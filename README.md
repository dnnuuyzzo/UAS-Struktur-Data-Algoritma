# Sistem Analisis Transaksi dan Pengindeksan Produk Online Retail

Proyek UAS Struktur Data dan Algoritma - Teknik Informatika.

## Daftar Isi
1. [Struktur Folder](#struktur-folder)
2. [Cara Instalasi dan Menjalankan](#cara-instalasi-dan-menjalankan)
3. [Daftar Fitur yang Sudah dan Belum Jadi](#daftar-fitur-yang-sudah-dan-belum-jadi)
4. [Panduan Mengerjakan TODO](#panduan-mengerjakan-todo)

---

## Struktur Folder
```text
UAS-Struktur-Data-Algoritma/
│
├── app.py                      # Aplikasi utama Flask
├── data_loader.py              # Pemuat dan pembersih data CSV (sekali saat startup)
├── online_retail.csv           # Berkas data transaksi
├── dataset.xlsx                # Sumber data asli
├── requirements.txt            # Daftar pustaka Python
├── README.md                   # Dokumentasi proyek
│
├── custom_ds/                  # Struktur data kustom (tanpa pandas/Flask)
│   ├── __init__.py
│   ├── sorting.py              # Merge Sort
│   ├── searching.py            # Binary Search & Linear Search
│   └── tree.py                 # ProductBST (TODO)
│
├── tests/
│   └── test_ds.py              # Pengujian unit untuk sorting dan searching
│
├── templates/                  # Template HTML Flask
│   ├── base.html               # Layout utama & navigasi
│   ├── index.html              # Halaman Beranda (Statistik Bisnis)
│   ├── faktur.html             # Halaman Pencarian Faktur
│   ├── produk.html             # Halaman Pencarian Produk (TODO)
│   └── peringkat.html          # Halaman Peringkat Produk & Negara (TODO)
│
└── static/
    └── style.css               # Desain antarmuka responsif
```

---

## Cara Instalasi dan Menjalankan

1. Pastikan Python 3.10+ telah terinstal.
2. Pasang pustaka yang diperlukan:
   ```bash
   pip install -r requirements.txt
   ```
3. Pastikan `online_retail.csv` berada di dalam folder utama proyek.
4. Jalankan pengujian unit (unit tests):
   ```bash
   python -m unittest tests/test_ds.py
   ```
5. Jalankan aplikasi Flask:
   ```bash
   python app.py
   ```
6. Buka browser di alamat: `http://127.0.0.1:5000`

---

## Daftar yang Sudah dan Belum Jadi

### Sudah Jadi:
1. **`data_loader.py`**: Memuat, membersihkan, dan mengelompokkan baris per nomor faktur menggunakan dictionary saat server pertama kali menyala.
2. **`custom_ds/sorting.py`**: Algoritma rekursif `merge_sort` tanpa fungsi bawaan Python/pandas.
3. **`custom_ds/searching.py`**: Algoritma `binary_search` dan `linear_search`.
4. **Halaman Beranda**: Menampilkan total omzet (£8,911,407.90), jumlah faktur (18,532), produk unik (3,665), pelanggan (4,338), dan negara (37).
5. **Halaman Cari Faktur**: Input nomor faktur, pencarian efisien dengan `binary_search`, pengukuran waktu eksekusi dalam milidetik, serta perbandingan dengan `linear_search`.
6. **Layout & Navigasi**: Desain antarmuka HTML/CSS rapi, modern, dan responsif.
7. **Unit Testing (`tests/test_ds.py`)**: Pengujian pengurutan dan pencarian (data kosong, satu elemen, elemen pertama, terakhir, tengah, dan tidak ada).

### Belum Dikerjakan (Berisi TODO):
1. **`custom_ds/tree.py`**: Kelas `ProductBST` dengan metode `insert`, `search`, dan `inorder`. Kunci berupa `StockCode`. Pohon harus seimbang (balanced BST).
2. **Halaman Cari Produk (`templates/produk.html` & `app.py`)**: Integrasi `ProductBST` untuk pencarian informasi produk.
3. **Halaman Peringkat (`templates/peringkat.html` & `app.py`)**: Perangkingan top produk dan negara menggunakan `merge_sort`.
4. **Analisis Perbandingan Waktu**: Pengukuran mendalam antara Binary Search dan Linear Search.

---

## Panduan Mengerjakan TODO

### 1. `custom_ds/tree.py` (ProductBST)
- **`insert(stock_code, description)`**: Masukkan simpul berdasarkan perbandingan string `StockCode`. Jika sudah ada, tambahkan deskripsi ke dalam set `self.descriptions`.
- **`search(stock_code)`**: Cari secara rekursif atau iteratif berdasarkan `StockCode`. Kembalikan simpul atau `None`.
- **Balanced BST**: Untuk membuat pohon seimbang, ambil list `StockCode` yang sudah terurut, lalu bangun pohon secara rekursif dengan memilih elemen tengah (`mid`) sebagai akar (root) sub-pohon.

### 2. Halaman Cari Produk (`produk.html`)
- Hubungkan rute `/produk` di `app.py` untuk menerima input `StockCode` dan memanggil metode `search` pada `ProductBST`.

### 3. Halaman Peringkat (`peringkat.html`)
- Buat fungsi agregasi omzet dan kuantitas per produk serta per negara menggunakan dictionary standar.
- Urutkan hasil agregasi menggunakan `merge_sort` dengan parameter `reverse=True`.
