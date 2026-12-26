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

if __name__ == "__main__":
    unittest.main()
