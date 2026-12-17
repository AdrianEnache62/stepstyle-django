from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
# --- Laborator 9, task 1
from django.contrib.sitemaps import GenericSitemap
from django.contrib.sitemaps.views import sitemap
from aplicatie_exemplu.models import Produs
from aplicatie_exemplu.sitemaps import CategorieSitemap, VederiStaticeSitemap

# GenericSitemap pentru modelul Produs: nu mai scriem o clasa separata,
# ii dam doar un dictionar cu queryset-ul si campul de tip data (pentru <lastmod>).
# Adresa fiecarui produs este luata din metoda get_absolute_url() a modelului.
info_produse = {
    "queryset": Produs.objects.all(),
    "date_field": "data_adaugarii",
}
sitemap_produse = GenericSitemap(
    info_produse,
    priority=0.9,
    changefreq="weekly",
)

sitemaps = {
    "produse": sitemap_produse,          # GenericSitemap
    "categorii": CategorieSitemap,       # clasa care extinde Sitemap (model)
    "statice": VederiStaticeSitemap,     # clasa care extinde Sitemap (pagini statice)
}
# ---

urlpatterns = [
    path("admin/", admin.site.urls),
    # --- Laborator 1, cer: 1 (toate paginile aplicatiei incep cu /aplicatie_exemplu/)
    path("aplicatie_exemplu/", include("aplicatie_exemplu.urls")),
    # ---
    # --- Laborator 9, task 1
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    # ---
]

# --- Laborator 3, task 1, cer: 12 (in dezvoltare, Django serveste imaginile incarcate din folderul media)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# ---
