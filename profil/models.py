from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from inti.tenant import TenantModel


class ProfilPerusahaan(TenantModel):
    TEMA_PILIHAN = [
        ("biru", "Biru Maritim (Korporat)"),
        ("hijau", "Hijau Logistik (Segar)"),
        ("gelap", "Navy Modern (Tegas)"),
        ("hangat", "Terakota Hangat (UMKM)"),
    ]

    nama_perusahaan = models.CharField("Nama perusahaan", max_length=140, default="PT Malika Lintas Logistik")
    tagline = models.CharField("Tagline", max_length=200, default="Pengiriman kargo, pergudangan, dan distribusi nasional yang tepat waktu.")
    deskripsi_singkat = models.TextField("Deskripsi singkat (Hero)", blank=True)
    tentang = models.TextField("Profil lengkap (Halaman Tentang)", blank=True)
    visi = models.TextField("Visi", blank=True)
    misi = models.TextField("Misi (satu poin per baris)", blank=True)
    tema = models.CharField("Tema warna", max_length=20, choices=TEMA_PILIHAN, default="biru")

    alamat = models.CharField("Alamat kantor", max_length=240, blank=True)
    kota = models.CharField("Kota", max_length=80, blank=True)
    jam_kerja = models.CharField("Jam operasional", max_length=120, blank=True)
    email = models.EmailField("Email resmi", blank=True)
    telepon = models.CharField("Telepon", max_length=40, blank=True)
    whatsapp = models.CharField("WhatsApp (628...)", max_length=25, blank=True)

    angka_1_nilai = models.CharField("Angka sorotan 1", max_length=30, default="18+ Tahun")
    angka_1_label = models.CharField("Label sorotan 1", max_length=60, default="Pengalaman operasional")
    angka_2_nilai = models.CharField("Angka sorotan 2", max_length=30, default="34 Kota")
    angka_2_label = models.CharField("Label sorotan 2", max_length=60, default="Jaringan distribusi aktif")
    angka_3_nilai = models.CharField("Angka sorotan 3", max_length=30, default="98,6%")
    angka_3_label = models.CharField("Label sorotan 3", max_length=60, default="Ketepatan jadwal kirim")

    meta_deskripsi = models.CharField("Meta deskripsi SEO", max_length=200, blank=True)

    class Meta:
        verbose_name = "Profil perusahaan"
        verbose_name_plural = "Profil perusahaan"
        constraints = [models.UniqueConstraint(fields=["organisasi"], name="unik_profil_per_org")]

    def __str__(self):
        return self.nama_perusahaan

    def daftar_misi(self):
        return [b.strip(" -•") for b in (self.misi or "").splitlines() if b.strip()]

    def inisial_merek(self):
        nama = (self.nama_perusahaan or "M").strip()
        for awalan in ("PT ", "PT. ", "CV ", "CV. ", "UD ", "UD. ", "PD ", "PD. "):
            if nama.upper().startswith(awalan):
                nama = nama[len(awalan):].strip()
                break
        return (nama[:1] or "M").upper()


class Layanan(TenantModel):
    judul = models.CharField("Nama layanan", max_length=120)
    kategori = models.CharField("Kategori", max_length=60, default="Distribusi")
    ringkasan = models.CharField("Ringkasan (1 kalimat)", max_length=220)
    deskripsi = models.TextField("Uraian layanan", blank=True)
    urutan = models.PositiveSmallIntegerField("Urutan tampil", default=10)
    aktif = models.BooleanField("Tampilkan di situs publik", default=True)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name = "Layanan"
        verbose_name_plural = "Layanan"

    def __str__(self):
        return self.judul


class Portofolio(TenantModel):
    judul = models.CharField("Judul proyek", max_length=140)
    kategori = models.CharField("Kategori", max_length=60, default="Distribusi")
    sektor = models.CharField("Sektor klien", max_length=80, blank=True)
    tahun = models.CharField("Tahun", max_length=10, default="2026")
    ringkasan = models.TextField("Tantangan & ruang lingkup")
    hasil = models.CharField("Hasil utama", max_length=220, blank=True)
    unggulan = models.BooleanField("Tampilkan di beranda", default=True)
    aktif = models.BooleanField("Tampilkan di situs publik", default=True)

    class Meta:
        ordering = ["-unggulan", "-tahun", "-id"]
        verbose_name = "Portofolio"
        verbose_name_plural = "Portofolio"

    def __str__(self):
        return self.judul


