"""Benchmark performa Merge Sort pada data agregasi dan pengujian skala ukuran."""

import random
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from custom_ds.sorting import merge_sort
from data_loader import DataLoader, aggregate_countries, aggregate_products


def insertion_sort(data, key=lambda x: x, reverse=False):
    """Algoritma pembanding O(n^2) untuk mengukur efisiensi Merge Sort."""
    arr = list(data)
    for i in range(1, len(arr)):
        cur = arr[i]
        cur_val = key(cur)
        j = i - 1
        while j >= 0 and (key(arr[j]) < cur_val if reverse else key(arr[j]) > cur_val):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = cur
    return arr


def measure_avg_ms(func, data, key, reverse=False, repeats=20):
    """Mengukur rata-rata waktu eksekusi pengurutan dalam milidetik."""
    start = time.perf_counter()
    for _ in range(repeats):
        func(data, key=key, reverse=reverse)
    return ((time.perf_counter() - start) * 1000) / repeats


def run_benchmark(csv_path=ROOT_DIR / "online_retail.csv", repeats=20):
    """Menjalankan benchmark Merge Sort pada data nyata dan uji skala acak."""
    print("Memuat dataset transaksi...")
    loader = DataLoader(csv_path)
    products = aggregate_products(loader.invoices)
    countries = aggregate_countries(loader.invoices, loader.total_omzet)
    invoice_keys = list(loader.invoices.keys())

    datasets = [
        ("Negara (Omzet)", countries, lambda x: x["TotalOmzet"], True),
        ("Produk (Omzet)", products, lambda x: x["TotalOmzet"], True),
        ("Produk (Kuantitas)", products, lambda x: x["TotalQty"], True),
        ("Produk (Faktur)", products, lambda x: x["JumlahFaktur"], True),
        ("Nomor Faktur (Menaik)", invoice_keys, lambda x: x, False),
    ]

    print(f"\n{'Dataset':<26} | {'Ukuran (n)':>10} | {'Merge Sort (ms)':>15}")
    print("-" * 59)
    for label, items, key_fn, rev in datasets:
        sorted_custom = merge_sort(items, key=key_fn, reverse=rev)
        expected = sorted(items, key=key_fn, reverse=rev)
        assert [key_fn(x) for x in sorted_custom] == [key_fn(x) for x in expected]

        ms = measure_avg_ms(merge_sort, items, key_fn, reverse=rev, repeats=repeats)
        print(f"{label:<26} | {len(items):>10,} | {ms:>15.4f}")

    # Perbandingan skala: Merge Sort O(n log n) vs Insertion Sort O(n^2)
    rng = random.Random(42)
    sizes = [250, 500, 1000, 2000, 4000]
    print(f"\n{'Ukuran (n)':>10} | {'Merge Sort (ms)':>15} | {'Insertion Sort (ms)':>19} | {'Speedup':>8}")
    print("-" * 62)
    for n in sizes:
        sample = [rng.randint(1, 100000) for _ in range(n)]
        key_fn = lambda x: x
        ms_merge = measure_avg_ms(merge_sort, sample, key_fn, repeats=5)
        ms_ins = measure_avg_ms(insertion_sort, sample, key_fn, repeats=5)
        speedup = ms_ins / ms_merge if ms_merge > 0 else float("inf")
        print(f"{n:>10,} | {ms_merge:>15.4f} | {ms_ins:>19.4f} | {speedup:>7.1f}x")


if __name__ == "__main__":
    run_benchmark()
    print()
