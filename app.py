from flask import Flask, render_template, request

from custom_ds.searching import binary_search
from custom_ds.sorting import merge_sort
from custom_ds.tree import ProductBST
from data_loader import (
    DataLoader,
    aggregate_countries,
    aggregate_monthly_trends,
    aggregate_products,
)

app = Flask(__name__)

# Inisialisasi dataset dan indeks struktur data sekali saat server menyala
loader = DataLoader("online_retail.csv")
sorted_invoice_keys = merge_sort(list(loader.invoices.keys()))
sorted_invoices_list = [loader.invoices[k] for k in sorted_invoice_keys]

products_agg = aggregate_products(loader.invoices)
countries_agg = aggregate_countries(loader.invoices, loader.total_omzet)
monthly_trends = aggregate_monthly_trends(loader.invoices)
product_bst = ProductBST().build_balanced(products_agg)

SORT_KEY_MAP = {
    "omzet": (lambda x: x["TotalOmzet"], "Revenue"),
    "qty": (lambda x: x["TotalQty"], "Quantity"),
    "faktur": (lambda x: x["JumlahFaktur"], "Invoices"),
}
VALID_LIMITS = {"5", "10", "25", "50", "all"}
VALID_KATEGORI = {"semua", "produk", "negara"}


def _extract_query(param_name):
    """Mengambil parameter pencarian dari form POST atau query string GET."""
    if request.method == "POST":
        return request.form.get(param_name, "").strip()
    if param_name in request.args:
        return request.args.get(param_name, "").strip()
    return None


def _sort_and_limit(items, key_fn, is_reverse, limit_int):
    """Mengurutkan item dengan Merge Sort lalu memotong sesuai batas baris."""
    sorted_items = merge_sort(items, key=key_fn, reverse=is_reverse)
    max_val = 1.0
    if sorted_items:
        peak = sorted_items[0] if is_reverse else sorted_items[-1]
        max_val = float(key_fn(peak)) or 1.0
    limited = sorted_items if limit_int is None else sorted_items[:limit_int]
    return limited, max_val


@app.route("/")
def index():
    """Halaman beranda dengan menu navigasi minimalis dan grafik tren bulanan."""
    return render_template("index.html", monthly_trends=monthly_trends)


@app.route("/faktur", methods=["GET", "POST"])
def faktur():
    """Halaman pencarian detail faktur menggunakan Binary Search."""
    invoice_data = None
    error_message = None
    searched_inv = ""
    total_qty_invoice = 0

    inv_no_input = _extract_query("invoice_no")
    if inv_no_input is not None:
        searched_inv = inv_no_input
        if not inv_no_input:
            error_message = "Invoice number cannot be empty."
        else:
            idx = binary_search(sorted_invoices_list, inv_no_input, key=lambda x: x["InvoiceNo"])
            if idx != -1:
                invoice_data = sorted_invoices_list[idx]
                total_qty_invoice = sum(int(item["Quantity"]) for item in invoice_data["Items"])
            else:
                error_message = f"Invoice '{inv_no_input}' not found."

    return render_template(
        "faktur.html",
        invoice_data=invoice_data,
        error_message=error_message,
        searched_inv=searched_inv,
        total_qty_invoice=total_qty_invoice,
    )


@app.route("/produk", methods=["GET", "POST"])
def produk():
    """Halaman pencarian detail produk menggunakan Balanced ProductBST."""
    product_data = None
    error_message = None
    searched_code = ""

    stock_code = _extract_query("stock_code")
    if stock_code is not None:
        searched_code = stock_code
        if not stock_code:
            error_message = "Stock code cannot be empty."
        else:
            node = product_bst.search(stock_code)
            if node is not None:
                product_data = node.to_dict()
            else:
                error_message = f"Product '{stock_code}' not found."

    return render_template(
        "produk.html",
        product_data=product_data,
        error_message=error_message,
        searched_code=searched_code,
    )


@app.route("/peringkat")
def peringkat():
    """Halaman peringkat produk dan negara menggunakan Merge Sort."""
    kategori = request.args.get("kategori", "semua").lower()
    if kategori not in VALID_KATEGORI:
        kategori = "semua"

    sort_by = request.args.get("sort_by", "omzet").lower()
    if sort_by not in SORT_KEY_MAP:
        sort_by = "omzet"

    order = request.args.get("order", "desc").lower()
    if order not in ("desc", "asc"):
        order = "desc"
    is_reverse = order == "desc"

    limit = request.args.get("limit", "10").lower()
    if limit not in VALID_LIMITS:
        limit = "10"
    limit_int = None if limit == "all" else int(limit)

    sort_key_fn, sort_label = SORT_KEY_MAP[sort_by]

    top_products, max_product_val = (
        _sort_and_limit(products_agg, sort_key_fn, is_reverse, limit_int)
        if kategori in ("semua", "produk")
        else ([], 1.0)
    )
    top_countries, max_country_val = (
        _sort_and_limit(countries_agg, sort_key_fn, is_reverse, limit_int)
        if kategori in ("semua", "negara")
        else ([], 1.0)
    )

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
        max_product_val=max_product_val,
        max_country_val=max_country_val,
    )


if __name__ == "__main__":
    app.run(debug=True)
