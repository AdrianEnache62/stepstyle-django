from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Produs, Categorie


# --- Laborator 9, task 1, cer: 1, 2
class ProdusSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Produs.objects.all()

    def lastmod(self, obj):
        return obj.data_adaugarii


class CategorieSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Categorie.objects.all()

    def location(self, obj):
        return reverse("produse_categorie", args=[obj.nume])


class VederiStaticeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return ["index", "despre", "istoric", "ghid_marimi", "livrare_retur", "produse"]

    def location(self, item):
        return reverse(item)
# ---