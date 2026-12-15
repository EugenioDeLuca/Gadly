"""Generate Gadly code reference PDFs into docs/."""

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent


class GuidePDF(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(120, 130, 140)
        self.cell(0, 5, f"Gadly - riferimento codice - pag. {self.page_no()}", align="C")


def h1(pdf, text):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(20, 55, 82)
    pdf.multi_cell(0, 9, text)
    pdf.ln(3)


def h2(pdf, text):
    pdf.ln(2)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(20, 55, 82)
    pdf.multi_cell(0, 7, text)
    pdf.ln(1)


def body(pdf, text):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 40, 50)
    pdf.multi_cell(0, 5.2, text)
    pdf.ln(1)


def bullet(pdf, title, text):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(20, 55, 82)
    pdf.multi_cell(0, 5.2, f"- {title}")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(45, 55, 65)
    pdf.multi_cell(0, 5.2, f"  {text}")
    pdf.ln(0.8)


def box(pdf, x, y, w, h, title, lines, fill=(232, 242, 250), border=(20, 55, 82)):
    pdf.set_fill_color(*fill)
    pdf.set_draw_color(*border)
    pdf.set_line_width(0.4)
    pdf.rect(x, y, w, h, style="DF")
    pdf.set_xy(x + 2, y + 2)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*border)
    pdf.multi_cell(w - 4, 4.2, title)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(40, 50, 60)
    for line in lines:
        pdf.set_x(x + 2)
        pdf.multi_cell(w - 4, 3.8, line)
    return y + h


def arrow_down(pdf, x, y):
    pdf.set_draw_color(20, 55, 82)
    pdf.set_line_width(0.6)
    pdf.line(x, y, x, y + 7)
    pdf.line(x, y + 7, x - 2.2, y + 4.5)
    pdf.line(x, y + 7, x + 2.2, y + 4.5)


