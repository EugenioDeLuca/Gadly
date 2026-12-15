"""Gadly product hub: catalog registry and public pages.

Brand: Gadly (domain). Meaning toolkit for products:
  G = Get, D = Digital. Claim (EN, fixed): Get Digital, Daily
  Mark: the gear is the brand mark for paid digital products.

Add a product here when ready. Status:
  - live: public product page + sellable offer
  - soon: listed (and may have a product page) but not sellable yet
"""

from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from . import drose_awakening
from . import ordine_del_giorno


# Soft-launch catalog: one thread — daily life in order (same shape, bundle-ready).
# Each single = 4 brochure tools. Blurb = problem → solution. No “1 PDF” framing.
_FORMAT_FOUR = gettext_lazy("4 tools")

PRODUCTS: list[dict] = [
    {
        "slug": ordine_del_giorno.SLUG,
        "name": gettext_lazy("Order in the Day"),
        "category": gettext_lazy("Productivity"),
        "category_key": "productivity",
        "blurb": (
            gettext_lazy("You start many things and finish only a few."),
            gettext_lazy("The day fills up, yet nothing important really lands."),
            gettext_lazy("This gives you clear priorities and a day you can close."),
        ),
        # Soft-launch: promessa / lista interesse (niente checkout finché il kit non è pronto)
        "status": "soon",
        "price_eur": ordine_del_giorno.PRICE_EUR,
        "format_label": _FORMAT_FOUR,
        "deliverables_from": "ordine_del_giorno",
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "When the day feels full and empty at once, four tools put priorities, focus, and closure back in place. You see what matters, protect the deep work, and end the day with a clean handoff to tomorrow."
                ),
            },
        ],
    },
    {
        "slug": "soldi-sotto-controllo",
        "name": gettext_lazy("Money Under Control"),
        "category": gettext_lazy("Money"),
        "category_key": "money",
        "blurb": (
            gettext_lazy("You never quite see where the money goes."),
            gettext_lazy("Without a clear picture, saving stays a vague hope."),
            gettext_lazy("This makes spending clear and saving start without jargon."),
        ),
        "status": "soon",
        "price_eur": 15,
        "format_label": _FORMAT_FOUR,
        "deliverables": [
            {
                "title": gettext_lazy("The map"),
                "detail": gettext_lazy("See income and spending in one clear view."),
            },
            {
                "title": gettext_lazy("The sheet"),
                "detail": gettext_lazy("Ready template to track where money goes."),
            },
            {
                "title": gettext_lazy("The rule"),
                "detail": gettext_lazy("One simple save habit without jargon."),
            },
            {
                "title": gettext_lazy("The month"),
                "detail": gettext_lazy(
                    "A monthly check so you keep the thread.\u00a0Five money blocks and what to do next."
                ),
            },
            {
                "title": gettext_lazy("The snags"),
                "detail": gettext_lazy("Five money blocks and what to do next."),
                "brochure_omit_detail": True,
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "When money feels foggy, four tools show the flow, the save rule, and a monthly check you can keep. You map income and spending, start a simple save habit, and close each month knowing what to do next."
                ),
            },
        ],
    },
    {
        "slug": "sport-senza-scuse",
        "name": gettext_lazy("Sport Without Excuses"),
        "category": gettext_lazy("Wellbeing"),
        "category_key": "wellbeing",
        "blurb": (
            gettext_lazy("You mean to train, then the week eats the plan."),
            gettext_lazy("Busy days win, and the rhythm never quite starts."),
            gettext_lazy("This builds a training rhythm you can keep on real weeks."),
        ),
        "status": "soon",
        "price_eur": 15,
        "format_label": _FORMAT_FOUR,
        "deliverables": [
            {
                "title": gettext_lazy("The plan"),
                "detail": gettext_lazy("A clear weekly training structure."),
            },
            {
                "title": gettext_lazy("The sheet"),
                "detail": gettext_lazy("Ready log to track your sessions."),
            },
            {
                "title": gettext_lazy("The warm-up"),
                "detail": gettext_lazy("A short start so you actually begin."),
            },
            {
                "title": gettext_lazy("The week"),
                "detail": gettext_lazy(
                    "Seven days with room for real life.\u00a0Five training blocks and what to do next."
                ),
            },
            {
                "title": gettext_lazy("The snags"),
                "detail": gettext_lazy("Five training blocks and what to do next."),
                "brochure_omit_detail": True,
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "When excuses win the week, four tools give you a plan, a log, a short start, and a rhythm that fits real life. You know what to do, you actually begin, and busy days stop wiping the whole week out."
                ),
            },
        ],
    },
    {
        "slug": "abitudini-che-restano",
        "name": gettext_lazy("Habits That Stick"),
        "category": gettext_lazy("Habits"),
        "category_key": "habits",
        "blurb": (
            gettext_lazy("Habits restart, then fade within days."),
            gettext_lazy("Busy weeks win, and the streak never quite sticks."),
            gettext_lazy("This builds small repeats that hold a whole week."),
        ),
        "status": "soon",
        "price_eur": 15,
        "format_label": _FORMAT_FOUR,
        "deliverables": [
            {
                "title": gettext_lazy("The cue"),
                "detail": gettext_lazy("One clear trigger so the habit starts."),
            },
            {
                "title": gettext_lazy("The sheet"),
                "detail": gettext_lazy("Ready log for the tiny daily repeat."),
            },
            {
                "title": gettext_lazy("The streak"),
                "detail": gettext_lazy("A simple way to see progress without guilt."),
            },
            {
                "title": gettext_lazy("The week"),
                "detail": gettext_lazy(
                    "Seven days built for real life.\u00a0Five habit blocks and what to do next."
                ),
            },
            {
                "title": gettext_lazy("The snags"),
                "detail": gettext_lazy("Five habit blocks and what to do next."),
                "brochure_omit_detail": True,
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "When habits keep slipping, four tools lock a cue, a log, a streak, and a week you can actually finish. You start with a clear trigger, keep the tiny repeat visible, and close the week without restarting from zero."
                ),
            },
        ],
    },
    {
        "slug": "esame-senza-panico",
        "name": gettext_lazy("Exam Without Panic"),
        "category": gettext_lazy("Study"),
        "category_key": "study",
        "blurb": (
            gettext_lazy("You study hard, then panic eats the plan."),
            gettext_lazy("Effort scatters, and the last days become a spiral."),
            gettext_lazy("This gives you a seven-day path you can follow."),
        ),
        "status": "soon",
        "price_eur": 15,
        "format_label": _FORMAT_FOUR,
        "deliverables": [
            {
                "title": gettext_lazy("The method"),
                "detail": gettext_lazy("How to study in focused blocks."),
            },
            {
                "title": gettext_lazy("Memory"),
                "detail": gettext_lazy("Techniques that stick without panic."),
            },
            {
                "title": gettext_lazy("Templates"),
                "detail": gettext_lazy("Ready sheets for the seven days."),
            },
            {
                "title": gettext_lazy("The plan"),
                "detail": gettext_lazy("A day-by-day path to the exam."),
            },
            {
                "title": gettext_lazy("The snags"),
                "detail": gettext_lazy("Five study blocks and what to do next."),
                "brochure_omit_detail": True,
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "When exam panic scatters your study, four tools give method, memory, ready sheets, and a day-by-day path. You work in focused blocks, keep what you learn, and walk into the exam with a plan instead of a spiral."
                ),
            },
        ],
    },
    {
        "slug": "bundle-daily-3",
        "name": gettext_lazy("Daily Core · 3"),
        "category": gettext_lazy("Bundle"),
        "category_key": "bundle-core",
        "is_bundle": True,
        "includes": [
            ordine_del_giorno.SLUG,
            "soldi-sotto-controllo",
            "sport-senza-scuse",
        ],
        "blurb": (
            gettext_lazy("Day, money, and training keep falling apart alone."),
            gettext_lazy("Fixing one piece fails when the other two drag it down."),
            gettext_lazy("This pack locks the three core systems together."),
        ),
        "status": "soon",
        "price_eur": 35,
        "format_label": gettext_lazy("3 tools"),
        "deliverables": [
            {
                "title": gettext_lazy("Order in the Day"),
                "detail": gettext_lazy("Priorities and a day you can close."),
            },
            {
                "title": gettext_lazy("Money Under Control"),
                "detail": gettext_lazy("See the flow and start saving."),
            },
            {
                "title": gettext_lazy("Sport Without Excuses"),
                "detail": gettext_lazy("A training rhythm for busy weeks."),
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "Three tools, one thread: order the day, the money, and the body without buying them one by one. You get the three core systems that hold a normal week: priorities, cash flow, and training, working as one pack."
                ),
            },
        ],
    },
    {
        "slug": "bundle-daily-5",
        "name": gettext_lazy("Full Daily · 5"),
        "category": gettext_lazy("Bundle"),
        "category_key": "bundle-full",
        "is_bundle": True,
        "includes": [
            ordine_del_giorno.SLUG,
            "soldi-sotto-controllo",
            "sport-senza-scuse",
            "abitudini-che-restano",
            "esame-senza-panico",
        ],
        "blurb": (
            gettext_lazy("Every area of the week has its own mess."),
            gettext_lazy("Day, money, body, habits, and study pull in five directions."),
            gettext_lazy("This pack covers the full daily line in one go."),
        ),
        "status": "soon",
        "price_eur": 55,
        "format_label": gettext_lazy("5 tools"),
        "deliverables": [
            {
                "title": gettext_lazy("Order in the Day"),
                "detail": gettext_lazy("Priorities and a day you can close."),
            },
            {
                "title": gettext_lazy("Money Under Control"),
                "detail": gettext_lazy("See the flow and start saving."),
            },
            {
                "title": gettext_lazy("Sport Without Excuses"),
                "detail": gettext_lazy("A training rhythm for busy weeks."),
            },
            {
                "title": gettext_lazy("Habits That Stick"),
                "detail": gettext_lazy("Small repeats that survive the week."),
            },
            {
                "title": gettext_lazy("Exam Without Panic"),
                "detail": gettext_lazy("A seven-day path without the spiral."),
            },
        ],
        "sections": [
            {
                "title": gettext_lazy("What is it?"),
                "body": gettext_lazy(
                    "All five tools in one pack: day, money, training, habits, and study in one daily system. One purchase covers the full line so every area of the week shares the same clear method."
                ),
            },
        ],
    },
]


