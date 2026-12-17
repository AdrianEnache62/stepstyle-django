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
    # --- Laborator 4, task admin, cer: 1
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
    # --- Laborator 4, task admin, cer: 5
    list_filter = ('categorie', 'brand', 'gen', 'in_stoc')
    # ---
    # --- Laborator 4, task admin, cer: 3
    search_fields = ('nume', 'cod_produs')
    search_help_text = "Caută produse după nume sau codul unic al produsului (ex: NK-AM90-001)."
    # ---
    # --- Laborator 4, task admin, cer: 4
    ordering = ('-pret', 'nume')
    # ---
    # --- Laborator 4, task admin, cer: 6
    list_per_page = 5
    # ---

    # --- Laborator 4, task admin, cer: 7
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

    # --- Laborator 4, task admin, cer: 1, 2
    @admin.display(description="Țară brand", ordering='brand__tara_origine')
    def tara_brand(self, obj):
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


# --- Laborator 3, task 2
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(ImaginePrincipala, ImaginePrincipalaAdmin)
admin.site.register(Marime, MarimeAdmin)
admin.site.register(Material, MaterialAdmin)
admin.site.register(Promotie, PromotieAdmin)
admin.site.register(Produs, ProdusAdmin)
# ---

# --- Laborator 4, task admin, cer: 3
class DepartamentAdmin(admin.ModelAdmin):
    list_display = ('nume', 'sef')
    search_fields = ('nume', 'sef__utilizator__username')
    search_help_text = "Caută departamente după nume sau după username-ul șefului."


class TipMesajAdmin(admin.ModelAdmin):
    list_display = ('nume', 'min_zile_asteptare')
    search_fields = ('nume', 'departamente__nume')
    search_help_text = "Caută tipuri de mesaje după nume sau după un departament asociat."


class AngajatAdmin(admin.ModelAdmin):
    list_display = ('utilizator', 'functie', 'departament')
    search_fields = ('utilizator__username', 'functie')
    search_help_text = "Caută angajați după username sau funcție."


class ComandaAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'status', 'data_inregistrare')
    search_fields = ('utilizator__username', 'adresa_livrare')
    search_help_text = "Caută comenzi după username-ul clientului sau adresa de livrare."


class ReviewAdmin(admin.ModelAdmin):
    list_display = ('produs', 'utilizator', 'rating')
    search_fields = ('produs__nume', 'comentariu')
    search_help_text = "Caută review-uri după numele produsului sau textul comentariului."


class VoucherAdmin(admin.ModelAdmin):
    list_display = ('cod', 'utilizator', 'procent_reducere', 'folosit')
    search_fields = ('cod', 'utilizator__username')
    search_help_text = "Caută vouchere după cod sau username-ul utilizatorului."


class ProdusFavoritAdmin(admin.ModelAdmin):
    list_display = ('utilizator', 'produs', 'data_adaugare')
    search_fields = ('produs__nume', 'notita')
    search_help_text = "Caută produse favorite după numele produsului sau notiță."
# ---


# --- Laborator 6, task 2, cer: 2
admin.site.register(Departament, DepartamentAdmin)
admin.site.register(TipMesaj, TipMesajAdmin)
admin.site.register(Angajat, AngajatAdmin)
admin.site.register(Comanda, ComandaAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(Voucher, VoucherAdmin)
admin.site.register(ProdusFavorit, ProdusFavoritAdmin)
# ---