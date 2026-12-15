
import urllib.request
import json

barcodes = [
    "3017620422003",
    "089686010343",
    "0089686010343"
]

for barcode in barcodes:
    print("\nMenguji barcode:", barcode)

    url = (
        f"https://world.openfoodfacts.org/api/v3/product/"
        f"{barcode}.json?product_type=all"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "SistemToko/1.0"}
    )

    try:
        response = urllib.request.urlopen(request, timeout=15)
        data = json.loads(response.read().decode("utf-8"))

        print("HTTP:", response.status)
        print("API STATUS:", data.get("status"))

        product = data.get("product", {})

        print("NAMA:", product.get("product_name"))
        print("MEREK:", product.get("brands"))

    except Exception as error:
        print("ERROR:", error)

print("\nPengujian selesai.")
