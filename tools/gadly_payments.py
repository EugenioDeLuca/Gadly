"""Gadly product checkout: Stripe session, access pass, PDF gate."""

from __future__ import annotations

import logging
import secrets

from django.conf import settings
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from . import drose_awakening
from . import gadly_catalog
from . import gadly_mail
from .auth_throttle import SCOPE_GADLY_INTEREST, allow_email_flow
from .models import GadlyProductPass

logger = logging.getLogger(__name__)

SESSION_TOKENS_KEY = "gadly_product_tokens"


def _stripe_ready() -> bool:
    return drose_awakening._stripe_ready()


def _stripe_client():
    return drose_awakening._stripe_client()


def _checkout_url_name(request=None) -> str:
    return "gadly_product_checkout_en"


def _pay_success_url_name(request=None) -> str:
    return "gadly_product_pay_success_en"


def _thanks_url_name(request=None) -> str:
    return "gadly_product_thanks_en"


def _interest_url_name(request=None) -> str:
    return "gadly_product_interest_en"


def _product_url_name(request) -> str:
    return gadly_catalog._product_url_name(request)


def _pdf_url_name(request) -> str:
    return gadly_catalog._product_pdf_url_name(request)


def _is_sellable(product: dict) -> bool:
    return (product.get("status") or "") == "live" and bool(product.get("price_eur"))


def _session_tokens(request) -> dict:
    raw = request.session.get(SESSION_TOKENS_KEY) or {}
    if not isinstance(raw, dict):
        return {}
    return {str(k): str(v) for k, v in raw.items() if k and v}


def _set_product_session(request, product_pass: GadlyProductPass) -> None:
    tokens = _session_tokens(request)
    tokens[product_pass.product_slug] = product_pass.access_token
    request.session[SESSION_TOKENS_KEY] = tokens
    request.session.modified = True


def owned_slugs(request) -> set[str]:
    tokens = _session_tokens(request)
    if not tokens:
        return set()
    owned = set()
    for slug, token in tokens.items():
        row = GadlyProductPass.objects.filter(
            product_slug=slug, access_token=token, paid_at__isnull=False
        ).first()
        if row:
            owned.add(slug)
    return owned


def has_access(request, slug: str) -> bool:
    slug = (slug or "").strip().lower()
    if not slug:
        return False
    q = (request.GET.get("t") or request.GET.get("token") or "").strip()
    if q:
        return GadlyProductPass.objects.filter(
            product_slug=slug, access_token=q, paid_at__isnull=False
        ).exists()
    token = _session_tokens(request).get(slug, "")
    if not token:
        return False
    return GadlyProductPass.objects.filter(
        product_slug=slug, access_token=token, paid_at__isnull=False
    ).exists()


def require_access_or_checkout(request, slug: str):
    """Return None if allowed, otherwise a redirect to the product page (preorder)."""
    if has_access(request, slug):
        return None
    return redirect(_product_url_name(request), slug=slug)


def _apply_paid(
    product_pass: GadlyProductPass, *, session_id: str = "", payment_intent: str = ""
) -> None:
    product_pass.paid_at = timezone.now()
    if session_id:
        product_pass.stripe_checkout_session_id = session_id
    if payment_intent:
        product_pass.stripe_payment_intent = payment_intent
    product_pass.save()


def _ensure_paid_pass(
    *,
    email: str,
    slug: str,
    session_id: str = "",
    payment_intent: str = "",
) -> GadlyProductPass:
    product_pass = None
    if session_id:
        product_pass = GadlyProductPass.objects.filter(
            stripe_checkout_session_id=session_id, product_slug=slug
        ).first()
    if product_pass is None:
        product_pass = GadlyProductPass.objects.filter(
            email=email, product_slug=slug
        ).first()
    if product_pass is None:
        product_pass = GadlyProductPass(
            email=email,
            product_slug=slug,
            access_token=secrets.token_urlsafe(32),
        )
    if not product_pass.is_paid:
        _apply_paid(
            product_pass,
            session_id=session_id,
            payment_intent=payment_intent,
        )
    elif session_id and product_pass.stripe_checkout_session_id != session_id:
        product_pass.stripe_checkout_session_id = session_id
        product_pass.save(update_fields=["stripe_checkout_session_id", "updated_at"])
    return product_pass


def _grant_bundle_children(
    *,
    email: str,
    product: dict,
    session_id: str = "",
    payment_intent: str = "",
) -> None:
    if not product.get("is_bundle"):
        return
    for child_slug in product.get("includes") or []:
        if gadly_catalog.get_product(child_slug) is None:
            continue
        _ensure_paid_pass(
            email=email,
            slug=child_slug,
            session_id=session_id,
            payment_intent=payment_intent,
        )