def build_summary():
    pdf = GuidePDF(unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 16, 16)
    pdf.add_page()

    h1(pdf, "Gadly prodotti - riassunto codice")
    body(
        pdf,
        "Guida rapida: cosa fa ogni pezzo e dove intervenire. "
        "URL canonici in inglese (/products/...). /prodotti/... reindirizza.",
    )

    h2(pdf, "1. Flusso utente")
    body(
        pdf,
        "Home / Products -> brochure carousel -> Anteprima (PDF gratis) oppure Acquista -> "
        "pagina Buy (email) -> Stripe Checkout -> payment/ok -> thanks -> Download PDF pieno "
        "(solo se pagato).",
    )

    h2(pdf, "2. File backend (cosa fanno)")
    bullet(
        pdf,
        "tools/gadly_catalog.py",
        "Catalogo PRODUCTS + pagine brochure + PDF anteprima + PDF pieno generico. "
        "Qui: slug, nome, prezzo, categoria, Cosa ricevi, testi.",
    )
    bullet(
        pdf,
        "tools/gadly_payments.py",
        "Pagamenti Stripe e accesso. checkout, pay_success, webhook, thanks, has_access.",
    )
    bullet(
        pdf,
        "tools/ordine_del_giorno.py",
        "Contenuto/PDF custom del prodotto Ordine del giorno (gli altri usano il PDF del catalogo).",
    )
    bullet(
        pdf,
        "tools/models.py -> GadlyProductPass",
        "DB: email + product_slug + access_token + paid_at + id Stripe. E' il pass che apre il PDF.",
    )
    bullet(
        pdf,
        "tools/urls.py",
        "Routing: /products/, /preview/, /buy/, /payment/ok/, /thanks/, /pdf/, webhook.",
    )
    bullet(
        pdf,
        "config/settings.py",
        "STRIPE_SECRET_KEY, STRIPE_PUBLISHABLE_KEY, STRIPE_WEBHOOK_SECRET.",
    )

    h2(pdf, "3. File frontend (cosa vedi)")
    bullet(pdf, "templates/.../gadly_products.html", "Brochure / carousel prodotti.")
    bullet(pdf, "templates/.../gadly_product_checkout.html", "Pagina Paga (email + bottone).")
    bullet(pdf, "templates/.../gadly_product_thanks.html", "Grazie + link download.")
    bullet(pdf, "static/.../js/gadly-products.js", "Frecce, pallini, cambio slide.")
    bullet(
        pdf,
        "static/.../css/drose-awakening.css",
        "Look Gadly (home, privacy, prodotti, checkout). Dopo modifiche CSS: bump ?v= nel template.",
    )

    h2(pdf, "4. Dove modificare cosa")
    bullet(pdf, "Testi / prezzo / Cosa ricevi", "PRODUCTS in gadly_catalog.py (+ .po se i18n).")
    bullet(pdf, "PDF Ordine del giorno", "ordine_del_giorno.py")
    bullet(
        pdf,
        "PDF altri prodotti (pieno / anteprima)",
        "_build_catalog_pdf / _build_preview_pdf in gadly_catalog.py",
    )
    bullet(pdf, "Logica pagamento / sblocco", "gadly_payments.py + GadlyProductPass")
    bullet(pdf, "Stile / colori / battiti", "drose-awakening.css + bump cache template")
    bullet(pdf, "URL / nuove route", "tools/urls.py")

    h2(pdf, "5. Gate PDF (importante)")
    body(
        pdf,
        "Anteprima (/preview/): sempre gratis, campione (cover + primo deliverable).\n"
        "PDF pieno (/pdf/): richiede GadlyProductPass pagato in sessione (o ?t=token).\n"
        "Se non pagato -> redirect a /buy/.",
    )

    h2(pdf, "6. Cosa manca per il go-live")
    body(
        pdf,
        "Chiavi Stripe live + webhook verso /products/stripe/webhook/ + un acquisto di prova "
        "end-to-end. Opzionale: email ricevuta, messaggi errore piu' chiari, contenuti PDF finali.",
    )

    h2(pdf, "7. Nota status")
    body(
        pdf,
        'In catalogo compare ancora status "soon", ma la brochure oggi mostra Acquista se c\'e\' '
        "PDF/prezzo: lo status non blocca piu' la UI.",
    )

    out = OUT / "gadly-riassunto-codice.pdf"
    pdf.output(str(out))
    return out


