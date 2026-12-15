"""Transactional email for Gadly product interest and paid access."""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.translation import gettext as _

logger = logging.getLogger(__name__)


def _from_email() -> str:
    return getattr(settings, "DEFAULT_FROM_EMAIL", None) or "Gadly Support <contact@gadly.it>"


def _absolute(request, path: str) -> str:
    return request.build_absolute_uri(path)


def send_interest_email(request, *, email: str, product: dict) -> bool:
    """Confirm we saved interest (soft-launch / soon products)."""
    name = str(product.get("name") or product.get("slug") or "Gadly")
    product_url = _absolute(
        request, reverse("gadly_product_en", kwargs={"slug": product["slug"]})
    )
    subject = _("Gadly — we saved your interest in %(name)s") % {"name": name}
    body = "\n".join(
        [
            _("Hi,"),
            "",
            _("We saved your interest in %(name)s.") % {"name": name},
            _("We will email you again when you can buy it."),
            "",
            _("Product page: %(url)s") % {"url": product_url},
            "",
            _("— Gadly"),
            "Get Digital, Daily",
        ]
    )
    try:
        send_mail(
            subject,
            body,
            _from_email(),
            [email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception("Gadly interest email failed for %s / %s", email, product.get("slug"))
        return False


def send_access_email(request, *, email: str, product: dict, access_token: str) -> bool:
    """Send the personal download link after payment (or reclaim)."""
    name = str(product.get("name") or product.get("slug") or "Gadly")
    slug = product["slug"]
    thanks = reverse("gadly_product_thanks_en", kwargs={"slug": slug})
    pdf = reverse("gadly_product_pdf_en", kwargs={"slug": slug})
    thanks_url = _absolute(request, f"{thanks}?t={access_token}")
    pdf_url = _absolute(request, f"{pdf}?t={access_token}")
    subject = _("Gadly — your %(name)s download") % {"name": name}
    body = "\n".join(
        [
            _("Hi,"),
            "",
            _("Your access to %(name)s is ready.") % {"name": name},
            _("Open your page: %(url)s") % {"url": thanks_url},
            _("Direct PDF link: %(url)s") % {"url": pdf_url},
            "",
            _("Keep this email — the links are personal."),
            "",
            _("— Gadly"),
            "Get Digital, Daily",
        ]
    )
    try:
        send_mail(
            subject,
            body,
            _from_email(),
            [email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception("Gadly access email failed for %s / %s", email, slug)
        return False
