from pathlib import Path
import pandas as pd

class DataLoader:
    """
    Kelas untuk memuat dan membersihkan data transaksi online retail.
    Data dimuat SEKALI saat server menyala, bukan di setiap request.
    """
    def __init__(self, csv_path="online_retail.csv"):
        self.csv_path = csv_path
        self.df_clean = None
        self.invoices = {} # Dictionary pengelompokan per InvoiceNo
        self.total_omzet = 0.0
        self.load_and_process()

    def load_and_process(self):
        # Membaca data mentah dari CSV
        df_raw = pd.read_csv(
            Path(self.csv_path),
            dtype={"InvoiceNo": str, "StockCode": str, "Description": str, "Country": str},
            parse_dates=["InvoiceDate"],
        )
        
        # Pembersihan data sesuai spesifikasi:
        # - Buang baris tanpa CustomerID atau Description
        # - Buang InvoiceNo berawalan "C" (pembatalan)
        # - Buang Quantity <= 0 atau UnitPrice <= 0
        df_clean = df_raw.dropna(subset=["CustomerID", "Description"]).copy()
        df_clean = df_clean[
            (~df_clean["InvoiceNo"].str.startswith("C", na=False))
            & (df_clean["Quantity"] > 0)
            & (df_clean["UnitPrice"] > 0)
        ].copy()
        
        # CustomerID jadi teks bilangan bulat, rapikan spasi Description
        df_clean["CustomerID"] = df_clean["CustomerID"].astype(int).astype(str)
        df_clean["Description"] = df_clean["Description"].str.strip()
        df_clean["TotalPrice"] = df_clean["Quantity"] * df_clean["UnitPrice"]
        
        self.df_clean = df_clean
        self.total_omzet = float(df_clean["TotalPrice"].sum())

        # Kelompokkan baris per nomor faktur menggunakan dictionary (tanpa groupby pandas)
        for row in df_clean.itertuples(index=False):
            inv = row.InvoiceNo
            if inv not in self.invoices:
                self.invoices[inv] = {
                    "InvoiceNo": inv,
                    "InvoiceDate": row.InvoiceDate,
                    "CustomerID": row.CustomerID,
                    "Country": row.Country,
                    "Items": [],
                    "TotalInvoice": 0.0
                }
            item = {
                "StockCode": row.StockCode,
                "Description": row.Description,
                "Quantity": row.Quantity,
                "UnitPrice": row.UnitPrice,
                "TotalPrice": row.TotalPrice
            }
            self.invoices[inv]["Items"].append(item)
            self.invoices[inv]["TotalInvoice"] += row.TotalPrice
