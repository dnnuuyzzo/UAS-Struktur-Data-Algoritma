from .sorting import merge_sort


def _parse_product(item):
    """Menormalisasi input dict atau tuple (kode, deskripsi) menjadi field produk."""
    if isinstance(item, dict):
        raw_code, primary = item.get("StockCode"), str(item.get("Description", "")).strip()
        descs = item.get("Descriptions")
        qty, omzet, inv = int(item.get("TotalQty", 0)), float(item.get("TotalOmzet", 0.0)), int(item.get("JumlahFaktur", 0))
    elif isinstance(item, (tuple, list)) and len(item) >= 2:
        raw_code, second = item[0], item[1]
        is_seq = isinstance(second, (set, list, tuple))
        primary = "" if is_seq or second is None else str(second).strip()
        descs = second if is_seq else ([primary] if primary else [])
        qty, omzet, inv = 0, 0.0, 0
    else:
        raise ValueError("Format item produk harus berupa dict atau tuple (stock_code, description).")

    code = "" if raw_code is None else str(raw_code).strip()
    if not code:
        return None

    desc_set = {primary} if primary else set()
    for d in (descs or []):
        cleaned = str(d).strip()
        if cleaned:
            desc_set.add(cleaned)
            primary = primary or cleaned
    return code, primary, desc_set, qty, omzet, inv


class ProductBSTNode:
    """Simpul penyimpan detail agregasi produk di dalam ProductBST."""

    def __init__(self, stock_code, description="", total_qty=0, total_omzet=0.0, invoice_count=0, primary_description=None):
        self.stock_code = str(stock_code).strip()
        self.descriptions = set()
        self.primary_description = ""
        self.add_description(primary_description)
        for d in (description if isinstance(description, (set, list, tuple)) else [description]):
            self.add_description(d)
        self.total_qty = int(total_qty)
        self.total_omzet = float(total_omzet)
        self.invoice_count = int(invoice_count)
        self.left = self.right = None

    def add_description(self, description):
        """Menambahkan variasi deskripsi produk jika tidak kosong."""
        cleaned = "" if description is None else str(description).strip()
        if cleaned:
            self.primary_description = self.primary_description or cleaned
            self.descriptions.add(cleaned)

    def to_dict(self):
        """Mengonversi simpul menjadi dictionary untuk kebutuhan tampilan web."""
        return {
            "StockCode": self.stock_code,
            "Description": self.primary_description,
            "Descriptions": merge_sort(list(self.descriptions)),
            "DescriptionCount": len(self.descriptions),
            "JumlahFaktur": self.invoice_count,
            "TotalQty": self.total_qty,
            "TotalOmzet": self.total_omzet,
        }


