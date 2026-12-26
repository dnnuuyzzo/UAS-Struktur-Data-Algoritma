from .sorting import merge_sort


class ProductBSTNode:
    """Simpul untuk ProductBST."""

    def __init__(
        self,
        stock_code,
        description="",
        total_qty=0,
        total_omzet=0.0,
        invoice_count=0,
        primary_description=None,
    ):
        self.stock_code = str(stock_code).strip()
        self.descriptions = set()
        self.primary_description = ""

        if primary_description is not None:
            cleaned_primary = str(primary_description).strip()
            if cleaned_primary:
                self.primary_description = cleaned_primary
                self.descriptions.add(cleaned_primary)

        if isinstance(description, (set, list, tuple)):
            for desc in description:
                self.add_description(desc)
        else:
            self.add_description(description)

        self.total_qty = int(total_qty)
        self.total_omzet = float(total_omzet)
        self.invoice_count = int(invoice_count)
        self.left = None
        self.right = None

    def add_description(self, description):
        """Menambahkan variasi deskripsi ke simpul produk jika tidak kosong."""
        if description is None:
            return
        cleaned = str(description).strip()
        if cleaned:
            if not self.primary_description:
                self.primary_description = cleaned
            self.descriptions.add(cleaned)

    def to_dict(self):
        """Mengembalikan data simpul sebagai dictionary (siap dipakai di app.py)."""
        return {
            "StockCode": self.stock_code,
            "Description": self.primary_description,
            "Descriptions": merge_sort(list(self.descriptions)),
            "DescriptionCount": len(self.descriptions),
            "JumlahFaktur": self.invoice_count,
            "TotalQty": self.total_qty,
            "TotalOmzet": self.total_omzet,
        }

    def __repr__(self):
        return (
            f"ProductBSTNode(stock_code={self.stock_code!r}, "
            f"descriptions={len(self.descriptions)}, "
            f"total_qty={self.total_qty}, "
            f"total_omzet={self.total_omzet:.2f})"
        )


