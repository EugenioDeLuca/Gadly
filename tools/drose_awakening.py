"""7-day closed path: know who you really are — 30 seconds a door."""

import json
import logging
import secrets
from datetime import timedelta
from pathlib import Path

import stripe
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .auth_brand import drose_email_brand_preview
from .models import DrosePathPass

logger = logging.getLogger(__name__)

DEFAULT_PLAN_ID = "prova"
DEFAULT_PATH_ID = "cicli"
DEFAULT_DOOR_N = 1
SESSION_TOKEN_KEY = "drose_path_token"
SESSION_NOTICE_KEY = "drose_notice"
FREE_TRIAL_DAYS = 7
FREE_MAX_DOOR = 3
MID_MAX_DOOR = 5
PATH_DAYS = 7
# Soft launch: catalog stays closed until a second path exists.
PATHS_CATALOG_OPEN = False
MAGIC_LINK_MINUTES = 30
# Decoy: mid is close in price to full, so completo feels like the smart buy.
PLAN_RANK = {"prova": 0, "intermedio": 1, "completo": 2, "biblioteca": 2}


def _paths():
    """Catalog of journeys. Plans (free/mid/full) belong to a live path."""
    return [
        {
            "id": "cicli",
            "name": _("Know who you really are"),
            "blurb": _("Seven doors. Thirty seconds a day."),
            "status": "live",
            "doors": 7,
            "days": PATH_DAYS,
            "includes": [
                _("7 doors"),
                _("30 seconds a day"),
                _("Free start on doors 1-3"),
            ],
        },
        {
            "id": "presenza",
            "name": _("Stay present"),
            "blurb": _("A second path. Coming next."),
            "status": "soon",
            "doors": 7,
            "days": PATH_DAYS,
            "includes": [
                _("Body and day, without fleeing"),
                _("Same short rhythm"),
                _("Opens after the first path"),
            ],
        },
        {
            "id": "silenzio",
            "name": _("Inner silence"),
            "blurb": _("A third path. Coming later."),
            "status": "soon",
            "doors": 7,
            "days": PATH_DAYS,
            "includes": [
                _("Less noise, clearer mind"),
                _("Same closed format"),
                _("Opens later"),
            ],
        },
    ]


def _resolve_path(path_id: str | None):
    paths = _paths()
    by_id = {p["id"]: p for p in paths}
    pid = (path_id or "").strip().lower()
    return by_id.get(pid, by_id[DEFAULT_PATH_ID])


def _plans():
    """Free sample, mid decoy (doors 1-5), full path (all 7)."""
    return [
        {
            "id": "prova",
            "name": _("Free start"),
            "price_eur": 0,
            "trial_days": FREE_TRIAL_DAYS,
            "access_days": FREE_TRIAL_DAYS,
            "max_door": FREE_MAX_DOOR,
            "blurb": _("Three doors. Thirty seconds each."),
            "includes": [
                _("Doors 1-3 unlocked"),
                _("7 days to try"),
                _("No homework"),
            ],
            "featured": False,
            "has_audio": False,
            "is_free": True,
        },
        {
            "id": "intermedio",
            "name": _("Middle path · 5 doors"),
            "price_eur": 15,
            "trial_days": None,
            "access_days": None,
            "max_door": MID_MAX_DOOR,
            "blurb": _("Five doors. Pay once."),
            "includes": [
                _("Doors 1-5 unlocked"),
                _("30 seconds a day"),
                _("Pay once · keep this access"),
            ],
            "featured": False,
            "has_audio": False,
            "is_free": False,
        },
        {
            "id": "completo",
            "name": _("Full path · 7 days"),
            "price_eur": 19,
            "trial_days": None,
            "access_days": None,  # pay once → keep the closed path
            "max_door": None,
            "blurb": _("Know who you really are. Seven doors, thirty seconds a day."),
            "includes": [
                _("All 7 doors"),
                _("30 seconds a day"),
                _("Pay once · keep this path"),
            ],
            "featured": True,
            "has_audio": False,
            "is_free": False,
        },
    ]

