# Toko POS Django — Mobile Barcode Scanner

Aplikasi kasir berbasis Django yang dapat dibuka dari HP Android. Scan barcode menggunakan kamera HP melalui browser, cari produk di database, simpan transaksi, kurangi stok, dan tampilkan nota siap cetak.

## Fitur
- Login admin/kasir (akun Django)
- Dashboard ringkasan
- CRUD produk: nama, barcode, harga beli/jual, stok, satuan
- Scan barcode dengan kamera HP (html5-qrcode)
- Input barcode manual sebagai alternatif
- Keranjang belanja, kuantitas, total, pembayaran, kembalian
- Checkout dengan validasi stok dan penyimpanan transaksi
- Stok berkurang otomatis setelah transaksi berhasil
- Riwayat transaksi dan nota print-friendly
- Ringkasan laporan omzet

## Menjalankan di komputer
Disarankan Python 3.11+.

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Buka http://127.0.0.1:8000 lalu login.

## Mengakses dari HP pada jaringan Wi-Fi yang sama
1. Cari IP lokal komputer, misalnya `192.168.1.10`.
2. Ubah `ALLOWED_HOSTS` di `config/settings.py` untuk memasukkan IP tersebut.
3. Jalankan:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
4. Buka `http://192.168.1.10:8000` dari HP.

**Penting:** Browser umumnya hanya mengizinkan akses kamera pada konteks aman (HTTPS) atau `localhost`. Untuk scan kamera dari HP, gunakan HTTPS (misalnya deploy ke hosting/VPS dengan sertifikat SSL). Akses melalui alamat IP lokal HTTP mungkin tidak mengaktifkan kamera.

## Menambahkan produk
- Buka menu Produk > Tambah Produk.
- Isi barcode sesuai kode di kemasan produk (misalnya EAN-13), harga, dan stok.
- Pastikan barcode unik.
- Jika produk tidak memiliki barcode, buat kode internal sendiri lalu cetak label barcode terpisah (fitur cetak label belum disertakan).

## Cetak nota
- Buka nota setelah transaksi dan tekan tombol Cetak nota.
- Dari HP, pilih printer yang tersedia pada dialog cetak browser. Dukungan printer Bluetooth berbeda menurut merek dan browser. Sebagian printer thermal membutuhkan aplikasi pendamping/vendor atau integrasi Android khusus.
- Atur lebar kertas printer 58 mm atau 80 mm. Template awal disiapkan untuk 58/72 mm.

## Catatan sebelum dipakai di toko sungguhan
- Ini adalah fondasi aplikasi yang bisa dijalankan dan dikembangkan, bukan konfigurasi produksi final.
- Ganti `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, gunakan HTTPS, dan lakukan backup database sebelum deployment.
- SQLite digunakan agar mudah dicoba. Untuk pemakaian banyak kasir/produksi, pertimbangkan PostgreSQL.
- Buat akun kasir terpisah dan atur hak akses sebelum operasional.
- Tambahkan audit log, pengelolaan retur, pembelian/stok masuk, diskon, pajak, dan laporan laba jika diperlukan.
- Library pemindai dimuat dari CDN, sehingga halaman kasir memerlukan koneksi internet saat pertama kali memuat library.