class ProductBST:
    """Balanced Binary Search Tree dengan kunci StockCode."""

    def __init__(self):
        self.root = None
        self.size = 0

    def __len__(self):
        return self.size

    def __contains__(self, stock_code):
        return self.search(stock_code) is not None

    def _new_node(self, code, desc, qty, price, inv_count):
        self.size += 1
        return ProductBSTNode(code, desc, qty, price, inv_count or 0)

    def insert(self, stock_code, description="", qty=0, total_price=0.0, invoice_count=None):
        """Menyisipkan atau memperbarui simpul produk secara iteratif."""
        code = "" if stock_code is None else str(stock_code).strip()
        if not code:
            return None
        if self.root is None:
            self.root = self._new_node(code, description, qty, total_price, invoice_count)
            return self.root

        cur = self.root
        while True:
            if code == cur.stock_code:
                cur.add_description(description)
                cur.total_qty += int(qty)
                cur.total_omzet += float(total_price)
                if invoice_count is not None:
                    cur.invoice_count = int(invoice_count)
                return cur
            go_left = code < cur.stock_code
            nxt = cur.left if go_left else cur.right
            if nxt is None:
                node = self._new_node(code, description, qty, total_price, invoice_count)
                if go_left:
                    cur.left = node
                else:
                    cur.right = node
                return node
            cur = nxt

    def search_with_steps(self, stock_code):
        """Mencari StockCode secara iteratif dan mengembalikan (simpul, jumlah_langkah)."""
        code = "" if stock_code is None else str(stock_code).strip()
        cur, steps = self.root, 0
        while code and cur is not None:
            steps += 1
            if code == cur.stock_code:
                return cur, steps
            cur = cur.left if code < cur.stock_code else cur.right
        return None, steps

    def search(self, stock_code):
        """Mengembalikan simpul produk yang cocok atau None jika tidak ditemukan."""
        return self.search_with_steps(stock_code)[0]

    def inorder(self):
        """Mengembalikan daftar simpul terurut menaik berdasarkan StockCode."""
        res, stack, cur = [], [], self.root
        while cur is not None or stack:
            while cur is not None:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            res.append(cur)
            cur = cur.right
        return res

    def height(self):
        """Menghitung tinggi pohon secara iteratif (0 jika kosong)."""
        if self.root is None:
            return 0
        queue, idx, max_d = [(self.root, 1)], 0, 0
        while idx < len(queue):
            node, d = queue[idx]
            idx += 1
            max_d = max(max_d, d)
            if node.left:
                queue.append((node.left, d + 1))
            if node.right:
                queue.append((node.right, d + 1))
        return max_d

    def is_balanced(self):
        """Memeriksa secara iteratif apakah setiap simpul memenuhi |tinggi_kiri - tinggi_kanan| <= 1."""
        heights, stack = {}, [(self.root, False)] if self.root else []
        while stack:
            node, visited = stack.pop()
            if node is None:
                continue
            if not visited:
                stack.extend([(node, True), (node.right, False), (node.left, False)])
            else:
                lh, rh = heights.get(node.left, 0), heights.get(node.right, 0)
                if abs(lh - rh) > 1:
                    return False
                heights[node] = max(lh, rh) + 1
        return True

    def build_balanced(self, products):
        """Membangun Balanced BST terurut berdasarkan StockCode memakai Merge Sort."""
        merged = {}
        for item in products:
            parsed = _parse_product(item)
            if not parsed:
                continue
            code, primary, descs, qty, omzet, inv = parsed
            if code not in merged:
                merged[code] = {"StockCode": code, "Primary": primary, "Descs": descs, "Qty": qty, "Omzet": omzet, "Inv": inv}
            else:
                e = merged[code]
                e["Descs"].update(descs)
                e["Primary"] = e["Primary"] or primary
                e["Qty"] += qty
                e["Omzet"] += omzet
                e["Inv"] += inv

        records = merge_sort(list(merged.values()), key=lambda x: x["StockCode"])
        self.root = self._build_mid(records, 0, len(records) - 1)
        self.size = len(records)
        return self

    def _build_mid(self, records, low, high):
        if low > high:
            return None
        mid = (low + high) // 2
        r = records[mid]
        node = ProductBSTNode(r["StockCode"], r["Descs"], r["Qty"], r["Omzet"], r["Inv"], r["Primary"])
        node.left = self._build_mid(records, low, mid - 1)
        node.right = self._build_mid(records, mid + 1, high)
        return node

    @classmethod
    def from_invoices(cls, invoices):
        """Membangun Balanced ProductBST langsung dari dictionary faktur."""
        pmap = {}
        for inv in invoices.values():
            inv_no = inv["InvoiceNo"]
            for item in inv["Items"]:
                code = str(item["StockCode"]).strip()
                if not code:
                    continue
                desc, qty, total = str(item["Description"]).strip(), int(item["Quantity"]), float(item["TotalPrice"])
                if code not in pmap:
                    pmap[code] = {"StockCode": code, "counts": {desc: 1} if desc else {}, "invs": {inv_no}, "Qty": qty, "Omzet": total}
                else:
                    e = pmap[code]
                    e["Qty"] += qty
                    e["Omzet"] += total
                    e["invs"].add(inv_no)
                    if desc:
                        e["counts"][desc] = e["counts"].get(desc, 0) + 1

        records = [
            {
                "StockCode": e["StockCode"],
                "Description": max(e["counts"], key=e["counts"].get) if e["counts"] else "",
                "Descriptions": set(e["counts"].keys()),
                "TotalQty": e["Qty"],
                "TotalOmzet": e["Omzet"],
                "JumlahFaktur": len(e["invs"]),
            }
            for e in pmap.values()
        ]
        return cls().build_balanced(records)