def _doors():
    """Path 1 — Know who you really are. Revelation → what you stop → 30s anchor."""
    return [
        {
            "n": 1,
            "title": _("More than the role"),
            "line": _("You are not only the part the world sees."),
            "zone": _("Day 1"),
            "zone_hint": _("Free. Under the name and the job, another layer."),
            "opens": _("You stop answering “who am I?” with a role."),
            "body": [
                _("Under the name and the job there is a quieter layer."),
                _("Stop answering with résumé words."),
                _("Thirty seconds: hand on the chest. Ask once — who am I, really? Do not answer with words."),
            ],
        },
        {
            "n": 2,
            "title": _("The body knows"),
            "line": _("Misalignment shows in the body first."),
            "zone": _("Day 2"),
            "zone_hint": _("Free. The body tells the truth before the mind does."),
            "opens": _("You stop ignoring what the body already said."),
            "body": [
                _("Tension, locked jaw, shallow breath are signals — not noise."),
                _("Stop pushing through without listening."),
                _("Thirty seconds: scan shoulders, jaw, belly. Name one sensation. Nothing else."),
            ],
        },
        {
            "n": 3,
            "title": _("Under the noise"),
            "line": _("Feeling speaks before the mind explains."),
            "zone": _("Day 3"),
            "zone_hint": _("Free. Closer to who you are than any story."),
            "opens": _("You hear one true feeling without a story."),
            "body": [
                _("Thoughts cover. Feeling is closer to who you are."),
                _("Stop explaining the feeling away."),
                _("Thirty seconds: notice one feeling under the thoughts. Only hear it."),
            ],
        },
        {
            "n": 4,
            "title": _("The quiet signal"),
            "line": _("Alignment arrives as a quiet pull, not a speech."),
            "zone": _("Day 4"),
            "zone_hint": _("Paid. The deeper self rarely shouts."),
            "opens": _("You catch one small signal without forcing it."),
            "body": [
                _("The deeper self rarely shouts."),
                _("Stop hunting for a big answer."),
                _("Thirty seconds: wait for one quiet intuition. If none comes, that silence is enough."),
            ],
        },
        {
            "n": 5,
            "title": _("The part that left"),
            "line": _("What feels empty often left during pain."),
            "zone": _("Day 5"),
            "zone_hint": _("Paid. A missing piece is a map, not a defect."),
            "opens": _("You name one distant part without fixing it."),
            "body": [
                _("A sense of missing pieces is a map — not proof that you are broken."),
                _("Stop calling it only “I’m broken.”"),
                _("Thirty seconds: name one part of you that feels far. Only name it."),
            ],
        },
        {
            "n": 6,
            "title": _("The pattern"),
            "line": _("What repeats is unfinished — not bad luck."),
            "zone": _("Day 6"),
            "zone_hint": _("Full path. Same conflict returning means a lesson still open."),
            "opens": _("You make one choice from the inner voice."),
            "body": [
                _("The same conflict returning means a lesson still open."),
                _("Stop answering only with haste and habit."),
                _("Thirty seconds: one tiny choice from the inner voice. Then do it."),
            ],
        },
        {
            "n": 7,
            "title": _("Back home"),
            "line": _("You reconnect now, in the body — not later."),
            "zone": _("Day 7"),
            "zone_hint": _("Full path. Knowing is useless without a daily return."),
            "opens": _("You ask what the deeper self needs today."),
            "body": [
                _("Knowing is useless without a daily return."),
                _("Stop starting the day only from the phone."),
                _("Thirty seconds: hand on the chest. Ask — what does my deeper self need today? Follow the feeling."),
            ],
        },
    ]


PLANS = None
DOORS = None


def _resolve_plan(plan_id: str | None):
    plans = _plans()
    by_id = {p["id"]: p for p in plans}
    pid = (plan_id or "").strip().lower()
    if pid in ("testo",):
        pid = "prova"
    if pid == "biblioteca":
        # Legacy plan → full closed path
        pid = "completo"
    return by_id.get(pid, by_id[DEFAULT_PLAN_ID])


def _door_content_unlocked(path_pass: DrosePathPass | None, door_n: int) -> bool:
    """Full door body: free only up to max_door; paid = all."""
    if path_pass is None:
        return False
    plan = _resolve_plan(path_pass.plan_id)
    max_door = plan.get("max_door")
    if max_door is None:
        return True
    return int(door_n) <= int(max_door)


def _pop_notice(request) -> str:
    raw = (request.session.pop(SESSION_NOTICE_KEY, None) or "").strip()
    if raw:
        request.session.modified = True
    if raw == "expired":
        return _("Your access period ended. Choose a plan to continue.")
    if raw == "logged_out":
        return _("You are logged out.")
    if raw == "payment_cancelled":
        return _("Payment cancelled. You can try again when ready.")
    if raw == "payment_failed":
        return _("Payment could not be confirmed. Try again or write to support.")
    if raw == "magic_sent":
        return _("Check your email for the login link. It expires in 30 minutes.")
    if raw == "magic_invalid":
        return _("That login link is invalid or expired. Request a new one.")
    return ""


def _notice_kind(notice: str) -> str:
    """ok | warn | '' — drives soft message style (no alert boxes)."""
    text = (notice or "").strip()
    if not text:
        return ""
    ok_markers = (
        _("Check your email for the login link. It expires in 30 minutes."),
        _("You are logged out."),
    )
    if text in ok_markers:
        return "ok"
    return "warn"


def _parse_email_input(raw: str, *, empty_error: str) -> tuple[str, str, str]:
    """Return (display_value, normalized_email, field_error)."""
    value = (raw or "").strip()
    if not value:
        return "", "", empty_error
    try:
        validate_email(value)
    except ValidationError:
        return value, "", _("Enter a valid email")
    return value, value.lower(), ""


def _set_notice(request, code: str) -> None:
    request.session[SESSION_NOTICE_KEY] = code
    request.session.modified = True


def _clear_pass_session(request) -> None:
    if SESSION_TOKEN_KEY in request.session:
        request.session.pop(SESSION_TOKEN_KEY, None)
        request.session.modified = True


