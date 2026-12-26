# Panduan Lengkap: Implementasi Binary Search Tree (`ProductBST`)

Dokumen ini merangkum seluruh kode yang dibuat untuk bagian **Binary Tree** pada proyek UAS *Sistem Analisis Transaksi dan Pengindeksan Produk Online Retail*.

> **Ringkasan 1 kalimat:** `ProductBST` menyusun **3.665 produk unik** dari `online_retail.csv` ke dalam pohon biner **seimbang (balanced BST)** agar pencarian kode produk (`StockCode`) berjalan dalam **O(log n)** (maksimal **12 langkah**), bukan **O(n)** (hingga 3.665 langkah).

---

## 1. File yang Berubah

| File | Peran |
|---|---|
| `custom_ds/tree.py` | Library inti `ProductBSTNode` dan `ProductBST` (0 import bawaan Python). |
| `tests/test_ds.py` | Unit test (`TestProductBST`) untuk memastikan logika BST benar. |
| `app.py` | Membangun `product_bst` sekali saat startup dan menghubungkan route `/produk`. |
| `templates/produk.html` | Menampilkan detail produk, variasi deskripsi, dan perbandingan BST vs Linear Search. |
| `benchmark_tree.py` | Skrip benchmark performa & jumlah langkah Balanced `ProductBST` vs Linear Search. |

---

## 2. Penjelasan `custom_ds/tree.py`

**Tanpa library bawaan Python & tanpa library eksternal.** Satu-satunya import adalah:
```python
from .sorting import merge_sort
```
yang merupakan library buatan kelompok sendiri (`custom_ds/sorting.py`).

### A. Class `ProductBSTNode` (Simpul / 1 Produk)
Bayangkan setiap node sebagai **1 kartu produk**:
- `stock_code`: kode unik produk (kunci perbandingan BST).
- `descriptions`: `set` berisi seluruh variasi nama produk untuk `StockCode` yang sama (contoh: `85123A` punya 2 variasi).
- `primary_description`: deskripsi utama (paling sering muncul di transaksi).
- `total_qty`: total unit terjual.
- `total_omzet`: total pendapatan (`Quantity × UnitPrice`).
- `invoice_count`: jumlah faktur unik yang memuat produk ini.
- `left` & `right`: penunjuk ke cabang kiri (`<`) dan cabang kanan (`>`).

Method pendukung:
- `add_description(description)`: membersihkan spasi lalu menambah ke `descriptions` jika belum kosong.
- `to_dict()`: mengubah node menjadi `dict` (dengan `Descriptions` diurutkan memakai `merge_sort` kustom) agar mudah dikirim ke template HTML di `app.py`.

### B. Class `ProductBST` (Pohon Pengindeks Produk)
Menyimpan `self.root` (akar pohon) dan `self.size` (jumlah produk unik).

| Method | Cara Kerja | Kompleksitas |
|---|---|---|
| `insert(stock_code, description, qty, total_price, invoice_count)` | Berjalan **iteratif** dari `root`: jika `code < current.stock_code` belok kiri, jika `>` belok kanan. Jika sudah ada (`==`), deskripsi digabung & qty/omzet dijumlahkan. | Rata-rata O(log n), worst O(n) |
| `search_with_steps(stock_code)` | Mencari **iteratif** sambil menghitung `steps` (berapa simpul dibandingkan). Mengembalikan `(node, steps)`. | Balanced: **O(log n)** |
| `search(stock_code)` | Memanggil `search_with_steps` lalu mengembalikan `node` saja. | Balanced: **O(log n)** |
| `inorder()` | Traversal **Kiri → Akar → Kanan** memakai `stack` (iteratif). Hasilnya selalu **terurut menaik** berdasarkan `StockCode`. | O(n) |
| `height()` | BFS level-order memakai `list` + index pointer (`idx`), **tanpa `collections.deque`**. Tinggi 0 = kosong, 1 = hanya root. | O(n) |
| `is_balanced()` | Post-order iteratif: memeriksa `\|tinggi_kiri - tinggi_kanan\| <= 1` di setiap simpul. | O(n) |
| `build_balanced(products)` | Menggabungkan duplikat lewat `dict`, mengurutkan dengan **`merge_sort`**, lalu memanggil `_build_balanced_recursive()` untuk memilih **elemen tengah (`mid`)** sebagai akar setiap sub-pohon. | O(n log n) |
| `from_invoices(invoices)` | `@classmethod` opsional untuk mengagregasi langsung `loader.invoices` dengan `dict` murni, lalu membangun Balanced BST. | O(n log n) |

