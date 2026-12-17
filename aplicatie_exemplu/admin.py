import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import (
    Departament,
    TipMesaj,
    Angajat,
    Comanda,
    Review,
    Voucher,
    ProdusFavorit,
    Categorie,
    Brand,
    ImaginePrincipala,
    Marime,
    Material,
    Promotie,
    Produs,
)

# --- Laborator 4, task admin, cer: 8
# site_header = textul din antet, site_title = titlul tabului, index_title = titlul paginii principale,
# site_url = adresa butonului "View site" (pagina principala a aplicatiei, nu a proiectului)
admin.site.site_header = "Panou de Administrare – StepStyle Încălțăminte"
admin.site.site_title = "Admin StepStyle"
admin.site.index_title = "Administrare Magazin de Încălțăminte"
admin.site.site_url = "/aplicatie_exemplu/"
# ---


# --- Laborator 4, task admin, cer: 3
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nume', 'culoare', 'icon', 'sezon', 'descriere')
    search_fields = ('nume', 'descriere')
    search_help_text = "Caută categorii după nume sau cuvinte din descriere."
# ---


# --- Laborator 4, task admin, cer: 3, 4
class BrandAdmin(admin.ModelAdmin):
    list_display = ('nume', 'tara_origine', 'an_fondare', 'website')
    search_fields = ('nume', 'tara_origine')
    search_help_text = "Caută branduri după nume sau țara de origine."
    ordering = ('nume',)
# ---


# --- Laborator 4, task admin, cer: 3
class ImaginePrincipalaAdmin(admin.ModelAdmin):
    list_display = ('alt_text', 'imagine')
    search_fields = ('alt_text', 'imagine')
    search_help_text = "Caută imagini după textul alternativ (alt_text) sau numele fișierului."
# ---


# --- Laborator 4, task admin, cer: 3, 4
class MarimeAdmin(admin.ModelAdmin):
    list_display = ('marime_eu', 'lungime_talpa_cm')
    search_fields = ('marime_eu', 'lungime_talpa_cm')
    search_help_text = "Caută mărimi după numărul EU sau lungimea tălpii în cm."
    ordering = ('marime_eu',)
# ---


# --- Laborator 4, task admin, cer: 3, 5
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('nume', 'rezistent_apa')
    search_fields = ('nume', 'rezistent_apa')
    search_help_text = "Caută materiale după nume sau rezistența la apă."
    list_filter = ('rezistent_apa',)
# ---


# --- Laborator 4, task admin, cer: 3, 4
class PromotieAdmin(admin.ModelAdmin):
    list_display = ('nume', 'procent_reducere', 'data_inceput', 'data_sfarsit')
    search_fields = ('nume', 'procent_reducere')
    search_help_text = "Caută promoții după nume sau procentul de reducere."
    ordering = ('-data_inceput',)
# ---


class ProdusAdmin(admin.ModelAdmin):
    # --- Laborator 4, task admin, cer: 1 (ordinea coloanelor + tara_brand = caracteristica a brandului legat prin ForeignKey)
    list_display = (
        'cod_produs',
        'nume',
        'pret_formatat',
        'categorie',
        'brand',
        'tara_brand',
        'gen',
        'in_stoc',
    )
    list_select_related = ('categorie', 'brand')
    # ---
    # --- Laborator 4, task admin, cer: 5 (filtre laterale)
    list_filter = ('categorie', 'brand', 'gen', 'in_stoc')
    # ---
    # --- Laborator 4, task admin, cer: 3
    search_fields = ('nume', 'cod_produs')
    search_help_text = "Caută produse după nume sau codul unic al produsului (ex: NK-AM90-001)."
    # ---
    # --- Laborator 4, task admin, cer: 4 (ordonare descrescatoare dupa pret)
    ordering = ('-pret', 'nume')
    # ---
    # --- Laborator 4, task admin, cer: 6 (5 randuri pe pagina)
    list_per_page = 5
    # ---

    # --- Laborator 4, task admin, cer: 7 (formular in 2 sectiuni; a doua e colapsabila si are doar campuri optionale)
    fieldsets = (
        ('Informații obligatorii produs', {
            'fields': (
                ('nume', 'cod_produs'),
                ('pret', 'gen', 'in_stoc', 'stoc'),
                'categorie',
            )
        }),
        ('Detalii opționale', {
            'fields': ('brand', 'descriere', 'taguri', 'imagine_principala', 'marimi', 'materiale', 'promotii'),
            'classes': ('collapse',),
            'description': 'Câmpuri opționale care pot fi completate ulterior.',
        }),
    )
    # ---

    # --- Laborator 4, task admin, cer: 1, 2 (coloane calculate; format_html = coloana formatata custom)
    @admin.display(description="Țară brand", ordering='brand__tara_origine')
    def tara_brand(self, obj):
        # brandul este optional (poate fi NULL)
        return obj.brand.tara_origine if obj.brand else "-"

    @admin.display(description="Preț", ordering='pret')
    def pret_formatat(self, obj):
        culoare = "#1b7a3d" if obj.in_stoc else "#c62828"
        return format_html('<b style="color: {};">{} RON</b>', culoare, obj.pret)
    # ---

    # --- Laborator 4, task admin, cer: 10
    actions = ['export_csv_produse', 'marcheaza_epuizat']

    @admin.action(description="Exportă produsele selectate în format CSV")
    def export_csv_produse(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="produse_stepstyle.csv"'
        writer = csv.writer(response)
        writer.writerow(['Cod produs', 'Nume', 'Preț (RON)', 'Categorie', 'Brand', 'Gen', 'În stoc'])
        for p in queryset:
            writer.writerow([
                p.cod_produs,
                p.nume,
                p.pret,
                p.categorie.nume,
                p.brand.nume if p.brand else '',
                p.get_gen_display(),
                'Da' if p.in_stoc else 'Nu',
            ])
        return response

    @admin.action(description="Marchează produsele selectate ca epuizate (în stoc = Nu)")
    def marcheaza_epuizat(self, request, queryset):
        nr = queryset.update(in_stoc=False)
        self.message_user(request, f"{nr} produse au fost marcate ca epuizate.")
    # ---


# --- Laborator 3, task 2 (inregistrarea modelelor in aplicatia admin)
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(ImaginePrincipala, ImaginePrincipalaAdmin)
admin.site.register(Marime, MarimeAdmin)
admin.site.register(Material, MaterialAdmin)
admin.site.register(Promotie, PromotieAdmin)
admin.site.register(Produs, ProdusAdmin)
# ---

# --- Laborator 6, task 2, cer: 2
admin.site.register(Departament)
admin.site.register(TipMesaj)
admin.site.register(Angajat)
admin.site.register(Comanda)
admin.site.register(Review)
admin.site.register(Voucher)
admin.site.register(ProdusFavorit)
# ---