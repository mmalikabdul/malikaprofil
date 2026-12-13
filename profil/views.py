from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import F, Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from inti.audit import catat, potret, selisih
from inti.ekspor import respons_excel
from inti.izin import perlu_peran, punya_peran
from inti.models import Organisasi
from inti.tenant import ambil_atau_404

from .forms import (
    FormBerita,
    FormKontakPublik,
    FormLayanan,
    FormPengiriman,
    FormPortofolio,
    FormProfilPerusahaan,
    FormStatusPesan,
)
from .models import Berita, Layanan, Pengiriman, PesanMasuk, Portofolio, ProfilPerusahaan, StatistikHarian


def _org_publik(request):
    """Organisasi untuk situs publik: organisasi aktif pengguna bila login, atau organisasi aktif pertama."""
    if getattr(request, "org", None) is not None:
        return request.org
    return Organisasi.objects.filter(aktif=True).order_by("id").first()


def _profil_org(org):
    if org is None:
        return ProfilPerusahaan()
    obj, _ = ProfilPerusahaan.objects.get_or_create(
        organisasi=org,
        defaults={
            "nama_perusahaan": org.nama,
            "tagline": "Solusi logistik, pengiriman kargo, dan distribusi nasional yang tepat waktu.",
        },
    )
    return obj


def _catat_kunjungan(request, org, halaman):
    if org is None or request.method != "GET":
        return
    ua = (request.META.get("HTTP_USER_AGENT") or "").lower()
    if any(b in ua for b in ("bot", "crawler", "spider", "curl", "wget")):
        return
    hari = timezone.localdate()
    obj, dibuat = StatistikHarian.objects.get_or_create(
        organisasi=org, tanggal=hari, halaman=halaman[:160], defaults={"jumlah": 1}
    )
    if not dibuat:
        StatistikHarian.objects.filter(pk=obj.pk).update(jumlah=F("jumlah") + 1)


def _konteks_publik(request, org, **ekstra):
    p = _profil_org(org)
    return {
        "p": p,
        "org_publik": org,
        "mode_demo": getattr(settings, "MODE_DEMO", False),
        "kanonik": request.build_absolute_uri(request.path),
        **ekstra,
    }


def _ip(request):
    return (request.META.get("REMOTE_ADDR") or "0.0.0.0")[:64]


# ==================================================================
# SITUS PUBLIK COMPANY PROFILE (tanpa login)
# ==================================================================
def beranda_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/")
    layanan = Layanan.objects.untuk(org).filter(aktif=True)[:6] if org else []
    portofolio = Portofolio.objects.untuk(org).filter(aktif=True, unggulan=True)[:4] if org else []
    berita = Berita.objects.untuk(org).filter(status="terbit")[:3] if org else []
    contoh_resi = list(Pengiriman.objects.untuk(org).values_list("nomor_resi", flat=True)[:3]) if org else []
    return render(
        request,
        "profil/publik/beranda.html",
        _konteks_publik(
            request,
            org,
            layanan=layanan,
            portofolio=portofolio,
            berita=berita,
            contoh_resi=contoh_resi,
            menu_aktif="beranda",
        ),
    )


def tentang_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/tentang/")
    return render(request, "profil/publik/tentang.html", _konteks_publik(request, org, menu_aktif="tentang"))


def layanan_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/layanan/")
    daftar = Layanan.objects.untuk(org).filter(aktif=True) if org else []
    return render(request, "profil/publik/layanan.html", _konteks_publik(request, org, layanan=daftar, menu_aktif="layanan"))


def portofolio_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/portofolio/")
    kat = (request.GET.get("kategori") or "").strip()[:60]
    if org:
        semua = Portofolio.objects.untuk(org).filter(aktif=True)
        kategori = sorted(set(semua.values_list("kategori", flat=True)))
        daftar = semua.filter(kategori=kat) if kat else semua
    else:
        kategori, daftar = [], []
    return render(
        request,
        "profil/publik/portofolio.html",
        _konteks_publik(request, org, portofolio=daftar, kategori=kategori, kat=kat, menu_aktif="portofolio"),
    )


