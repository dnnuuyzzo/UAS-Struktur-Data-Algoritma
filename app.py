from flask import Flask, render_template, request
from data_loader import DataLoader
from custom_ds.sorting import merge_sort
from custom_ds.searching import binary_search_with_steps, linear_search_with_steps
import time

app = Flask(__name__)

# Memuat data SEKALI saat server menyala
loader = DataLoader("online_retail.csv")

# Urutkan list kunci faktur sekali saat startup untuk binary search
sorted_invoice_keys = merge_sort(list(loader.invoices.keys()))
sorted_invoices_list = [loader.invoices[k] for k in sorted_invoice_keys]

@app.route("/")
def index():
    """Halaman Beranda: kosong sesuai permintaan."""
    return render_template("index.html")

@app.route("/faktur", methods=["GET", "POST"])
def faktur():
    """Halaman Cari Faktur: pencarian dengan Binary Search dan Linear Search."""
    invoice_data = None
    error_message = None
    search_time_binary = None
    search_time_linear = None
    steps_binary = None
    steps_linear = None
    speedup = None
    
    if request.method == "POST":
        inv_no = request.form.get("invoice_no", "").strip()
        if not inv_no:
            error_message = "Nomor faktur tidak boleh kosong."
        else:
            # Pengukuran waktu dan langkah Binary Search
            start_t = time.perf_counter()
            idx, steps_binary = binary_search_with_steps(
                sorted_invoices_list, inv_no, key=lambda x: x["InvoiceNo"]
            )
            search_time_binary = (time.perf_counter() - start_t) * 1000

            # Pengukuran waktu dan langkah Linear Search (untuk perbandingan)
            start_t = time.perf_counter()
            lin_idx, steps_linear = linear_search_with_steps(
                sorted_invoices_list, inv_no, key=lambda x: x["InvoiceNo"]
            )
            search_time_linear = (time.perf_counter() - start_t) * 1000

            if search_time_binary and search_time_binary > 0:
                speedup = search_time_linear / search_time_binary

            if idx != -1:
                invoice_data = sorted_invoices_list[idx]
            else:
                error_message = f"Faktur '{inv_no}' tidak ditemukan."

    return render_template(
        "faktur.html",
        invoice_data=invoice_data,
        error_message=error_message,
        search_time_binary=search_time_binary,
        search_time_linear=search_time_linear,
        steps_binary=steps_binary,
        steps_linear=steps_linear,
        speedup=speedup,
        total_invoices=len(sorted_invoices_list),
    )

@app.route("/produk", methods=["GET", "POST"])
def produk():
    """Halaman Cari Produk (Menggunakan ProductBST - Sedang Dikerjakan)."""
    product_data = None
    error_message = None
    search_time_binary = None
    search_time_linear = None
    
    if request.method == "POST":
        stock_code = request.form.get("stock_code", "").strip()
        if not stock_code:
            error_message = "Kode produk tidak boleh kosong."
        else:
            error_message = f"Produk '{stock_code}' belum diimplementasikan (TODO)."

    return render_template(
        "produk.html",
        product_data=product_data,
        error_message=error_message,
        search_time_binary=search_time_binary,
        search_time_linear=search_time_linear
    )

@app.route("/peringkat")
def peringkat():
    """Halaman Peringkat: kosong sesuai permintaan."""
    return render_template("peringkat.html")

if __name__ == "__main__":
    app.run(debug=True)