**Kenapa `insert`, `search`, `inorder`, `height`, dan `is_balanced` dibuat iteratif?**  
Python punya batas rekursi bawaan (~1.000). Jika data produk yang sudah terurut dimasukkan satu per satu ke BST biasa (skewed), versi rekursif akan kena `RecursionError`. Versi iteratif **aman** untuk data besar.

**Kenapa `_build_balanced_recursive` aman pakai rekursi?**  
Karena selalu membagi di tengah (`mid = (low + high) // 2`), kedalaman rekursinya hanya $\lfloor \log_2(3665) \rfloor + 1 = 12$ tingkat — jauh di bawah batas 1.000.

---

## 3. Penjelasan Integrasi di `app.py`

1. **Saat server startup (hanya 1 kali):**
   ```python
   product_bst = ProductBST().build_balanced(products_agg)
   product_bst_height = product_bst.height()
   product_bst_balanced = product_bst.is_balanced()
   ```
   Tujuannya agar server tidak membangun ulang pohon setiap kali user mencari produk.

2. **Di route `/produk` (`POST`):**
   - Ambil input `stock_code = request.form.get("stock_code", "").strip()`.
   - Ukur waktu & langkah pencarian dengan `product_bst.search_with_steps(stock_code)` memakai `time.perf_counter()`.
   - Ukur waktu & langkah **Linear Search** pada `products_agg` sebagai pembanding.
   - Hitung `speedup = search_time_linear / search_time_bst`.
   - Jika `node` ketemu, kirim `node.to_dict()` ke template; jika tidak, kirim pesan error.

---

## 4. Penjelasan `templates/produk.html`

- Jika `product_data` ada: menampilkan `StockCode`, `Description` (deskripsi utama), `JumlahFaktur`, `TotalQty`, `TotalOmzet`.
- Jika `DescriptionCount > 1`: menampilkan daftar `<ul>` seluruh variasi deskripsi (`product_data.Descriptions`).
- Jika pencarian sudah dijalankan: menampilkan 3 kartu perbandingan (`time-grid`):
  1. **Balanced BST — O(log n)** (waktu ms & jumlah langkah)
  2. **Linear Search — O(n)** (waktu ms & jumlah langkah)
  3. **Rasio Kecepatan** (`speedup`)

---

## 5. Penjelasan `tests/test_ds.py` (`TestProductBST`)

Berisi 7 pengujian otomatis:
1. `test_empty_tree`: cek BST kosong (`len=0`, `height=0`, `is_balanced=True`).
2. `test_insert_and_duplicate_descriptions`: cek insert normal, duplikat `StockCode` (variasi deskripsi & akumulasi), spasi ekstra, dan kode kosong diabaikan.
3. `test_inorder_sorted_order`: cek hasil `inorder()` terurut menaik.
4. `test_build_balanced_from_sorted_tuples`: 1.023 data terurut tetap `Balanced` dan langkah pencarian ≤ 10.
5. `test_build_balanced_from_dicts_and_duplicates`: input `dict` mirip `products_agg` dengan duplikat.
6. `test_from_invoices`: input identik dengan struktur `DataLoader.invoices`.
7. `test_skewed_insert_no_recursion_error`: insert 1.500 data berurutan tidak memicu `RecursionError`.

---

## 6. Penjelasan `benchmark_tree.py` & Hasil Uji Nyata

`benchmark_tree.py` mengadu performa **Balanced `ProductBST`** melawan **Linear Search** pada seluruh **3.665 produk unik** dari `online_retail.csv`.

