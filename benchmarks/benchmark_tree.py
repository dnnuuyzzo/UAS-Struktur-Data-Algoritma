"""Benchmark performa Balanced ProductBST vs Linear Search pada daftar produk unik."""

import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from custom_ds.tree import ProductBST
from data_loader import DataLoader


def linear_search_product_with_steps(data, target_code):
    """Mencari StockCode secara linear sekaligus menghitung jumlah langkah."""
    for i, item in enumerate(data):
        if item["StockCode"] == target_code:
            return item, i + 1
    return None, len(data)


def measure_avg_ms(func, repeats=500):
    """Mengukur rata-rata waktu eksekusi fungsi dalam milidetik."""
    start = time.perf_counter()
    for _ in range(repeats):
        func()
    return ((time.perf_counter() - start) * 1000) / repeats


def run_benchmark(csv_path=ROOT_DIR / "online_retail.csv", repeats=500, sample_size=200, seed=42):
    """Menjalankan pengujian skenario dan rata-rata sampel acak."""
    print("Memuat dataset transaksi...")
    loader = DataLoader(csv_path)

    bst = ProductBST.from_invoices(loader.invoices)
    products_list = [node.to_dict() for node in bst.inorder()]

    n = len(products_list)
    height = bst.height()
    balanced = bst.is_balanced()
    max_theory_steps = math.floor(math.log2(n)) + 1 if n > 0 else 0

    print(f"Total produk unik         : {n:,}")
    print(f"Tinggi Balanced BST       : {height} (Balanced: {balanced})")
    print(f"Batas atas teori O(log2 n): {max_theory_steps} langkah")
    print(f"Pengulangan per skenario  : {repeats}x\n")

    root_code = bst.root.stock_code if bst.root else ""
    scenarios = [
        ("Elemen Pertama (Best Linear)", products_list[0]["StockCode"]),
        ("Akar BST (Best BST)", root_code),
        ("Kuartil 25%", products_list[n // 4]["StockCode"]),
        ("Kuartil 75%", products_list[(3 * n) // 4]["StockCode"]),
        ("Elemen Terakhir (Worst Linear)", products_list[-1]["StockCode"]),
        ("Tidak Ditemukan (Worst Both)", "999999"),
    ]

    header = (
        f"{'Skenario':<32} | {'Target':<8} | "
        f"{'BST (ms)':>9} | {'LS (ms)':>9} | {'Speedup':>8} | "
        f"{'BST Stp':>7} | {'LS Stp':>7}"
    )
    print(header)
    print("-" * len(header))

    for label, target in scenarios:
        bst_node, bst_steps = bst.search_with_steps(target)
        ls_item, ls_steps = linear_search_product_with_steps(products_list, target)
        assert (bst_node is not None) == (ls_item is not None), (
            f"Ketidaksesuaian hasil untuk target {target}"
        )

        bst_ms = measure_avg_ms(lambda t=target: bst.search(t), repeats=repeats)
        ls_ms = measure_avg_ms(
            lambda t=target: linear_search_product_with_steps(products_list, t),
            repeats=repeats,
        )
        speedup = ls_ms / bst_ms if bst_ms > 0 else float("inf")

        print(
            f"{label:<32} | {target:<8} | "
            f"{bst_ms:>9.5f} | {ls_ms:>9.5f} | {speedup:>7.1f}x | "
            f"{bst_steps:>7} | {ls_steps:>7,}"
        )

    rng = random.Random(seed)
    sample_targets = [item["StockCode"] for item in rng.sample(products_list, sample_size)]
    bst_times, ls_times, bst_steps_list, ls_steps_list = [], [], [], []

    for target in sample_targets:
        bst_node, bst_steps = bst.search_with_steps(target)
        ls_item, ls_steps = linear_search_product_with_steps(products_list, target)
        assert (bst_node is not None) == (ls_item is not None)

        bst_steps_list.append(bst_steps)
        ls_steps_list.append(ls_steps)
        bst_times.append(measure_avg_ms(lambda t=target: bst.search(t), repeats=50))
        ls_times.append(
            measure_avg_ms(
                lambda t=target: linear_search_product_with_steps(products_list, t),
                repeats=50,
            )
        )

    avg_bst_ms = statistics.mean(bst_times)
    avg_ls_ms = statistics.mean(ls_times)
    avg_speedup = avg_ls_ms / avg_bst_ms if avg_bst_ms > 0 else float("inf")

    print("\n=== Ringkasan Kasus Rata-Rata ===")
    print(f"Jumlah sampel acak        : {sample_size} produk (seed={seed})")
    print(
        f"Balanced BST rata-rata    : {avg_bst_ms:.5f} ms | "
        f"{statistics.mean(bst_steps_list):.2f} langkah "
        f"(min={min(bst_steps_list)}, max={max(bst_steps_list)})"
    )
    print(
        f"Linear Search rata-rata   : {avg_ls_ms:.5f} ms | "
        f"{statistics.mean(ls_steps_list):,.2f} langkah "
        f"(min={min(ls_steps_list):,}, max={max(ls_steps_list):,})"
    )
    print(f"Rata-rata speedup         : {avg_speedup:.1f}x lebih cepat")


if __name__ == "__main__":
    run_benchmark()