class Berita(TenantModel):
    STATUS = [("draf", "Draf"), ("terbit", "Terbit")]

    judul = models.CharField("Judul berita", max_length=160)
    slug = models.SlugField("Slug URL", max_length=180, blank=True)
    kategori = models.CharField("Kategori", max_length=60, default="Berita")
    ringkasan = models.CharField("Ringkasan", max_length=220)
    isi = models.TextField("Isi berita (paragraf dipisah baris kosong)")
    status = models.CharField("Status", max_length=12, choices=STATUS, default="draf")
    terbit_pada = models.DateTimeField("Tanggal terbit", null=True, blank=True)

    class Meta:
        ordering = ["-terbit_pada", "-id"]
        verbose_name = "Berita"
        verbose_name_plural = "Berita"
        constraints = [models.UniqueConstraint(fields=["organisasi", "slug"], name="unik_slug_berita_org")]

    def __str__(self):
        return self.judul

    def save(self, *args, **kwargs):
        if not self.slug:
            dasar = slugify(self.judul)[:160] or "berita"
            calon, n = dasar, 2
            while Berita.objects.filter(organisasi=self.organisasi, slug=calon).exclude(pk=self.pk).exists():
                calon, n = f"{dasar[:150]}-{n}", n + 1
            self.slug = calon
        if self.status == "terbit" and not self.terbit_pada:
            self.terbit_pada = timezone.now()
        super().save(*args, **kwargs)

    def paragraf(self):
        return [p.strip() for p in (self.isi or "").split("\n\n") if p.strip()]


class PesanMasuk(TenantModel):
    STATUS = [("baru", "Baru"), ("diproses", "Diproses"), ("selesai", "Selesai")]

    nama = models.CharField("Nama pengirim", max_length=100)
    perusahaan = models.CharField("Perusahaan / instansi", max_length=120, blank=True)
    email = models.EmailField("Email", blank=True)
    whatsapp = models.CharField("WhatsApp", max_length=30, blank=True)
    layanan = models.CharField("Layanan diminati", max_length=120, blank=True)
    pesan = models.TextField("Isi pesan")
    status = models.CharField("Status", max_length=12, choices=STATUS, default="baru")
    catatan_admin = models.TextField("Catatan tindak lanjut", blank=True)

    class Meta:
        ordering = ["-dibuat", "-id"]
        verbose_name = "Pesan masuk"
        verbose_name_plural = "Pesan masuk"

    def __str__(self):
        return f"{self.nama} ({self.get_status_display()})"


class StatistikHarian(TenantModel):
    tanggal = models.DateField("Tanggal")
    halaman = models.CharField("Halaman", max_length=160)
    jumlah = models.PositiveIntegerField("Jumlah kunjungan", default=0)

    class Meta:
        ordering = ["-tanggal", "-jumlah"]
        constraints = [models.UniqueConstraint(fields=["organisasi", "tanggal", "halaman"], name="unik_stat_harian")]


class Pengiriman(TenantModel):
    STATUS = [
        ("diterima", "Diterima di Gudang"),
        ("diproses", "Dalam Muat / Pengemasan"),
        ("perjalanan", "Dalam Perjalanan"),
        ("transit", "Transit Hub / Pelabuhan"),
        ("terkirim", "Terkirim"),
    ]
    URUTAN_STATUS = ["diterima", "diproses", "perjalanan", "transit", "terkirim"]

    nomor_resi = models.CharField("Nomor resi / AWB", max_length=40)
    layanan = models.CharField("Jenis layanan", max_length=100, default="Kargo Darat & Trucking")
    pengirim = models.CharField("Asal / pengirim", max_length=120)
    penerima = models.CharField("Tujuan / penerima", max_length=120)
    estimasi_tiba = models.CharField("Estimasi tiba", max_length=60, blank=True)
    status = models.CharField("Status terkini", max_length=20, choices=STATUS, default="diterima")
    lokasi_terkini = models.CharField("Lokasi terkini", max_length=120, blank=True)
    riwayat = models.TextField(
        "Riwayat perjalanan",
        blank=True,
        help_text="Satu baris per kejadian. Format: Tanggal | Lokasi | Keterangan (terbaru di atas).",
    )

    class Meta:
        ordering = ["-diubah", "-id"]
        verbose_name = "Pengiriman"
        verbose_name_plural = "Pengiriman"
        constraints = [models.UniqueConstraint(fields=["organisasi", "nomor_resi"], name="unik_resi_per_org")]

    def __str__(self):
        return f"{self.nomor_resi} · {self.get_status_display()}"

    def tahap_aktif(self):
        try:
            return self.URUTAN_STATUS.index(self.status) + 1
        except ValueError:
            return 1

    def daftar_riwayat(self):
        hasil = []
        for baris in (self.riwayat or "").splitlines():
            teks = baris.strip()
            if not teks:
                continue
            bagian = [b.strip() for b in teks.split("|")]
            if len(bagian) >= 3:
                hasil.append({"waktu": bagian[0], "lokasi": bagian[1], "ket": " | ".join(bagian[2:])})
            elif len(bagian) == 2:
                hasil.append({"waktu": bagian[0], "lokasi": "", "ket": bagian[1]})
            else:
                hasil.append({"waktu": "", "lokasi": "", "ket": teks})
        return hasil
