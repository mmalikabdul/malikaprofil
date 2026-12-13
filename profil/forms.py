from django import forms

from .models import Berita, Layanan, Pengiriman, PesanMasuk, Portofolio, ProfilPerusahaan


class FormProfilPerusahaan(forms.ModelForm):
    class Meta:
        model = ProfilPerusahaan
        fields = [
            "nama_perusahaan", "tagline", "tema", "deskripsi_singkat", "tentang", "visi", "misi",
            "alamat", "kota", "jam_kerja", "email", "telepon", "whatsapp",
            "angka_1_nilai", "angka_1_label", "angka_2_nilai", "angka_2_label", "angka_3_nilai", "angka_3_label",
            "meta_deskripsi",
        ]
        widgets = {
            "deskripsi_singkat": forms.Textarea(attrs={"rows": 3}),
            "tentang": forms.Textarea(attrs={"rows": 5}),
            "visi": forms.Textarea(attrs={"rows": 2}),
            "misi": forms.Textarea(attrs={"rows": 4}),
        }


class FormLayanan(forms.ModelForm):
    class Meta:
        model = Layanan
        fields = ["judul", "kategori", "ringkasan", "deskripsi", "urutan", "aktif"]
        widgets = {"deskripsi": forms.Textarea(attrs={"rows": 4})}


class FormPortofolio(forms.ModelForm):
    class Meta:
        model = Portofolio
        fields = ["judul", "kategori", "sektor", "tahun", "ringkasan", "hasil", "unggulan", "aktif"]
        widgets = {"ringkasan": forms.Textarea(attrs={"rows": 4})}


class FormBerita(forms.ModelForm):
    class Meta:
        model = Berita
        fields = ["judul", "kategori", "ringkasan", "isi", "status"]
        widgets = {"isi": forms.Textarea(attrs={"rows": 8})}


class FormStatusPesan(forms.ModelForm):
    class Meta:
        model = PesanMasuk
        fields = ["status", "catatan_admin"]
        widgets = {"catatan_admin": forms.Textarea(attrs={"rows": 3})}


class FormPengiriman(forms.ModelForm):
    class Meta:
        model = Pengiriman
        fields = [
            "nomor_resi",
            "layanan",
            "pengirim",
            "penerima",
            "status",
            "lokasi_terkini",
            "estimasi_tiba",
            "riwayat",
        ]
        widgets = {
            "riwayat": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "13 Des 2026 09:30 | Pelabuhan Balikpapan | Kontainer tiba di terminal tujuan",
                }
            ),
        }

    def clean_nomor_resi(self):
        return (self.cleaned_data.get("nomor_resi") or "").strip().upper()


class FormKontakPublik(forms.Form):
    nama = forms.CharField(label="Nama lengkap", max_length=100)
    perusahaan = forms.CharField(label="Perusahaan / instansi (opsional)", max_length=120, required=False)
    email = forms.EmailField(label="Email", max_length=254, required=False)
    whatsapp = forms.CharField(label="WhatsApp", max_length=30, required=False)
    layanan = forms.CharField(label="Layanan yang dibutuhkan (opsional)", max_length=120, required=False)
    pesan = forms.CharField(label="Kebutuhan Anda", max_length=3000, widget=forms.Textarea(attrs={"rows": 5}))
    situs = forms.CharField(label="Situs", max_length=100, required=False)  # jebakan bot (honeypot)

    def clean(self):
        data = super().clean()
        if data.get("situs"):
            return data
        if not data.get("email") and not data.get("whatsapp"):
            raise forms.ValidationError("Isi minimal salah satu: email atau nomor WhatsApp agar kami dapat menghubungi Anda.")
        if len((data.get("pesan") or "").strip()) < 10:
            raise forms.ValidationError("Ceritakan kebutuhan pengiriman atau layanan Anda minimal satu kalimat.")
        return data
