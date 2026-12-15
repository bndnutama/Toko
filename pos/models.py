from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

class Product(models.Model):
    name = models.CharField("Nama produk", max_length=200)
    barcode = models.CharField("Barcode", max_length=100, unique=True)
    purchase_price = models.DecimalField("Harga beli", max_digits=14, decimal_places=2, default=0)
    selling_price = models.DecimalField("Harga jual", max_digits=14, decimal_places=2)
    stock = models.PositiveIntegerField("Stok", default=0)
    unit = models.CharField("Satuan", max_length=30, default="pcs")
    created_at = models.DateTimeField(auto_now_add=True)
    brand = models.CharField("Merek", max_length=150, blank=True)
    category = models.CharField("Kategori", max_length=150, blank=True)
    description = models.TextField("Deskripsi", blank=True)
    image_url = models.URLField("URL Gambar", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.barcode})"

class Sale(models.Model):
    number = models.CharField(max_length=40, unique=True)
    cashier = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    paid = models.DecimalField(max_digits=14, decimal_places=2)
    change = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.number

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_name = models.CharField(max_length=200)
    barcode = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=14, decimal_places=2)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
