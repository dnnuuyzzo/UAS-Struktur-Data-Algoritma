import unittest
from custom_ds.sorting import merge_sort
from custom_ds.searching import binary_search, linear_search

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

    def test_linear_search(self):
        # Pengujian linear_search
        data = [40, 10, 50, 30, 20]
        self.assertEqual(linear_search(data, 40), 0)    # Elemen pertama
        self.assertEqual(linear_search(data, 20), 4)    # Elemen terakhir
        self.assertEqual(linear_search(data, 50), 2)    # Elemen tengah
        self.assertEqual(linear_search(data, 99), -1)   # Tidak ada
        self.assertEqual(linear_search([], 10), -1)     # Data kosong
        self.assertEqual(linear_search([42], 42), 0)    # Satu elemen

if __name__ == "__main__":
    unittest.main()