def _no_orphan_line(text: str, tail: int = 2) -> str:
    """Keep the last words together so EN wrap doesn’t leave one word alone."""
    text = (text or "").strip()
    if not text:
        return text
    # Già con NBSP manuali (es. blurb IT bilanciati): non ritoccare
    if "\u00a0" in text:
        return text
    words = text.split(" ")
    if len(words) <= tail:
        return "\u00a0".join(words)
    return " ".join(words[:-tail]) + "\u00a0" + "\u00a0".join(words[-tail:])


def _should_glue_orphans() -> bool:
    """Sempre: in IT/EN le code orfane su blurb stacked sono brutte."""
    return True


def _resolve_blurb(raw_blurb):
    """Single string, or two lines that stack like Privacy split."""
    glue = _should_glue_orphans()
    if isinstance(raw_blurb, (list, tuple)):
        lines = [str(part) for part in raw_blurb if str(part).strip()]
        if glue:
            # Ultime 3 parole unite: niente coda orfana, senza blocchi troppo lunghi
            lines = [_no_orphan_line(part, tail=3) for part in lines]
        return " ".join(lines), lines
    text = str(raw_blurb)
    if glue:
        text = _no_orphan_line(text, tail=3)
    return text, []


def _resolve_sections(raw_sections):
    sections = []
    glue = _should_glue_orphans()
    for raw in raw_sections or []:
        body = raw.get("body")
        if isinstance(body, (list, tuple)):
            body_lines = [str(part) for part in body if str(part).strip()]
            if glue:
                body_lines = [_no_orphan_line(part) for part in body_lines]
            body_text = " ".join(body_lines)
        else:
            body_text = str(body or "")
            if glue:
                # Longer EN prose: keep last 3 words together
                body_text = _no_orphan_line(body_text, tail=3)
            body_lines = []
        sections.append(
            {
                "title": str(raw.get("title") or ""),
                "body": body_text,
                "body_lines": body_lines,
            }
        )
    return sections


