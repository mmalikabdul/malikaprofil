# MalikaProfil — Web Company Profile + Panel CMS

Produk **Web Company Profile** siap pakai milik MalikaTech (dibangun di atas `malika-starter` · Django 5.2 LTS). Situs publik dan panel admin CMS berada dalam satu aplikasi yang ringan, aman (CSP ketat tanpa skrip/gaya inline), multi-organisasi, dan mudah dikelola tanpa coding.

## Fitur Utama

- **Situs Publik (7 halaman):** Beranda, Tentang Kami, Layanan & Produk, Portofolio & Proyek, Berita & Pengumuman (dengan detail artikel), Hubungi Kami, serta `robots.txt` dan `sitemap.xml` otomatis.
- **Panel Admin CMS (`/panel/`):**
  - Edit profil situs & ganti tema warna (4 tema: Biru Korporat, Hijau Zamrud, Gelap Elegan, Hangat Terracotta)
  - Kelola Layanan, Portofolio, dan Berita (terbit/draf)
  - Kotak masuk pesan/penawaran dengan filter status (`Baru`, `Diproses`, `Selesai`), catatan tindak lanjut, dan ekspor Excel (`.xlsx`)
  - Statistik kunjungan 14 hari terakhir tanpa pelacak pihak ketiga
  - Proteksi spam form kontak (honeypot + rate limit 5 kirim/jam per IP)
  - Multi-peran (`Pemilik`, `Admin`, `Anggota`, `Pembaca`) & Log Audit lengkap

## Menjalankan Secara Lokal

```powershell
cd malikaprofil
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py seed_demo --sandi "DemoProfil2026!"
.venv\Scripts\python.exe manage.py seed_profil
.venv\Scripts\python.exe manage.py runserver
```

- **Situs publik:** http://127.0.0.1:8000/ (contoh perusahaan: *PT Malika Lintas Logistik*)
- **Panel admin CMS:** http://127.0.0.1:8000/panel/
  - Akun demo: `admin@demo.test` (atau `pemilik@demo.test`, `staf@demo.test`, `tamu@demo.test`)
  - Sandi demo: `DemoProfil2026!`

Untuk mereset data contoh perusahaan ke kondisi awal:

```powershell
.venv\Scripts\python.exe manage.py seed_profil --reset
```

## Menjalankan Pengujian

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
```