def fulfill_checkout_session(session, request=None) -> GadlyProductPass | None:
    """Idempotent unlock after Stripe Checkout payment for a product PDF."""
    meta = getattr(session, "metadata", None) or {}
    if hasattr(meta, "to_dict"):
        meta = meta.to_dict()
    email = (meta.get("email") or getattr(session, "customer_email", None) or "").strip().lower()
    slug = (meta.get("product_slug") or "").strip().lower()
    session_id = getattr(session, "id", "") or ""
    payment_intent = getattr(session, "payment_intent", None) or ""
    if isinstance(payment_intent, dict):
        payment_intent = payment_intent.get("id") or ""
    payment_status = getattr(session, "payment_status", "") or ""
    if payment_status and payment_status != "paid":
        return None
    if not email or not slug:
        logger.warning("Gadly Stripe session missing email/slug: %s", session_id)
        return None
    product = gadly_catalog.get_product(slug)
    if product is None:
        logger.warning("Gadly Stripe session unknown slug %s (%s)", slug, session_id)
        return None

    product_pass = _ensure_paid_pass(
        email=email,
        slug=slug,
        session_id=session_id,
        payment_intent=str(payment_intent or ""),
    )
    _grant_bundle_children(
        email=email,
        product=product,
        session_id=session_id,
        payment_intent=str(payment_intent or ""),
    )
    if request is not None:
        gadly_mail.send_access_email(
            request,
            email=email,
            product=product,
            access_token=product_pass.access_token,
        )
    return product_pass


def _create_checkout_session(request, *, email: str, product: dict) -> str:
    client = _stripe_client()
    slug = product["slug"]
    success = request.build_absolute_uri(
        reverse(_pay_success_url_name(request), kwargs={"slug": slug})
    )
    cancel = request.build_absolute_uri(
        reverse(_product_url_name(request), kwargs={"slug": slug}) + "?cancelled=1"
    )
    if "?" in success:
        success = f"{success}&session_id={{CHECKOUT_SESSION_ID}}"
    else:
        success = f"{success}?session_id={{CHECKOUT_SESSION_ID}}"

    amount_cents = int(product.get("price_eur") or 0) * 100
    if amount_cents <= 0:
        raise ValueError("product has no price")

    session = client.checkout.Session.create(
        mode="payment",
        customer_email=email,
        client_reference_id=f"{email}:{slug}",
        success_url=success,
        cancel_url=cancel,
        line_items=[
            {
                "quantity": 1,
                "price_data": {
                    "currency": "eur",
                    "unit_amount": amount_cents,
                    "product_data": {
                        "name": str(product.get("name") or slug),
                        "description": str(product.get("blurb") or "Gadly PDF"),
                    },
                },
            }
        ],
        metadata={"email": email, "product_slug": slug},
        payment_intent_data={"metadata": {"email": email, "product_slug": slug}},
    )
    return session.url


def _checkout_ctx(request, product, **extra):
    sellable = _is_sellable(product)
    return drose_awakening._ctx(
        request,
        product=product,
        stripe_ready=_stripe_ready(),
        product_sellable=sellable,
        product_can_pay=sellable and _stripe_ready(),
        product_url_name=_product_url_name(request),
        product_pdf_url_name=_pdf_url_name(request),
        product_preview_url_name=gadly_catalog._product_preview_url_name(request),
        product_checkout_url_name=_checkout_url_name(request),
        **extra,
    )


def _render_product_preorder(
    request,
    product,
    *,
    email="",
    email_error="",
    notice="",
    notice_kind="",
):
    """Interest/preorder form lives on the product page — no duplicate /buy/ UI."""
    return gadly_catalog._render_product_browser(
        request,
        initial_slug=product["slug"],
        bundles=False,
        email=email,
        email_error=email_error,
        notice=notice,
        notice_kind=notice_kind or drose_awakening._notice_kind(notice),
    )


def process_preorder_post(request, product):
    """Handle email preorder/interest (or Stripe) from the product page form."""
    slug = product["slug"]
    email_value, email, email_error = drose_awakening._parse_email_input(
        request.POST.get("email") or "",
        empty_error=_("Enter email"),
    )
    if email_error:
        return _render_product_preorder(
            request,
            product,
            email=email_value,
            email_error=email_error,
        )

    paid = GadlyProductPass.objects.filter(
        email=email, product_slug=slug, paid_at__isnull=False
    ).first()
    if paid:
        # Do not unlock from email alone: resend personal link (throttled).
        mail_ok, mail_throttle_msg = allow_email_flow(
            request, scope=SCOPE_GADLY_INTEREST, email=email
        )
        if not mail_ok:
            return _render_product_preorder(
                request,
                product,
                email=email_value,
                notice=mail_throttle_msg,
                notice_kind="warn",
            )
        gadly_mail.send_access_email(
            request,
            email=email,
            product=product,
            access_token=paid.access_token,
        )
        return _render_product_preorder(
            request,
            product,
            email=email_value,
            notice=_("We emailed your personal download link."),
            notice_kind="ok",
        )

    if _is_sellable(product) and _stripe_ready():
        GadlyProductPass.objects.get_or_create(
            email=email,
            product_slug=slug,
            defaults={},
        )
        try:
            url = _create_checkout_session(request, email=email, product=product)
        except Exception:
            logger.exception("Gadly Stripe checkout create failed")
            return _render_product_preorder(
                request,
                product,
                email=email_value,
                email_error=_("Payment could not start. Try again in a moment."),
            )
        return redirect(url)

    # Interest (soon, or live without Stripe keys yet).
    GadlyProductPass.objects.get_or_create(
        email=email,
        product_slug=slug,
        defaults={},
    )
    # Always confirm in UI; skip email when throttled (anti-spam).
    mail_ok, _mail_throttle_msg = allow_email_flow(
        request, scope=SCOPE_GADLY_INTEREST, email=email
    )
    if mail_ok:
        gadly_mail.send_interest_email(request, email=email, product=product)
    return redirect(_interest_url_name(request), slug=slug)