def _pass_is_active(path_pass: DrosePathPass) -> bool:
    """Free trial or paid plan that was actually paid, and not expired."""
    if path_pass.is_expired:
        return False
    plan = _resolve_plan(path_pass.plan_id)
    if plan.get("is_free"):
        return True
    return path_pass.is_paid


def _get_pass(request) -> DrosePathPass | None:
    token = (request.session.get(SESSION_TOKEN_KEY) or "").strip()
    if not token:
        return None
    path_pass = DrosePathPass.objects.filter(access_token=token).first()
    if path_pass is None:
        _clear_pass_session(request)
        return None
    if not _pass_is_active(path_pass):
        _clear_pass_session(request)
        if path_pass.is_expired:
            _set_notice(request, "expired")
        return None
    return path_pass


def _set_pass_session(request, path_pass: DrosePathPass) -> None:
    request.session[SESSION_TOKEN_KEY] = path_pass.access_token
    request.session.modified = True


def _stripe_ready() -> bool:
    return bool(getattr(settings, "STRIPE_SECRET_KEY", ""))


def _stripe_client():
    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe


def _expiry_for_plan(plan: dict):
    """None = no expiry (paid forever for that plan)."""
    if plan.get("is_free"):
        days = plan.get("trial_days") or FREE_TRIAL_DAYS
        return timezone.now() + timedelta(days=int(days))
    days = plan.get("access_days")
    if days is None:
        return None
    return timezone.now() + timedelta(days=int(days))


def _apply_paid_plan(path_pass: DrosePathPass, plan: dict, *, session_id: str = "", payment_intent: str = "") -> None:
    path_pass.plan_id = plan["id"]
    path_pass.expires_at = _expiry_for_plan(plan)
    path_pass.paid_at = timezone.now()
    if session_id:
        path_pass.stripe_checkout_session_id = session_id
    if payment_intent:
        path_pass.stripe_payment_intent = payment_intent
    if path_pass.pk:
        path_pass.save(
            update_fields=[
                "plan_id",
                "expires_at",
                "paid_at",
                "stripe_checkout_session_id",
                "stripe_payment_intent",
                "updated_at",
            ]
        )
    else:
        path_pass.save()


def _fulfill_checkout_session(session) -> DrosePathPass | None:
    """Idempotent unlock after Stripe Checkout payment."""
    meta = getattr(session, "metadata", None) or {}
    if hasattr(meta, "to_dict"):
        meta = meta.to_dict()
    email = (meta.get("email") or getattr(session, "customer_email", None) or "").strip().lower()
    plan_id = (meta.get("plan_id") or "").strip().lower()
    session_id = getattr(session, "id", "") or ""
    payment_intent = getattr(session, "payment_intent", None) or ""
    if isinstance(payment_intent, dict):
        payment_intent = payment_intent.get("id") or ""
    payment_status = getattr(session, "payment_status", "") or ""
    if payment_status and payment_status != "paid":
        return None
    if not email or not plan_id:
        logger.warning("Stripe session missing email/plan metadata: %s", session_id)
        return None
    plan = _resolve_plan(plan_id)
    if plan.get("is_free"):
        return None

    path_pass = None
    if session_id:
        path_pass = DrosePathPass.objects.filter(stripe_checkout_session_id=session_id).first()
    if path_pass is None:
        path_pass = DrosePathPass.objects.filter(email=email).order_by("-updated_at").first()
    if path_pass is None:
        path_pass = DrosePathPass(email=email, plan_id=plan["id"])
        path_pass.access_token = secrets.token_urlsafe(32)

    if path_pass.is_paid and path_pass.plan_id == plan["id"] and not path_pass.is_expired:
        if session_id and path_pass.stripe_checkout_session_id != session_id:
            path_pass.stripe_checkout_session_id = session_id
            path_pass.save(update_fields=["stripe_checkout_session_id", "updated_at"])
        return path_pass

    _apply_paid_plan(path_pass, plan, session_id=session_id, payment_intent=str(payment_intent or ""))
    return path_pass


def _issue_magic_token(path_pass: DrosePathPass) -> str:
    token = secrets.token_urlsafe(32)
    path_pass.login_token = token
    path_pass.login_token_expires_at = timezone.now() + timedelta(minutes=MAGIC_LINK_MINUTES)
    path_pass.save(update_fields=["login_token", "login_token_expires_at", "updated_at"])
    return token


def _clear_magic_token(path_pass: DrosePathPass) -> None:
    path_pass.login_token = ""
    path_pass.login_token_expires_at = None
    path_pass.save(update_fields=["login_token", "login_token_expires_at", "updated_at"])