def berita_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/berita/")
    qs = Berita.objects.untuk(org).filter(status="terbit") if org else Berita.objects.none()
    halaman = Paginator(qs, 9).get_page(request.GET.get("hal"))
    return render(request, "profil/publik/berita.html", _konteks_publik(request, org, halaman=halaman, menu_aktif="berita"))


def berita_detail_publik(request, slug):
    org = _org_publik(request)
    if org is None:
        raise Http404
    artikel = get_object_or_404(Berita.objects.untuk(org), slug=slug, status="terbit")
    _catat_kunjungan(request, org, f"/berita/{slug}/")
    lain = Berita.objects.untuk(org).filter(status="terbit").exclude(pk=artikel.pk)[:3]
    return render(
        request,
        "profil/publik/berita_detail.html",
        _konteks_publik(request, org, a=artikel, lain=lain, menu_aktif="berita"),
    )


def hubungi_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/hubungi/")
    dipilih = (request.GET.get("layanan") or "").strip()[:120]
    layanan_opsi = list(Layanan.objects.untuk(org).filter(aktif=True).values_list("judul", flat=True)) if org else []
    terkirim = False

    if request.method == "POST":
        form = FormKontakPublik(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            if cd.get("situs"):  # bot mengisi kolom jebakan: pura-pura sukses tanpa simpan
                terkirim = True
            else:
                kunci = f"kontak_rl:{_ip(request)}"
                hitung = cache.get(kunci, 0)
                if hitung >= 5:
                    form.add_error(None, "Anda sudah mengirim beberapa pesan dalam 1 jam terakhir. Silakan coba lagi nanti.")
                elif org is not None:
                    pesan = PesanMasuk.objects.create(
                        organisasi=org,
                        nama=cd["nama"].strip(),
                        perusahaan=(cd.get("perusahaan") or "").strip(),
                        email=(cd.get("email") or "").strip().lower(),
                        whatsapp=(cd.get("whatsapp") or "").strip(),
                        layanan=(cd.get("layanan") or "").strip(),
                        pesan=cd["pesan"].strip(),
                    )
                    cache.set(kunci, hitung + 1, 3600)
                    p = _profil_org(org)
                    if p.email:
                        try:
                            send_mail(
                                f"[{p.nama_perusahaan}] Pesan baru dari {pesan.nama}",
                                f"Nama: {pesan.nama}\nPerusahaan: {pesan.perusahaan or '-'}\nEmail: {pesan.email or '-'}\n"
                                f"WhatsApp: {pesan.whatsapp or '-'}\nLayanan: {pesan.layanan or '-'}\n\n{pesan.pesan}",
                                settings.DEFAULT_FROM_EMAIL,
                                [p.email],
                                fail_silently=True,
                            )
                        except Exception:
                            pass
                    terkirim = True
                    form = FormKontakPublik(initial={"layanan": dipilih})
    else:
        form = FormKontakPublik(initial={"layanan": dipilih})

    return render(
        request,
        "profil/publik/hubungi.html",
        _konteks_publik(request, org, form=form, layanan_opsi=layanan_opsi, terkirim=terkirim, menu_aktif="hubungi"),
    )


def lacak_publik(request):
    org = _org_publik(request)
    _catat_kunjungan(request, org, "/lacak/")
    resi = (request.GET.get("resi") or "").strip().upper()[:40]
    hasil = None
    tidak_ditemukan = False
    contoh_resi = list(Pengiriman.objects.untuk(org).values_list("nomor_resi", flat=True)[:4]) if org else []
    if resi and org:
        hasil = Pengiriman.objects.untuk(org).filter(nomor_resi__iexact=resi).first()
        if hasil is None:
            tidak_ditemukan = True
    return render(
        request,
        "profil/publik/lacak.html",
        _konteks_publik(
            request,
            org,
            resi=resi,
            hasil=hasil,
            tidak_ditemukan=tidak_ditemukan,
            contoh_resi=contoh_resi,
            menu_aktif="lacak",
        ),
    )


def robots_txt(request):
    sitemap = request.build_absolute_uri(reverse("profil:sitemap_xml"))
    return HttpResponse(f"User-agent: *\nAllow: /\nDisallow: /panel/\nSitemap: {sitemap}\n", content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    org = _org_publik(request)
    dasar = [
        reverse("profil:beranda_publik"),
        reverse("profil:tentang_publik"),
        reverse("profil:layanan_publik"),
        reverse("profil:portofolio_publik"),
        reverse("profil:berita_publik"),
        reverse("profil:lacak_publik"),
        reverse("profil:hubungi_publik"),
    ]
    entri = [(request.build_absolute_uri(u), None) for u in dasar]
    if org:
        for b in Berita.objects.untuk(org).filter(status="terbit").only("slug", "diubah", "terbit_pada")[:500]:
            tgl = (b.diubah or b.terbit_pada).date().isoformat() if (b.diubah or b.terbit_pada) else None
            entri.append((request.build_absolute_uri(reverse("profil:berita_detail", args=[b.slug])), tgl))
    isi = "".join(f"<url><loc>{u}</loc>{f'<lastmod>{lm}</lastmod>' if lm else ''}</url>" for u, lm in entri)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{isi}</urlset>'
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


# ==================================================================
# PANEL ADMIN CMS (multi-tenant, audit log, peran)
# ==================================================================
@perlu_peran("admin")
def edit_profil(request):
    obj = _profil_org(request.org)
    lama = potret(obj)
    form = FormProfilPerusahaan(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        beda = selisih(lama, potret(obj))
        if beda:
            catat(request, "profil_situs_diubah", obj, perubahan=beda)
        messages.success(request, "Profil situs publik disimpan dan langsung tayang.")
        return redirect("profil:edit_profil")
    return render(request, "profil/admin/profil_form.html", {"form": form, "obj": obj})


@perlu_peran("pembaca")
def layanan_daftar(request):
    qs = Layanan.objects.untuk(request.org)
    q = request.GET.get("q", "").strip()[:80]
    if q:
        qs = qs.filter(Q(judul__icontains=q) | Q(kategori__icontains=q) | Q(ringkasan__icontains=q))
    return render(request, "profil/admin/layanan_daftar.html", {"daftar": qs, "q": q})


@perlu_peran("anggota")
def layanan_tambah(request):
    form = FormLayanan(request.POST or None)
    if request.method == "POST" and form.is_valid():
        x = form.save(commit=False)
        x.organisasi = request.org
        x.save()
        catat(request, "layanan_dibuat", x, perubahan=potret(x))
        messages.success(request, f"Layanan '{x.judul}' ditambahkan.")
        return redirect("profil:layanan_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": "Tambah layanan", "kembali": reverse("profil:layanan_daftar")})


@perlu_peran("anggota")
def layanan_ubah(request, pk):
    x = ambil_atau_404(Layanan, request, pk=pk)
    lama = potret(x)
    form = FormLayanan(request.POST or None, instance=x)
    if request.method == "POST" and form.is_valid():
        x = form.save()
        beda = selisih(lama, potret(x))
        if beda:
            catat(request, "layanan_diubah", x, perubahan=beda)
        messages.success(request, "Perubahan layanan disimpan.")
        return redirect("profil:layanan_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": f"Ubah layanan · {x.judul}", "kembali": reverse("profil:layanan_daftar")})


@perlu_peran("anggota")
@require_POST
def layanan_hapus(request, pk):
    x = ambil_atau_404(Layanan, request, pk=pk)
    catat(request, "layanan_dihapus", x, perubahan=potret(x))
    x.delete()
    messages.success(request, f"Layanan '{x.judul}' dihapus.")
    return redirect("profil:layanan_daftar")


@perlu_peran("pembaca")
def portofolio_daftar(request):
    qs = Portofolio.objects.untuk(request.org)
    return render(request, "profil/admin/portofolio_daftar.html", {"daftar": qs})


@perlu_peran("anggota")
def portofolio_tambah(request):
    form = FormPortofolio(request.POST or None)
    if request.method == "POST" and form.is_valid():
        x = form.save(commit=False)
        x.organisasi = request.org
        x.save()
        catat(request, "portofolio_dibuat", x, perubahan=potret(x))
        messages.success(request, f"Portofolio '{x.judul}' ditambahkan.")
        return redirect("profil:portofolio_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": "Tambah portofolio", "kembali": reverse("profil:portofolio_daftar")})


