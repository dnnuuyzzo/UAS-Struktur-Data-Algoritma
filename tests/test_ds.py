import math
import unittest
from custom_ds.sorting import merge_sort
from custom_ds.searching import (
    binary_search,
    binary_search_with_steps,
    binary_search_with_trace,
    linear_search,
    linear_search_with_steps,
)
from custom_ds.tree import ProductBST, ProductBSTNode

class TestCustomDS(unittest.TestCase):
    def test_merge_sort(self):
        # Pengujian merge_sort
        self.assertEqual(merge_sort([3, 1, 4, 1, 5]), [1, 1, 3, 4, 5])
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([42]), [42])
        self.assertEqual(merge_sort([5, 2, 9, 1], reverse=True), [9, 5, 2, 1])

    def test_binary_search(self):
        # Pengujian binary_search (data terurut)
        data = [10, 20, 30, 40, 50]
        self.assertEqual(binary_search(data, 10), 0)    # Elemen pertama
        self.assertEqual(binary_search(data, 50), 4)    # Elemen terakhir
        self.assertEqual(binary_search(data, 30), 2)    # Elemen tengah
        self.assertEqual(binary_search(data, 99), -1)   # Tidak ada
        self.assertEqual(binary_search([], 10), -1)     # Data kosong
        self.assertEqual(binary_search([42], 42), 0)    # Satu elemen
        self.assertEqual(binary_search([42], 7), -1)    # Satu elemen tidak cocok

    def test_binary_search_with_key_and_strings(self):
        # Pengujian dengan parameter key seperti struktur faktur pada aplikasi
        invoices = [
            {"InvoiceNo": "536365"},
            {"InvoiceNo": "536366"},
            {"InvoiceNo": "536367"},
            {"InvoiceNo": "536368"},
            {"InvoiceNo": "536369"},
            {"InvoiceNo": "536370"},
        ]
        key_fn = lambda x: x["InvoiceNo"]
        self.assertEqual(binary_search(invoices, "536365", key=key_fn), 0)
        self.assertEqual(binary_search(invoices, "536368", key=key_fn), 3)
        self.assertEqual(binary_search(invoices, "536370", key=key_fn), 5)
        self.assertEqual(binary_search(invoices, "999999", key=key_fn), -1)

    def test_binary_search_with_steps_bound(self):
        # Verifikasi jumlah langkah memenuhi batas O(log n)
        data = list(range(1, 1025))  # 1024 elemen -> maks floor(log2(1024)) + 1 = 11 langkah
        max_steps = math.floor(math.log2(len(data))) + 1

        idx_mid, steps_mid = binary_search_with_steps(data, 512)
        self.assertEqual(idx_mid, 511)
        self.assertEqual(steps_mid, 1)

        idx_miss, steps_miss = binary_search_with_steps(data, 9999)
        self.assertEqual(idx_miss, -1)
        self.assertLessEqual(steps_miss, max_steps)

        idx_empty, steps_empty = binary_search_with_steps([], 1)
        self.assertEqual((idx_empty, steps_empty), (-1, 0))

    def test_binary_search_with_trace(self):
        data = [10, 20, 30, 40, 50, 60, 70]
        idx, steps, trace = binary_search_with_trace(data, 60)
        self.assertEqual(idx, 5)
        self.assertEqual(steps, len(trace))
        self.assertEqual(trace[-1]["status"], "found")
        self.assertEqual(trace[-1]["mid_val"], 60)

        miss_idx, miss_steps, miss_trace = binary_search_with_trace(data, 99)
        self.assertEqual(miss_idx, -1)
        self.assertEqual(miss_steps, len(miss_trace))

    def test_linear_search(self):
        # Pengujian linear_search
        data = [40, 10, 50, 30, 20]
        self.assertEqual(linear_search(data, 40), 0)    # Elemen pertama
        self.assertEqual(linear_search(data, 20), 4)    # Elemen terakhir
        self.assertEqual(linear_search(data, 50), 2)    # Elemen tengah
        self.assertEqual(linear_search(data, 99), -1)   # Tidak ada
        self.assertEqual(linear_search([], 10), -1)     # Data kosong
        self.assertEqual(linear_search([42], 42), 0)    # Satu elemen

    def test_linear_search_with_steps(self):
        data = [40, 10, 50, 30, 20]
        self.assertEqual(linear_search_with_steps(data, 40), (0, 1))
        self.assertEqual(linear_search_with_steps(data, 20), (4, 5))
        self.assertEqual(linear_search_with_steps(data, 99), (-1, 5))
        self.assertEqual(linear_search_with_steps([], 10), (-1, 0))


