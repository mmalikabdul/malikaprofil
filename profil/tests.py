from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from inti.models import Keanggotaan, LogAudit, Organisasi
from profil.models import Berita, Layanan, Pengiriman, PesanMasuk, Portofolio, ProfilPerusahaan, StatistikHarian

Pengguna = get_user_model()


class ProfilTestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.org_a = Organisasi.objects.create(nama="PT Samudra Logistik", slug="samudra-logistik")
        self.org_b = Organisasi.objects.create(nama="PT Bintang Cargo", slug="bintang-cargo")

        self.profil_a = ProfilPerusahaan.objects.create(
            organisasi=self.org_a,
            nama_perusahaan="PT Samudra Logistik",
            tagline="Pengiriman cepat antar pulau",
            deskripsi_singkat="Jaringan distribusi nasional.",
            tema="biru",
            email="halo@samudra.contoh",
        )
        self.layanan_a = Layanan.objects.create(
            organisasi=self.org_a,
            judul="Ekspedisi Laut",
            kategori="Pengiriman",
            ringkasan="Kargo kontainer antar pelabuhan.",
            aktif=True,
        )
        self.layanan_b = Layanan.objects.create(
            organisasi=self.org_b,
            judul="Layanan Rahasia B",
            kategori="Khusus",
            ringkasan="Hanya milik org B.",
            aktif=True,
        )
        self.porto_a = Portofolio.objects.create(
            organisasi=self.org_a,
            judul="Distribusi FMCG Jawa",
            sektor="Konsumer & Ritel",
            tahun="2025",
            ringkasan="Distribusi harian 40 titik.",
            aktif=True,
        )
        self.porto_b = Portofolio.objects.create(
            organisasi=self.org_b,
            judul="Proyek Org B",
            ringkasan="Milik org B.",
            aktif=True,
        )
        self.berita_terbit = Berita.objects.create(
            organisasi=self.org_a,
            judul="Gudang Baru Surabaya",
            slug="gudang-baru-surabaya",
            kategori="Ekspansi",
            ringkasan="Pembukaan gudang berpendingin.",
            isi="Paragraf pertama.\n\nParagraf kedua.",
            status="terbit",
        )
        self.berita_draf = Berita.objects.create(
            organisasi=self.org_a,
            judul="Rencana Rahasia 2027",
            slug="rencana-rahasia-2027",
            ringkasan="Belum terbit.",
            isi="Isi draf.",
            status="draf",
        )
        self.berita_b = Berita.objects.create(
            organisasi=self.org_b,
            judul="Berita Org B",
            slug="berita-org-b",
            isi="Isi org B.",
            status="terbit",
        )
        self.pesan_a = PesanMasuk.objects.create(
            organisasi=self.org_a,
            nama="Budi Santoso",
            perusahaan="CV Maju",
            email="budi@maju.contoh",
            pesan="Minta penawaran rute Jakarta-Makassar.",
        )
        self.pesan_b = PesanMasuk.objects.create(
            organisasi=self.org_b,
            nama="Klien Org B",
            pesan="Pesan milik org B.",
        )
        self.resi_a = Pengiriman.objects.create(
            organisasi=self.org_a,
            nomor_resi="MLL-TEST-001",
            layanan="Kargo Laut",
            pengirim="Jakarta",
            penerima="Balikpapan",
            status="transit",
            lokasi_terkini="Pelabuhan Semayang",
            riwayat="13 Des 2026 | Balikpapan | Kontainer tiba",
        )
        self.resi_b = Pengiriman.objects.create(
            organisasi=self.org_b,
            nomor_resi="ORGB-999",
            pengirim="Medan",
            penerima="Batam",
        )

        self.admin_a = Pengguna.objects.create_user(email="admin@a.test", password="PasswordKuat123!", nama="Admin A")
        self.staf_a = Pengguna.objects.create_user(email="staf@a.test", password="PasswordKuat123!", nama="Staf A")
        self.pembaca_a = Pengguna.objects.create_user(email="baca@a.test", password="PasswordKuat123!", nama="Pembaca A")
        Keanggotaan.objects.create(pengguna=self.admin_a, organisasi=self.org_a, peran="admin")
        Keanggotaan.objects.create(pengguna=self.staf_a, organisasi=self.org_a, peran="anggota")
        Keanggotaan.objects.create(pengguna=self.pembaca_a, organisasi=self.org_a, peran="pembaca")

    def _masuk(self, pengguna):
        self.client.force_login(pengguna)
        sesi = self.client.session
        sesi["org_id"] = self.org_a.id
        sesi.save()

    # ---------- Situs Publik ----------

    def test_halaman_publik_200_dan_tanpa_inline_csp(self):
        daftar_url = [
            reverse("profil:beranda_publik"),
            reverse("profil:tentang_publik"),
            reverse("profil:layanan_publik"),
            reverse("profil:portofolio_publik"),
            reverse("profil:berita_publik"),
            reverse("profil:berita_detail", args=[self.berita_terbit.slug]),
            reverse("profil:lacak_publik"),
            reverse("profil:lacak_publik") + "?resi=MLL-TEST-001",
            reverse("profil:hubungi_publik"),
        ]
        for url in daftar_url:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Gagal 200 pada {url}")
            html = resp.content.decode("utf-8")
            self.assertNotIn(" style=", html, f"Ditemukan inline style pada {url}")
            self.assertNotIn("<script>", html, f"Ditemukan inline script pada {url}")

        # Kunjungan tercatat di StatistikHarian
        self.assertTrue(StatistikHarian.objects.untuk(self.org_a).filter(halaman="/").exists())

        # Lacak resi valid & tidak ditemukan
        resp_ok = self.client.get(reverse("profil:lacak_publik") + "?resi=mll-test-001")
        self.assertContains(resp_ok, "Pelabuhan Semayang")
        resp_miss = self.client.get(reverse("profil:lacak_publik") + "?resi=TIDAK-ADA")
        self.assertContains(resp_miss, "tidak ditemukan")

    def test_berita_draf_tidak_tayang_di_publik_dan_sitemap(self):
        resp_draf = self.client.get(reverse("profil:berita_detail", args=[self.berita_draf.slug]))
        self.assertEqual(resp_draf.status_code, 404)

        resp_daftar = self.client.get(reverse("profil:berita_publik"))
        self.assertContains(resp_daftar, "Gudang Baru Surabaya")
        self.assertNotContains(resp_daftar, "Rencana Rahasia 2027")

        resp_sitemap = self.client.get(reverse("profil:sitemap_xml"))
        self.assertEqual(resp_sitemap.status_code, 200)
        self.assertContains(resp_sitemap, "gudang-baru-surabaya")
        self.assertNotContains(resp_sitemap, "rencana-rahasia-2027")

        resp_robots = self.client.get(reverse("profil:robots_txt"))
        self.assertEqual(resp_robots.status_code, 200)
        self.assertContains(resp_robots, "Disallow: /panel/")

    def test_form_kontak_valid_honeypot_dan_rate_limit(self):
        url = reverse("profil:hubungi_publik")
        awal = PesanMasuk.objects.untuk(self.org_a).count()

        # 1. Honeypot terisi -> dianggap bot, tidak disimpan ke DB
        resp_bot = self.client.post(url, {
            "nama": "Bot Spam",
            "email": "bot@spam.test",
            "pesan": "Beli obat murah di sini sekarang juga.",
            "situs": "https://spam.example",
        })
        self.assertEqual(resp_bot.status_code, 200)
        self.assertEqual(PesanMasuk.objects.untuk(self.org_a).count(), awal)

        # 2. Kirim valid 5 kali -> semua tersimpan
        for i in range(5):
            resp = self.client.post(url, {
                "nama": f"Calon Klien {i}",
                "perusahaan": "PT Contoh",
                "email": f"klien{i}@contoh.test",
                "whatsapp": "08123456789",
                "layanan": "Ekspedisi Laut",
                "pesan": f"Mohon informasi harga kontainer rute ke-{i}.",
            })
            self.assertEqual(resp.status_code, 200)
        self.assertEqual(PesanMasuk.objects.untuk(self.org_a).count(), awal + 5)

        # 3. Kirim ke-6 dalam 1 jam -> ditolak rate limit
        resp_limit = self.client.post(url, {
            "nama": "Calon Klien 6",
            "email": "klien6@contoh.test",
            "pesan": "Pesan keenam yang harus kena batas pengiriman.",
        })
        self.assertEqual(resp_limit.status_code, 200)
        self.assertEqual(PesanMasuk.objects.untuk(self.org_a).count(), awal + 5)
        self.assertContains(resp_limit, "1 jam terakhir")

    # ---------- Panel Admin CMS & Peran ----------

    def test_admin_crud_dan_audit_log(self):
        self._masuk(self.admin_a)

        # Edit profil situs + ganti tema
        resp = self.client.post(reverse("profil:edit_profil"), {
            "nama_perusahaan": "PT Samudra Logistik Nusantara",
            "tagline": "Pengiriman cepat antar pulau",
            "deskripsi_singkat": "Jaringan distribusi nasional.",
            "tema": "hijau",
            "email": "halo@samudra.contoh",
            "angka_1_nilai": "18+ Tahun",
            "angka_1_label": "Pengalaman operasional",
            "angka_2_nilai": "34 Kota",
            "angka_2_label": "Jaringan distribusi aktif",
            "angka_3_nilai": "98,6%",
            "angka_3_label": "Ketepatan jadwal kirim",
        })
        self.assertRedirects(resp, reverse("profil:edit_profil"))
        self.profil_a.refresh_from_db()
        self.assertEqual(self.profil_a.tema, "hijau")
        self.assertTrue(LogAudit.objects.filter(organisasi=self.org_a, aksi="profil_situs_diubah").exists())

        # Tambah layanan
        resp_t = self.client.post(reverse("profil:layanan_tambah"), {
            "judul": "Gudang Berpendingin",
            "kategori": "Pergudangan",
            "ringkasan": "Suhu terjaga -18C sampai 4C.",
            "deskripsi": "Cocok untuk pangan dan farmasi.",
            "urutan": 2,
            "aktif": True,
        })
        self.assertRedirects(resp_t, reverse("profil:layanan_daftar"))
        self.assertTrue(Layanan.objects.untuk(self.org_a).filter(judul="Gudang Berpendingin").exists())

        # Update status pesan & ekspor Excel
        resp_p = self.client.post(reverse("profil:pesan_rinci", args=[self.pesan_a.pk]), {
            "status": "diproses",
            "catatan_admin": "Sudah dihubungi via WhatsApp.",
        })
        self.assertRedirects(resp_p, reverse("profil:pesan_rinci", args=[self.pesan_a.pk]))
        self.pesan_a.refresh_from_db()
        self.assertEqual(self.pesan_a.status, "diproses")

        resp_xls = self.client.get(reverse("profil:pesan_ekspor"))
        self.assertEqual(resp_xls.status_code, 200)
        self.assertIn("spreadsheetml", resp_xls["Content-Type"])

        # Halaman statistik & daftar lain render 200 tanpa inline style
        for url in [
            reverse("inti:beranda"),
            reverse("profil:edit_profil"),
            reverse("profil:layanan_daftar"),
            reverse("profil:portofolio_daftar"),
            reverse("profil:berita_daftar"),
            reverse("profil:pengiriman_daftar"),
            reverse("profil:pesan_daftar"),
            reverse("profil:pesan_rinci", args=[self.pesan_a.pk]),
            reverse("profil:statistik_admin"),
        ]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, f"Gagal 200 pada {url}")
            html = r.content.decode("utf-8")
            self.assertNotIn(" style=", html, f"Inline style di {url}")
            self.assertNotIn("<script>", html, f"Inline script di {url}")

    def test_pembaca_tidak_bisa_ubah_dan_staf_tidak_bisa_edit_profil(self):
        self._masuk(self.pembaca_a)
        self.assertEqual(self.client.get(reverse("profil:layanan_daftar")).status_code, 200)
        self.assertEqual(self.client.get(reverse("profil:layanan_tambah")).status_code, 403)
        self.assertEqual(self.client.post(reverse("profil:layanan_hapus", args=[self.layanan_a.pk])).status_code, 403)

        self._masuk(self.staf_a)
        # Staf (anggota) boleh tambah layanan, tapi tidak boleh ubah profil situs (khusus admin)
        self.assertEqual(self.client.get(reverse("profil:layanan_tambah")).status_code, 200)
        self.assertEqual(self.client.get(reverse("profil:edit_profil")).status_code, 403)

    # ---------- Isolasi Multi-Tenant ----------

    def test_id_org_lain_selalu_404(self):
        self._masuk(self.admin_a)
        self.assertEqual(self.client.get(reverse("profil:layanan_ubah", args=[self.layanan_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("profil:layanan_hapus", args=[self.layanan_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("profil:portofolio_ubah", args=[self.porto_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("profil:portofolio_hapus", args=[self.porto_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("profil:berita_ubah", args=[self.berita_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("profil:berita_hapus", args=[self.berita_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("profil:pesan_rinci", args=[self.pesan_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("profil:pengiriman_ubah", args=[self.resi_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("profil:pengiriman_hapus", args=[self.resi_b.pk])).status_code, 404)