def _send_magic_link_email(request, path_pass: DrosePathPass, token: str) -> bool:
    login_url = request.build_absolute_uri(
        reverse("drose_awakening_magic", kwargs={"token": token})
    )
    lang = (getattr(request, "LANGUAGE_CODE", None) or "it")[:2]
    brand = drose_email_brand_preview(request)
    with override(lang):
        subject = _("Your Drose login link")
        plain = _(
            "Open this link to resume your path (valid %(minutes)s minutes):\n\n"
            "%(url)s\n\n"
            "If you did not ask for this, you can ignore the email.\n\n"
            "Drose"
        ) % {"minutes": MAGIC_LINK_MINUTES, "url": login_url}
        html = render_to_string(
            "tools/emails/drose_magic_link.html",
            {
                "login_url": login_url,
                "minutes": MAGIC_LINK_MINUTES,
                **brand,
            },
            request=request,
        )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@gadly.local")
    msg = EmailMultiAlternatives(subject, plain, from_email, [path_pass.email])
    msg.attach_alternative(html, "text/html")
    try:
        msg.send(fail_silently=False)
        return True
    except Exception:
        logger.exception("Drose magic link email failed for %s", path_pass.email)
        return False


def _create_checkout_session(request, *, email: str, plan: dict) -> str:
    """Create Stripe Checkout Session; return hosted URL."""
    client = _stripe_client()
    success = request.build_absolute_uri(reverse("drose_awakening_pay_success"))
    cancel = request.build_absolute_uri(
        reverse("drose_awakening_checkout") + f"?piano={plan['id']}&cancelled=1"
    )
    if "?" in success:
        success = f"{success}&session_id={{CHECKOUT_SESSION_ID}}"
    else:
        success = f"{success}?session_id={{CHECKOUT_SESSION_ID}}"

    amount_cents = int(plan["price_eur"]) * 100
    session = client.checkout.Session.create(
        mode="payment",
        customer_email=email,
        client_reference_id=email,
        success_url=success,
        cancel_url=cancel,
        line_items=[
            {
                "quantity": 1,
                "price_data": {
                    "currency": "eur",
                    "unit_amount": amount_cents,
                    "product_data": {
                        "name": str(plan["name"]),
                        "description": str(plan.get("blurb") or "Drose path"),
                    },
                },
            }
        ],
        metadata={"email": email, "plan_id": plan["id"]},
        payment_intent_data={"metadata": {"email": email, "plan_id": plan["id"]}},
    )
    return session.url


def _ctx(request=None, **extra):
    path_pass = _get_pass(request) if request is not None else None
    plan = None
    if path_pass:
        plan = _resolve_plan(path_pass.plan_id)
    data = {
        "brand": "Gadly",
        "tagline": _("One problem. One clear product."),
        # Tagline: always English. G=Get, D=Digital (product naming toolkit).
        "grace": "Get Digital, Daily",
        "brand_lockup": "Gadly",
        "plans": _plans(),
        "paths": _paths(),
        "default_plan_id": DEFAULT_PLAN_ID,
        "default_path_id": DEFAULT_PATH_ID,
        "doors": _doors(),
        "path_pass": path_pass,
        "path_plan": plan,
        "has_path_access": path_pass is not None,
        "doors_done": set(path_pass.doors_done or []) if path_pass else set(),
        "path_days": PATH_DAYS,
        "free_max_door": FREE_MAX_DOOR,
    }
    data.update(extra)
    return data


def _pdf_text(value: str) -> str:
    """Normalize copy for core PDF fonts (Western European)."""
    text = str(value or "").replace("\u00a0", " ").replace("·", "-").replace("—", "-").replace("–", "-")
    return text.encode("latin-1", "replace").decode("latin-1")


def _unlocked_doors_for_pass(path_pass: DrosePathPass) -> list[dict]:
    return [d for d in _doors() if _door_content_unlocked(path_pass, d["n"])]


def _workbook_door_extras(door: dict) -> dict:
    """Writing prompts + typical mistake for each door page."""
    n = int(door["n"])
    extras = {
        1: {
            "prompt_a": _("Which loop did I notice today?"),
            "prompt_b": _("Where and when does it usually start?"),
            "mistake": _("Do not fix it yet. Naming is enough for this door."),
        },
        2: {
            "prompt_a": _("What urge did I interrupt?"),
            "prompt_b": _("What stayed for a second after the three breaths?"),
            "mistake": _("Do not use the pause to rush better. Only stop once."),
        },
        3: {
            "prompt_a": _("Which sense did I stay with?"),
            "prompt_b": _("What pulled me away, and how did I return?"),
            "mistake": _("Do not turn the minute into a performance."),
        },
        4: {
            "prompt_a": _("Which ordinary act did I leave alone?"),
            "prompt_b": _("What 'upgrade' did I refuse?"),
            "mistake": _("Do not make the ordinary act special or spiritual."),
        },
        5: {
            "prompt_a": _("Which word held the hour?"),
            "prompt_b": _("When did attention want to split?"),
            "mistake": _("Do not collect many words. One is enough."),
        },
        6: {
            "prompt_a": _("What did I feel when nothing was earned?"),
            "prompt_b": _("What bargain did the mind try to make?"),
            "mistake": _("Do not grade the quiet. Rest is not a score."),
        },
        7: {
            "prompt_a": _("What remained when I stopped becoming?"),
            "prompt_b": _("How did the day end without the race?"),
            "mistake": _("Do not answer forever. Ask once, then stop."),
        },
    }
    return extras.get(
        n,
        {
            "prompt_a": _("My note"),
            "prompt_b": _("When / where I notice it"),
            "mistake": _("Do not turn this into a performance."),
        },
    )