def build_map():
    pdf = GuidePDF(unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False, margin=12)
    pdf.set_margins(12, 12, 12)
    pdf.add_page()

    h1(pdf, "Gadly prodotti - mappa struttura")
    body(pdf, "Disegno da tenere sotto mano: flusso + file da toccare.")

    y = 38
    cx = 105
    w = 78
    x = cx - w / 2

    y = box(
        pdf,
        x,
        y,
        w,
        16,
        "1. /products/  (brochure)",
        [
            "gadly_products.html + gadly-products.js",
            "gadly_catalog.products_index / product_detail",
        ],
        fill=(232, 242, 250),
    )
    arrow_down(pdf, cx, y + 1)
    y += 9

    y = box(
        pdf,
        x,
        y,
        w,
        18,
        "2. Scelta utente",
        [
            "Anteprima -> /products/<slug>/preview/",
            "Acquista -> /products/<slug>/buy/",
        ],
        fill=(255, 246, 232),
    )
    arrow_down(pdf, cx, y + 1)
    y += 9

    left_x, right_x = 18, 108
    row_y = y
    box(
        pdf,
        left_x,
        row_y,
        80,
        28,
        "Anteprima (gratis)",
        [
            "gadly_catalog.product_preview",
            "_build_preview_pdf",
            "Niente pagamento",
            "Sample PDF",
        ],
        fill=(236, 253, 245),
        border=(17, 94, 89),
    )
    box(
        pdf,
        right_x,
        row_y,
        80,
        28,
        "Checkout (a pagamento)",
        [
            "gadly_payments.checkout",
            "gadly_product_checkout.html",
            "Email -> Stripe Session",
            "settings: STRIPE_*",
        ],
        fill=(255, 241, 232),
        border=(154, 52, 18),
    )

    arrow_down(pdf, right_x + 40, row_y + 29)
    y = row_y + 38

    box(
        pdf,
        right_x,
        y,
        80,
        24,
        "Stripe paga -> ritorno",
        [
            "/payment/ok/  -> pay_success",
            "webhook: fulfill_checkout_session",
            "scrive GadlyProductPass.paid_at",
        ],
        fill=(255, 241, 232),
        border=(154, 52, 18),
    )
    arrow_down(pdf, right_x + 40, y + 25)
    y += 34

    box(
        pdf,
        right_x,
        y,
        80,
        20,
        "Thanks + Download",
        [
            "gadly_product_thanks.html",
            "/pdf/ solo se has_access",
        ],
        fill=(232, 242, 250),
    )

    box(
        pdf,
        left_x,
        row_y + 38,
        80,
        22,
        "PDF pieno (gate)",
        [
            "gadly_catalog.product_pdf",
            "Ordine giorno -> ordine_del_giorno.py",
            "Altri -> _build_catalog_pdf",
        ],
        fill=(236, 245, 255),
        border=(30, 58, 138),
    )

    pdf.add_page()
    h1(pdf, "Mappa file - dove mettere le mani")
    body(pdf, "Stessa struttura, vista per cartella.")

    col_w = 58
    gap = 6
    c1, c2, c3 = 14, 14 + col_w + gap, 14 + 2 * (col_w + gap)
    y0 = 36

    box(
        pdf,
        c1,
        y0,
        col_w,
        62,
        "PYTHON",
        [
            "gadly_catalog.py",
            "  catalogo + PDF",
            "gadly_payments.py",
            "  Stripe + access",
            "ordine_del_giorno.py",
            "  PDF prodotto 1",
            "models.py",
            "  GadlyProductPass",
            "urls.py",
            "  route pubbliche",
        ],
        fill=(232, 242, 250),
    )

    box(
        pdf,
        c2,
        y0,
        col_w,
        62,
        "TEMPLATE",
        [
            "gadly_products.html",
            "  brochure",
            "gadly_product_",
            "  checkout.html",
            "gadly_product_",
            "  thanks.html",
            "locale it/en .po",
            "  testi tradotti",
        ],
        fill=(255, 246, 232),
    )

    box(
        pdf,
        c3,
        y0,
        col_w,
        62,
        "STATIC / CONFIG",
        [
            "drose-awakening.css",
            "  look + colori",
            "gadly-products.js",
            "  carousel",
            "settings.py",
            "  STRIPE_* keys",
            "Render env",
            "  webhook secret",
        ],
        fill=(236, 253, 245),
        border=(17, 94, 89),
    )

    pdf.set_y(y0 + 70)
    h2(pdf, "Checklist modifiche tipiche")
    bullet(pdf, "Nuovo prodotto", "Aggiungi dict in PRODUCTS (gadly_catalog.py) + stringhe .po")
    bullet(pdf, "Cambia prezzo / Cosa ricevi", "Stesso PRODUCTS + eventuale PDF builder")
    bullet(pdf, "Cambia look brochure/checkout", "drose-awakening.css + bump ?v= sul template")
    bullet(pdf, "Sblocca pagamenti", "Env Stripe + webhook URL + test buy")
    bullet(pdf, "PDF Ordine del giorno", "Solo ordine_del_giorno.py")
    bullet(pdf, "PDF altri", "_build_catalog_pdf / _build_preview_pdf")

    pdf.ln(2)
    h2(pdf, "Shortcut mentale")
    body(
        pdf,
        "Catalogo/testi/PDF sample = gadly_catalog.py\n"
        "Soldi/pass/sblocco = gadly_payments.py + GadlyProductPass\n"
        "Schermo = template HTML + drose-awakening.css + gadly-products.js\n"
        "Porte pubbliche = urls.py",
    )

    out = OUT / "gadly-mappa-struttura.pdf"
    pdf.output(str(out))
    return out


if __name__ == "__main__":
    a = build_summary()
    b = build_map()
    print(a)
    print(b)
