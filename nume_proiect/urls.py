from django.contrib import admin
from django.urls import path, include
# --- Laborator 9, task 1, cer: 1, 2
from django.contrib.sitemaps.views import sitemap
from aplicatie_exemplu.sitemaps import ProdusSitemap, CategorieSitemap, VederiStaticeSitemap

sitemaps = {
    "produse": ProdusSitemap,
    "categorii": CategorieSitemap,
    "statice": VederiStaticeSitemap,
}
# ---

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("aplicatie_exemplu.urls")),
    # --- Laborator 9, task 1, cer: 1, 2
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    # ---
]