# Tools Data Scraping Mobile API Preloved — Kelompok 8

Aplikasi pengumpulan, penyimpanan, dan pemantauan data produk *e-commerce* barang bekas (`preloved.co.id`) berbasis Python dan Streamlit. Sistem ini menarik data langsung melalui Mobile API endpoint (`/web-api/product`), menyimpannya ke dalam database lokal SQLite tanpa duplikasi, serta dilengkapi sistem autentikasi pengguna (registrasi & login) dan dashboard analitik interaktif.

---

## 1. Struktur Direktori Proyek

```text
kelompok8_preloved/
├── TOOLS_SCRAPING_KELOMPOK8/
│   ├── dashboard/
│   │   ├── app.py              # Aplikasi utama dashboard & antarmuka pengguna (Streamlit)
│   │   ├── auth_manager.py     # Manajemen registrasi & autentikasi akun (SQLite + SHA-256)
│   │   └── bg.jpg              # (Opsional) Gambar latar belakang dashboard
│   ├── data/
│   │   ├── preloved_data.db    # Database SQLite hasil scraping produk
│   │   └── users_auth.db       # Database SQLite akun pengguna
│   ├── database/
│   │   └── db_manager.py       # Modul operasi CRUD database produk
│   ├── scraper/
│   │   ├── api_client.py       # Klien HTTP pengambil data dari Mobile API Preloved
│   │   └── parser.py           # Pembersihan & transformasi respons JSON ke DataFrame
│   └── README.md
└── requirements.txt            # Daftar pustaka Python yang dibutuhkan
```
## 2. Prasyarat Sistem
- Python 3.9 atau versi lebih baru

- pip (Python Package Manager)

- Koneksi internet (untuk mengakses endpoint Mobile API preloved.co.id)

## 3. Cara Instalasi & Menjalankan Kode
### Langkah 1: Clone Repositori dari GitHub
Buka terminal (Command Prompt / PowerShell / Terminal VS Code), lalu jalankan perintah berikut:

```text
git clone https://github.com/pinpinaaa923-creator/kelompok8_preloved
cd kelompok8_preloved
```
### Langkah 2: Instal Pustaka yang Dibutuhkan
Pastikan posisi terminal berada di folder utama yang memiliki file requirements.txt, kemudian instal seluruh dependensi:

```text
pip install -r requirements.txt
```
Jika perintah pip tidak dikenali, gunakan alternatif :
```
python -m pip install -r requirements.txt
```
### Langkah 3: Masuk ke Folder Aplikasi & Jalankan Dashboard
Pindah ke dalam subdirektori TOOLS_SCRAPING_KELOMPOK8 agar jalur penyimpanan database terbaca dengan benar, lalu jalankan server Streamlit:

```text
cd TOOLS_SCRAPING_KELOMPOK8
streamlit run dashboard/app.py
```
Setelah perintah dijalankan, terminal akan menampilkan alamat lokal berikut dan tab browser akan terbuka secara otomatis:

```text
Local URL: http://localhost:8501
```
## 5. Panduan Penggunaan Dashboard
### 1. Login atau Registrasi Akun

- Masuk menggunakan akun default:

    - Username: admin

    - Password: kelompok8

- Pengguna baru juga dapat mendaftarkan akun mandiri melalui tab Daftar Akun Baru pada halaman awal.

### 2. Menarik Data Produk (Scraping)

- Pada panel Pengaturan Scraper di sidebar sebelah kiri, masukkan Kata kunci produk (contoh: jersey, celana, sepatu).

- Atur Item per halaman (10–40) dan Jumlah halaman (1–5).

- Centang opsi Ambil deskripsi lengkap jika membutuhkan detail deskripsi setiap item.

- Klik tombol Ambil Data dan tunggu hingga notifikasi penyimpanan berhasil muncul.

### 3. Filter, Visualisasi, dan Export Data

- Gunakan filter Kata kunci scraping, Kondisi barang, atau Cari nama produk di bagian atas dashboard untuk menyaring data tersimpan.

- Telusuri hasil pada tiga tab utama:

    - Ringkasan Grafik: Menampilkan proporsi kondisi barang, histogram sebaran harga, dan kategori terbanyak.

    - Katalog Produk: Menampilkan kartu visual produk lengkap dengan foto, ukuran, harga, dan tautan langsung ke halaman Preloved.

    - Data Tabel: Menampilkan seluruh atribut data secara tabular beserta tombol Unduh CSV.
