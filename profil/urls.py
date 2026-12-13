from django.urls import path

from . import views

app_name = "profil"

urlpatterns = [
    # Situs publik Company Profile
    path("", views.beranda_publik, name="beranda_publik"),
    path("tentang/", views.tentang_publik, name="tentang_publik"),
    path("layanan/", views.layanan_publik, name="layanan_publik"),
    path("portofolio/", views.portofolio_publik, name="portofolio_publik"),
    path("berita/", views.berita_publik, name="berita_publik"),
    path("berita/<slug:slug>/", views.berita_detail_publik, name="berita_detail"),
    path("lacak/", views.lacak_publik, name="lacak_publik"),
    path("hubungi/", views.hubungi_publik, name="hubungi_publik"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap_xml"),

    # Panel Admin CMS (butuh login & peran)
    path("panel/situs/", views.edit_profil, name="edit_profil"),
    path("panel/layanan/", views.layanan_daftar, name="layanan_daftar"),
    path("panel/layanan/tambah/", views.layanan_tambah, name="layanan_tambah"),
    path("panel/layanan/<int:pk>/ubah/", views.layanan_ubah, name="layanan_ubah"),
    path("panel/layanan/<int:pk>/hapus/", views.layanan_hapus, name="layanan_hapus"),
    path("panel/portofolio/", views.portofolio_daftar, name="portofolio_daftar"),
    path("panel/portofolio/tambah/", views.portofolio_tambah, name="portofolio_tambah"),
    path("panel/portofolio/<int:pk>/ubah/", views.portofolio_ubah, name="portofolio_ubah"),
    path("panel/portofolio/<int:pk>/hapus/", views.portofolio_hapus, name="portofolio_hapus"),
    path("panel/berita/", views.berita_daftar, name="berita_daftar"),
    path("panel/berita/tambah/", views.berita_tambah, name="berita_tambah"),
    path("panel/berita/<int:pk>/ubah/", views.berita_ubah, name="berita_ubah"),
    path("panel/berita/<int:pk>/hapus/", views.berita_hapus, name="berita_hapus"),
    path("panel/pengiriman/", views.pengiriman_daftar, name="pengiriman_daftar"),
    path("panel/pengiriman/tambah/", views.pengiriman_tambah, name="pengiriman_tambah"),
    path("panel/pengiriman/<int:pk>/ubah/", views.pengiriman_ubah, name="pengiriman_ubah"),
    path("panel/pengiriman/<int:pk>/hapus/", views.pengiriman_hapus, name="pengiriman_hapus"),
    path("panel/pesan/", views.pesan_daftar, name="pesan_daftar"),
    path("panel/pesan/<int:pk>/", views.pesan_rinci, name="pesan_rinci"),
    path("panel/pesan/ekspor/", views.pesan_ekspor, name="pesan_ekspor"),
    path("panel/statistik/", views.statistik_admin, name="statistik_admin"),
]