def _build_workbook_pdf(path_pass: DrosePathPass, plan: dict) -> bytes:
    """Cover + door pages: why, practice, write lines, done signal, mistake."""
    from fpdf import FPDF

    doors = _unlocked_doors_for_pass(path_pass)
    brand = _pdf_text("Gadly")
    tagline = _pdf_text("Get Digital, Daily")
    title = _pdf_text(_("Workbook"))
    why_label = _pdf_text(_("Why this door"))
    practice_label = _pdf_text(_("Practice"))
    write_label = _pdf_text(_("Write here"))
    done_label = _pdf_text(_("Done when"))
    mistake_label = _pdf_text(_("Typical mistake"))
    how_label = _pdf_text(_("How to use"))
    map_label = _pdf_text(_("Your doors in this workbook"))

    class WorkbookPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                return
            self.set_font("Helvetica", "", 9)
            self.set_text_color(90, 105, 120)
            self.set_x(self.l_margin)
            self.cell(0, 6, f"{brand}  |  {title}", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(180, 190, 200)
            self.set_line_width(0.3)
            y = self.get_y() + 1
            self.line(self.l_margin, y, self.w - self.r_margin, y)
            self.ln(6)
            self.set_text_color(20, 28, 36)

        def footer(self):
            self.set_y(-14)
            self.set_font("Helvetica", "", 8)
            self.set_text_color(120, 130, 140)
            self.set_x(self.l_margin)
            half = (self.w - self.l_margin - self.r_margin) / 2
            self.cell(half, 5, _pdf_text(_("Know who you really are")), align="L")
            self.cell(half, 5, str(self.page_no()), align="R")

    pdf = WorkbookPDF(unit="mm", format="A4")
    pdf.set_compression(False)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(18, 22, 18)

    usable = pdf.w - pdf.l_margin - pdf.r_margin

    def _rule(*, gap_before=3, gap_after=4):
        pdf.ln(gap_before)
        pdf.set_draw_color(200, 208, 216)
        pdf.set_line_width(0.25)
        y = pdf.get_y()
        pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
        pdf.ln(gap_after)

    def _block(text, *, size=11, style="", gap=0, color=(20, 28, 36), leading=None):
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*color)
        pdf.set_font("Helvetica", style, size)
        lh = leading if leading is not None else max(5.5, size * 0.52)
        pdf.multi_cell(usable, lh, text)
        if gap:
            pdf.ln(gap)

    def _section(label):
        _rule()
        _block(label, size=10, style="B", gap=2, color=(55, 78, 98))

    def _write_lines(count=3, height=8):
        pdf.set_draw_color(170, 180, 190)
        pdf.set_line_width(0.2)
        for _i in range(count):
            pdf.set_x(pdf.l_margin)
            y = pdf.get_y() + height
            if y > pdf.h - 22:
                break
            pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            pdf.set_y(y)

    # Cover
    pdf.add_page()
    pdf.set_fill_color(246, 248, 250)
    pdf.rect(0, 0, pdf.w, 48, style="F")
    pdf.set_y(16)
    _block(brand, size=26, style="B", gap=2)
    _block(tagline, size=13, style="I", gap=2, color=(70, 85, 100))
    pdf.set_y(56)
    _block(title, size=20, style="B", gap=3)
    _block(_pdf_text(_("Know who you really are")), size=13, gap=2)
    _block(_pdf_text(plan.get("name") or ""), size=12, color=(55, 78, 98))
    if path_pass.email:
        _block(_pdf_text(path_pass.email), size=11, gap=4, color=(90, 105, 120))
    else:
        pdf.ln(4)

    _section(how_label)
    for step in (
        _("1. Print it, or write on a tablet."),
        _("2. Fill one door, then stop for the day."),
        _("3. Do not skip ahead to fix yourself."),
        _("4. Come back to the same page if the loop returns."),
    ):
        _block(_pdf_text(step), size=11, gap=1.5)

    _section(map_label)
    _block(
        _pdf_text(
            _("Includes the doors unlocked on your plan: %(count)s of 7.")
            % {"count": len(doors)}
        ),
        size=11,
        gap=3,
        color=(70, 85, 100),
    )
    for door in doors:
        _block(
            _pdf_text(
                _("Door %(n)s - %(title)s")
                % {"n": door["n"], "title": door["title"]}
            )
            + "  -  "
            + _pdf_text(door["zone"]),
            size=11,
            gap=1.2,
        )
    pdf.ln(6)
    _block(
        _pdf_text(
            _("Print it. Fill one door at a time. Do not rush to the next page.")
        ),
        size=10,
        style="I",
        color=(90, 105, 120),
    )

    for door in doors:
        extras = _workbook_door_extras(door)
        pdf.add_page()
        _block(
            _pdf_text(
                _("Door %(n)s - %(title)s")
                % {"n": door["n"], "title": door["title"]}
            ),
            size=18,
            style="B",
            gap=2,
        )
        _block(_pdf_text(door["line"]), size=12, style="I", gap=1, color=(55, 78, 98))
        _block(_pdf_text(door["zone"]), size=10, gap=1, color=(90, 105, 120))

        _section(why_label)
        _block(_pdf_text(door["zone_hint"]), size=11, gap=1)

        _section(practice_label)
        for i, step in enumerate(door.get("body") or [], start=1):
            _block(_pdf_text(f"{i}. {step}"), size=11, gap=2)

        _section(write_label)
        _block(_pdf_text(extras["prompt_a"]), size=11, gap=1, color=(55, 78, 98))
        _write_lines(3)
        pdf.ln(4)
        _block(_pdf_text(extras["prompt_b"]), size=11, gap=1, color=(55, 78, 98))
        _write_lines(3)

        _section(done_label)
        _block(_pdf_text(door["opens"]), size=11, gap=1)

        _section(mistake_label)
        _block(_pdf_text(extras["mistake"]), size=11, style="I", color=(90, 70, 80))

    return bytes(pdf.output())


