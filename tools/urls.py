from django.shortcuts import redirect
from django.urls import path
from . import drose_awakening
from . import gadly_catalog
from . import gadly_payments
from . import ordine_del_giorno


def _to_products(request):
    if gadly_catalog.is_soft_launch():
        return redirect("gadly_product_en", slug=gadly_catalog.SOFT_LAUNCH_SLUG)
    return redirect("gadly_products_en")


def _to_bundles(request):
    if gadly_catalog.is_soft_launch():
        return redirect("gadly_product_en", slug=gadly_catalog.SOFT_LAUNCH_SLUG)
    return redirect("gadly_bundles_en")


def _to_product(request, slug):
    # Soft-launch renames
    key = (slug or "").strip().lower()
    if key == "menopausa-in-equilibrio":
        slug = "sport-senza-scuse"
    elif key == "famiglia-senza-schermo":
        slug = "abitudini-che-restano"
    elif key in ("ordine-del-giorno", "ordine-nel-giorno"):
        slug = gadly_catalog.SOFT_LAUNCH_SLUG
    return redirect("gadly_product_en", slug=slug)


def _to_product_pdf(request, slug):
    return redirect("gadly_product_pdf_en", slug=slug)


def _to_product_preview(request, slug):
    return redirect("gadly_product_preview_en", slug=slug)


def _to_product_preview_file(request, slug):
    return redirect("gadly_product_preview_file_en", slug=slug)


def _to_product_checkout(request, slug):
    return redirect("gadly_product_checkout_en", slug=slug)


def _to_product_pay_success(request, slug):
    return redirect("gadly_product_pay_success_en", slug=slug)


def _to_product_thanks(request, slug):
    return redirect("gadly_product_thanks_en", slug=slug)


def _to_product_interest(request, slug):
    return redirect("gadly_product_interest_en", slug=slug)


def _to_ordine_pdf(request):
    return redirect("ordine_del_giorno_pdf_en")


urlpatterns = [
    path("", drose_awakening.landing, name="home"),
    # Canonical English product URLs
    path("products/", gadly_catalog.products_index, name="gadly_products_en"),
    path("products/bundles/", gadly_catalog.bundles_index, name="gadly_bundles_en"),
    path(
        "products/stripe/webhook/",
        gadly_payments.stripe_webhook,
        name="gadly_stripe_webhook_en",
    ),
    path(
        "products/giornata-sotto-controllo/pdf/",
        ordine_del_giorno.pdf_response,
        name="ordine_del_giorno_pdf_en",
    ),
    path(
        "products/order-in-the-day/pdf/",
        ordine_del_giorno.pdf_response,
        name="ordine_del_giorno_pdf_en_legacy",
    ),
    path(
        "products/order-of-the-day/pdf/",
        ordine_del_giorno.pdf_response,
        name="ordine_del_giorno_pdf_en_legacy2",
    ),
    path(
        "products/ordine-nel-giorno/pdf/",
        ordine_del_giorno.pdf_response,
        name="ordine_del_giorno_pdf_en_legacy3",
    ),
    path(
        "products/<slug:slug>/pdf/",
        gadly_catalog.product_pdf,
        name="gadly_product_pdf_en",
    ),
    path(
        "products/<slug:slug>/preview.pdf/",
        gadly_catalog.product_preview_file,
        name="gadly_product_preview_file_en",
    ),
    path(
        "products/<slug:slug>/preview/",
        gadly_catalog.product_preview,
        name="gadly_product_preview_en",
    ),
    path(
        "products/<slug:slug>/buy/",
        gadly_payments.checkout,
        name="gadly_product_checkout_en",
    ),
    path(
        "products/<slug:slug>/payment/ok/",
        gadly_payments.pay_success,
        name="gadly_product_pay_success_en",
    ),
    path(
        "products/<slug:slug>/thanks/",
        gadly_payments.thanks,
        name="gadly_product_thanks_en",
    ),
    path(
        "products/<slug:slug>/interest/",
        gadly_payments.interest_saved,
        name="gadly_product_interest_en",
    ),
    path("products/<slug:slug>/", gadly_catalog.product_detail, name="gadly_product_en"),
    # Legacy Italian aliases → English
    path("prodotti/", _to_products, name="gadly_products"),
    path("prodotti/bundles/", _to_bundles, name="gadly_bundles"),
    path(
        "prodotti/stripe/webhook/",
        gadly_payments.stripe_webhook,
        name="gadly_stripe_webhook",
    ),
    path(
        "prodotti/ordine-nel-giorno/pdf/",
        _to_ordine_pdf,
        name="ordine_del_giorno_pdf",
    ),
    path(
        "prodotti/ordine-del-giorno/pdf/",
        _to_ordine_pdf,
        name="ordine_del_giorno_pdf_legacy",
    ),
    path(
        "prodotti/<slug:slug>/pdf/",
        _to_product_pdf,
        name="gadly_product_pdf",
    ),
    path(
        "prodotti/<slug:slug>/anteprima.pdf/",
        _to_product_preview_file,
        name="gadly_product_preview_file",
    ),
    path(
        "prodotti/<slug:slug>/anteprima/",
        _to_product_preview,
        name="gadly_product_preview",
    ),
    path(
        "prodotti/<slug:slug>/acquista/",
        _to_product_checkout,
        name="gadly_product_checkout",
    ),
    path(
        "prodotti/<slug:slug>/pagamento/ok/",
        _to_product_pay_success,
        name="gadly_product_pay_success",
    ),
    path(
        "prodotti/<slug:slug>/grazie/",
        _to_product_thanks,
        name="gadly_product_thanks",
    ),
    path(
        "prodotti/<slug:slug>/interesse/",
        _to_product_interest,
        name="gadly_product_interest",
    ),
    path("prodotti/<slug:slug>/", _to_product, name="gadly_product"),
    # Gadly public pages
    path("privacy/", drose_awakening.privacy, name="drose_awakening_privacy"),
    path("terms/", drose_awakening.terms, name="drose_awakening_terms"),
    path("contact/", drose_awakening.contact, name="drose_awakening_contact"),
]
