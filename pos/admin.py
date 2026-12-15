from django.contrib import admin
from .models import Product, Sale, SaleItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "barcode", "selling_price", "stock", "unit")
    search_fields = ("name", "barcode")
    list_filter = ("unit",)

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ("product", "product_name", "barcode", "quantity", "price", "subtotal")

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("number", "created_at", "cashier", "total", "paid")
    inlines = [SaleItemInline]
    readonly_fields = ("number", "cashier", "created_at", "total", "paid", "change")
