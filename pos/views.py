import json
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Product, Sale, SaleItem
from .forms import ProductForm
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

@login_required
def dashboard(request):
    today = timezone.localdate()
    today_sales = Sale.objects.filter(created_at__date=today)
    context = {
        "today_total": today_sales.aggregate(v=Sum("total"))["v"] or Decimal("0"),
        "today_count": today_sales.count(),
        "product_count": Product.objects.count(),
        "low_stock": Product.objects.filter(stock__lte=5).count(),
        "recent_sales": Sale.objects.select_related("cashier")[:8],
    }
    return render(request, "pos/dashboard.html", context)

@login_required
def product_list(request):
    q = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if q:
        products = products.filter(name__icontains=q) | products.filter(barcode__icontains=q)
    return render(request, "pos/product_list.html", {"products": products, "q": q})

@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Produk berhasil ditambahkan.")
        return redirect("product_list")
    return render(request, "pos/product_form.html", {"form": form, "heading": "Tambah Produk"})

@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Produk berhasil diperbarui.")
        return redirect("product_list")
    return render(request, "pos/product_form.html", {"form": form, "heading": "Ubah Produk"})

@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Produk berhasil dihapus.")
        return redirect("product_list")
    return render(request, "pos/product_confirm_delete.html", {"product": product})

@login_required
def cashier(request):
    return render(request, "pos/cashier.html")

@login_required
def product_by_barcode(request, barcode):
    try:
        product = Product.objects.get(barcode=barcode)
    except Product.DoesNotExist:
        return JsonResponse({"ok": False, "message": "Produk dengan barcode tersebut tidak ditemukan."}, status=404)
    return JsonResponse({
        "ok": True, "id": product.id, "name": product.name, "barcode": product.barcode,
        "price": str(product.selling_price), "stock": product.stock, "unit": product.unit
    })

@login_required
@transaction.atomic
def checkout(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Metode tidak diizinkan.")
    try:
        payload = json.loads(request.body)
        items = payload.get("items", [])
        paid = Decimal(str(payload.get("paid", "0")))
        if not items:
            return JsonResponse({"ok": False, "message": "Keranjang masih kosong."}, status=400)
        if paid < 0:
            return JsonResponse({"ok": False, "message": "Nominal pembayaran tidak valid."}, status=400)

        normalized = {}
        for item in items:
            pid = int(item["id"])
            qty = int(item["quantity"])
            if qty < 1:
                raise ValueError("Jumlah produk tidak valid.")
            normalized[pid] = normalized.get(pid, 0) + qty

        locked_products = {}
        total = Decimal("0")
        for pid, qty in normalized.items():
            product = Product.objects.select_for_update().get(pk=pid)
            if product.stock < qty:
                return JsonResponse({"ok": False, "message": f"Stok {product.name} tidak mencukupi. Sisa: {product.stock}"}, status=400)
            locked_products[pid] = (product, qty)
            total += product.selling_price * qty

        if paid < total:
            return JsonResponse({"ok": False, "message": "Uang pembayaran kurang."}, status=400)

        sale = Sale.objects.create(
            number="TRX-" + timezone.localtime().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:5].upper(),
            cashier=request.user, total=total, paid=paid, change=paid-total
        )
        for product, qty in locked_products.values():
            subtotal = product.selling_price * qty
            SaleItem.objects.create(
                sale=sale, product=product, product_name=product.name,
                barcode=product.barcode, quantity=qty,
                price=product.selling_price, subtotal=subtotal
            )
            product.stock -= qty
            product.save(update_fields=["stock"])

        return JsonResponse({"ok": True, "sale_id": sale.pk, "receipt_url": f"/transaksi/{sale.pk}/"})
    except Product.DoesNotExist:
        return JsonResponse({"ok": False, "message": "Ada produk yang sudah tidak tersedia."}, status=400)
    except (KeyError, ValueError, InvalidOperation, TypeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "message": "Data transaksi tidak valid."}, status=400)

@login_required
def sale_list(request):
    sales = Sale.objects.select_related("cashier")
    return render(request, "pos/sale_list.html", {"sales": sales[:100]})

@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale.objects.prefetch_related("items"), pk=pk)
    return render(request, "pos/receipt.html", {"sale": sale})

@login_required
def report(request):
    sales = Sale.objects.all()
    today = timezone.localdate()
    daily = sales.filter(created_at__date=today)
    return render(request, "pos/report.html", {
        "today_total": daily.aggregate(v=Sum("total"))["v"] or Decimal("0"),
        "today_count": daily.count(),
        "all_total": sales.aggregate(v=Sum("total"))["v"] or Decimal("0"),
    })


@login_required
def lookup_external_product(request, barcode):
    if request.method != "GET":
        return JsonResponse({
            "ok": False,
            "message": "Metode tidak diizinkan."
        }, status=405)

    url = (
        f"https://world.openfoodfacts.org/api/v3/product/"
        f"{barcode}.json?product_type=all"
        f"&fields=code,product_name,brands,categories,"
        f"generic_name,quantity,image_url"
    )

    try:
        req = Request(
            url,
            headers={
                "User-Agent": "SistemToko/1.0"
            }
        )

        with urlopen(req, timeout=15) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        # Ambil data produk
        product = data.get("product")

        # Periksa apakah produk benar-benar tersedia
        if not isinstance(product, dict) or not product:
            return JsonResponse({
                "ok": False,
                "message": "Produk tidak ditemukan di database internet."
            })

        return JsonResponse({
            "ok": True,
            "data": {
                "name": (
                    product.get("product_name")
                    or product.get("generic_name")
                    or ""
                ),
                "brand": product.get("brands") or "",
                "category": product.get("categories") or "",
                "description": product.get("generic_name") or "",
                "image_url": product.get("image_url") or "",
                "quantity": product.get("quantity") or "",
            }
        })

    except HTTPError as e:
        return JsonResponse({
            "ok": False,
            "message": f"API menolak permintaan. HTTP {e.code}"
        }, status=502)

    except (URLError, TimeoutError, json.JSONDecodeError) as e:
        return JsonResponse({
            "ok": False,
            "message": f"Gagal menghubungi API: {str(e)}"
        }, status=502)