def _resolve_deliverables(raw):
    if raw.get("deliverables_from") == "ordine_del_giorno":
        source = ordine_del_giorno.deliverables()
    else:
        source = raw.get("deliverables") or []
    items = []
    for item in source:
        title = str(item.get("title") or "").replace(" ", "\u00a0")
        items.append(
            {
                "title": title,
                "detail": str(item.get("detail") or ""),
                "brochure_omit_detail": bool(item.get("brochure_omit_detail")),
            }
        )
    return items


def _brochure_prose(deliverables, sections=None):
    """Una frase sotto Cosa ricevi (non il muro dei 4 detail)."""
    for section in sections or []:
        body = (section.get("body") or "").strip()
        if body:
            return body
    details = [
        item["detail"]
        for item in deliverables
        if item.get("detail") and not item.get("brochure_omit_detail")
    ]
    return " ".join(details)


def _bundle_save_percent(raw: dict, price_by_slug: dict[str, int]) -> int | None:
    """% risparmio vs somma dei singoli (solo pack)."""
    if not raw.get("is_bundle"):
        return None
    bundle_price = raw.get("price_eur")
    includes = raw.get("includes") or []
    if not bundle_price or not includes:
        return None
    total = 0
    for slug in includes:
        part = price_by_slug.get(slug)
        if not part:
            return None
        total += part
    if total <= bundle_price:
        return None
    return int(round((total - bundle_price) * 100 / total))


