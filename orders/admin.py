from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ("product_name", "quantity", "unit_price")
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total", "delivery_date", "created_at")
    list_filter = ("status",)
    search_fields = ("user__email", "user__name")
    inlines = [OrderItemInline]
