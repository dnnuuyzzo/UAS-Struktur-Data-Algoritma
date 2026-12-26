from flask import Flask, render_template, request
from data_loader import DataLoader
from custom_ds.sorting import merge_sort
from custom_ds.searching import (
    binary_search_with_steps,
    binary_search_with_trace,
    linear_search_with_steps,
)
from custom_ds.tree import ProductBST
import math
import time

app = Flask(__name__)

# Memuat data SEKALI saat server menyala
loader = DataLoader("online_retail.csv")

# Urutkan list kunci faktur sekali saat startup untuk binary search
sorted_invoice_keys = merge_sort(list(loader.invoices.keys()))
sorted_invoices_list = [loader.invoices[k] for k in sorted_invoice_keys]


def aggregate_products(invoices):
    """
    Agregasi total omzet, kuantitas, dan jumlah faktur per StockCode
    menggunakan dictionary standar Python (tanpa pandas groupby).
    """
    product_map = {}

    for inv in invoices.values():
        inv_no = inv["InvoiceNo"]
        for item in inv["Items"]:
            code = item["StockCode"]
            desc = item["Description"]
            qty = int(item["Quantity"])
            total = float(item["TotalPrice"])

            if code not in product_map:
                product_map[code] = {
                    "StockCode": code,
                    "Description": desc,
                    "_desc_counts": {desc: 1},
                    "_invoices": {inv_no},
                    "TotalQty": qty,
                    "TotalOmzet": total,
                }
            else:
                entry = product_map[code]
                entry["TotalQty"] += qty
                entry["TotalOmzet"] += total
                entry["_invoices"].add(inv_no)
                entry["_desc_counts"][desc] = entry["_desc_counts"].get(desc, 0) + 1

    products = []
    for entry in product_map.values():
        # Pilih deskripsi yang paling sering muncul tanpa fungsi sort bawaan
        best_desc = entry["Description"]
        best_count = -1
        for d, c in entry["_desc_counts"].items():
            if c > best_count:
                best_count = c
                best_desc = d

        products.append({
            "StockCode": entry["StockCode"],
            "Description": best_desc,
            "DescriptionCount": len(entry["_desc_counts"]),
            "JumlahFaktur": len(entry["_invoices"]),
            "TotalQty": entry["TotalQty"],
            "TotalOmzet": entry["TotalOmzet"],
        })

    return products


def aggregate_countries(invoices, total_omzet):
    """
    Agregasi total omzet, kuantitas, dan jumlah faktur per Negara
    menggunakan dictionary standar Python (tanpa pandas groupby).
    """
    country_map = {}

    for inv in invoices.values():
        country = inv["Country"]
        inv_total = float(inv["TotalInvoice"])
        inv_qty = sum(int(item["Quantity"]) for item in inv["Items"])

        if country not in country_map:
            country_map[country] = {
                "Country": country,
                "JumlahFaktur": 1,
                "TotalQty": inv_qty,
                "TotalOmzet": inv_total,
            }
        else:
            entry = country_map[country]
            entry["JumlahFaktur"] += 1
            entry["TotalQty"] += inv_qty
            entry["TotalOmzet"] += inv_total

    countries = []
    for entry in country_map.values():
        share = (entry["TotalOmzet"] / total_omzet * 100) if total_omzet > 0 else 0.0
        countries.append({
            "Country": entry["Country"],
            "JumlahFaktur": entry["JumlahFaktur"],
            "TotalQty": entry["TotalQty"],
            "TotalOmzet": entry["TotalOmzet"],
            "PersentaseOmzet": share,
        })

    return countries


# Agregasi data produk dan negara SEKALI saat server menyala
products_agg = aggregate_products(loader.invoices)
countries_agg = aggregate_countries(loader.invoices, loader.total_omzet)

# Bangun indeks Balanced BST produk SEKALI saat server menyala
product_bst = ProductBST().build_balanced(products_agg)
product_bst_height = product_bst.height()
product_bst_balanced = product_bst.is_balanced()

SORT_KEY_MAP = {
    "omzet": (lambda x: x["TotalOmzet"], "Total Omzet"),
    "qty": (lambda x: x["TotalQty"], "Total Kuantitas"),
    "faktur": (lambda x: x["JumlahFaktur"], "Jumlah Faktur"),
}

