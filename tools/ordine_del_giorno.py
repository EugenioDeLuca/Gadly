"""Giornata sotto controllo — digital product content and PDF kit."""

from __future__ import annotations

from django.http import HttpResponse
from django.utils.translation import gettext as _
from django.utils.translation import get_language
from django.utils.translation import pgettext

from . import drose_awakening


PRICE_EUR = 15
SLUG = "giornata-sotto-controllo"
# Soft-launch rename: keep old URLs working
SLUG_ALIASES = ("ordine-nel-giorno", "ordine-del-giorno")


def deliverables() -> list[dict]:
    """What the buyer receives — same list on page and PDF cover."""
    return [
        {
            "title": _("The method"),
            "detail": _("How to pick 1-3 priorities and leave the rest out."),
        },
        {
            "title": _("The daily sheet"),
            "detail": _("Ready template: priorities, focus, day closed."),
        },
        {
            "title": _("The rhythm"),
            "detail": _("Morning, during the day, evening. Three short checks."),
        },
        {
            "title": _("The week"),
            "detail": _("One simple line per day for seven days."),
        },
        {
            "title": _("The snags"),
            "detail": _("Five common blocks and what to do next."),
            # In brochure/anteprima restano i 4 tools; gli intoppi restano nel PDF.
            "brochure_omit_detail": True,
        },
    ]


def _pdf_text(value: str) -> str:
    return drose_awakening._pdf_text(value)


def _weekdays() -> list[str]:
    """Unique msgids — avoid clashing with Django's date catalog."""
    return [
        pgettext("ordine weekday", "Monday"),
        pgettext("ordine weekday", "Tuesday"),
        pgettext("ordine weekday", "Wednesday"),
        pgettext("ordine weekday", "Thursday"),
        pgettext("ordine weekday", "Friday"),
        pgettext("ordine weekday", "Saturday"),
        pgettext("ordine weekday", "Sunday"),
    ]


