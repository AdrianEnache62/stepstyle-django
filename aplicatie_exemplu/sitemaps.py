from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Categorie

# --- Laborator 9, task 1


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
