"""Favicon linguetta: file SVG statici per categoria (cache browser → meno lampeggio al refresh)."""
from django import template
from django.templatetags.static import static

register = template.Library()

_KNOWN = frozenset(
    {
        "default",
        "productivity",
        "money",
        "wellbeing",
        "habits",
        "bundle",
        "bundle-core",
        "bundle-full",
        "study",
    }
)

# Bump quando ritocchi i file favicon-cat-*.svg
FAVICON_VER = "8"


def tab_favicon_name(cat=None):
    key = (cat or "").strip() or "default"
    if key not in _KNOWN:
        key = "default"
    return "favicon-cat-%s.svg" % key


def tab_favicon_static_path(cat=None):
    return "tools/images/%s" % tab_favicon_name(cat)


@register.simple_tag
def gadly_tab_favicon_href(cat=None):
    return "%s?v=%s" % (static(tab_favicon_static_path(cat)), FAVICON_VER)


@register.simple_tag
def gadly_tab_favicon_ver():
    return FAVICON_VER
