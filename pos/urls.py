from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("produk/", views.product_list, name="product_list"),
    path("produk/tambah/", views.product_create, name="product_create"),
    path("produk/<int:pk>/ubah/", views.product_update, name="product_update"),
    path("produk/<int:pk>/hapus/", views.product_delete, name="product_delete"),
    path("kasir/", views.cashier, name="cashier"),
    path("api/produk/<str:barcode>/", views.product_by_barcode, name="product_by_barcode"),
    path("api/checkout/", views.checkout, name="checkout"),
    path("transaksi/", views.sale_list, name="sale_list"),
    path("transaksi/<int:pk>/", views.sale_detail, name="sale_detail"),
    path("laporan/", views.report, name="report"),
    path("api/lookup-produk/<str:barcode>/", views.lookup_external_product, name="lookup_external_product"),
]
