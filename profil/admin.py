from django.contrib import admin

from .models import Berita, Layanan, Pengiriman, PesanMasuk, Portofolio, ProfilPerusahaan, StatistikHarian

for _m in (ProfilPerusahaan, Layanan, Portofolio, Berita, PesanMasuk, StatistikHarian, Pengiriman):
    admin.site.register(_m)
