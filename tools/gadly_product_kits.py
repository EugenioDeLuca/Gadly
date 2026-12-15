"""Operational PDF kits for Gadly singles (except Ordine, which has its own module)."""

from __future__ import annotations

from django.utils.translation import gettext as _
from django.utils.translation import pgettext

from . import drose_awakening


def _pdf_text(value: str) -> str:
    return drose_awakening._pdf_text(value)


def _weekdays() -> list[str]:
    return [
        pgettext("ordine weekday", "Monday"),
        pgettext("ordine weekday", "Tuesday"),
        pgettext("ordine weekday", "Wednesday"),
        pgettext("ordine weekday", "Thursday"),
        pgettext("ordine weekday", "Friday"),
        pgettext("ordine weekday", "Saturday"),
        pgettext("ordine weekday", "Sunday"),
    ]


def _kit_specs() -> dict[str, dict]:
    """Content keyed by product slug."""
    return {
        "soldi-sotto-controllo": {
            "title": _("Money Under Control"),
            "tagline": _("One practical PDF to see money clearly."),
            "how": _(
                "How to use: open on phone, tablet, or computer. Write on screen or "
                "print the sheets. Duplicate the money pages when you need a fresh month."
            ),
            "method_title": _("1. The map"),
            "method_short": _("In short"),
            "method_body": [
                _(
                    "List income and the main spending buckets. Not every receipt: "
                    "enough to see where money actually goes."
                ),
                _(
                    "If a number is fuzzy, write a range. Clarity beats fake precision."
                ),
            ],
            "do_title": _("Do this"),
            "steps": [
                _("1. Write this month's income."),
                _("2. Name at most five spending buckets."),
                _("3. Circle the bucket that leaks the most."),
                _("4. Pick one save move for the next seven days."),
            ],
            "rule": _(
                "Rule: if you cannot name the next money action, shrink it until you can."
            ),
            "sheet_title": _("2. The sheet"),
            "sheet_sub": _("Fill one page per week or month. Keep it visible."),
            "sheet_fields": [
                (_("Period"), 1),
                (_("Income"), 2),
                (_("Spending buckets"), 5),
                (_("Save move this period"), 2),
            ],
            "rhythm_title": _("3. The rule"),
            "rhythm_intro": _("One simple save habit. No jargon."),
            "rhythm": [
                (_("When money arrives"), _("Move the save amount first, then spend.")),
                (_("Mid period - 2 minutes"), _("Check the leaking bucket only.")),
                (_("Month close - 5 minutes"), _("Mark what worked. Keep one rule.")),
            ],
            "week_title": _("4. The month"),
            "week_intro": _("One line per week. Only the money outcome that matters."),
            "week_label": _("Month of"),
            "week_rows": [_("Week 1"), _("Week 2"), _("Week 3"), _("Week 4")],
            "snags_title": _("5. The snags"),
            "snags_intro": _("When money feels foggy, pick the snag and do the next move."),
            "snags": [
                (_("No idea where it goes"), _("Fill five buckets only. Stop there.")),
                (_("Saving feels impossible"), _("Save a tiny fixed amount for seven days.")),
                (_("Surprise bill"), _("Ask: does this replace a bucket? Swap or wait.")),
                (_("Impulse buy loop"), _("24-hour pause on non-essentials over a set limit.")),
                (_("Avoiding the numbers"), _("Open the sheet for three minutes. Then stop.")),
            ],
        },
        "sport-senza-scuse": {
            "title": _("Sport Without Excuses"),
            "tagline": _("One practical PDF to keep training on real weeks."),
            "how": _(
                "How to use: open on phone, tablet, or computer. Log sessions on screen "
                "or print. Duplicate the week when you need a fresh plan."
            ),
            "method_title": _("1. The plan"),
            "method_short": _("In short"),
            "method_body": [
                _(
                    "Choose a weekly structure you can keep when life is busy. "
                    "Fewer sessions done beat a perfect plan abandoned."
                ),
                _("Protect one short start so training begins even on thin days."),
            ],
            "do_title": _("Do this"),
            "steps": [
                _("1. Pick how many sessions this week (1-4)."),
                _("2. Write the shortest acceptable session."),
                _("3. Put the first session on the calendar."),
                _("4. After each session, mark done — nothing else."),
            ],
            "rule": _(
                "Rule: if you skip, do not rebuild the week. Do the shortest session tomorrow."
            ),
            "sheet_title": _("2. The sheet"),
            "sheet_sub": _("Log sessions. Keep the bar low enough to start."),
            "sheet_fields": [
                (_("Week of"), 1),
                (_("Planned sessions"), 3),
                (_("Shortest session (minutes)"), 1),
                (_("Done / notes"), 4),
            ],
            "rhythm_title": _("3. The warm-up"),
            "rhythm_intro": _("A short start so you actually begin."),
            "rhythm": [
                (_("Before - 2 minutes"), _("Clothes on. Timer ready. No negotiation.")),
                (_("Start - 5 minutes"), _("Move. Only then decide to extend.")),
                (_("After - 1 minute"), _("Mark done. That is the win.")),
            ],
            "week_title": _("4. The week"),
            "week_intro": _("One line per day. Training or rest — honest."),
            "week_label": _("Week of"),
            "week_rows": None,
            "snags_title": _("5. The snags"),
            "snags_intro": _("When excuses win, pick the snag and move."),
            "snags": [
                (_("No time"), _("Do the shortest session. Ten minutes still counts.")),
                (_("No energy"), _("Walk or mobility only. Keep the streak of showing up.")),
                (_("Missed two days"), _("Do not catch up. Resume the next planned slot.")),
                (_("All-or-nothing"), _("Lower the bar for seven days, then review.")),
                (_("Travel / chaos"), _("One non-negotiable session this week. Only one.")),
            ],
        },
        "abitudini-che-restano": {
            "title": _("Habits That Stick"),
            "tagline": _("One practical PDF for small repeats that hold."),
            "how": _(
                "How to use: open on phone, tablet, or computer. Track the tiny repeat "
                "daily. Duplicate the week sheet when you start a new habit."
            ),
            "method_title": _("1. The cue"),
            "method_short": _("In short"),
            "method_body": [
                _(
                    "Tie the habit to one clear trigger you already do. "
                    "Small and obvious beats ambitious and vague."
                ),
                _("Track the repeat without guilt. Missing a day is data, not failure."),
            ],
            "do_title": _("Do this"),
            "steps": [
                _("1. Name the habit in one short action."),
                _("2. Attach it to one daily cue."),
                _("3. Make the first version embarrassingly small."),
                _("4. Mark the sheet every day you show up."),
            ],
            "rule": _(
                "Rule: if you cannot do it in under two minutes, shrink it again."
            ),
            "sheet_title": _("2. The sheet"),
            "sheet_sub": _("One tiny daily repeat. Tick the day."),
            "sheet_fields": [
                (_("Habit"), 1),
                (_("Cue (after / before)"), 1),
                (_("Tiny version"), 1),
                (_("Notes"), 3),
            ],
            "rhythm_title": _("3. The streak"),
            "rhythm_intro": _("See progress without guilt."),
            "rhythm": [
                (_("Morning cue"), _("Do the tiny version right after the trigger.")),
                (_("Evening - 30 seconds"), _("Tick the day. No essay.")),
                (_("Week review"), _("Keep, shrink, or change the cue — only one change.")),
            ],
            "week_title": _("4. The week"),
            "week_intro": _("Seven ticks. Real life allowed."),
            "week_label": _("Week of"),
            "week_rows": None,
            "snags_title": _("5. The snags"),
            "snags_intro": _("When the habit slips, pick the snag."),
            "snags": [
                (_("Forgot"), _("Make the cue more visible. Put the sheet where you fail.")),
                (_("Too big"), _("Cut to two minutes for a full week.")),
                (_("Guilt spiral"), _("Skip the story. Tick tomorrow only.")),
                (_("Busy week"), _("Keep the cue; allow the tiny version only.")),
                (_("Restart itch"), _("Do not restart. Continue from today.")),
            ],
        },
        "esame-senza-panico": {
            "title": _("Exam Without Panic"),
            "tagline": _("One practical PDF for a seven-day study path."),
            "how": _(
                "How to use: open on phone, tablet, or computer. Fill one day at a time. "
                "Duplicate the day sheet when you need another block."
            ),
            "method_title": _("1. The method"),
            "method_short": _("In short"),
            "method_body": [
                _(
                    "Study in focused blocks with a clear finish line for the day. "
                    "Panic shrinks when the next action is written."
                ),
                _("Protect memory with short recalls — not endless rereading."),
            ],
            "do_title": _("Do this"),
            "steps": [
                _("1. Name tomorrow's exam outcome in one line."),
                _("2. Split the day into two or three study blocks."),
                _("3. End each block with a short recall."),
                _("4. Close the day: what is done, what moves tomorrow."),
            ],
            "rule": _(
                "Rule: if panic rises, shrink to one block and one recall. Then stop."
            ),
            "sheet_title": _("2. Templates"),
            "sheet_sub": _("One day sheet. Keep it beside you while you study."),
            "sheet_fields": [
                (_("Date / day to exam"), 1),
                (_("Today's outcome"), 1),
                (_("Block 1 / Block 2 / Block 3"), 3),
                (_("Recall notes"), 3),
                (_("Carry to tomorrow"), 2),
            ],
            "rhythm_title": _("3. Memory"),
            "rhythm_intro": _("Techniques that stick without panic."),
            "rhythm": [
                (_("After a block - 3 minutes"), _("Close the notes. Recall out loud.")),
                (_("Midday reset"), _("One page: what I still confuse.")),
                (_("Evening - 5 minutes"), _("Teach the topic in plain words.")),
            ],
            "week_title": _("4. The plan"),
            "week_intro": _("One line per day to the exam."),
            "week_label": _("Exam date"),
            "week_rows": [
                _("Day -6"),
                _("Day -5"),
                _("Day -4"),
                _("Day -3"),
                _("Day -2"),
                _("Day -1"),
                _("Exam day"),
            ],
            "snags_title": _("5. The snags"),
            "snags_intro": _("When panic scatters study, pick the snag."),
            "snags": [
                (_("Endless rereading"), _("Close the book. Write five recall lines.")),
                (_("No plan"), _("Write only tomorrow's outcome. Then one block.")),
                (_("Panic spiral"), _("Two minutes breathing. One tiny block. Stop.")),
                (_("Comparing to others"), _("Return to your day sheet only.")),
                (_("Too late feeling"), _("Cut scope. Prioritise the exam must-knows.")),
            ],
        },
    }