@perlu_peran("anggota")
def portofolio_ubah(request, pk):
    x = ambil_atau_404(Portofolio, request, pk=pk)
    lama = potret(x)
    form = FormPortofolio(request.POST or None, instance=x)
    if request.method == "POST" and form.is_valid():
        x = form.save()
        beda = selisih(lama, potret(x))
        if beda:
            catat(request, "portofolio_diubah", x, perubahan=beda)
        messages.success(request, "Portofolio diperbarui.")
        return redirect("profil:portofolio_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": f"Ubah portofolio · {x.judul}", "kembali": reverse("profil:portofolio_daftar")})


@perlu_peran("anggota")
@require_POST
def portofolio_hapus(request, pk):
    x = ambil_atau_404(Portofolio, request, pk=pk)
    catat(request, "portofolio_dihapus", x, perubahan=potret(x))
    x.delete()
    messages.success(request, f"Portofolio '{x.judul}' dihapus.")
    return redirect("profil:portofolio_daftar")


@perlu_peran("pembaca")
def berita_daftar(request):
    qs = Berita.objects.untuk(request.org)
    return render(request, "profil/admin/berita_daftar.html", {"daftar": qs})


@perlu_peran("anggota")
def berita_tambah(request):
    form = FormBerita(request.POST or None)
    if request.method == "POST" and form.is_valid():
        x = form.save(commit=False)
        x.organisasi = request.org
        x.save()
        catat(request, "berita_dibuat", x, perubahan=potret(x))
        messages.success(request, f"Berita '{x.judul}' disimpan ({x.get_status_display()}).")
        return redirect("profil:berita_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": "Tulis berita baru", "kembali": reverse("profil:berita_daftar")})


