from unittest.mock import patch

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
        self.assertContains(response, "Gadly - Get Digital, Daily")
        self.assertNotContains(response, "Gadly — Get Digital, Daily")
        self.assertNotContains(response, "da-menu-locked")
        self.assertContains(response, "Strumenti")
        self.assertContains(response, "Giornata sotto controllo")
        self.assertContains(response, "Voglio Giornata sotto controllo")
        self.assertContains(response, "Inizi tanto")
        self.assertContains(
            response,
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
        )
        self.assertNotContains(response, "Pacchetti")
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
        self.assertContains(response, "Day Under Control")
        self.assertContains(response, "I want Day Under Control")
        self.assertContains(response, "You start a lot")
        self.assertContains(
            response,
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
        )
        self.assertNotContains(response, "See tools")
        self.assertNotContains(response, "Bundles")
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
        # Soft-launch: /products/ e /products/bundles/ → solo Giornata sotto controllo
        alias = self.client.get(reverse("gadly_products"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(alias.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", alias["Location"])
        hub = self.client.get(reverse("gadly_products_en"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(hub.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", hub["Location"])
        bundles = self.client.get(reverse("gadly_bundles_en"), HTTP_ACCEPT_LANGUAGE="it")
        self.assertEqual(bundles.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", bundles["Location"])
        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'data-da-product-start="giornata-sotto-controllo"')
        self.assertContains(page, "Giornata sotto controllo")
        self.assertContains(page, "Produttività")
        self.assertContains(page, "15\u00a0€")
        self.assertContains(page, "da-product-brochure__cat")
        self.assertNotContains(page, "Soldi sotto controllo")
        self.assertNotContains(page, "Daily Core")
        self.assertNotContains(page, "Pacchetti")
        self.assertNotContains(page, 'data-da-product-prev')
        self.assertNotContains(page, "In arrivo")
        money = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "soldi-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(money.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", money["Location"])
        old_name = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "ordine-nel-giorno"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(old_name.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", old_name["Location"])
        unknown = self.client.get(reverse("gadly_product_en", kwargs={"slug": "non-esiste"}))
        self.assertEqual(unknown.status_code, 404)

    def test_daily_order_product_page(self):
        it_alias = self.client.get(
            reverse("gadly_product", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(it_alias.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", it_alias["Location"])

        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Giornata sotto controllo")
        self.assertContains(page, "15\u00a0€")
        self.assertContains(page, "Kit interattivo")
        self.assertContains(page, "da-product-brochure__price")
        self.assertContains(page, "da-product-brochure__prose")
        self.assertContains(page, "da-product-pdf-mock")
        self.assertContains(page, "da-product-pdf-mock__device")
        self.assertContains(page, "Un kit")
        self.assertNotContains(page, "da-product-brochure__list")
        self.assertContains(
            page,
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
        )
        self.assertContains(page, 'name="email"')
        self.assertContains(page, "da-product-preorder-form")
        self.assertContains(page, 'action="/products/giornata-sotto-controllo/"')
        self.assertNotContains(page, 'action="/products/giornata-sotto-controllo/buy/"')
        self.assertContains(page, "/products/")
        self.assertNotContains(page, 'href="/prodotti/')
        body = page.content.decode("utf-8")
        self.assertTrue(
            ("Preorder kit -" in body)
            or ("Preordina kit -" in body)
            or ("Buy kit -" in body)
            or ("Acquista kit -" in body)
        )
        self.assertContains(
            page,
            reverse("gadly_product_preview_en", kwargs={"slug": "giornata-sotto-controllo"}),
        )
        self.assertTrue(
            ("See the kit" in body)
            or ("Vedi il kit" in body)
        )
        self.assertNotContains(page, "In arrivo")
        self.assertNotContains(page, "Coming soon")
        preview = self.client.get(
            reverse("gadly_product_preview_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(preview.status_code, 200)
        self.assertContains(preview, "da-product-pdf-mock")
        self.assertContains(preview, "da-kit-screen")
        self.assertContains(preview, "da-preview-page--kit")
        preview_file = self.client.get(
            reverse("gadly_product_preview_file_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(preview_file.status_code, 200)
        self.assertEqual(preview_file["Content-Type"], "application/pdf")
        pdf = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(pdf.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", pdf["Location"])
        self.assertNotIn("/buy/", pdf["Location"])
        money_pdf = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "soldi-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(money_pdf.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", money_pdf["Location"])
        checkout = self.client.get(
            reverse("gadly_product_checkout_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(checkout.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", checkout["Location"])
        self.assertNotIn("/buy/", checkout["Location"])

        empty = self.client.post(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
            {"email": ""},
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(empty.status_code, 200)
        self.assertContains(empty, "da-product-preorder-form")
        self.assertContains(empty, "da-checkout-email-error")
        self.assertNotContains(empty, "da-checkout-kit-prose")
        # Legacy /buy/ must not render a second page (always redirect).
        buy_post = self.client.post(
            reverse("gadly_product_checkout_en", kwargs={"slug": "giornata-sotto-controllo"}),
            {"email": "x@example.com"},
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(buy_post.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", buy_post["Location"])

        from tools.models import GadlyProductPass
        from tools.gadly_payments import SESSION_TOKENS_KEY

        paid = GadlyProductPass.objects.create(
            email="buyer@example.com",
            product_slug="giornata-sotto-controllo",
            paid_at=timezone.now(),
        )
        session = self.client.session
        session[SESSION_TOKENS_KEY] = {"giornata-sotto-controllo": paid.access_token}
        session.save()
        unlocked = self.client.get(
            reverse("gadly_product_pdf_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(unlocked.status_code, 200)
        self.assertEqual(unlocked["Content-Type"], "application/pdf")
        self.assertTrue(unlocked.content.startswith(b"%PDF"))

    def test_products_en_alias_and_closed_passthrough(self):
        en = self.client.get(reverse("gadly_products_en"), HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(en.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", en["Location"])
        page = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="en",
        )
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Day Under Control")
        self.assertContains(page, 'data-da-product-start="giornata-sotto-controllo"')
        self.assertNotContains(page, "Money Under Control")
        self.assertNotContains(page, 'data-da-product-prev')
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
        self.assertEqual(products.status_code, 302)
        self.assertIn("/products/giornata-sotto-controllo/", products["Location"])
        product = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"}),
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(product.status_code, 200)
        self.assertContains(product, "Giornata sotto controllo")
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
            "drose_awakening_privacy",
            "drose_awakening_contact",
        ]:
            with self.subTest(url_name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
        product = self.client.get(
            reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"})
        )
        self.assertEqual(product.status_code, 200)
        hub = self.client.get(reverse("gadly_products_en"))
        self.assertEqual(hub.status_code, 302)


@override_settings(
    AUTH_THROTTLE_GADLY_INTEREST_EMAIL_LIMIT=2,
    AUTH_THROTTLE_GADLY_INTEREST_IP_LIMIT=5,
    AUTH_THROTTLE_GADLY_INTEREST_WINDOW_SECONDS=900,
)
class GadlyInterestThrottleTests(TestCase):
    @patch("tools.gadly_mail.send_interest_email", return_value=True)
    def test_interest_email_throttled_per_address(self, send_mail):
        url = reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"})
        for _ in range(2):
            res = self.client.post(url, {"email": "limit@example.com"})
            self.assertEqual(res.status_code, 302)
            self.assertIn("/interest/", res["Location"])
        self.assertEqual(send_mail.call_count, 2)

        # Third attempt: still confirms, but no extra email.
        res = self.client.post(url, {"email": "limit@example.com"})
        self.assertEqual(res.status_code, 302)
        self.assertIn("/interest/", res["Location"])
        self.assertEqual(send_mail.call_count, 2)

    @patch("tools.gadly_mail.send_interest_email", return_value=False)
    def test_interest_is_saved_even_if_email_fails(self, send_mail):
        from django.contrib.auth import get_user_model
        from tools.models import GadlyProductPass

        url = reverse("gadly_product_en", kwargs={"slug": "giornata-sotto-controllo"})
        res = self.client.post(url, {"email": "seen@example.com"})
        self.assertEqual(res.status_code, 302)
        self.assertTrue(
            GadlyProductPass.objects.filter(
                email="seen@example.com",
                product_slug="giornata-sotto-controllo",
            ).exists()
        )

        User = get_user_model()
        ops = User.objects.create_superuser("ops", "ops@gadly.it", "pass-ops-123")
        self.client.force_login(ops)
        admin_list = self.client.get("/admin/tools/gadlyproductpass/")
        self.assertEqual(admin_list.status_code, 200)
        self.assertContains(admin_list, "seen@example.com")
        self.assertContains(admin_list, "giornata-sotto-controllo")
        admin_home = self.client.get("/admin/")
        self.assertEqual(admin_home.status_code, 200)
        self.assertContains(admin_home, "Gadly product passes")
        self.assertNotContains(admin_home, "Auth throttles")
        self.assertNotContains(admin_home, "Drose quote requests")
        self.assertNotContains(admin_home, "Drose work items")