def _products():
    """Resolved catalog (lazy strings evaluated in active language)."""
    price_by_slug = {
        str(raw["slug"]): int(raw["price_eur"])
        for raw in PRODUCTS
        if raw.get("price_eur") and not raw.get("is_bundle")
    }
    # SLUG costante (ordine_nel_giorno) è già in PRODUCTS
    items = []
    for raw in PRODUCTS:
        blurb, blurb_lines = _resolve_blurb(raw["blurb"])
        price = raw.get("price_eur")
        deliverables = _resolve_deliverables(raw)
        sections = _resolve_sections(raw.get("sections"))
        save_pct = _bundle_save_percent(raw, price_by_slug)
        save_label = ""
        if save_pct:
            save_label = _("Save %(pct)s%%") % {"pct": save_pct}
        items.append(
            {
                "slug": raw["slug"],
                "name": str(raw["name"]),
                "category": str(raw["category"]) if raw.get("category") else "",
                "category_key": (raw.get("category_key") or "").strip().lower(),
                "blurb": blurb,
                "blurb_lines": blurb_lines,
                "status": raw.get("status") or "soon",
                "sections": sections,
                "deliverables": deliverables,
                "brochure_prose": _brochure_prose(deliverables, sections),
                "price_eur": price,
                "price_label": f"{price} €" if price else "",
                "save_percent": save_pct,
                "save_label": save_label,
                "format_label": str(raw["format_label"]) if raw.get("format_label") else "",
                "has_pdf": bool(deliverables),
                "is_bundle": bool(raw.get("is_bundle")),
            }
        )
    return items


def _browser_products(*, bundles: bool = False):
    """Product carousel list: singles OR bundles — never mixed."""
    return [item for item in _products() if bool(item.get("is_bundle")) is bundles]


# Soft-launch renames (old brochure slugs → current)
_SLUG_ALIASES = {
    "menopausa-in-equilibrio": "sport-senza-scuse",
    "famiglia-senza-schermo": "abitudini-che-restano",
    "ordine-del-giorno": "ordine-nel-giorno",
}


def get_product(slug: str):
    key = (slug or "").strip().lower()
    key = _SLUG_ALIASES.get(key, key)
    for product in _products():
        if product["slug"] == key:
            return product
    return None


def _product_url_name(request=None) -> str:
    """Canonical public product URLs are English (`/products/...`)."""
    return "gadly_product_en"


def _product_pdf_url_name(request=None) -> str:
    return "gadly_product_pdf_en"