@perlu_peran("anggota")
def berita_ubah(request, pk):
    x = ambil_atau_404(Berita, request, pk=pk)
    lama = potret(x)
    form = FormBerita(request.POST or None, instance=x)
    if request.method == "POST" and form.is_valid():
        x = form.save()
        beda = selisih(lama, potret(x))
        if beda:
            catat(request, "berita_diubah", x, perubahan=beda)
        messages.success(request, "Berita diperbarui.")
        return redirect("profil:berita_daftar")
    return render(request, "profil/admin/form_umum.html", {"form": form, "judul": f"Ubah berita · {x.judul}", "kembali": reverse("profil:berita_daftar")})


@perlu_peran("anggota")
@require_POST
def berita_hapus(request, pk):
    x = ambil_atau_404(Berita, request, pk=pk)
    catat(request, "berita_dihapus", x, perubahan=potret(x))
    x.delete()
    messages.success(request, f"Berita '{x.judul}' dihapus.")
    return redirect("profil:berita_daftar")


@perlu_peran("pembaca")
def pesan_daftar(request):
    qs = PesanMasuk.objects.untuk(request.org)
    st = request.GET.get("status", "").strip()
    if st in ("baru", "diproses", "selesai"):
        qs = qs.filter(status=st)
    halaman = Paginator(qs, 20).get_page(request.GET.get("hal"))
    baru_jml = PesanMasuk.objects.untuk(request.org).filter(status="baru").count()
    return render(request, "profil/admin/pesan_daftar.html", {"halaman": halaman, "st": st, "baru_jml": baru_jml})


@perlu_peran("pembaca")
def pesan_rinci(request, pk):
    x = ambil_atau_404(PesanMasuk, request, pk=pk)
    if request.method == "POST":
        if not punya_peran(request, "anggota"):
            messages.error(request, "Peran Anda hanya dapat melihat pesan.")
            return redirect("profil:pesan_rinci", pk=pk)
        lama = potret(x)
        form = FormStatusPesan(request.POST, instance=x)
        if form.is_valid():
            x = form.save()
            beda = selisih(lama, potret(x))
            if beda:
                catat(request, "pesan_diperbarui", x, perubahan=beda)
            messages.success(request, "Status tindak lanjut pesan diperbarui.")
            return redirect("profil:pesan_rinci", pk=pk)
    else:
        form = FormStatusPesan(instance=x)
    return render(request, "profil/admin/pesan_rinci.html", {"x": x, "form": form})


