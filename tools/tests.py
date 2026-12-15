from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone



class DroseAwakeningTests(TestCase):
    def test_landing_is_brand_hub(self):
        response = self.client.get(reverse("home"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gadly")
        self.assertContains(response, "Get Digital, Daily")
        self.assertNotContains(response, "Guided Action, Daily.")
        self.assertNotContains(response, "Azione guidata, ogni giorno.")
        self.assertContains(response, "Strumenti")
        self.assertContains(response, reverse("gadly_products_en"))
        self.assertContains(response, "Gadly - Get Digital, Daily")
        self.assertNotContains(response, "Gadly — Get Digital, Daily")
        self.assertNotContains(response, "da-menu-locked")
        self.assertContains(response, "Vedi gli strumenti")
        self.assertContains(response, "Strumenti digitali a pagamento")
        self.assertNotContains(response, "porta")
        self.assertNotContains(response, "Il percorso")
        self.assertNotContains(response, "Accedi")

    def test_landing_follows_english_browser(self):
        response = self.client.get(reverse("home"), HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gadly")
        self.assertContains(response, "Get Digital, Daily")
        self.assertContains(response, "Gadly - Get Digital, Daily")
        self.assertContains(response, "Tools")
        self.assertContains(response, "See tools")
        self.assertContains(response, reverse("gadly_products_en"))
        self.assertContains(response, "Paid digital tools")
        self.assertNotContains(response, "da-gear-full")
        self.assertNotContains(response, "data-da-star-hunt")
        self.assertNotContains(response, "door")
        self.assertNotContains(response, "Drag to turn")
        self.assertNotContains(response, "Login")

    def test_privacy_and_contact_pages(self):
        privacy = self.client.get(reverse("drose_awakening_privacy"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(privacy.status_code, 200)
        self.assertContains(privacy, reverse("drose_awakening_contact"))
        self.assertContains(privacy, "Gadly")
        self.assertContains(privacy, 'mailto:info@gadly.it')
        self.assertContains(privacy, "info@gadly.it")
        contact = self.client.get(reverse("drose_awakening_contact"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(contact.status_code, 200)
        self.assertContains(contact, "Contatti")
        self.assertContains(contact, "Get Digital, Daily")
        self.assertContains(contact, "Gadly")
        self.assertContains(contact, "Gadly.it")
        self.assertContains(contact, "info@gadly.it")
        self.assertContains(contact, 'mailto:info@gadly.it')
        self.assertNotContains(contact, "eu.deluca@proton.me")

    def test_products_hub_lists_dedicated_pages(self):
        alias = self.client.get(reverse("gadly_products"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(alias.status_code, 302)
        self.assertIn("/products/", alias["Location"])
        response = self.client.get(reverse("gadly_products_en"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ordine nel giorno")
        self.assertContains(response, "Soldi sotto controllo")
        self.assertContains(response, "Sport senza scuse")
        self.assertContains(response, "Abitudini che restano")
        self.assertContains(response, "Esame senza panico")
        self.assertNotContains(response, "Daily Core")
        self.assertNotContains(response, "Full Daily")
        self.assertContains(response, "15 €")
        bundles = self.client.get(reverse("gadly_bundles_en"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(bundles.status_code, 200)
        self.assertContains(bundles, "Daily Core")
        self.assertContains(bundles, "Full Daily")
        self.assertContains(bundles, 'data-da-browser="bundles"')
        self.assertNotContains(bundles, 'data-da-product-slug="ordine-nel-giorno"')
        self.assertContains(response, "Pacchetti")
        self.assertContains(response, 'data-da-product-prev')
        self.assertContains(response, 'data-da-product-next')
        self.assertContains(response, "data-da-product-dot")
        self.assertContains(response, "da-product-brochure__cat")
        self.assertContains(response, "Produttività")
        self.assertContains(response, "gadly-products.js")
        self.assertContains(response, "/products/")
        self.assertNotContains(response, 'href="/prodotti/')
        self.assertNotContains(response, "In arrivo")
        self.assertNotContains(response, "Il primo prodotto è in arrivo")
        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'data-da-product-start="ordine-nel-giorno"')
        self.assertContains(page, "Ordine nel giorno")
        self.assertContains(page, "Produttività")
        self.assertContains(page, "Soldi sotto controllo")
        money = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "soldi-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(money.status_code, 200)
        self.assertContains(money, 'data-da-product-start="soldi-sotto-controllo"')
        self.assertContains(money, "Soldi sotto controllo")
        self.assertContains(money, "15 €")
        self.assertContains(money, "4 strumenti")
        self.assertContains(money, "Cosa ricevi")
        self.assertContains(money, "La\xa0mappa")
        unknown = self.client.get(reverse("gadly_product_en", kwargs={"slug": "non-esiste"}))
        self.assertEqual(unknown.status_code, 404)

    def test_daily_order_product_page(self):
        it_alias = self.client.get(
            reverse("gadly_product", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(it_alias.status_code, 302)
        self.assertIn("/products/ordine-nel-giorno/", it_alias["Location"])

        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Ordine nel giorno")
        self.assertContains(page, "15 €")
        self.assertContains(page, "4 strumenti")
        self.assertContains(page, "Il\xa0metodo")
        self.assertContains(page, "Il\xa0foglio\xa0del\xa0giorno")
        self.assertContains(page, "da-product-brochure__price")
        self.assertContains(
            page,
            reverse("gadly_product_checkout_en", kwargs={"slug": "ordine-nel-giorno"}),
        )
        self.assertContains(page, "/products/")
        self.assertNotContains(page, 'href="/prodotti/')
        # Live product CTA (EN msgid until IT catalog string is used in template)
        self.assertTrue(
            ("Buy -" in page.content.decode("utf-8"))
            or ("Acquista -" in page.content.decode("utf-8"))
            or ("Preordine" in page.content.decode("utf-8"))
        )
        self.assertContains(page, "Anteprima")
        self.assertContains(
            page,
            reverse("gadly_product_preview_en", kwargs={"slug": "ordine-nel-giorno"}),
        )
        self.assertNotContains(page, "In arrivo")
        self.assertNotContains(page, "Coming soon")
        preview = self.client.get(
            reverse("gadly_product_preview_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(preview.status_code, 200)
        self.assertContains(preview, "Anteprima")
        self.assertContains(preview, "Preordine")
        self.assertContains(preview, "Torna indietro")
        self.assertContains(preview, "da-preview-shell")
        self.assertContains(preview, "da-product-arrows")
        self.assertContains(preview, "da-preview-pack")
        self.assertContains(preview, "Cosa ricevi")
        self.assertContains(preview, "Il metodo")
        self.assertNotContains(preview, "Un solo file PDF")
        self.assertNotContains(preview, "One PDF file")
        preview_file = self.client.get(
            reverse("gadly_product_preview_file_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(preview_file.status_code, 200)
        self.assertEqual(preview_file["Content-Type"], "application/pdf")
        pdf = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(pdf.status_code, 302)
        self.assertIn("/buy/", pdf["Location"])
        money_pdf = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "soldi-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(money_pdf.status_code, 302)
        checkout = self.client.get(
            reverse("gadly_product_checkout_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(checkout.status_code, 200)
        self.assertContains(checkout, "Ordine nel giorno")
        self.assertContains(checkout, 'name="email"')
        self.assertContains(checkout, "Anteprima")
        self.assertContains(
            checkout,
            reverse("gadly_product_preview_en", kwargs={"slug": "ordine-nel-giorno"}),
        )

        from tools.models import GadlyProductPass
        from tools.gadly_payments import SESSION_TOKENS_KEY

        paid = GadlyProductPass.objects.create(
            email="buyer@example.com",
            product_slug="ordine-nel-giorno",
            paid_at=timezone.now(),
        )
        session = self.client.session
        session[SESSION_TOKENS_KEY] = {"ordine-nel-giorno": paid.access_token}
        session.save()
        unlocked = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(unlocked.status_code, 200)
        self.assertEqual(unlocked["Content-Type"], "application/pdf")
        self.assertTrue(unlocked.content.startswith(b"%PDF"))

    def test_products_en_alias_and_closed_passthrough(self):
        en = self.client.get(reverse("gadly_products_en"), HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(en.status_code, 200)
        self.assertContains(en, "Order in the Day")
        self.assertContains(en, "Money Under Control")
        self.assertContains(en, 'data-da-product-prev')
        self.assertContains(en, 'data-da-product-next')
        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="en",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Order in the Day")
        self.assertContains(page, 'data-da-product-start="ordine-nel-giorno"')
        self.assertNotContains(page, "Coming soon")
        self.assertNotContains(page, "The first product is on the way")


@override_settings(GADLY_CLOSED=True)
class SiteClosedTests(TestCase):
    def test_non_hub_paths_are_closed(self):
        for path in ("/drose/", "/risveglio/", "/qr-generator/", "/accounts/login/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 410)
                self.assertContains(response, "Per ora è sospeso", status_code=410)

    def test_soft_launch_stays_open_when_closed(self):
        home = self.client.get("/", HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "Gadly")
        terms = self.client.get(reverse("drose_awakening_terms"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(terms.status_code, 200)
        body = terms.content.decode("utf-8")
        self.assertTrue("Terms" in body or "Termini" in body)
        products = self.client.get(reverse("gadly_products_en"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(products.status_code, 200)
        self.assertContains(products, "Strumenti")
        self.assertContains(products, "Ordine nel giorno")
        self.assertEqual(reverse("drose_awakening_privacy"), "/privacy/")
        self.assertEqual(reverse("drose_awakening_contact"), "/contact/")
        privacy = self.client.get("/privacy/", HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(privacy.status_code, 200)
        contact = self.client.get("/contact/", HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(contact.status_code, 200)

    def test_robots_disallows_everything(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Disallow: /")

    def test_service_worker_cleanup_still_served(self):
        response = self.client.get("/sw.js")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "unregister")


@override_settings(GADLY_CLOSED=False)
class CorePagesSmokeTests(TestCase):
    def test_key_pages_return_200(self):
        for name in [
            "home",
            "gadly_products_en",
            "drose_awakening_privacy",
            "drose_awakening_contact",
        ]:
            with self.subTest(url_name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