def _product_preview_url_name(request=None) -> str:
    return "gadly_product_preview_en"


def _product_preview_file_url_name(request=None) -> str:
    return "gadly_product_preview_file_en"


def _product_checkout_url_name(request=None) -> str:
    return "gadly_product_checkout_en"


def _products_index_url_name(request=None) -> str:
    return "gadly_products_en"


def _build_catalog_pdf(product: dict) -> bytes:
    """Soft-launch PDF: cover + one page per deliverable (full copy later)."""
    from fpdf import FPDF

    brand = drose_awakening._pdf_text("Gadly")
    tagline = drose_awakening._pdf_text("Get Digital, Daily")
    product_name = drose_awakening._pdf_text(product.get("name") or "")
    blurb = drose_awakening._pdf_text(product.get("blurb") or "")
    contains = drose_awakening._pdf_text(_("This file contains:"))
    items = product.get("deliverables") or []
    write_here = drose_awakening._pdf_text(_("Write here"))

    class ProductPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                return
            self.set_font("Helvetica", "", 9)
            self.set_text_color(90, 105, 120)
            self.set_x(self.l_margin)
            self.cell(0, 6, f"{brand}  |  {product_name}", new_x="LMARGIN", new_y="NEXT")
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
            self.cell(half, 5, tagline, align="L")
            self.cell(half, 5, str(self.page_no()), align="R")

    pdf = ProductPDF(unit="mm", format="A4")
    pdf.set_compression(False)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(18, 22, 18)
    usable = pdf.w - pdf.l_margin - pdf.r_margin

    def block(text, *, size=11, style="", gap=0, color=(20, 28, 36)):
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*color)
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(usable, max(5.5, size * 0.52), drose_awakening._pdf_text(text))
        if gap:
            pdf.ln(gap)

    pdf.add_page()
    pdf.ln(18)
    block(brand, size=14, style="B", gap=2, color=(20, 55, 82))
    block(tagline, size=11, gap=10, color=(47, 111, 173))
    block(product_name, size=26, style="B", gap=6, color=(20, 55, 82))
    if blurb:
        block(blurb, size=13, gap=12, color=(20, 55, 82))
    block(contains, size=12, style="B", gap=4, color=(20, 55, 82))
    for i, item in enumerate(items, start=1):
        block(
            f"{i}. {drose_awakening._pdf_text(item['title'])}",
            size=12,
            style="B",
            gap=1,
            color=(20, 55, 82),
        )
        block(
            drose_awakening._pdf_text(item["detail"]),
            size=11,
            gap=4,
            color=(55, 78, 98),
        )

    for i, item in enumerate(items, start=1):
        pdf.add_page()
        block(
            f"{i}. {drose_awakening._pdf_text(item['title'])}",
            size=18,
            style="B",
            gap=4,
            color=(20, 55, 82),
        )
        block(
            drose_awakening._pdf_text(item["detail"]),
            size=13,
            gap=8,
            color=(20, 55, 82),
        )
        block(write_here, size=11, style="B", gap=3, color=(55, 78, 98))
        pdf.set_draw_color(170, 180, 190)
        for _line in range(8):
            y = pdf.get_y() + 8
            if y > pdf.h - 24:
                break
            pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            pdf.set_y(y + 1)

    return bytes(pdf.output())


