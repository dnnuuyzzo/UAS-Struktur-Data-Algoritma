"""Benchmark performa Binary Search vs Linear Search pada daftar faktur terurut."""

import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from custom_ds.searching import (
    binary_search,
    binary_search_with_steps,
    linear_search,
    linear_search_with_steps,
)
from custom_ds.sorting import merge_sort
from data_loader import DataLoader


def measure_avg_ms(func, data, target, key, repeats=500):
    """Mengukur rata-rata waktu eksekusi pencarian dalam milidetik."""
    start = time.perf_counter()
    for _ in range(repeats):
        func(data, target, key=key)
    return ((time.perf_counter() - start) * 1000) / repeats


def run_benchmark(csv_path=ROOT_DIR / "online_retail.csv", repeats=500, sample_size=200, seed=42):
    """Menjalankan pengujian skenario dan rata-rata sampel acak."""
    print("Memuat dataset transaksi...")
    loader = DataLoader(csv_path)

    sorted_keys = merge_sort(list(loader.invoices.keys()))
    sorted_invoices = [loader.invoices[k] for k in sorted_keys]
    n = len(sorted_invoices)
    key_fn = lambda x: x["InvoiceNo"]
    max_theory_steps = math.floor(math.log2(n)) + 1 if n > 0 else 0

    print(f"Total faktur unik terurut : {n:,}")
    print(f"Batas atas teori O(log2 n): {max_theory_steps} langkah")
    print(f"Pengulangan per skenario  : {repeats}x\n")

    mid_idx = (n - 1) // 2
    scenarios = [
        ("Elemen Pertama (Best Linear)", sorted_invoices[0]["InvoiceNo"]),
        ("Elemen Tengah (Best Binary)", sorted_invoices[mid_idx]["InvoiceNo"]),
        ("Kuartil 25%", sorted_invoices[n // 4]["InvoiceNo"]),
        ("Kuartil 75%", sorted_invoices[(3 * n) // 4]["InvoiceNo"]),
        ("Elemen Terakhir (Worst Linear)", sorted_invoices[-1]["InvoiceNo"]),
        ("Tidak Ditemukan (Worst Both)", "999999"),
    ]

    header = (
        f"{'Skenario':<32} | {'Target':<8} | "
        f"{'BS (ms)':>9} | {'LS (ms)':>9} | {'Speedup':>8} | "
        f"{'BS Steps':>8} | {'LS Steps':>8}"
    )
    print(header)
    print("-" * len(header))

    for label, target in scenarios:
        bs_idx, bs_steps = binary_search_with_steps(sorted_invoices, target, key=key_fn)
        ls_idx, ls_steps = linear_search_with_steps(sorted_invoices, target, key=key_fn)
        assert bs_idx == ls_idx, f"Ketidaksesuaian hasil untuk target {target}"

        bs_ms = measure_avg_ms(binary_search, sorted_invoices, target, key_fn, repeats=repeats)
        ls_ms = measure_avg_ms(linear_search, sorted_invoices, target, key_fn, repeats=repeats)
        speedup = ls_ms / bs_ms if bs_ms > 0 else float("inf")

        print(
            f"{label:<32} | {target:<8} | "
            f"{bs_ms:>9.5f} | {ls_ms:>9.5f} | {speedup:>7.1f}x | "
            f"{bs_steps:>8} | {ls_steps:>8,}"
        )

    rng = random.Random(seed)
    sample_targets = [inv["InvoiceNo"] for inv in rng.sample(sorted_invoices, sample_size)]
    bs_times, ls_times, bs_steps_list, ls_steps_list = [], [], [], []

    for target in sample_targets:
        bs_idx, bs_steps = binary_search_with_steps(sorted_invoices, target, key=key_fn)
        ls_idx, ls_steps = linear_search_with_steps(sorted_invoices, target, key=key_fn)
        assert bs_idx == ls_idx

        bs_steps_list.append(bs_steps)
        ls_steps_list.append(ls_steps)
        bs_times.append(measure_avg_ms(binary_search, sorted_invoices, target, key_fn, repeats=50))
        ls_times.append(measure_avg_ms(linear_search, sorted_invoices, target, key_fn, repeats=50))

    avg_bs_ms = statistics.mean(bs_times)
    avg_ls_ms = statistics.mean(ls_times)
    avg_speedup = avg_ls_ms / avg_bs_ms if avg_bs_ms > 0 else float("inf")

    print("\n=== Ringkasan Kasus Rata-Rata ===")
    print(f"Jumlah sampel acak        : {sample_size} faktur (seed={seed})")
    print(
        f"Binary Search rata-rata   : {avg_bs_ms:.5f} ms | {statistics.mean(bs_steps_list):.2f} langkah "
        f"(min={min(bs_steps_list)}, max={max(bs_steps_list)})"
    )
    print(
        f"Linear Search rata-rata   : {avg_ls_ms:.5f} ms | {statistics.mean(ls_steps_list):,.2f} langkah "
        f"(min={min(ls_steps_list):,}, max={max(ls_steps_list):,})"
    )
    print(f"Rata-rata speedup         : {avg_speedup:.1f}x lebih cepat")


if __name__ == "__main__":
    run_benchmark()
