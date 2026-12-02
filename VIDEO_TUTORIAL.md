# Panduan & Naskah Video Tutorial: Vector Map Tile (Kota Bandung)

Dokumen ini disusun sebagai panduan terstruktur untuk pembuatan video demo/presentasi proyek **Vector Map Tile (VMT) Kota Bandung**.

---

## 1. Penjelasan Vector Map Tile
- **Definisi**: Vector Map Tile (MVT) adalah teknik penyajian peta digital dengan membagi data geospasial (titik, garis, poligon, dan atributnya) menjadi potongan-potongan kecil berformat biner **Protocol Buffer (`.pbf`)**.
- **Keunggulan dibanding Raster Tile (`.png`/`.jpg`)**:
  - Ukuran file lebih ringan.
  - Tetap tajam di semua tingkat zoom karena di-render langsung oleh GPU browser (WebGL via **MapLibre GL JS**).
  - Gaya peta (*styling*) dapat diubah secara dinamis di sisi klien (misalnya tema Terang/Gelap, menyalakan/mematikan layer) tanpa mengunduh ulang tile.
  - Setiap objek peta membawa atribut data (nama jalan, kelas jalan, jenis lokasi) yang dapat diklik.

---

## 2. Penjelasan Koordinat X, Y, Z
- Sistem alamat tile menggunakan pola standar **`tiles/{z}/{x}/{y}.pbf`**:
  - **`Z` (Zoom)**: Tingkat pembesaran peta (pada proyek ini: **Z11 – Z14**). Semakin besar `Z`, semakin detail petanya ($2^Z \times 2^Z$ grid).
  - **`X` (Horizontal)**: Posisi kolom tile dari barat ke timur.
  - **`Y` (Vertical)**: Posisi baris tile dari utara ke selatan.
- **Demo di Layar**: Aktifkan opsi *"Tampilkan Batas Grid Tile (XYZ)"* di aplikasi web, lalu geser/zoom peta untuk menunjukkan angka `Z`, `X`, dan `Y` berubah secara *real-time* di panel kiri.

---

## 3. Proses Pembuatan Tile
1. **Sumber Data Legal**: Data diambil dari **OpenStreetMap (OSM)** melalui **Overpass API** (lisensi **ODbL 1.0**) untuk *bounding box* Kota Bandung (`107.5450, -6.9700, 107.7350, -6.8400`).
2. **Pemrosesan Python (`scripts/generate_tiles.py`)**:
   - Mengambil fitur jalan (`roads`), sungai (`waterway`), perairan (`water`), taman/ruang hijau (`landuse`), rel kereta (`railway`), dan titik lokasi (`places`).
   - Memotong (*clipping*) geometri ke masing-masing grid tile `Z=11..14` menggunakan `mercantile` dan `shapely`.
   - Meng-encode setiap tile menjadi file `.pbf` (*uncompressed* MVT) menggunakan pustaka `mapbox-vector-tile` agar kompatibel dengan hosting statis GitHub Pages.
   - Total dihasilkan **83 file `.pbf`** dengan ukuran total sekitar **1,23 MB**.

---

## 4. Struktur Folder Proyek
Jelaskan fungsi masing-masing direktori/file:
- `index.html` — Antarmuka utama viewer peta berbasis MapLibre GL JS.
- `assets/css/style.css` & `assets/js/app.js` — Styling UI, konfigurasi style vector tile (Light/Dark), kalkulasi XYZ, dan inspeksi atribut fitur.
- `tiles/{z}/{x}/{y}.pbf` — Kumpulan tile vektor Kota Bandung + `tiles/metadata.json`.
- `scripts/generate_tiles.py` & `scripts/requirements.txt` — Skrip Python untuk membuat ulang tile dari OpenStreetMap.
- `README.md`, `CURL_TEST.md`, `VIDEO_TUTORIAL.md` — Dokumentasi lengkap proyek.

---

## 5. Cara Menjalankan Website
1. Buka terminal di folder proyek.
2. Jalankan server HTTP lokal:
   ```bash
   python -m http.server 8000
   ```
3. Buka browser ke `http://localhost:8000/`.
4. Tunjukkan fitur interaktif:
   - Zoom in/out pada pusat Kota Bandung (Alun-Alun, Gedung Sate, Stasiun Bandung, ITB/Dago).
   - Klik salah satu jalan atau lokasi untuk menampilkan popup atribut vektor.
   - Ubah tema **Terang ↔ Gelap** dan matikan/nyalakan layer **Jalan / Taman / Sungai** untuk membuktikan bahwa tile yang digunakan adalah **Vector Tile**.

---

## 6. Cara Deployment GitHub Pages
1. Push seluruh kode dan folder `tiles/` ke repository GitHub (branch `main`).
2. Buka **Settings → Pages** di repository GitHub.
3. Pilih **Source: Deploy from a branch**, lalu pilih branch `main` dan folder `/ (root)`, kemudian klik **Save**.
4. Buka URL GitHub Pages (`https://<USERNAME>.github.io/<REPO>/`) dan tunjukkan peta berjalan lancar menggunakan *relative path* `tiles/{z}/{x}/{y}.pbf`.

---

## 7. Pengujian CURL
Buka terminal dan jalankan perintah `curl -I` untuk menguji akses langsung ke beberapa kombinasi XYZ:
```bash
curl -I http://localhost:8000/tiles/11/1636/1063.pbf
curl -I http://localhost:8000/tiles/13/6544/4253.pbf
curl -I http://localhost:8000/tiles/14/13089/8507.pbf
```
Tunjukkan bahwa server mengembalikan status **`200 OK`** dengan `Content-Length > 0`, serta uji koordinat di luar Bandung (`tiles/14/0/0.pbf`) yang mengembalikan **`404 Not Found`**.

---

## 8. Kesimpulan
- Proyek **Vector Map Tile Kota Bandung** berhasil dibangun menggunakan data legal OpenStreetMap, format MVT `.pbf` murni, sistem koordinat XYZ (`Z=11..14`), dan visualisasi interaktif berbasis MapLibre GL JS.
- Proyek telah siap diunggah ke GitHub dan dipublikasikan secara gratis melalui **GitHub Pages** tanpa memerlukan server backend khusus.