class TestProductBST(unittest.TestCase):
    def test_empty_tree(self):
        bst = ProductBST()
        self.assertEqual(len(bst), 0)
        self.assertIsNone(bst.search("85123A"))
        self.assertEqual(bst.search_with_steps("85123A"), (None, 0))
        self.assertEqual(bst.inorder(), [])
        self.assertEqual(bst.height(), 0)
        self.assertTrue(bst.is_balanced())
        self.assertNotIn("85123A", bst)

    def test_insert_and_duplicate_descriptions(self):
        bst = ProductBST()
        bst.insert("85123A", "WHITE HANGING HEART T-LIGHT HOLDER", qty=6, total_price=15.30)
        bst.insert("71053", "WHITE METAL LANTERN", qty=6, total_price=20.34)
        bst.insert("85123A", "CREAM HANGING HEART T-LIGHT HOLDER", qty=4, total_price=10.20)
        bst.insert("   ", "HARUS DIABAIKAN")

        self.assertEqual(len(bst), 2)
        node = bst.search(" 85123A ")
        self.assertIsInstance(node, ProductBSTNode)
        self.assertEqual(node.stock_code, "85123A")
        self.assertEqual(
            node.descriptions,
            {"WHITE HANGING HEART T-LIGHT HOLDER", "CREAM HANGING HEART T-LIGHT HOLDER"},
        )
        self.assertEqual(node.primary_description, "WHITE HANGING HEART T-LIGHT HOLDER")
        self.assertEqual(node.total_qty, 10)
        self.assertAlmostEqual(node.total_omzet, 25.50, places=2)
        self.assertIn("71053", bst)
        self.assertIsNone(bst.search("TIDAKADA"))

    def test_inorder_sorted_order(self):
        bst = ProductBST()
        for code, desc in [("85123A", "A"), ("22423", "B"), ("71053", "C"), ("84029G", "D")]:
            bst.insert(code, desc)

        codes = [node.stock_code for node in bst.inorder()]
        self.assertEqual(codes, ["22423", "71053", "84029G", "85123A"])

    def test_build_balanced_from_sorted_tuples(self):
        # Data terurut berisiko skew jika insert berurutan; build_balanced harus tetap seimbang
        products = [(f"{i:05d}", f"PRODUK {i}") for i in range(1, 1024)]  # 1023 elemen
        bst = ProductBST().build_balanced(products)

        max_balanced_height = math.floor(math.log2(len(products))) + 1
        self.assertEqual(len(bst), 1023)
        self.assertTrue(bst.is_balanced())
        self.assertLessEqual(bst.height(), max_balanced_height)

        # Cari elemen yang tidak ada -> jumlah langkah tidak boleh melebihi tinggi O(log n)
        miss_node, miss_steps = bst.search_with_steps("99999")
        self.assertIsNone(miss_node)
        self.assertLessEqual(miss_steps, max_balanced_height)

        # Pastikan inorder tetap terurut
        codes = [node.stock_code for node in bst.inorder()]
        self.assertEqual(codes[0], "00001")
        self.assertEqual(codes[-1], "01023")

    def test_build_balanced_from_dicts_and_duplicates(self):
        items = [
            {
                "StockCode": "85123A",
                "Description": "WHITE HANGING HEART",
                "TotalQty": 10,
                "TotalOmzet": 25.50,
                "JumlahFaktur": 2,
            },
            {
                "StockCode": "22423",
                "Description": "REGENCY CAKESTAND",
                "TotalQty": 5,
                "TotalOmzet": 63.75,
                "JumlahFaktur": 1,
            },
            {
                "StockCode": "85123A",
                "Description": "HEART T-LIGHT HOLDER",
                "TotalQty": 2,
                "TotalOmzet": 5.10,
                "JumlahFaktur": 1,
            },
        ]
        bst = ProductBST().build_balanced(items)
        self.assertEqual(len(bst), 2)
        self.assertTrue(bst.is_balanced())

        node = bst.search("85123A")
        self.assertEqual(node.total_qty, 12)
        self.assertAlmostEqual(node.total_omzet, 30.60, places=2)
        self.assertEqual(node.invoice_count, 3)
        self.assertEqual(node.descriptions, {"WHITE HANGING HEART", "HEART T-LIGHT HOLDER"})
        self.assertEqual(node.to_dict()["StockCode"], "85123A")

    def test_from_invoices(self):
        invoices = {
            "536365": {
                "InvoiceNo": "536365",
                "Items": [
                    {"StockCode": "85123A", "Description": "DESC A", "Quantity": 6, "TotalPrice": 15.30},
                    {"StockCode": "71053", "Description": "DESC B", "Quantity": 2, "TotalPrice": 6.78},
                ],
            },
            "536366": {
                "InvoiceNo": "536366",
                "Items": [
                    {"StockCode": "85123A", "Description": "DESC A", "Quantity": 4, "TotalPrice": 10.20},
                    {"StockCode": "85123A", "Description": "DESC ALT", "Quantity": 1, "TotalPrice": 2.55},
                ],
            },
        }
        bst = ProductBST.from_invoices(invoices)
        self.assertEqual(len(bst), 2)
        self.assertTrue(bst.is_balanced())

        node = bst.search("85123A")
        self.assertEqual(node.primary_description, "DESC A")
        self.assertEqual(node.descriptions, {"DESC A", "DESC ALT"})
        self.assertEqual(node.invoice_count, 2)
        self.assertEqual(node.total_qty, 11)
        self.assertAlmostEqual(node.total_omzet, 28.05, places=2)

    def test_skewed_insert_no_recursion_error(self):
        # 1500 data terurut berurutan melebihi batas rekursi default Python (1000)
        bst = ProductBST()
        for i in range(1500):
            bst.insert(f"{i:04d}", f"ITEM {i}")

        self.assertEqual(len(bst), 1500)
        self.assertEqual(bst.height(), 1500)
        self.assertFalse(bst.is_balanced())
        self.assertEqual(len(bst.inorder()), 1500)
        self.assertEqual(bst.search("1499").stock_code, "1499")

if __name__ == "__main__":
    unittest.main()