### Cara Kerja Skrip
1. Memuat data bersih via `DataLoader("online_retail.csv")`.
2. Membangun `ProductBST.from_invoices(loader.invoices)` lalu mengambil daftar produk dari `inorder()` untuk dibandingkan dengan Linear Search.
3. Menjalankan `500` pengulangan per skenario (elemen pertama, akar BST, kuartil 25%, kuartil 75%, elemen terakhir, dan tidak ditemukan `"999999"`) memakai `time.perf_counter()`.
4. Menjalankan uji rata-rata pada **200 produk acak** (`seed=42`, 50 pengulangan per produk) agar hasil objektif dan dapat diulang (*reproducible*).
5. Memverifikasi setiap hasil pencarian dengan `assert` bahwa keberadaan produk dari BST selalu sama dengan Linear Search.

### Hasil Pengukuran Aktual
- **Total produk unik:** `3,665`
- **Tinggi Balanced BST:** `12` (`Balanced: True`)
- **Batas atas teori O(log₂ n):** `12` langkah

| Skenario | Target | BST (ms) | LS (ms) | Speedup | BST Stp | LS Stp |
|---|---:|---:|---:|---:|---:|---:|
| Elemen Pertama (Best Linear) | `10002` | 0.00284 | 0.00041 | 0.1× | 11 | 1 |
| Akar BST (Best BST) | `22991` | 0.00060 | 0.26105 | 436.0× | 1 | 1,833 |
| Kuartil 25% | `21985` | 0.00287 | 0.12688 | 44.2× | 11 | 917 |
| Kuartil 75% | `79321` | 0.00118 | 0.22763 | 192.6× | 2 | 2,749 |
| Elemen Terakhir (Worst Linear) | `POST` | 0.00152 | 0.22188 | 145.7× | 12 | 3,665 |
| Tidak Ditemukan (Worst Both) | `999999` | 0.00105 | 0.22993 | 219.1× | 12 | 3,665 |

### Ringkasan Kasus Rata-Rata (200 Sampel Acak, `seed=42`)
- **Balanced BST:** `0.00116 ms` | rata-rata `10.86` langkah (min = `5`, max = `12`)
- **Linear Search:** `0.10782 ms` | rata-rata `1,838.11` langkah (min = `14`, max = `3,655`)
- **Rata-rata speedup:** **`92.9×` lebih cepat**

### Kesimpulan untuk Laporan
- **Kenapa Linear Search menang di skenario Elemen Pertama (`10002`)?** Karena target kebetulan berada tepat di indeks `0` (1 langkah), sedangkan di BST kode `10002` berada di daun kiri terdalam (11 langkah).
- **Kenapa secara umum BST jauh lebih unggul?** Pada semua kasus lain dan rata-rata acak, jumlah langkah BST tidak pernah melewati **12** (batas teori O(log n)), sedangkan Linear Search rata-rata memeriksa separuh dataset (~1.838 langkah) dan melonjak hingga **3.665 langkah** saat data berada di akhir atau tidak ditemukan.

---

## 7. Pertanyaan yang Sering Ditanya Dosen (Contekan Presentasi)

1. **Kenapa memilih BST dibandingkan list biasa?**  
   List biasa butuh Linear Search O(n) (hingga 3.665 cek). Balanced BST memangkasnya menjadi O(log n) (maksimal 12 cek untuk 3.665 produk).
2. **Kenapa pohonnya harus dibuat *balanced*?**  
   Jika data dimasukkan dalam keadaan terurut ke BST biasa, pohon jadi miring (*skewed*) seperti linked list dan turun kembali ke O(n). Dengan memilih elemen tengah (`mid`) setelah diurutkan dengan `merge_sort`, tinggi pohon optimal (12).
3. **Apakah `custom_ds/tree.py` memakai fungsi bawaan Python / pandas?**  
   Tidak. Tidak ada `pandas`, `Flask`, `collections`, `.sort()`, maupun `sorted()`. Pengurutan menggunakan `merge_sort` dari `custom_ds/sorting.py`.
4. **Bagaimana jika 1 `StockCode` punya lebih dari 1 nama/deskripsi barang?**  
   Disimpan di atribut `descriptions` bertipe `set`, sehingga tidak ada duplikat deskripsi dan semua variasi tetap tercatat.
5. **Apakah `StockCode` dibandingkan sebagai angka atau string?**  
   Sebagai **string** (leksikografis), karena di dataset ada kode berhuruf seperti `85123A`, `84406B`, dan `POST`.
