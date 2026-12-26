from pathlib import Path
import pandas as pd

from custom_ds.sorting import merge_sort


class DataLoader:
    """Memuat, membersihkan, dan mengelompokkan data transaksi dari CSV."""

    def __init__(self, csv_path="online_retail.csv"):
        self.csv_path = csv_path
        self.df_clean = None
        self.invoices = {}
        self.total_omzet = 0.0
        self.load_and_process()

    def load_and_process(self):
        """Membaca dataset, menyaring baris valid, dan mengelompokkan item per faktur."""
        df_raw = pd.read_csv(
            Path(self.csv_path),
            dtype={"InvoiceNo": str, "StockCode": str, "Description": str, "Country": str},
            parse_dates=["InvoiceDate"],
        )

        # Pertahankan transaksi valid (bukan pembatalan 'C', kuantitas dan harga > 0)
        df_clean = df_raw.dropna(subset=["CustomerID", "Description"]).copy()
        df_clean = df_clean[
            (~df_clean["InvoiceNo"].str.startswith("C", na=False))
            & (df_clean["Quantity"] > 0)
            & (df_clean["UnitPrice"] > 0)
        ].copy()

        df_clean["CustomerID"] = df_clean["CustomerID"].astype(int).astype(str)
        df_clean["Description"] = df_clean["Description"].str.strip()
        df_clean["TotalPrice"] = df_clean["Quantity"] * df_clean["UnitPrice"]

        self.df_clean = df_clean
        self.total_omzet = float(df_clean["TotalPrice"].sum())

        for row in df_clean.itertuples(index=False):
            inv = row.InvoiceNo
            if inv not in self.invoices:
                self.invoices[inv] = {
                    "InvoiceNo": inv,
                    "InvoiceDate": row.InvoiceDate,
                    "CustomerID": row.CustomerID,
                    "Country": row.Country,
                    "Items": [],
                    "TotalInvoice": 0.0,
                }
            self.invoices[inv]["Items"].append({
                "StockCode": row.StockCode,
                "Description": row.Description,
                "Quantity": row.Quantity,
                "UnitPrice": row.UnitPrice,
                "TotalPrice": row.TotalPrice,
            })
            self.invoices[inv]["TotalInvoice"] += row.TotalPrice


def _most_frequent_description(desc_counts, fallback):
    """Mengambil deskripsi produk yang paling sering muncul."""
    best_desc, best_count = fallback, -1
    for desc, count in desc_counts.items():
        if count > best_count:
            best_desc, best_count = desc, count
    return best_desc


def aggregate_products(invoices):
    """Mengagregasi total omzet, kuantitas, dan jumlah faktur per StockCode."""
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

    return [
        {
            "StockCode": entry["StockCode"],
            "Description": _most_frequent_description(entry["_desc_counts"], entry["Description"]),
            "DescriptionCount": len(entry["_desc_counts"]),
            "JumlahFaktur": len(entry["_invoices"]),
            "TotalQty": entry["TotalQty"],
            "TotalOmzet": entry["TotalOmzet"],
        }
        for entry in product_map.values()
    ]


def aggregate_countries(invoices, total_omzet):
    """Mengagregasi total omzet, kuantitas, dan jumlah faktur per negara."""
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

    return [
        {
            "Country": entry["Country"],
            "JumlahFaktur": entry["JumlahFaktur"],
            "TotalQty": entry["TotalQty"],
            "TotalOmzet": entry["TotalOmzet"],
            "PersentaseOmzet": (entry["TotalOmzet"] / total_omzet * 100) if total_omzet > 0 else 0.0,
        }
        for entry in country_map.values()
    ]


def aggregate_monthly_trends(invoices):
    """Mengagregasi omzet, jumlah faktur, dan unit terjual per bulan secara kronologis."""
    monthly_map = {}

    for inv in invoices.values():
        dt = inv["InvoiceDate"]
        key = dt.strftime("%Y-%m")
        inv_units = sum(int(item["Quantity"]) for item in inv["Items"])

        if key not in monthly_map:
            monthly_map[key] = {
                "key": key,
                "label": dt.strftime("%b %Y"),
                "revenue": float(inv["TotalInvoice"]),
                "invoices": 1,
                "units": inv_units,
            }
        else:
            entry = monthly_map[key]
            entry["revenue"] += float(inv["TotalInvoice"])
            entry["invoices"] += 1
            entry["units"] += inv_units

    sorted_months = merge_sort(list(monthly_map.values()), key=lambda x: x["key"])
    for item in sorted_months:
        item["revenue"] = round(item["revenue"], 2)
    return sorted_months
