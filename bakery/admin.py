from django.contrib import admin

from .models import Order, OrderItem, Product


admin.site.site_header = "Administração · Padaria Forno da Vila"
admin.site.site_title = "Forno da Vila"
admin.site.index_title = "Gestão da padaria"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    fields = ("product", "quantity", "unit_price")
    readonly_fields = fields
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_reference", "customer_name", "pickup_at", "status")
    list_filter = ("status",)
    search_fields = ("id", "customer_name", "customer_phone")
    fields = ("order_reference", "customer_name", "customer_phone", "pickup_at", "status", "created_at")
    readonly_fields = ("order_reference", "customer_name", "customer_phone", "pickup_at", "created_at")
    inlines = (OrderItemInline,)

    @admin.display(description="Código")
    def order_reference(self, obj):
        return obj.reference

    def has_add_permission(self, request):
        return False