@require_GET
def workbook_download(request):
    """Download the printable workbook PDF for unlocked doors only."""
    path_pass = _get_pass(request)
    if path_pass is None:
        return redirect("drose_awakening_login")
    plan = _resolve_plan(path_pass.plan_id)
    pdf_bytes = _build_workbook_pdf(path_pass, plan)
    lang = (getattr(request, "LANGUAGE_CODE", None) or "en")[:2]
    filename = (
        "eserciziario-il-percorso.pdf" if lang == "it" else "workbook-the-path.pdf"
    )
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Cache-Control"] = "no-store"
    return response


def redirect_home(request, *args, **kwargs):
    """Legacy product URLs land on the brand hub."""
    return redirect("home")


def landing(request):
    from . import gadly_catalog

    product = gadly_catalog.get_product(gadly_catalog.SOFT_LAUNCH_SLUG)
    return render(
        request,
        "tools/drose_awakening_landing.html",
        _ctx(request, product=product),
    )


def privacy(request):
    return render(request, "tools/drose_awakening_privacy.html", _ctx(request))


def terms(request):
    return render(request, "tools/drose_awakening_terms.html", _ctx(request))


def contact(request):
    return render(request, "tools/drose_awakening_contact.html", _ctx(request))



def paths_catalog(request):
    """Entry: open the first (live) path card. Closed for soft launch."""
    if not PATHS_CATALOG_OPEN:
        return redirect("home")
    return redirect("drose_awakening_path_detail", path_id=DEFAULT_PATH_ID)


def path_detail(request, path_id):
    if not PATHS_CATALOG_OPEN:
        return redirect("home")
    paths_list = _paths()
    by_id = {p["id"]: p for p in paths_list}
    path = by_id.get((path_id or "").strip().lower())
    if path is None:
        raise Http404("Unknown path")
    idx = next(i for i, p in enumerate(paths_list) if p["id"] == path["id"])
    prev_path = paths_list[(idx - 1) % len(paths_list)]
    next_path = paths_list[(idx + 1) % len(paths_list)]
    return render(
        request,
        "tools/drose_awakening_paths.html",
        _ctx(
            request,
            path=path,
            prev_path=prev_path,
            next_path=next_path,
            path_index=idx + 1,
            path_total=len(paths_list),
        ),
    )


def plans(request):
    """Entry: open the free plan for the live path."""
    return redirect("drose_awakening_plan", plan_id=DEFAULT_PLAN_ID)


def plan_detail(request, plan_id):
    plans_list = _plans()
    by_id = {p["id"]: p for p in plans_list}
    plan = by_id.get((plan_id or "").strip().lower())
    if plan is None:
        raise Http404("Unknown plan")
    idx = next(i for i, p in enumerate(plans_list) if p["id"] == plan["id"])
    prev_plan = plans_list[(idx - 1) % len(plans_list)]
    next_plan = plans_list[(idx + 1) % len(plans_list)]
    live_path = _resolve_path(DEFAULT_PATH_ID)
    return render(
        request,
        "tools/drose_awakening_plans.html",
        _ctx(
            request,
            plan=plan,
            prev_plan=prev_plan,
            next_plan=next_plan,
            plan_index=idx + 1,
            plan_total=len(plans_list),
            live_path=live_path,
        ),
    )


def checkout(request):
    plan = _resolve_plan(request.GET.get("piano"))
    notice = ""
    if request.GET.get("cancelled") == "1":
        notice = _("Payment cancelled. You can try again when ready.")
    return render(
        request,
        "tools/drose_awakening_checkout.html",
        _ctx(
            request,
            selected_plan=plan,
            notice=notice,
            notice_kind=_notice_kind(notice),
            stripe_ready=_stripe_ready(),
            email=request.GET.get("email") or "",
        ),
    )