@require_http_methods(["GET", "POST"])
def checkout(request, slug):
    """Legacy /buy/ URL — always redirect to the product page (single canonical UI)."""
    product = gadly_catalog.get_product(slug)
    if not product or not product.get("price_eur"):
        raise Http404(_("Unknown product"))
    if not gadly_catalog._is_public_product(product):
        return redirect("gadly_product_en", slug=gadly_catalog.SOFT_LAUNCH_SLUG)
    if has_access(request, slug):
        return redirect(_thanks_url_name(request), slug=slug)
    return redirect("gadly_product_en", slug=product["slug"])


@require_GET
def pay_success(request, slug):
    product = gadly_catalog.get_product(slug)
    if not product:
        raise Http404(_("Unknown product"))

    session_id = (request.GET.get("session_id") or "").strip()
    if not session_id or not _stripe_ready():
        return redirect(_product_url_name(request), slug=slug)

    try:
        client = _stripe_client()
        session = client.checkout.Session.retrieve(session_id)
    except Exception:
        logger.exception("Gadly Stripe session retrieve failed: %s", session_id)
        return redirect(_product_url_name(request), slug=slug)

    product_pass = fulfill_checkout_session(session, request=request)
    if product_pass is None or product_pass.product_slug != slug:
        return redirect(_product_url_name(request), slug=slug)

    _set_product_session(request, product_pass)
    if product.get("is_bundle"):
        for child_slug in product.get("includes") or []:
            child = GadlyProductPass.objects.filter(
                email=product_pass.email,
                product_slug=child_slug,
                paid_at__isnull=False,
            ).first()
            if child:
                _set_product_session(request, child)
    return redirect(_thanks_url_name(request), slug=slug)


@require_GET
def thanks(request, slug):
    product = gadly_catalog.get_product(slug)
    if not product:
        raise Http404(_("Unknown product"))
    if not has_access(request, slug):
        return redirect(_product_url_name(request), slug=slug)
    q = (request.GET.get("t") or request.GET.get("token") or "").strip()
    if q:
        row = GadlyProductPass.objects.filter(
            product_slug=slug, access_token=q, paid_at__isnull=False
        ).first()
        if row:
            _set_product_session(request, row)
    return render(
        request,
        "tools/gadly_product_thanks.html",
        _checkout_ctx(request, product),
    )


@require_GET
def interest_saved(request, slug):
    """Confirmation page after interest signup (no payment yet)."""
    product = gadly_catalog.get_product(slug)
    if not product or not product.get("price_eur"):
        raise Http404(_("Unknown product"))
    return render(
        request,
        "tools/gadly_product_interest.html",
        _checkout_ctx(request, product),
    )


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Stripe webhook: unlock product PDF on checkout.session.completed."""
    if not _stripe_ready():
        return HttpResponseBadRequest("stripe not configured")
    secret = (getattr(settings, "STRIPE_WEBHOOK_SECRET", "") or "").strip()
    if not secret:
        logger.error("Gadly Stripe webhook rejected: STRIPE_WEBHOOK_SECRET missing")
        return HttpResponseBadRequest("webhook secret required")
    payload = request.body
    sig = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    client = _stripe_client()
    try:
        event = client.Webhook.construct_event(payload, sig, secret)
    except Exception:
        logger.exception("Gadly Stripe webhook verification failed")
        return HttpResponseBadRequest("invalid payload")

    event_type = event["type"] if isinstance(event, dict) else event.type
    data_object = (
        event["data"]["object"] if isinstance(event, dict) else event.data.object
    )
    if event_type in (
        "checkout.session.completed",
        "checkout.session.async_payment_succeeded",
    ):
        try:
            if isinstance(data_object, dict):
                session = client.checkout.Session.retrieve(data_object.get("id"))
            else:
                session = data_object
            fulfill_checkout_session(session)
        except Exception:
            logger.exception("Gadly Stripe fulfill failed")
            return HttpResponse(status=500)
    return HttpResponse(status=200)