class ProductBST:
    """
    Binary Search Tree (BST) untuk pengindeksan produk berdasarkan StockCode (teks).

    Fitur utama:
    - insert: menambahkan/memperbarui simpul secara iteratif (aman dari RecursionError).
    - search & search_with_steps: mencari produk berdasarkan StockCode sekaligus
      menghitung jumlah langkah perbandingan.
    - inorder: traversal terurut menaik berdasarkan StockCode.
    - build_balanced: membangun BST seimbang (balanced BST) dari elemen tengah
      data terurut (menggunakan merge_sort kustom) agar pencarian tetap O(log n).
    - from_invoices: membangun BST seimbang langsung dari struktur DataLoader.invoices.
    - height & is_balanced: utilitas untuk memverifikasi keseimbangan pohon.
    """

    def __init__(self):
        self.root = None
        self.size = 0

    def __len__(self):
        return self.size

    def __contains__(self, stock_code):
        return self.search(stock_code) is not None

    def insert(self, stock_code, description="", qty=0, total_price=0.0, invoice_count=None):
        """
        Memasukkan StockCode dan Description ke dalam BST (iteratif).
        Jika StockCode sudah ada, tambahkan Description ke set descriptions
        serta akumulasi kuantitas dan omzet jika diberikan.
        StockCode kosong akan diabaikan.

        Input:
          stock_code: str (Kode produk)
          description: str (Nama/deskripsi produk)
          qty: int (opsional, jumlah unit terjual)
          total_price: float (opsional, total pendapatan baris)
          invoice_count: int (opsional, jumlah faktur unik)
        Output:
          ProductBSTNode yang dimasukkan/diperbarui, atau None jika stock_code kosong.
        """
        if stock_code is None:
            return None
        code = str(stock_code).strip()
        if not code:
            return None

        if self.root is None:
            new_node = ProductBSTNode(
                stock_code=code,
                description=description,
                total_qty=qty,
                total_omzet=total_price,
                invoice_count=invoice_count if invoice_count is not None else 0,
            )
            self.root = new_node
            self.size += 1
            return new_node

        current = self.root
        while True:
            if code == current.stock_code:
                current.add_description(description)
                current.total_qty += int(qty)
                current.total_omzet += float(total_price)
                if invoice_count is not None:
                    current.invoice_count = int(invoice_count)
                return current
            elif code < current.stock_code:
                if current.left is None:
                    new_node = ProductBSTNode(
                        stock_code=code,
                        description=description,
                        total_qty=qty,
                        total_omzet=total_price,
                        invoice_count=invoice_count if invoice_count is not None else 0,
                    )
                    current.left = new_node
                    self.size += 1
                    return new_node
                current = current.left
            else:
                if current.right is None:
                    new_node = ProductBSTNode(
                        stock_code=code,
                        description=description,
                        total_qty=qty,
                        total_omzet=total_price,
                        invoice_count=invoice_count if invoice_count is not None else 0,
                    )
                    current.right = new_node
                    self.size += 1
                    return new_node
                current = current.right

    def search_with_steps(self, stock_code):
        """
        Mencari StockCode di dalam BST secara iteratif sekaligus menghitung
        jumlah langkah (perbandingan simpul).

        Input:
          stock_code: str (Kode produk yang dicari)
        Output:
          tuple (node, steps):
            - node: ProductBSTNode jika ditemukan, atau None jika tidak ada.
            - steps: jumlah simpul yang dibandingkan selama pencarian.
        """
        if stock_code is None:
            return None, 0
        code = str(stock_code).strip()
        if not code:
            return None, 0

        current = self.root
        steps = 0

        while current is not None:
            steps += 1
            if code == current.stock_code:
                return current, steps
            elif code < current.stock_code:
                current = current.left
            else:
                current = current.right

        return None, steps

    def search(self, stock_code):
        """
        Mencari StockCode di dalam BST.

        Input:
          stock_code: str (Kode produk yang dicari)
        Output:
          ProductBSTNode jika ditemukan, atau None jika tidak ada.
        """
        node, _ = self.search_with_steps(stock_code)
        return node

    def inorder(self):
        """
        Melakukan traversal inorder secara iteratif untuk menghasilkan list simpul
        terurut menaik berdasarkan StockCode.

        Output:
          list dari ProductBSTNode berurutan berdasarkan StockCode.
        """
        result = []
        stack = []
        current = self.root

        while current is not None or stack:
            while current is not None:
                stack.append(current)
                current = current.left
            current = stack.pop()
            result.append(current)
            current = current.right

        return result

    def height(self):
        """
        Menghitung tinggi pohon (0 jika kosong, 1 jika hanya memiliki root)
        secara iteratif (BFS) tanpa library bawaan Python.
        """
        if self.root is None:
            return 0

        max_depth = 0
        queue = [(self.root, 1)]
        idx = 0

        while idx < len(queue):
            node, depth = queue[idx]
            idx += 1
            if depth > max_depth:
                max_depth = depth
            if node.left is not None:
                queue.append((node.left, depth + 1))
            if node.right is not None:
                queue.append((node.right, depth + 1))

        return max_depth

    def is_balanced(self):
        """
        Memeriksa apakah seluruh simpul memenuhi syarat keseimbangan BST
        (|tinggi_kiri - tinggi_kanan| <= 1) secara iteratif (post-order).
        """
        if self.root is None:
            return True

        heights = {}
        stack = [(self.root, False)]

        while stack:
            node, visited = stack.pop()
            if node is None:
                continue

            if not visited:
                stack.append((node, True))
                stack.append((node.right, False))
                stack.append((node.left, False))
            else:
                left_h = heights.get(node.left, 0)
                right_h = heights.get(node.right, 0)
                if abs(left_h - right_h) > 1:
                    return False
                heights[node] = max(left_h, right_h) + 1

        return True

    def build_balanced(self, products):
        """
        Membangun ulang pohon menjadi Balanced BST dari kumpulan data produk.
        Pengurutan dilakukan dengan merge_sort kustom (tanpa .sort() / sorted() bawaan),
        lalu simpul dipilih rekursif dari elemen tengah (mid) agar tinggi O(log n).

        Format elemen `products` yang didukung:
        1. dict (sesuai products_agg di app.py):
           {
               "StockCode": str,
               "Description": str (opsional),
               "Descriptions": iterable[str] (opsional),
               "TotalQty": int (opsional),
               "TotalOmzet": float (opsional),
               "JumlahFaktur": int (opsional),
           }
        2. tuple / list: (stock_code, description) atau (stock_code, descriptions_set)

        Output:
          self (instance ProductBST yang sudah terisi seimbang)
        """
        merged = {}

        for item in products:
            if isinstance(item, dict):
                raw_code = item.get("StockCode")
                primary_desc = str(item.get("Description", "")).strip()
                descs = item.get("Descriptions")
                qty = int(item.get("TotalQty", 0))
                omzet = float(item.get("TotalOmzet", 0.0))
                inv_count = int(item.get("JumlahFaktur", 0))
            elif isinstance(item, (tuple, list)) and len(item) >= 2:
                raw_code = item[0]
                primary_desc = ""
                second = item[1]
                if isinstance(second, (set, list, tuple)):
                    descs = second
                else:
                    primary_desc = str(second).strip() if second is not None else ""
                    descs = [primary_desc] if primary_desc else []
                qty = 0
                omzet = 0.0
                inv_count = 0
            else:
                raise ValueError(
                    "Format item produk tidak didukung. Gunakan dict atau tuple (stock_code, description)."
                )

            if raw_code is None:
                continue
            code = str(raw_code).strip()
            if not code:
                continue

            desc_set = set()
            if primary_desc:
                desc_set.add(primary_desc)
            if descs is not None:
                for d in descs:
                    cleaned = str(d).strip()
                    if cleaned:
                        desc_set.add(cleaned)
                        if not primary_desc:
                            primary_desc = cleaned

            if code not in merged:
                merged[code] = {
                    "StockCode": code,
                    "PrimaryDescription": primary_desc,
                    "Descriptions": desc_set,
                    "TotalQty": qty,
                    "TotalOmzet": omzet,
                    "JumlahFaktur": inv_count,
                }
            else:
                entry = merged[code]
                entry["Descriptions"].update(desc_set)
                if not entry["PrimaryDescription"] and primary_desc:
                    entry["PrimaryDescription"] = primary_desc
                entry["TotalQty"] += qty
                entry["TotalOmzet"] += omzet
                entry["JumlahFaktur"] += inv_count

        if not merged:
            self.root = None
            self.size = 0
            return self

        # Urutkan menggunakan merge_sort kustom berdasarkan StockCode
        sorted_records = merge_sort(list(merged.values()), key=lambda x: x["StockCode"])

        self.root = self._build_balanced_recursive(sorted_records, 0, len(sorted_records) - 1)
        self.size = len(sorted_records)
        return self

    def _build_balanced_recursive(self, records, low, high):
        """Helper rekursif memilih elemen tengah (mid) sebagai akar sub-pohon."""
        if low > high:
            return None

        mid = (low + high) // 2
        rec = records[mid]

        node = ProductBSTNode(
            stock_code=rec["StockCode"],
            description=rec["Descriptions"],
            total_qty=rec["TotalQty"],
            total_omzet=rec["TotalOmzet"],
            invoice_count=rec["JumlahFaktur"],
            primary_description=rec["PrimaryDescription"],
        )
        node.left = self._build_balanced_recursive(records, low, mid - 1)
        node.right = self._build_balanced_recursive(records, mid + 1, high)
        return node

    @classmethod
    def from_invoices(cls, invoices):
        """
        Membangun Balanced ProductBST langsung dari dictionary loader.invoices
        (agregasi murni menggunakan dict standar Python tanpa pandas).

        Input:
          invoices: dict seperti DataLoader.invoices
        Output:
          ProductBST seimbang berisi seluruh produk unik.
        """
        product_map = {}

        for inv in invoices.values():
            inv_no = inv["InvoiceNo"]
            for item in inv["Items"]:
                code = str(item["StockCode"]).strip()
                if not code:
                    continue
                desc = str(item["Description"]).strip()
                qty = int(item["Quantity"])
                total = float(item["TotalPrice"])

                if code not in product_map:
                    product_map[code] = {
                        "StockCode": code,
                        "_desc_counts": {desc: 1} if desc else {},
                        "_invoices": {inv_no},
                        "TotalQty": qty,
                        "TotalOmzet": total,
                    }
                else:
                    entry = product_map[code]
                    entry["TotalQty"] += qty
                    entry["TotalOmzet"] += total
                    entry["_invoices"].add(inv_no)
                    if desc:
                        entry["_desc_counts"][desc] = entry["_desc_counts"].get(desc, 0) + 1

        records = []
        for entry in product_map.values():
            best_desc = ""
            best_count = -1
            for d, c in entry["_desc_counts"].items():
                if c > best_count:
                    best_count = c
                    best_desc = d

            records.append({
                "StockCode": entry["StockCode"],
                "Description": best_desc,
                "Descriptions": set(entry["_desc_counts"].keys()),
                "TotalQty": entry["TotalQty"],
                "TotalOmzet": entry["TotalOmzet"],
                "JumlahFaktur": len(entry["_invoices"]),
            })

        bst = cls()
        return bst.build_balanced(records)
