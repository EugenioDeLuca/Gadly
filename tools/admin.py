from django.contrib import admin

from .models import GadlyProductPass


@admin.register(GadlyProductPass)
class GadlyProductPassAdmin(admin.ModelAdmin):
    list_display = ("email", "product_slug", "created_at", "paid_at")
    list_filter = ("product_slug", "paid_at", "created_at")
    search_fields = ("email", "product_slug")
    ordering = ("-created_at",)
    readonly_fields = (
        "email",
        "product_slug",
        "access_token",
        "paid_at",
        "stripe_checkout_session_id",
        "stripe_payment_intent",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False