def build_kit_pdf(slug: str, *, product_name: str | None = None) -> bytes | None:
    """Build an operational kit PDF for a known slug, or None if unsupported."""
    spec = _kit_specs().get(slug)
    if not spec:
        return None

    from fpdf import FPDF

    brand = _pdf_text("Gadly")
    tagline = _pdf_text("Get Digital, Daily")
    product = _pdf_text(product_name or spec["title"])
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

    def section_label(text: str):
        block(text, size=11, style="B", gap=2, color=muted)

    # Cover
    pdf.add_page()
    pdf.ln(14)
    block(brand, size=14, style="B", gap=2, color=accent)
    block(tagline, size=11, gap=10, color=(47, 111, 173))
    block(product, size=26, style="B", gap=6, color=accent)
    block(spec["tagline"], size=13, gap=6, color=accent)
    block(spec["how"], size=11, gap=8, color=muted)
    block(_("This file contains:"), size=12, style="B", gap=4, color=accent)
    for i, label in enumerate(
        [
            spec["method_title"],
            spec["sheet_title"],
            spec["rhythm_title"],
            spec["week_title"],
            spec["snags_title"],
        ],
        start=1,
    ):
        block(f"{i}. {_pdf_text(label).split('. ', 1)[-1]}", size=12, gap=2, color=accent)

    # Method
    pdf.add_page()
    block(spec["method_title"], size=18, style="B", gap=5, color=accent)
    block(spec["method_short"], size=12, style="B", gap=2, color=accent)
    for para in spec["method_body"]:
        block(para, size=12, gap=4)
    block(spec["do_title"], size=12, style="B", gap=3, color=accent)
    for step in spec["steps"]:
        block(step, size=12, gap=3)
    pdf.ln(2)
    rule()
    block(spec["rule"], size=12, gap=2)

    # Sheet
    pdf.add_page()
    block(spec["sheet_title"], size=18, style="B", gap=3, color=accent)
    block(spec["sheet_sub"], size=11, gap=5, color=muted)
    for label, lines in spec["sheet_fields"]:
        section_label(label)
        for _i in range(lines):
            write_line(height=9)
        pdf.ln(1)

    # Rhythm
    pdf.add_page()
    block(spec["rhythm_title"], size=18, style="B", gap=5, color=accent)
    block(spec["rhythm_intro"], size=12, gap=5, color=muted)
    for title, tip in spec["rhythm"]:
        block(title, size=13, style="B", gap=2, color=accent)
        block(tip, size=12, gap=5)

    # Week / month
    pdf.add_page()
    block(spec["week_title"], size=18, style="B", gap=4, color=accent)
    block(spec["week_intro"], size=12, gap=3, color=muted)
    section_label(spec["week_label"])
    write_line(height=8)
    pdf.ln(2)
    rows = spec["week_rows"] or _weekdays()
    for row in rows:
        section_label(row)
        write_line(height=10)

    # Snags
    pdf.add_page()
    block(spec["snags_title"], size=18, style="B", gap=5, color=accent)
    block(spec["snags_intro"], size=12, gap=4, color=muted)
    for title, tip in spec["snags"]:
        rule()
        block(title, size=12, style="B", gap=2, color=accent)
        block(tip, size=11, gap=2)

    # Extra blank sheet
    pdf.add_page()
    block(_("Extra sheet"), size=18, style="B", gap=3, color=accent)
    block(_("Blank copy — print or duplicate when you need another page."), size=11, gap=5, color=muted)
    for label, lines in spec["sheet_fields"]:
        section_label(label)
        for _i in range(max(1, lines)):
            write_line(height=9)
        pdf.ln(1)

    return bytes(pdf.output())