VALID_LIMITS = {"5", "10", "25", "50", "all"}
VALID_KATEGORI = {"semua", "produk", "negara"}

@app.route("/")
def index():
    """Halaman Beranda: kosong sesuai permintaan."""
    return render_template("index.html")

@app.route("/faktur", methods=["GET", "POST"])
def faktur():
    """Halaman Cari Faktur: pencarian dengan Binary Search dan perbandingan Linear Search."""
    invoice_data = None
    error_message = None
    search_time_binary = None
    search_time_linear = None
    steps_binary = None
    steps_linear = None
    speedup = None
    search_trace = []
    searched_inv = ""
    found_index = None
    total_qty_invoice = 0

    total_invoices = len(sorted_invoices_list)
    max_theory_steps = math.floor(math.log2(total_invoices)) + 1 if total_invoices > 0 else 0

    # Siapkan contoh skenario cepat langsung dari data terurut
    preset_examples = []
    if total_invoices > 0:
        preset_examples = [
            {"label": "Elemen Pertama (Best LS)", "inv_no": sorted_invoices_list[0]["InvoiceNo"]},
            {"label": "Elemen Tengah (Best BS)", "inv_no": sorted_invoices_list[(total_invoices - 1) // 2]["InvoiceNo"]},
            {"label": "Kuartil 75%", "inv_no": sorted_invoices_list[(3 * total_invoices) // 4]["InvoiceNo"]},
            {"label": "Elemen Terakhir (Worst LS)", "inv_no": sorted_invoices_list[-1]["InvoiceNo"]},
            {"label": "Tidak Ada (Worst Both)", "inv_no": "999999"},
        ]

    inv_no_input = None
    if request.method == "POST":
        inv_no_input = request.form.get("invoice_no", "").strip()
    elif "invoice_no" in request.args:
        inv_no_input = request.args.get("invoice_no", "").strip()

    if inv_no_input is not None:
        searched_inv = inv_no_input
        if not inv_no_input:
            error_message = "Nomor faktur tidak boleh kosong."
        else:
            key_fn = lambda x: x["InvoiceNo"]

            # Pengukuran waktu murni Binary Search (tanpa pencatatan trace)
            start_t = time.perf_counter()
            idx, steps_binary = binary_search_with_steps(sorted_invoices_list, inv_no_input, key=key_fn)
            search_time_binary = (time.perf_counter() - start_t) * 1000

            # Pengukuran waktu murni Linear Search (pembanding)
            start_t = time.perf_counter()
            _, steps_linear = linear_search_with_steps(sorted_invoices_list, inv_no_input, key=key_fn)
            search_time_linear = (time.perf_counter() - start_t) * 1000

            # Jejak langkah Binary Search untuk visualisasi tabel trace
            _, _, search_trace = binary_search_with_trace(sorted_invoices_list, inv_no_input, key=key_fn)

            if search_time_binary and search_time_binary > 0:
                speedup = search_time_linear / search_time_binary

            if idx != -1:
                found_index = idx
                invoice_data = sorted_invoices_list[idx]
                total_qty_invoice = sum(int(item["Quantity"]) for item in invoice_data["Items"])
            else:
                error_message = f"Faktur '{inv_no_input}' tidak ditemukan dalam {total_invoices:,} faktur."

    return render_template(
        "faktur.html",
        invoice_data=invoice_data,
        error_message=error_message,
        search_time_binary=search_time_binary,
        search_time_linear=search_time_linear,
        steps_binary=steps_binary,
        steps_linear=steps_linear,
        speedup=speedup,
        search_trace=search_trace,
        searched_inv=searched_inv,
        found_index=found_index,
        total_qty_invoice=total_qty_invoice,
        total_invoices=total_invoices,
        max_theory_steps=max_theory_steps,
        total_omzet=loader.total_omzet,
        preset_examples=preset_examples,
    )

@app.route("/produk", methods=["GET", "POST"])
def produk():
    """Halaman Cari Produk menggunakan Balanced ProductBST."""
    product_data = None
    error_message = None
    search_time_bst = None
    search_time_linear = None
    steps_bst = None
    steps_linear = None
    speedup = None

    if request.method == "POST":
        stock_code = request.form.get("stock_code", "").strip()
        if not stock_code:
            error_message = "Kode produk tidak boleh kosong."
        else:
            # Pengukuran waktu dan langkah Balanced BST Search
            start_t = time.perf_counter()
            node, steps_bst = product_bst.search_with_steps(stock_code)
            search_time_bst = (time.perf_counter() - start_t) * 1000

            # Pengukuran waktu dan langkah Linear Search (untuk perbandingan)
            start_t = time.perf_counter()
            steps_linear = 0
            for item in products_agg:
                steps_linear += 1
                if item["StockCode"] == stock_code:
                    break
            search_time_linear = (time.perf_counter() - start_t) * 1000

            if search_time_bst and search_time_bst > 0:
                speedup = search_time_linear / search_time_bst

            if node is not None:
                product_data = node.to_dict()
            else:
                error_message = f"Produk '{stock_code}' tidak ditemukan."

    return render_template(
        "produk.html",
        product_data=product_data,
        error_message=error_message,
        search_time_bst=search_time_bst,
        search_time_linear=search_time_linear,
        steps_bst=steps_bst,
        steps_linear=steps_linear,
        speedup=speedup,
        total_products=len(product_bst),
        tree_height=product_bst_height,
        tree_balanced=product_bst_balanced,
    )

@app.route("/peringkat")
def peringkat():
    """Halaman Peringkat Produk & Negara menggunakan algoritma Merge Sort."""
    kategori = request.args.get("kategori", "semua").lower()
    if kategori not in VALID_KATEGORI:
        kategori = "semua"

    sort_by = request.args.get("sort_by", "omzet").lower()
    if sort_by not in SORT_KEY_MAP:
        sort_by = "omzet"

    order = request.args.get("order", "desc").lower()
    if order not in ("desc", "asc"):
        order = "desc"
    is_reverse = (order == "desc")

    limit = request.args.get("limit", "10").lower()
    if limit not in VALID_LIMITS:
        limit = "10"
    limit_int = None if limit == "all" else int(limit)

    sort_key_fn, sort_label = SORT_KEY_MAP[sort_by]

    top_products = []
    top_countries = []
    sort_time_produk = None
    sort_time_negara = None
    max_product_val = 1.0
    max_country_val = 1.0

    # Pengurutan Produk menggunakan Merge Sort
    if kategori in ("semua", "produk"):
        start_t = time.perf_counter()
        sorted_products = merge_sort(products_agg, key=sort_key_fn, reverse=is_reverse)
        sort_time_produk = (time.perf_counter() - start_t) * 1000

        if sorted_products:
            peak_item = sorted_products[0] if is_reverse else sorted_products[-1]
            max_product_val = float(sort_key_fn(peak_item)) or 1.0

        top_products = sorted_products if limit_int is None else sorted_products[:limit_int]

    # Pengurutan Negara menggunakan Merge Sort
    if kategori in ("semua", "negara"):
        start_t = time.perf_counter()
        sorted_countries = merge_sort(countries_agg, key=sort_key_fn, reverse=is_reverse)
        sort_time_negara = (time.perf_counter() - start_t) * 1000

        if sorted_countries:
            peak_country = sorted_countries[0] if is_reverse else sorted_countries[-1]
            max_country_val = float(sort_key_fn(peak_country)) or 1.0

        top_countries = sorted_countries if limit_int is None else sorted_countries[:limit_int]

    total_sort_time = (sort_time_produk or 0.0) + (sort_time_negara or 0.0)

    return render_template(
        "peringkat.html",
        kategori=kategori,
        sort_by=sort_by,
        sort_label=sort_label,
        order=order,
        limit=limit,
        top_products=top_products,
        top_countries=top_countries,
        total_products=len(products_agg),
        total_countries=len(countries_agg),
        total_omzet=loader.total_omzet,
        sort_time_produk=sort_time_produk,
        sort_time_negara=sort_time_negara,
        total_sort_time=total_sort_time,
        max_product_val=max_product_val,
        max_country_val=max_country_val,
    )

if __name__ == "__main__":
    app.run(debug=True)