@perlu_peran("pembaca")
def pesan_ekspor(request):
    qs = PesanMasuk.objects.untuk(request.org)
    catat(request, "pesan_diekspor", ringkasan=f"Ekspor {qs.count()} pesan masuk")
    return respons_excel(
        "pesan-masuk",
        "Pesan Masuk",
        ["Tanggal", "Nama", "Perusahaan", "Email", "WhatsApp", "Layanan", "Status", "Pesan", "Catatan"],
        (
            [
                timezone.localtime(x.dibuat).replace(tzinfo=None),
                x.nama, x.perusahaan, x.email, x.whatsapp, x.layanan,
                x.get_status_display(), x.pesan, x.catatan_admin,
            ]
            for x in qs.iterator()
        ),
    )


@perlu_peran("pembaca")
def statistik_admin(request):
    batas = timezone.localdate() - timedelta(days=13)
    qs = StatistikHarian.objects.untuk(request.org).filter(tanggal__gte=batas)
    per_hari = list(qs.values("tanggal").annotate(total=Sum("jumlah")).order_by("-tanggal"))
    per_halaman = list(qs.values("halaman").annotate(total=Sum("jumlah")).order_by("-total")[:15])
    total_14 = sum(r["total"] for r in per_hari)
    return render(
        request,
        "profil/admin/statistik.html",
        {"per_hari": per_hari, "per_halaman": per_halaman, "total_14": total_14},
    )


@perlu_peran("pembaca")
def pengiriman_daftar(request):
    qs = Pengiriman.objects.untuk(request.org)
    q = request.GET.get("q", "").strip()[:80]
    if q:
        qs = qs.filter(Q(nomor_resi__icontains=q) | Q(pengirim__icontains=q) | Q(penerima__icontains=q))
    return render(request, "profil/admin/pengiriman_daftar.html", {"daftar": qs, "q": q})


@perlu_peran("anggota")
def pengiriman_tambah(request):
    form = FormPengiriman(request.POST or None)
    if request.method == "POST" and form.is_valid():
        x = form.save(commit=False)
        x.organisasi = request.org
        x.save()
        catat(request, "pengiriman_dibuat", x, perubahan=potret(x))
        messages.success(request, f"Resi '{x.nomor_resi}' ditambahkan.")
        return redirect("profil:pengiriman_daftar")
    return render(
        request,
        "profil/admin/form_umum.html",
        {"form": form, "judul": "Tambah pengiriman / resi", "kembali": reverse("profil:pengiriman_daftar")},
    )


@perlu_peran("anggota")
def pengiriman_ubah(request, pk):
    x = ambil_atau_404(Pengiriman, request, pk=pk)
    lama = potret(x)
    form = FormPengiriman(request.POST or None, instance=x)
    if request.method == "POST" and form.is_valid():
        x = form.save()
        beda = selisih(lama, potret(x))
        if beda:
            catat(request, "pengiriman_diubah", x, perubahan=beda)
        messages.success(request, f"Status resi '{x.nomor_resi}' diperbarui.")
        return redirect("profil:pengiriman_daftar")
    return render(
        request,
        "profil/admin/form_umum.html",
        {"form": form, "judul": f"Ubah pengiriman · {x.nomor_resi}", "kembali": reverse("profil:pengiriman_daftar")},
    )


@perlu_peran("anggota")
@require_POST
def pengiriman_hapus(request, pk):
    x = ambil_atau_404(Pengiriman, request, pk=pk)
    catat(request, "pengiriman_dihapus", x, perubahan=potret(x))
    x.delete()
    messages.success(request, f"Resi '{x.nomor_resi}' dihapus.")
    return redirect("profil:pengiriman_daftar")