def build_bundle_pdf(product: dict) -> bytes:
    """Pack cover for a bundle: what is inside + how access works."""
    from fpdf import FPDF

    brand = _pdf_text("Gadly")
    tagline = _pdf_text("Get Digital, Daily")
    product_name = _pdf_text(str(product.get("name") or "Bundle"))
    accent = (20, 55, 82)
    muted = (55, 78, 98)

    class ProductPDF(FPDF):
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
    pdf.set_margins(16, 20, 16)
    usable = pdf.w - pdf.l_margin - pdf.r_margin

    def block(text, *, size=11, style="", gap=0, color=(20, 28, 36)):
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*color)
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(usable, max(5.2, size * 0.5), _pdf_text(text))
        if gap:
            pdf.ln(gap)

    pdf.add_page()
    pdf.ln(14)
    block(brand, size=14, style="B", gap=2, color=accent)
    block(tagline, size=11, gap=10, color=(47, 111, 173))
    block(product_name, size=26, style="B", gap=6, color=accent)
    block(_("Your bundle access is ready."), size=13, gap=6, color=accent)
    block(
        _(
            "This purchase unlocks every tool in the pack. Open each product page "
            "to download its full PDF kit with your personal access."
        ),
        size=12,
        gap=8,
        color=muted,
    )
    block(_("Included tools"), size=14, style="B", gap=4, color=accent)
    for item in product.get("deliverables") or []:
        block(f"• {_pdf_text(item.get('title') or '')}", size=12, style="B", gap=1, color=accent)
        detail = item.get("detail") or ""
        if detail:
            block(_pdf_text(detail), size=11, gap=3, color=muted)
    return bytes(pdf.output())