@require_http_methods(["GET", "POST"])
def checkout_submit(request):
    """Free: open path. Paid: redirect to Stripe Checkout (unlock after payment)."""
    if request.method == "POST":
        plan = _resolve_plan(request.POST.get("piano") or request.GET.get("piano"))
        email_value, email, email_error = _parse_email_input(
            request.POST.get("email") or "",
            empty_error=_("Enter an email to start the path"),
        )
        if email_error:
            return render(
                request,
                "tools/drose_awakening_checkout.html",
                _ctx(
                    request,
                    selected_plan=plan,
                    email=email_value,
                    email_error=email_error,
                    stripe_ready=_stripe_ready(),
                ),
            )

        if plan.get("is_free"):
            path_pass = DrosePathPass.objects.filter(email=email).order_by("-updated_at").first()
            if path_pass is None:
                path_pass = DrosePathPass(email=email, plan_id=plan["id"])
                path_pass.access_token = secrets.token_urlsafe(32)
                path_pass.expires_at = _expiry_for_plan(plan)
                path_pass.save()
            elif (path_pass.plan_id or "") == "prova" and not path_pass.is_expired and not path_pass.is_paid:
                _set_pass_session(request, path_pass)
                return redirect("drose_awakening_thanks")
            else:
                return render(
                    request,
                    "tools/drose_awakening_checkout.html",
                    _ctx(
                        request,
                        selected_plan=plan,
                        email=email,
                        stripe_ready=_stripe_ready(),
                        notice=_(
                            "Your free period already ended or was used. Choose a paid plan to continue."
                        ),
                    ),
                )
            _set_pass_session(request, path_pass)
            return redirect("drose_awakening_thanks")

        # Paid plan → Stripe
        if not _stripe_ready():
            return render(
                request,
                "tools/drose_awakening_checkout.html",
                _ctx(
                    request,
                    selected_plan=plan,
                    email=email,
                    stripe_ready=False,
                    notice=_(
                        "Card payments are not configured yet. Set Stripe keys on the server, or start free."
                    ),
                ),
            )

        # Resume if already paid and active for this or a higher plan.
        existing = DrosePathPass.objects.filter(email=email).order_by("-updated_at").first()
        if existing and existing.is_paid and not existing.is_expired:
            have = PLAN_RANK.get((existing.plan_id or "").strip().lower(), 0)
            want = PLAN_RANK.get(plan["id"], 0)
            if have >= want:
                _set_pass_session(request, existing)
                return redirect("drose_awakening_thanks")

        try:
            url = _create_checkout_session(request, email=email, plan=plan)
        except Exception:
            logger.exception("Stripe Checkout Session create failed for %s", email)
            return render(
                request,
                "tools/drose_awakening_checkout.html",
                _ctx(
                    request,
                    selected_plan=plan,
                    email=email,
                    stripe_ready=_stripe_ready(),
                    notice=_("Could not start card payment. Try again in a moment."),
                ),
            )
        return redirect(url)
    return checkout(request)


