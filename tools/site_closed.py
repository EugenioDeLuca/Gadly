"""Optional public closure (env GADLY_CLOSED): blocks paths outside the soft-launch hub."""

from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string

_ROBOTS = "User-agent: *\nDisallow: /\n"


def _is_passthrough(path: str) -> bool:
    if path.startswith("/static/") or path.startswith("/media/"):
        return True
    if path in ("/favicon.ico", "/sw.js"):
        return True
    # Soft-launch hub Gadly: home, prodotti, privacy/contact.
    if path == "/":
        return True
    if path.startswith("/privacy") or path.startswith("/contact") or path.startswith("/terms"):
        return True
    if path.startswith("/prodotti") or path.startswith("/products"):
        return True
    admin_prefix = "/" + settings.ADMIN_URL.lstrip("/")
    if path == admin_prefix.rstrip("/") or path.startswith(admin_prefix):
        return True
    return False


class SiteClosedMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not getattr(settings, "GADLY_CLOSED", False):
            return self.get_response(request)

        path = request.path or "/"
        if _is_passthrough(path):
            return self.get_response(request)

        if path == "/robots.txt":
            response = HttpResponse(_ROBOTS, content_type="text/plain; charset=utf-8")
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "no-store"
            return response

        html = render_to_string("tools/closed.html")
        response = HttpResponse(html, status=410, content_type="text/html; charset=utf-8")
        response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        response["Cache-Control"] = "no-store"
        return response
