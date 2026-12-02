# Vector Map Tile (VMT) — Kota Bandung

Proyek sistem penyediaan peta berbasis **Vector Map Tile (`.pbf`)** menggunakan sistem koordinat **XYZ (`{z}/{x}/{y}`)** untuk wilayah **Kota Bandung, Jawa Barat, Indonesia**, yang di-render menggunakan **MapLibre GL JS** dan siap dipublikasikan secara statis melalui **GitHub Pages**.

---

## 1. Perbedaan Vector Tile (`.pbf`) vs Raster Tile (`.png`/`.jpg`)

Proyek ini **menggunakan Vector Tile (`.pbf`) secara murni** tanpa mencampur dengan Raster Tile:

| Aspek | Vector Tile (`.pbf` / MVT) | Raster Tile (`.png` / `.jpg`) |
| :--- | :--- | :--- |
| **Isi Data** | Data geometri biner (titik, garis, poligon) + atribut (nama jalan, jenis, dll.) | Gambar piksel yang sudah di-render di server |
| **Rendering** | Di sisi klien (browser / GPU via WebGL oleh MapLibre GL JS) | Hanya menampilkan gambar statis (Leaflet / browser) |
| **Kustomisasi Gaya** | Dinamis di browser (ubah tema Terang/Gelap, sembunyikan layer) tanpa unduh ulang tile | Harus generate ulang semua gambar di server |
| **Ketajaman** | Tajam di segala resolusi/DPI dan zoom | Bisa pecah/blur saat diperbesar |
| **Interaktivitas** | Setiap fitur bisa diklik untuk membaca atributnya langsung | Tidak membawa atribut vektor |

---

## 2. Sistem Koordinat XYZ (`{z}/{x}/{y}`)

Peta dibagi menjadi grid persegi berdasarkan skema **Slippy Map / XYZ**:
- **`Z` (Zoom)**: Tingkat pembesaran peta. Proyek ini menyediakan **Zoom 11, 12, 13, dan 14**. Pada zoom `z`, dunia dibagi menjadi $2^z \times 2^z$ tile.
- **`X` (Kolom / Horizontal)**: Indeks posisi dari barat ke timur ($0 \le X < 2^z$).
- **`Y` (Baris / Vertical)**: Indeks posisi dari utara ke selatan ($0 \le Y < 2^z$).

---

## 3. Sumber Data Legal & Lisensi

- **Sumber Data**: **OpenStreetMap (OSM)** diambil secara legal melalui **Overpass API** (`https://overpass-api.de/api/interpreter`).
- **Lisensi**: **Open Database License (ODbL 1.0)** — `© OpenStreetMap contributors`.
- **Wilayah (Bounding Box Kota Bandung)**:
  - Barat: `107.5450`, Selatan: `-6.9700`, Timur: `107.7350`, Utara: `-6.8400`
  - Pusat: `107.6191, -6.9175`
- **Layer di dalam setiap `.pbf`**:
  - `landuse` (taman, hutan kota, ruang terbuka hijau)
  - `water` (danau/kolam/waduk)
  - `waterway` (sungai, kanal, aliran air)
  - `railway` (jalur rel kereta api)
  - `roads` (jalan tol, arteri/trunk, primer, sekunder, tersier)
  - `places` (kecamatan, kelurahan, stasiun, kampus, objek wisata)

---

## 4. Struktur Proyek

```text
vector-map-tile/
├── index.html                 # Halaman utama viewer MapLibre GL JS
├── .nojekyll                   # Memastikan GitHub Pages tidak memfilter folder/file
├── .gitignore                 # Mengecualikan file cache mentah Overpass
├── assets/
│   ├── css/
│   │   └── style.css          # Tata letak responsif & tema UI
│   └── js/
│       └── app.js             # Konfigurasi MapLibre GL JS, style vektor, HUD XYZ
├── tiles/
│   ├── metadata.json          # Ringkasan bounds, zoom, dan statistik tile
│   └── {z}/{x}/{y}.pbf        # 83 file Mapbox Vector Tile (Zoom 11–14, total ~1.23 MB)
├── scripts/
│   ├── requirements.txt       # Dependensi Python pembuat tile
│   └── generate_tiles.py      # Skrip pengunduh OSM & generator .pbf
├── README.md                  # Dokumentasi utama proyek
├── CURL_TEST.md               # Panduan & hasil pengujian akses tile via cURL
└── VIDEO_TUTORIAL.md          # Naskah lengkap panduan video tutorial
```

---

## 5. Catatan Teknis Hosting Statis (GitHub Pages)

Pada umumnya, tool seperti `tippecanoe` menghasilkan `.pbf` terkompresi `gzip`. Namun, **GitHub Pages menyajikan file `.pbf` sebagai file biner statis tanpa header `Content-Encoding: gzip`**. Jika `.pbf` tetap terkompresi gzip tanpa header tersebut, browser/MapLibre GL JS akan gagal melakukan *decode* protobuf.

Oleh karena itu, `scripts/generate_tiles.py` menghasilkan tile **Mapbox Vector Tile (MVT) uncompressed `.pbf`** sehingga dapat langsung dibaca oleh MapLibre GL JS baik melalui server lokal maupun GitHub Pages.

---

## 6. Cara Menjalankan Secara Lokal

Karena browser memblokir `fetch()` pada protokol `file://`, jalankan server HTTP lokal dari root repository:

```bash
python -m http.server 8000
```

Kemudian buka browser ke:
`http://localhost:8000/`

---

## 7. Cara Membuat Ulang Tile (Opsional)

Seluruh tile `.pbf` sudah tersedia di folder `tiles/`. Jika ingin memperbarui data dari OpenStreetMap:

```bash
pip install -r scripts/requirements.txt
python scripts/generate_tiles.py
```

---

## 8. Cara Deployment ke GitHub Pages

1. Buat repository baru di GitHub (misalnya `vector-map-tile`).
2. Unggah seluruh isi proyek ini ke branch `main`:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Vector Map Tile Kota Bandung"
   git branch -M main
   git remote add origin https://github.com/<USERNAME>/<REPO>.git
   git push -u origin main
   ```
3. Buka repository di GitHub, masuk ke **Settings → Pages**.
4. Pada bagian **Build and deployment**:
   - **Source**: pilih `Deploy from a branch`
   - **Branch**: pilih `main` dan folder `/ (root)`, lalu klik **Save**.
5. Tunggu 1–2 menit hingga GitHub Pages selesai membangun situs, lalu akses URL:
   `https://<USERNAME>.github.io/<REPO>/`
