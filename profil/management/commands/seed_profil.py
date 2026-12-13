"""Isi data contoh realistis untuk live demo MalikaProfil (PT Malika Lintas Logistik).

Jalankan:
  python manage.py seed_profil
  python manage.py seed_profil --reset
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from inti.models import Organisasi
from profil.models import Berita, Layanan, Pengiriman, PesanMasuk, Portofolio, ProfilPerusahaan, StatistikHarian


class Command(BaseCommand):
    help = "Buat data contoh PT Malika Lintas Logistik untuk live demo Company Profile."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Hapus data profil lama organisasi utama lalu isi ulang.")

    def handle(self, *args, **opts):
        org = Organisasi.objects.filter(aktif=True).order_by("id").first()
        if org is None:
            org = Organisasi.objects.create(nama="PT Malika Lintas Logistik", slug="malika-lintas-logistik")
        else:
            if org.nama in ("Toko Sinar Jaya", "PT Samudra Lintas Logistik"):
                org.nama = "PT Malika Lintas Logistik"
                org.save(update_fields=["nama"])

        if opts["reset"]:
            for m in (Layanan, Portofolio, Berita, Pengiriman, PesanMasuk, StatistikHarian, ProfilPerusahaan):
                m.objects.filter(organisasi=org).delete()

        ProfilPerusahaan.objects.update_or_create(
            organisasi=org,
            defaults={
                "nama_perusahaan": "PT Malika Lintas Logistik",
                "tagline": "Pengiriman kargo, pergudangan, dan distribusi rantai pasok nasional yang tepat waktu.",
                "deskripsi_singkat": (
                    "Mitra logistik B2B untuk pengiriman darat, laut, dan pengelolaan gudang di 34 kota Indonesia. "
                    "Jadwal terukur, pelacakan status berkala, dan tim operasional yang responsif."
                ),
                "tentang": (
                    "PT Malika Lintas Logistik berdiri untuk membantu produsen, distributor, dan perusahaan ritel "
                    "menjaga kelancaran pasokan barang dari pabrik hingga titik penjualan. Kami menggabungkan armada "
                    "terkelola, gudang strategis dekat pelabuhan dan kawasan industri, serta pelaporan pengiriman "
                    "yang transparan agar tim logistik Anda selalu memegang kendali."
                ),
                "visi": "Menjadi mitra distribusi dan pergudangan nasional yang paling dapat diandalkan oleh pelaku industri Indonesia.",
                "misi": (
                    "Menjaga ketepatan waktu pengiriman lewat perencanaan rute dan jadwal terukur.\n"
                    "Menyediakan fasilitas pergudangan bersih, aman, dan tertata untuk barang kering maupun rantai dingin.\n"
                    "Memberikan pelaporan status pengiriman yang jelas tanpa biaya tersembunyi."
                ),
                "tema": "biru",
                "alamat": "Jl. Yos Sudarso Kav. 88, Sunter Jaya, Tanjung Priok",
                "kota": "Jakarta Utara 14350",
                "jam_kerja": "Senin – Jumat, 08.00 – 17.00 WIB · Operasional armada 24 jam",
                "email": "halo@malikalogistik.contoh",
                "telepon": "(021) 650-8820",
                "whatsapp": "6281234567890",
                "angka_1_nilai": "18+ Tahun",
                "angka_1_label": "Pengalaman logistik B2B",
                "angka_2_nilai": "34 Kota",
                "angka_2_label": "Jaringan distribusi aktif",
                "angka_3_nilai": "98,6%",
                "angka_3_label": "Ketepatan jadwal kirim",
                "meta_deskripsi": "PT Malika Lintas Logistik melayani pengiriman kargo darat & laut, pergudangan B2B, dan distribusi nasional di 34 kota Indonesia.",
            },
        )

        if not Layanan.objects.filter(organisasi=org).exists():
            layanan_data = [
                ("Kargo Darat & Trucking Nasional", "Transportasi", 10,
                 "Pengiriman FTL dan LTL lintas Jawa, Sumatera, dan Bali dengan jadwal keberangkatan harian.",
                 "Armada CDD, Fuso, hingga Wingbox terawat dengan pemantauan GPS dan surat jalan terverifikasi."),
                ("Pengiriman Laut & Kontainer Antarpulau", "Transportasi", 20,
                 "Pengiriman kontainer FCL 20ft/40ft dan LCL ke pelabuhan utama Kalimantan, Sulawesi, dan Indonesia Timur.",
                 "Koordinasi door-to-door dari gudang pengirim sampai gudang penerima dengan jadwal kapal terencana."),
                ("Pergudangan & Fulfillment B2B", "Pergudangan", 30,
                 "Penyimpanan palet, sortir pesanan, pengemasan ulang, dan pencatatan stok real-time.",
                 "Lokasi gudang dekat kawasan industri Cikarang, Surabaya, dan Makassar untuk memperpendek waktu kirim."),
                ("Distribusi Rantai Dingin (Cold Chain)", "Khusus", 40,
                 "Pengiriman dan penyimpanan bersuhu terkendali untuk bahan pangan segar, beku, dan farmasi.",
                 "Pemantauan suhu berkala dari ruang pendingin hingga armada reefer sampai titik serah terima."),
                ("Pengurusan Dokumen & Kepabeanan", "Administrasi", 50,
                 "Pendampingan dokumen ekspor-impor, PIB/PEB, dan koordinasi pengeluaran barang di pelabuhan.",
                 "Memastikan dokumen pengiriman sesuai ketentuan agar terhindar dari keterlambatan dan biaya demurrage."),
                ("Manajemen Armada Terdedikasi", "Kemitraan", 60,
                 "Penyediaan unit truk khusus berlogo klien dengan kontrak bulanan atau tahunan.",
                 "Solusi bagi perusahaan yang membutuhkan kapasitas angkut pasti tanpa beban perawatan armada sendiri."),
            ]
            for j, k, u, r, d in layanan_data:
                Layanan.objects.create(organisasi=org, judul=j, kategori=k, urutan=u, ringkasan=r, deskripsi=d, aktif=True)

        if not Portofolio.objects.filter(organisasi=org).exists():
            porto_data = [
                ("Distribusi Produk FMCG ke 14 Kota Jawa & Sumatera", "Distribusi", "Industri Makanan & Minuman", "2026",
                 "Menangani pengiriman rutin dari pabrik Cikarang ke 14 gudang cabang distributor dengan target lead time maksimal 48 jam untuk Pulau Jawa.",
                 "Ketepatan jadwal naik menjadi 98,9% dengan penurunan kerusakan karton di bawah 0,2%.", True),
                ("Operasional Gudang Rantai Dingin Bahan Pangan di Surabaya", "Pergudangan", "Pangan & Agribisnis", "2025",
                 "Pengelolaan 1.200 posisi palet bersuhu -18°C beserta jadwal pengiriman pagi ke 45 dapur hotel dan restoran.",
                 "Suhu penyimpanan stabil 24/7 dan selisih stok bulanan terjaga di bawah 0,1%.", True),
                ("Pengiriman Material & Alat Proyek Infrastruktur Kalimantan", "Kargo Laut", "Konstruksi & Energi", "2025",
                 "Kombinasi pengiriman kontainer laut dari Tanjung Priok ke Balikpapan dilanjutkan pengangkutan darat menuju lokasi proyek.",
                 "Seluruh 38 kontainer tiba sesuai jadwal tahap konstruksi tanpa biaya inap pelabuhan.", True),
                ("Konsolidasi Pengiriman 120 Gerai Ritel Modern", "Distribusi", "Ritel & Fesyen", "2024",
                 "Menggabungkan pengiriman dari 6 pemasok berbeda di satu hub sortir Jakarta untuk dikirim serentak ke 120 gerai.",
                 "Biaya angkut per gerai turun 22% dibanding pengiriman terpisah per pemasok.", True),
            ]
            for j, k, s, t, r, h, ung in porto_data:
                Portofolio.objects.create(organisasi=org, judul=j, kategori=k, sektor=s, tahun=t, ringkasan=r, hasil=h, unggulan=ung, aktif=True)

        if not Berita.objects.filter(organisasi=org).exists():
            now = timezone.now()
            berita_data = [
                ("Pembukaan Hub Distribusi Baru di Kawasan Industri Gresik", "Ekspansi", "terbit", now - timedelta(days=3),
                 "Fasilitas gudang seluas 4.500 m² di Gresik resmi beroperasi untuk mempercepat pengiriman ke Jawa Timur dan Indonesia Timur.",
                 "PT Malika Lintas Logistik meresmikan hub distribusi baru di Gresik sebagai bagian dari penguatan jalur logistik Jawa Timur.\n\nGudang ini dilengkapi 8 pintu bongkar muat (loading dock), area penyimpanan palet kering, serta zona transit konsolidasi untuk pengiriman antarpulau melalui Pelabuhan Tanjung Perak.\n\nDengan beroperasinya hub ini, waktu tunggu konsolidasi kargo tujuan Makassar, Balikpapan, dan Banjarmasin dapat dipangkas hingga 1 hari kerja."),
                ("Tips Menyiapkan Kemasan Palet agar Aman di Pengiriman Antarpulau", "Panduan", "terbit", now - timedelta(days=11),
                 "Empat langkah sederhana menata karton, wrapping, dan label pengiriman agar barang tiba utuh melewati perjalanan darat dan laut.",
                 "Kerusakan barang saat pengiriman antarpulau paling sering disebabkan oleh susunan palet yang tidak seimbang atau karton yang lembap.\n\nPastikan beban terberat selalu diletakkan di lapisan bawah, gunakan pelindung sudut (corner protector), dan bungkus minimal 4 lapis stretch film.\n\nCantumkan label tujuan tahan air di dua sisi berbeda agar mudah dipindai petugas gudang transit."),
                ("Pembaruan Jadwal Keberangkatan Kargo Reguler Menjelang Akhir Tahun", "Operasional", "terbit", now - timedelta(days=20),
                 "Penambahan frekuensi keberangkatan armada Wingbox rute Jakarta–Semarang–Surabaya untuk mengantisipasi lonjakan pesanan.",
                 "Menghadapi peningkatan volume distribusi akhir tahun, kami menambah jadwal keberangkatan harian pada rute utama Pantura dan Tol Trans-Jawa.\n\nPelanggan kontrak disarankan mengirimkan rencana muatan minimal H-2 agar alokasi armada dan slot gudang tetap terjamin."),
                ("Draf: Rencana Penambahan Armada Reefer 2027", "Internal", "draf", None,
                 "Contoh berita berstatus draf — hanya tampil di panel admin, tidak muncul di situs publik.",
                 "Tulisan ini sengaja disimpan sebagai draf untuk menunjukkan bahwa konten draf tidak muncul di halaman publik maupun sitemap.xml sebelum diterbitkan."),
            ]
            for j, k, st, tp, r, isi in berita_data:
                Berita.objects.create(organisasi=org, judul=j, kategori=k, status=st, terbit_pada=tp, ringkasan=r, isi=isi)

        if not Pengiriman.objects.filter(organisasi=org).exists():
            pengiriman_data = [
                (
                    "MLL-2026-001",
                    "Pengiriman Laut & Kontainer 40ft",
                    "Cikarang, Jawa Barat",
                    "Balikpapan, Kalimantan Timur",
                    "transit",
                    "Pelabuhan Semayang, Balikpapan",
                    "15 Des 2026",
                    "13 Des 2026 08:20 | Pelabuhan Semayang, Balikpapan | Kontainer tiba di terminal tujuan, antre bongkar pelabuhan\n"
                    "11 Des 2026 19:00 | Laut Jawa | Kapal peti kemas berlayar sesuai jadwal menuju Balikpapan\n"
                    "10 Des 2026 14:15 | Pelabuhan Tanjung Priok | Muat kontainer ke kapal dan verifikasi manifest selesai\n"
                    "09 Des 2026 10:00 | Hub Cikarang | Muatan diterima, segel kontainer dipasang & dokumen diterbitkan",
                ),
                (
                    "MLL-2026-002",
                    "Distribusi Rantai Dingin (Cold Chain)",
                    "Bekasi, Jawa Barat",
                    "Surabaya, Jawa Timur",
                    "perjalanan",
                    "Tol Trans-Jawa · KM 412 Semarang",
                    "14 Des 2026 · 06:00 WIB",
                    "13 Des 2026 15:40 | Semarang, Jawa Tengah | Armada reefer melintas koridor Semarang, suhu stabil -18,2°C\n"
                    "13 Des 2026 07:30 | Hub Bekasi | Armada reefer berangkat menuju Surabaya via Tol Trans-Jawa\n"
                    "12 Des 2026 21:10 | Cold Storage Bekasi | Pemeriksaan suhu -18°C & pemuatan palet selesai",
                ),
                (
                    "MLL-2026-003",
                    "Kargo Darat Wingbox (FTL)",
                    "Bandung, Jawa Barat",
                    "Semarang, Jawa Tengah",
                    "terkirim",
                    "Gudang Penerima · Kawasan Industri Wijaya Kusuma",
                    "Sudah tiba",
                    "12 Des 2026 14:05 | Semarang | Diterima lengkap oleh bagian gudang, surat jalan digital terverifikasi\n"
                    "12 Des 2026 09:20 | Kendal, Jawa Tengah | Armada mendekati titik bongkar tujuan\n"
                    "11 Des 2026 20:00 | Hub Bandung | Wingbox berangkat menuju Semarang\n"
                    "11 Des 2026 16:30 | Hub Bandung | Penjemputan dan pemeriksaan muatan selesai",
                ),
                (
                    "MLL-2026-004",
                    "Pergudangan & Fulfillment B2B",
                    "Jakarta Utara",
                    "Makassar, Sulawesi Selatan",
                    "diproses",
                    "Hub Konsolidasi Tanjung Priok",
                    "18 Des 2026",
                    "13 Des 2026 11:00 | Hub Jakarta Utara | Sortir palet & pengemasan ulang selesai, dijadwalkan muat kontainer\n"
                    "13 Des 2026 08:15 | Hub Jakarta Utara | Barang diterima dari gudang pengirim",
                ),
            ]
            for nr, lyn, pg, pn, st, lok, est, riw in pengiriman_data:
                Pengiriman.objects.create(
                    organisasi=org,
                    nomor_resi=nr,
                    layanan=lyn,
                    pengirim=pg,
                    penerima=pn,
                    status=st,
                    lokasi_terkini=lok,
                    estimasi_tiba=est,
                    riwayat=riw,
                )

        if not PesanMasuk.objects.filter(organisasi=org).exists():
            PesanMasuk.objects.create(
                organisasi=org, nama="Budi Santoso", perusahaan="PT Prima Pangan Nusantara",
                email="budi@primapangan.contoh", whatsapp="081290001122", layanan="Distribusi Rantai Dingin (Cold Chain)",
                pesan="Mohon penawaran tarif pengiriman beku rute Cikarang – Surabaya rutin 2 kali seminggu kapasitas 4 ton.", status="baru",
            )
            PesanMasuk.objects.create(
                organisasi=org, nama="Rina Marlina", perusahaan="CV Sumber Jaya Tekstil",
                email="rina@sumberjaya.contoh", whatsapp="081388776655", layanan="Kargo Darat & Trucking Nasional",
                pesan="Kami butuh armada Wingbox kontrak bulanan dari Bandung ke pelabuhan Tanjung Priok.", status="diproses",
                catatan_admin="Penawaran tarif sudah dikirim via email, menunggu jadwal survei gudang.",
            )
            PesanMasuk.objects.create(
                organisasi=org, nama="Hendra Wijaya", perusahaan="PT Karya Mandiri",
                email="hendra@karyamandiri.contoh", whatsapp="081122334455", layanan="Pergudangan & Fulfillment B2B",
                pesan="Tanya ketersediaan ruang penyimpanan 300 palet untuk periode 6 bulan di area Jakarta Utara.", status="selesai",
                catatan_admin="Sudah tanda tangan perjanjian sewa gudang.",
            )

        if not StatistikHarian.objects.filter(organisasi=org).exists():
            hari_ini = timezone.localdate()
            pola = [("/", 42), ("/layanan/", 28), ("/portofolio/", 19), ("/berita/", 14), ("/hubungi/", 11)]
            for d in range(7):
                tgl = hari_ini - timedelta(days=d)
                for hal, jml in pola:
                    StatistikHarian.objects.create(organisasi=org, tanggal=tgl, halaman=hal, jumlah=max(3, jml - d * 2))

        self.stdout.write(self.style.SUCCESS(f"Data demo MalikaProfil siap untuk organisasi: {org.nama}"))