def product_pdf(request, slug):
    """Download product PDF (requires paid access)."""
    from . import gadly_payments

    product = get_product(slug)
    if not product or not product.get("has_pdf"):
        raise Http404(_("Unknown product"))
    blocked = gadly_payments.require_access_or_checkout(request, slug)
    if blocked is not None:
        return blocked
    if slug == ordine_del_giorno.SLUG:
        return ordine_del_giorno.pdf_response(request)

    from . import gadly_product_kits

    if product.get("is_bundle"):
        raw = gadly_product_kits.build_bundle_pdf(product)
    else:
        raw = gadly_product_kits.build_kit_pdf(
            slug, product_name=str(product.get("name") or "")
        )
        if raw is None:
            raw = _build_catalog_pdf(product)
    lang = (get_language() or "it")[:2]
    filename = f"{slug}-{lang}.pdf"
    response = HttpResponse(raw, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Content-Length"] = str(len(raw))
    return response


def _build_preview_pdf(product: dict) -> bytes:
    """Free sample: cover + first deliverable only (full PDF stays behind paywall)."""
    from fpdf import FPDF

    brand = drose_awakening._pdf_text("Gadly")
    tagline = drose_awakening._pdf_text("Get Digital, Daily")
    product_name = drose_awakening._pdf_text(product.get("name") or "")
    blurb = drose_awakening._pdf_text(product.get("blurb") or "")
    preview_label = drose_awakening._pdf_text(_("Preview"))
    sample_note = drose_awakening._pdf_text(
        _("This is a free preview. Buy the product to unlock the full PDF.")
    )
    items = product.get("deliverables") or []
    first = items[0] if items else None

    pdf = FPDF(unit="mm", format="A4")
    pdf.set_compression(False)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(18, 22, 18)
    usable = pdf.w - pdf.l_margin - pdf.r_margin

    def block(text, *, size=11, style="", gap=0, color=(20, 28, 36)):
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*color)
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(usable, max(5.5, size * 0.52), drose_awakening._pdf_text(text))
        if gap:
            pdf.ln(gap)

    pdf.add_page()
    pdf.ln(16)
    block(brand, size=14, style="B", gap=2, color=(20, 55, 82))
    block(tagline, size=11, gap=6, color=(47, 111, 173))
    block(preview_label, size=12, style="B", gap=8, color=(154, 52, 18))
    block(product_name, size=24, style="B", gap=6, color=(20, 55, 82))
    if blurb:
        block(blurb, size=13, gap=10, color=(20, 55, 82))
    block(sample_note, size=11, gap=10, color=(90, 105, 120))
    if first:
        block(
            drose_awakening._pdf_text(first.get("title") or ""),
            size=16,
            style="B",
            gap=4,
            color=(20, 55, 82),
        )
        if first.get("detail"):
            block(
                drose_awakening._pdf_text(first["detail"]),
                size=12,
                gap=4,
                color=(55, 78, 98),
            )

    return bytes(pdf.output())