@require_GET
def pay_success(request):
    """Return from Stripe Checkout: confirm session and open path."""
    session_id = (request.GET.get("session_id") or "").strip()
    if not session_id or not _stripe_ready():
        _set_notice(request, "payment_failed")
        return redirect("drose_awakening_login")
    try:
        client = _stripe_client()
        session = client.checkout.Session.retrieve(session_id)
    except Exception:
        logger.exception("Stripe session retrieve failed: %s", session_id)
        _set_notice(request, "payment_failed")
        return redirect("drose_awakening_checkout")

    path_pass = _fulfill_checkout_session(session)
    if path_pass is None:
        _set_notice(request, "payment_failed")
        return redirect("drose_awakening_checkout")
    _set_pass_session(request, path_pass)
    return redirect("drose_awakening_thanks")


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Stripe webhook: unlock path on checkout.session.completed."""
    if not _stripe_ready():
        return HttpResponseBadRequest("stripe not configured")
    payload = request.body
    sig = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    secret = getattr(settings, "STRIPE_WEBHOOK_SECRET", "") or ""
    client = _stripe_client()
    try:
        if secret:
            event = client.Webhook.construct_event(payload, sig, secret)
        else:
            # Local/dev without webhook secret: parse JSON only (never use in prod).
            import json

            event = json.loads(payload.decode("utf-8"))
    except Exception:
        logger.exception("Stripe webhook verification failed")
        return HttpResponseBadRequest("invalid payload")

    event_type = event["type"] if isinstance(event, dict) else event.type
    data_object = (
        event["data"]["object"] if isinstance(event, dict) else event.data.object
    )
    if event_type in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        try:
            if isinstance(data_object, dict):
                session = client.checkout.Session.retrieve(data_object.get("id"))
            else:
                session = data_object
            _fulfill_checkout_session(session)
        except Exception:
            logger.exception("Stripe fulfill failed")
            return HttpResponse(status=500)
    return HttpResponse(status=200)


def thanks(request):
    path_pass = _get_pass(request)
    if path_pass is None:
        return redirect("drose_awakening_login")
    return render(
        request,
        "tools/drose_awakening_thanks.html",
        _ctx(request),
    )


def my_path(request):
    path_pass = _get_pass(request)
    if path_pass is None:
        return redirect("drose_awakening_login")
    doors = _doors()
    done = set(path_pass.doors_done or [])
    door_rows = [
        {
            **d,
            "done": d["n"] in done,
            "unlocked": _door_content_unlocked(path_pass, d["n"]),
        }
        for d in doors
    ]
    next_door = next((d for d in door_rows if d["unlocked"] and not d["done"]), None)
    open_doors = [d for d in door_rows if d["unlocked"]]
    return render(
        request,
        "tools/drose_awakening_path.html",
        _ctx(
            request,
            next_door=next_door,
            done_count=len([d for d in open_doors if d["done"]]),
            open_count=len(open_doors),
        ),
    )


@require_http_methods(["GET", "POST"])
def login(request):
    """Request a one-time email link to resume the path."""
    notice = _pop_notice(request)
    email_value = ""
    email_error = ""
    if request.method == "POST":
        email_value, email, email_error = _parse_email_input(
            request.POST.get("email") or "",
            empty_error=_("Enter your email"),
        )
        if not email_error:
            path_pass = DrosePathPass.objects.filter(email=email).order_by("-updated_at").first()
            if path_pass and _pass_is_active(path_pass):
                token = _issue_magic_token(path_pass)
                if _send_magic_link_email(request, path_pass, token):
                    _set_notice(request, "magic_sent")
                    return redirect("drose_awakening_login")
                _clear_magic_token(path_pass)
                notice = _("Could not send the login email. Try again in a moment.")
            elif path_pass and path_pass.is_expired:
                notice = _("Your access period ended. Choose a plan to continue.")
            elif path_pass and not path_pass.is_paid and not _resolve_plan(path_pass.plan_id).get(
                "is_free"
            ):
                notice = _("Payment is required for that plan. Complete checkout to open the path.")
            else:
                notice = _("No path with this email yet. Start free to open it.")
    return render(
        request,
        "tools/drose_awakening_enter.html",
        _ctx(
            request,
            notice=notice,
            notice_kind=_notice_kind(notice),
            email=email_value,
            email_error=email_error,
        ),
    )


@require_GET
def magic_login(request, token):
    """Consume one-time login link and open the path session."""
    raw = (token or "").strip()
    if not raw:
        _set_notice(request, "magic_invalid")
        return redirect("drose_awakening_login")
    path_pass = DrosePathPass.objects.filter(login_token=raw).first()
    if path_pass is None:
        _set_notice(request, "magic_invalid")
        return redirect("drose_awakening_login")
    expires = path_pass.login_token_expires_at
    if expires is None or expires < timezone.now() or not _pass_is_active(path_pass):
        _clear_magic_token(path_pass)
        _set_notice(request, "magic_invalid")
        return redirect("drose_awakening_login")
    _clear_magic_token(path_pass)
    _set_pass_session(request, path_pass)
    return redirect("drose_awakening_path")


def logout(request):
    _clear_pass_session(request)
    _set_notice(request, "logged_out")
    return redirect("drose_awakening_login")


def login_redirect(request):
    """Old /risveglio/entra/ URL → login form."""
    return redirect("drose_awakening_login")


@never_cache
@require_GET
def service_worker(request):
    """Serve SW under /risveglio/ so it can control the path app scope."""
    sw_path = Path(__file__).resolve().parent / "static" / "tools" / "js" / "drose-sw.js"
    try:
        body = sw_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise Http404("Service worker missing") from exc
    response = HttpResponse(body, content_type="application/javascript; charset=utf-8")
    response["Service-Worker-Allowed"] = "/risveglio/"
    response["Cache-Control"] = "no-cache"
    return response


def access(request):
    """With access → my path; otherwise preview door 1."""
    if _get_pass(request):
        return redirect("drose_awakening_path")
    return redirect("drose_awakening_door", door_n=DEFAULT_DOOR_N)


@require_http_methods(["GET", "POST"])
def door_detail(request, door_n):
    doors = _doors()
    door = next((d for d in doors if d["n"] == door_n), None)
    if door is None:
        raise Http404("Unknown door")
    path_pass = _get_pass(request)
    unlocked = _door_content_unlocked(path_pass, door["n"])

    if request.method == "POST":
        if not unlocked:
            return redirect("drose_awakening_plans")
        action = (request.POST.get("action") or "").strip()
        if action == "done":
            path_pass.mark_door_done(door["n"])
        return redirect("drose_awakening_path")

    idx = next(i for i, d in enumerate(doors) if d["n"] == door["n"])
    prev_door = doors[(idx - 1) % len(doors)]
    next_door = doors[(idx + 1) % len(doors)]
    done = door["n"] in set(path_pass.doors_done or []) if path_pass else False
    plan = _resolve_plan(path_pass.plan_id) if path_pass else None
    return render(
        request,
        "tools/drose_awakening_access.html",
        _ctx(
            request,
            preview=not unlocked,
            unlocked=unlocked,
            door=door,
            door_done=done,
            prev_door=prev_door,
            next_door=next_door,
            door_index=idx + 1,
            door_total=len(doors),
            show_audio=bool(plan and plan.get("has_audio")),
            needs_upgrade=bool(path_pass) and not unlocked,
        ),
    )