def build_pdf() -> bytes:
    """Operational kit: method + fillable sheets + rhythm + week + snags + extras."""
    from fpdf import FPDF

    brand = _pdf_text("Gadly")
    tagline = _pdf_text("Get Digital, Daily")
    product = _pdf_text(_("Day Under Control"))
    contains = _pdf_text(_("This file contains:"))
    items = deliverables()
    accent = (20, 55, 82)
    muted = (55, 78, 98)
    line_c = (170, 180, 190)

    class ProductPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                return
            self.set_font("Helvetica", "", 9)
            self.set_text_color(90, 105, 120)
            self.set_x(self.l_margin)
            self.cell(0, 6, f"{brand}  |  {product}", new_x="LMARGIN", new_y="NEXT")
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
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 20, 16)
    usable = pdf.w - pdf.l_margin - pdf.r_margin

    def block(text, *, size=11, style="", gap=0, color=(20, 28, 36)):
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*color)
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(usable, max(5.2, size * 0.5), _pdf_text(text))
        if gap:
            pdf.ln(gap)

    def rule():
        pdf.ln(2)
        pdf.set_draw_color(200, 208, 216)
        pdf.set_line_width(0.25)
        y = pdf.get_y()
        pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
        pdf.ln(3)

    def write_line(*, height=9):
        pdf.set_draw_color(*line_c)
        pdf.set_line_width(0.3)
        y = pdf.get_y() + height
        pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
        pdf.set_y(y + 2)

    def checkbox_row(label: str):
        """Empty square + writing line (works on print / tablet annotate)."""
        x0 = pdf.l_margin
        y0 = pdf.get_y()
        box = 4.2
        pdf.set_draw_color(*line_c)
        pdf.set_line_width(0.35)
        pdf.rect(x0, y0 + 0.4, box, box)
        pdf.set_xy(x0 + box + 2.5, y0)
        pdf.set_text_color(*muted)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(8, 5, _pdf_text(label), new_x="END", new_y="TOP")
        x_line = pdf.get_x() + 1
        pdf.set_draw_color(*line_c)
        pdf.line(x_line, y0 + 4.5, pdf.w - pdf.r_margin, y0 + 4.5)
        pdf.set_y(y0 + 9)

    def section_label(text: str):
        block(text, size=11, style="B", gap=2, color=muted)

    def daily_sheet_page(*, title: str, subtitle: str | None = None):
        pdf.add_page()
        block(title, size=18, style="B", gap=3, color=accent)
        if subtitle:
            block(subtitle, size=11, gap=5, color=muted)
        section_label(_("Date"))
        write_line(height=8)
        section_label(_("Today's three priorities"))
        block(
            _("Tick the one that must move first."),
            size=10,
            gap=3,
            color=muted,
        )
        for n in (1, 2, 3):
            checkbox_row(f"{n}.")
        pdf.ln(2)
        section_label(_("Main focus block (when / where)"))
        write_line(height=9)
        write_line(height=9)
        pdf.ln(1)
        section_label(_("Closed today"))
        for _i in range(3):
            write_line(height=9)
        pdf.ln(1)
        section_label(_("Carry to tomorrow (optional)"))
        write_line(height=9)
        write_line(height=9)

    # —— Cover ——
    pdf.add_page()
    pdf.ln(14)
    block(brand, size=14, style="B", gap=2, color=accent)
    block(tagline, size=11, gap=10, color=(47, 111, 173))
    block(product, size=28, style="B", gap=6, color=accent)
    block(_("One practical PDF to put order in your day."), size=13, gap=6, color=accent)
    block(
        _(
            "How to use: open on phone, tablet, or computer. Write on screen or "
            "print the sheets. Duplicate the daily pages when you need a fresh day."
        ),
        size=11,
        gap=10,
        color=muted,
    )
    block(contains, size=12, style="B", gap=4, color=accent)
    for i, item in enumerate(items, start=1):
        block(f"{i}. {_pdf_text(item['title'])}", size=12, style="B", gap=1, color=accent)
        block(_pdf_text(item["detail"]), size=11, gap=3, color=muted)

    # —— 1 Method ——
    pdf.add_page()
    block(_("1. The method"), size=18, style="B", gap=5, color=accent)
    block(_("In short"), size=12, style="B", gap=2, color=accent)
    block(
        _(
            "Each morning, write at most three priorities. Not a wish list: "
            "three things that would make the day feel done if you finish them."
        ),
        size=12,
        gap=4,
    )
    block(
        _(
            "Everything else is optional. If a new task arrives, it waits or it "
            "replaces one of the three - it does not sit on top."
        ),
        size=12,
        gap=6,
    )
    block(_("Do this"), size=12, style="B", gap=3, color=accent)
    steps = [
        _("1. Name at most three priorities for today."),
        _("2. Circle (or tick) the one that must move first."),
        _("3. Protect one focus block for that first priority."),
        _("4. In the evening, mark what closed and move the rest."),
    ]
    for step in steps:
        block(step, size=12, gap=3)
    pdf.ln(2)
    rule()
    block(
        _(
            "Rule: if you cannot name the next physical action, it is not a "
            "priority yet. Break it until you can."
        ),
        size=12,
        gap=2,
    )

    # —— 2 Daily sheet (primary) ——
    daily_sheet_page(
        title=_("2. The daily sheet"),
        subtitle=_("Fill one page per day. Keep it visible while you work."),
    )

    # —— 3 Rhythm ——
    pdf.add_page()
    block(_("3. The rhythm"), size=18, style="B", gap=5, color=accent)
    block(
        _("Three short checks. No long ritual — just return to the sheet."),
        size=12,
        gap=5,
        color=muted,
    )
    block(_("Morning - 2 minutes"), size=13, style="B", gap=2, color=accent)
    block(_("Choose the three priorities. Circle the one that must move first."), size=12, gap=5)
    block(_("During the day - 1 minute"), size=13, style="B", gap=2, color=accent)
    block(_("Ask: am I on a priority, or on noise? Return to the circled one."), size=12, gap=5)
    block(_("Evening - 2 minutes"), size=13, style="B", gap=2, color=accent)
    block(
        _("Mark what closed. Move what remains. Do not rebuild a giant list."),
        size=12,
        gap=2,
    )

    # —— 4 Week ——
    pdf.add_page()
    block(_("4. The week"), size=18, style="B", gap=4, color=accent)
    block(
        _("One line per day. Not a full planner: only the main outcome you want."),
        size=12,
        gap=3,
        color=muted,
    )
    section_label(_("Week of"))
    write_line(height=8)
    pdf.ln(2)
    for day in _weekdays():
        section_label(day)
        write_line(height=10)

    # —— 5 Snags ——
    pdf.add_page()
    block(_("5. The snags"), size=18, style="B", gap=5, color=accent)
    block(
        _("When the day slips, pick the matching snag and do the next move."),
        size=12,
        gap=4,
        color=muted,
    )
    snags = [
        (
            _("Too many things"),
            _("Cut to three. Park the rest on a waiting list, not on today."),
        ),
        (
            _("No energy"),
            _("Keep only the smallest priority. Finishing one beat is still order."),
        ),
        (
            _("Surprise interrupt"),
            _("Ask: does this replace a priority? If yes, swap. If no, it waits."),
        ),
        (
            _("Endless scrolling / busywork"),
            _("Return to the circled priority for twenty minutes. Then reassess."),
        ),
        (
            _("Nothing got done"),
            _("Write why in one line. Tomorrow, make priority 1 embarrassingly small."),
        ),
    ]
    for title, tip in snags:
        rule()
        block(title, size=12, style="B", gap=2, color=accent)
        block(tip, size=11, gap=2)

    # —— Extra blank daily sheets (reuse) ——
    for n in (1, 2):
        daily_sheet_page(
            title=_("Extra daily sheet"),
            subtitle=_(
                "Blank copy %(n)s — print or duplicate when you need another day."
            )
            % {"n": n},
        )

    return bytes(pdf.output())


def pdf_response(request):
    """Download the product PDF (requires paid access)."""
    from . import gadly_payments

    blocked = gadly_payments.require_access_or_checkout(request, SLUG)
    if blocked is not None:
        return blocked
    raw = build_pdf()
    lang = (get_language() or "it")[:2]
    filename = f"giornata-sotto-controllo-{lang}.pdf"
    response = HttpResponse(raw, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Content-Length"] = str(len(raw))
    return response
