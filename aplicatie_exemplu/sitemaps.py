from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Categorie

# --- Laborator 9, task 1
# Sitemap-ul pentru produse este un GenericSitemap, definit direct in nume_proiect/urls.py.


# Sitemap pentru un model: cate o intrare pentru pagina fiecarei categorii
class CategorieSitemap(Sitemap):
    changefreq = "monthly"      # cat de des se modifica pagina
    priority = 0.7              # importanta paginii (intre 0.0 si 1.0)

    def items(self):
        # obiectele care vor fi incluse in sitemap
        return Categorie.objects.all()

    def location(self, obj):
        # adresa paginii pentru fiecare obiect (Categorie nu are get_absolute_url)
        return reverse("produse_categorie", args=[obj.nume])


# Sitemap pentru paginile statice care nu depind de logarea utilizatorului
class VederiStaticeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        # numele rutelor (parametrul name din urls.py)
        return ["index", "despre", "istoric", "ghid_marimi", "livrare_retur", "produse"]

    def location(self, item):
        return reverse(item)
# ---
