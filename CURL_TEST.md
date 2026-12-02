# Pengujian Tile Vector (`.pbf`) Menggunakan cURL

Dokumen ini berisi panduan pengujian akses HTTP langsung terhadap endpoint tile `tiles/{z}/{x}/{y}.pbf` menggunakan `curl` untuk memverifikasi bahwa setiap tile tersedia, dapat diakses melalui URL, dan mengembalikan status HTTP yang benar.

> **Catatan**: Ganti `BASE_URL` sesuai lingkungan pengujian Anda:
> - **Lokal**: `http://localhost:8000` (saat menjalankan `python -m http.server 8000`)
> - **GitHub Pages**: `https://<USERNAME>.github.io/<REPO>`

---

## 1. Daftar Kombinasi Koordinat XYZ untuk Pengujian

Berikut adalah kombinasi koordinat `Z / X / Y` yang valid untuk wilayah **Kota Bandung**:

| Zoom (`Z`) | `X` | `Y` | Cakupan Area Perkiraan | Ukuran File |
| :---: | :---: | :---: | :--- | :---: |
| `11` | `1636` | `1063` | Sebagian besar Kota Bandung | 197.327 bytes |
| `12` | `3272` | `2126` | Bandung Tengah & Utara | 116.224 bytes |
| `13` | `6544` | `4253` | Pusat Kota Bandung | 77.771 bytes |
| `14` | `13089` | `8506` | Gedung Sate / Dago | 30.839 bytes |
| `14` | `13089` | `8507` | Alun-Alun / Asia Afrika | 27.633 bytes |

---

## 2. Perintah Pengujian Header (`curl -I`)

Gunakan flag `-I` (HTTP `HEAD`) untuk memeriksa status kode dan metadata tanpa mengunduh seluruh isi biner `.pbf`.

### A. Pengujian di Server Lokal (`http://localhost:8000`)

```bash
# Zoom 11
curl -I http://localhost:8000/tiles/11/1636/1063.pbf

# Zoom 12
curl -I http://localhost:8000/tiles/12/3272/2126.pbf

# Zoom 13 (Pusat Kota Bandung)
curl -I http://localhost:8000/tiles/13/6544/4253.pbf

# Zoom 14 (Gedung Sate / Dago)
curl -I http://localhost:8000/tiles/14/13089/8506.pbf

# Zoom 14 (Alun-Alun Bandung)
curl -I http://localhost:8000/tiles/14/13089/8507.pbf
```

### B. Pengujian di GitHub Pages (Setelah Deployment)

```bash
curl -I https://<USERNAME>.github.io/<REPO>/tiles/11/1636/1063.pbf
curl -I https://<USERNAME>.github.io/<REPO>/tiles/12/3272/2126.pbf
curl -I https://<USERNAME>.github.io/<REPO>/tiles/13/6544/4253.pbf
curl -I https://<USERNAME>.github.io/<REPO>/tiles/14/13089/8506.pbf
curl -I https://<USERNAME>.github.io/<REPO>/tiles/14/13089/8507.pbf
```

---

## 3. Pengujian Negatif (Tile di Luar Cakupan Bandung)

Untuk memastikan server merespons dengan benar jika koordinat berada di luar area yang disediakan:

```bash
curl -I http://localhost:8000/tiles/14/0/0.pbf
```

---

## 4. Penjelasan Hasil HTTP Status yang Diharapkan

1. **Tile Valid Tersedia → `HTTP/1.0 200 OK` (atau `HTTP/2 200` di GitHub Pages)**
   - Menandakan file `.pbf` pada koordinat `{z}/{x}/{y}` ditemukan dan siap dikirim ke klien.
   - `Content-Length`: Harus bernilai **> 0** dan sesuai dengan ukuran file `.pbf` (misalnya `77771` untuk `13/6544/4253.pbf`).
   - `Content-Type`: Umumnya `application/octet-stream` atau `application/x-protobuf` pada server statis / GitHub Pages.
   - Tidak ada header `Content-Encoding: gzip` karena `.pbf` disimpan dalam format MVT *uncompressed* agar kompatibel penuh dengan GitHub Pages.

2. **Tile di Luar Area → `404 Not Found`**
   - Menandakan koordinat XYZ tersebut memang tidak termasuk dalam *bounding box* Kota Bandung yang di-generate. Pada browser, MapLibre GL JS menangani `404` pada tile luar batas secara aman tanpa menghentikan render peta.