def product_preview_file(request, slug):
    """Raw preview PDF bytes (embedded by the preview page)."""
    product = get_product(slug)
    if not product or not product.get("has_pdf"):
        raise Http404(_("Unknown product"))
    raw = _build_preview_pdf(product)
    lang = (get_language() or "it")[:2]
    filename = f"{slug}-preview-{lang}.pdf"
    response = HttpResponse(raw, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    response["Content-Length"] = str(len(raw))
    return response


# Icone anteprima (stile finestra): sequenza per categoria, max 4 card.
_PREVIEW_PACK_ICONS = {
    "productivity": ("checklist", "sheet", "calendar", "bolt"),
    "money": ("coin", "sheet", "checklist", "calendar"),
    "wellbeing": ("dumbbell", "sheet", "bolt", "calendar"),
    "habits": ("checklist", "sheet", "bolt", "calendar"),
    "study": ("book", "checklist", "sheet", "calendar"),
    "bundle": ("spark", "checklist", "sheet", "calendar"),
}


def _preview_pack_cards(product) -> list[dict]:
    """Deliverable utili → mini-finestre (4 tools; bundle fino a 5)."""
    cat = product.get("category_key") or ""
    icons = _PREVIEW_PACK_ICONS.get(cat, ("checklist", "sheet", "calendar", "bolt"))
    limit = 5 if product.get("is_bundle") else 4
    cards = []
    for item in product.get("deliverables") or []:
        if item.get("brochure_omit_detail"):
            continue
        # Titoli brochure usano NBSP (una riga nei nomi); qui servono spazi
        # normali così le mini-card mobile/tablet possono andare a capo.
        title = str(item.get("title") or "").replace("\u00a0", " ").strip()
        if not title:
            continue
        cards.append({"title": title, "icon": icons[len(cards) % len(icons)]})
        if len(cards) >= limit:
            break
    return cards


def _preview_short_blurb_lines(product) -> list[str]:
    """Anteprima: 2 righe max (problema → soluzione). La brochure prodotto resta lunga."""
    lines = [str(x).strip() for x in (product.get("blurb_lines") or []) if str(x).strip()]
    if len(lines) >= 3:
        return [lines[0], lines[-1]]
    if lines:
        return lines
    blurb = str(product.get("blurb") or "").strip()
    return [blurb] if blurb else []


def _preview_short_intro(intro_body: str, fallback: str) -> str:
    """Prima frase sola: l’anteprima non ripete il box brochure lungo."""
    text = (intro_body or "").strip() or (fallback or "").strip()
    if not text:
        return ""
    for sep in (". ", "! ", "? "):
        if sep in text:
            end = text.index(sep) + 1
            return text[:end].strip()
    return text


def product_preview(request, slug):
    """In-site presentation: short slides + interest CTA."""
    product = get_product(slug)
    if not product or not product.get("has_pdf"):
        raise Http404(_("Unknown product"))
    sections = product.get("sections") or []
    intro = sections[0] if sections else None
    preview_blurb_lines = _preview_short_blurb_lines(product)
    blurb = " ".join(preview_blurb_lines)
    intro_body = _preview_short_intro(
        (intro.get("body") if intro else "") or "",
        blurb,
    )
    pack_cards = _preview_pack_cards(product)
    is_bundle = bool(product.get("is_bundle"))
    # 1) cos’è · 2) cosa ricevi (4 tools / pezzi bundle) · 3) CTA
    slides = [
        {
            "kicker": "",
            "title": (intro.get("title") if intro else "") or str(_("What is it?")),
            "body": intro_body,
            "visual": "spark" if is_bundle else "checklist",
        }
    ]
    if pack_cards:
        if is_bundle:
            pack_body = str(_("One pack. Here is the pack."))
        else:
            pack_body = str(_("Four clear tools. Here is the pack."))
        slides.append(
            {
                "kicker": "",
                "title": str(_("What you receive")),
                "body": pack_body,
                "kind": "pack",
                "cards": pack_cards,
            }
        )
    slides.append(
        {
            "kicker": "",
            "title": str(_("Ready to preorder?")),
            "body_lines": (
                str(_("Leave your email with Preorder.")),
                str(_("We will tell you when it is for sale.")),
            ),
            "visual": "mail",
        }
    )
    return render(
        request,
        "tools/gadly_product_preview.html",
        drose_awakening._ctx(
            request,
            product=product,
            preview_blurb_lines=preview_blurb_lines,
            preview_slides=slides,
            product_url_name=_product_url_name(request),
            product_checkout_url_name=_product_checkout_url_name(request),
        ),
    )


def _render_product_browser(
    request,
    *,
    initial_slug: str | None = None,
    bundles: bool = False,
):
    """Horizontal product browser: one dedicated slide per tool + bottom arrows."""
    from . import gadly_payments

    products = _browser_products(bundles=bundles)
    owned = gadly_payments.owned_slugs(request)
    for item in products:
        item["can_download"] = item["slug"] in owned
    initial = None
    if initial_slug:
        initial = next((item for item in products if item["slug"] == initial_slug), None)
        if initial is None:
            raise Http404(_("Unknown product"))
    elif products:
        initial = products[0]
    return render(
        request,
        "tools/gadly_products.html",
        drose_awakening._ctx(
            request,
            products=products,
            products_empty=not products,
            initial_slug=(initial or {}).get("slug") if initial else "",
            initial_product=initial,
            browser_kind="bundles" if bundles else "products",
            product_url_name=_product_url_name(request),
            product_pdf_url_name=_product_pdf_url_name(request),
            product_preview_url_name=_product_preview_url_name(request),
            product_checkout_url_name=_product_checkout_url_name(request),
        ),
    )


def products_index(request):
    return _render_product_browser(request, bundles=False)


def bundles_index(request):
    return _render_product_browser(request, bundles=True)


def product_detail(request, slug):
    product = get_product(slug)
    if product is None:
        raise Http404(_("Unknown product"))
    return _render_product_browser(
        request,
        initial_slug=slug,
        bundles=bool(product.get("is_bundle")),
    )
