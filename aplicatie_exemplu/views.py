from collections import Counter
from datetime import datetime
import logging
import random
from decimal import Decimal
from django.conf import settings
from django.core.mail import mail_admins
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import DatabaseError
from django.http import HttpResponse, HttpResponseForbidden, Http404
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import Group, Permission
from django.contrib import messages
from .models import Produs, Categorie, Profil
from .forms import (
    InregistrareForm,
    LoginPersonalizatForm,
    EditareDateForm,
    ProdusModelForm,
    FiltruProduseForm,
)


# --- Laborator 7, task 4 (logger-ul aplicatiei, configurat in settings.py -> LOGGING)
logger = logging.getLogger('aplicatie_exemplu')
# ---


# --- Laborator 1, cer: 3, 7 (denumirile in romana pentru zile si luni)
ZILE_RO = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]
LUNI_RO = ["", "Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"]
# ---


# --- Laborator 4, task QuerySets, cer: 1, 3, 4, 5, 6, 7, 9
# --- Laborator 5, task 2, cer: 2, 3, 7, 8, 9
def _randare_lista_produse(request, queryset, categorie_curenta=None):
    if request.GET:
        form = FiltruProduseForm(request.GET, categorie_fixa=categorie_curenta)
    else:
        initial = {'prod_per_pag': '6', 'coloane': '3'}
        if categorie_curenta:
            initial['categorie'] = categorie_curenta.pk
        form = FiltruProduseForm(initial=initial, categorie_fixa=categorie_curenta)

    # --- Laborator 5, task 2, cer: 9
    if categorie_curenta and 'categorie' in request.GET:
        cat_trimisa = request.GET.get('categorie')
        if str(cat_trimisa) != str(categorie_curenta.pk):
            messages.error(
                request,
                "Eroare de securitate: valoarea categoriei a fost modificată ilegal! Filtrarea a fost păstrată pe categoria curentă.",
            )
            # --- Laborator 7, task 4 (nivel WARNING - locul 1)
            logger.warning(f"Tentativă de modificare categorie în URL de la IP {request.ip_client}.")
            # ---
            # --- Laborator 7, task 3
            mail_admins(
                subject="Alertă securitate filtrare categorie",
                message=f"S-a încercat modificarea categoriei în URL pentru {categorie_curenta.nume} de la IP {request.ip_client}.",
                html_message=f"<p><strong>Alertă securitate!</strong> Modificare ilegală a categoriei <b>{categorie_curenta.nume}</b> de la IP {request.ip_client}.</p>",
                fail_silently=True,
            )
            # ---
    # ---

    prod_per_pag = settings.PROD_PER_PAG
    coloane = 3

    # --- Laborator 5, task 2, cer: 2, 6, 7, 8
    if request.GET and form.is_valid():
        cd = form.cleaned_data
        if cd.get('nume'):
            queryset = queryset.filter(nume__icontains=cd['nume'])
        if cd.get('cod_produs'):
            queryset = queryset.filter(cod_produs__icontains=cd['cod_produs'])
        if cd.get('pret_min') is not None:
            queryset = queryset.filter(pret__gte=cd['pret_min'])
        if cd.get('pret_max') is not None:
            queryset = queryset.filter(pret__lte=cd['pret_max'])
        if cd.get('stoc_min_filtru') is not None:
            queryset = queryset.filter(stoc__gte=cd['stoc_min_filtru'])
        if cd.get('in_stoc') == 'da':
            queryset = queryset.filter(in_stoc=True)
        elif cd.get('in_stoc') == 'nu':
            queryset = queryset.filter(in_stoc=False)
        if cd.get('gen'):
            queryset = queryset.filter(gen=cd['gen'])
        if not categorie_curenta and cd.get('categorie'):
            queryset = queryset.filter(categorie=cd['categorie'])
        if cd.get('brand'):
            queryset = queryset.filter(brand=cd['brand'])
        if cd.get('marime'):
            queryset = queryset.filter(marimi=cd['marime'])
        if cd.get('material'):
            queryset = queryset.filter(materiale=cd['material'])
        if cd.get('promotie'):
            queryset = queryset.filter(promotii=cd['promotie'])
        if cd.get('data_dupa'):
            queryset = queryset.filter(data_adaugarii__date__gte=cd['data_dupa'])
        if cd.get('tag_filtru'):
            queryset = queryset.filter(taguri__contains=[cd['tag_filtru'].strip()])

        if cd.get('coloane'):
            coloane = int(cd['coloane'])

        if cd.get('prod_per_pag'):
            noua_paginare = int(cd['prod_per_pag'])
            vechea_paginare = request.session.get('ultima_paginare', settings.PROD_PER_PAG)
            if noua_paginare != vechea_paginare:
                messages.warning(
                    request,
                    "Ai schimbat numărul de produse pe pagină: în urma repaginării este posibil să fi sărit peste unele produse sau să le vezi din nou pe cele deja vizualizate.",
                )
                request.session['ultima_paginare'] = noua_paginare
            prod_per_pag = noua_paginare
    # ---

    # --- Laborator 4, task QuerySets, cer: 5
    taguri_active = request.GET.getlist('tag')
    for tag in taguri_active:
        queryset = queryset.filter(taguri__contains=[tag])
    # ---

    # --- Laborator 4, task QuerySets, cer: 3
    sort = request.GET.get('sort', '')
    coloana = request.GET.get('coloana', 'nume')
    coloane_permise = ['nume', 'pret', 'data_adaugarii', 'stoc']
    if coloana not in coloane_permise:
        coloana = 'nume'

    if sort == 'a':
        queryset = queryset.order_by(coloana)
    elif sort == 'd':
        queryset = queryset.order_by(f'-{coloana}')
    # ---

    queryset = queryset.distinct()

    # --- Laborator 5, task 1, cer: 1
    total_produse = queryset.count()
    if total_produse == 0:
        messages.warning(request, "Nu a fost găsit niciun produs pentru filtrele selectate.")
    elif taguri_active or sort:
        messages.success(request, f"Filtrarea/sortarea a fost aplicată cu succes ({total_produse} produse găsite).")
    # ---

    # --- Laborator 4, task QuerySets, cer: 6
    paginator = Paginator(queryset, prod_per_pag)
    nr_pagina = request.GET.get('pagina', 1)

    try:
        pagina = paginator.page(nr_pagina)
    except PageNotAnInteger:
        pagina = paginator.page(1)
    except EmptyPage:
        pagina = paginator.page(paginator.num_pages)

    params_fara_pagina = request.GET.copy()
    params_fara_pagina.pop('pagina', None)
    qs_baza = params_fara_pagina.urlencode()
    # ---

    # --- Laborator 4, task QuerySets, cer: 5
    taguri_cu_link_eliminare = []
    for t in taguri_active:
        params = request.GET.copy()
        params.pop('pagina', None)
        lista_noua = [x for x in taguri_active if x != t]
        params.setlist('tag', lista_noua)
        taguri_cu_link_eliminare.append((t, params.urlencode()))
    # ---

    return render(request, 'aplicatie_exemplu/produse.html', {
        'form': form,
        'coloane': coloane,
        'pagina': pagina,
        'total_produse': total_produse,
        'stoc_min': settings.STOC_MIN,
        'categorie_curenta': categorie_curenta,
        'sort': sort,
        'coloana': coloana,
        'taguri_active': taguri_active,
        'taguri_cu_link_eliminare': taguri_cu_link_eliminare,
        'qs_baza': qs_baza,
    })
# ---


# --- Laborator 4, task QuerySets, cer: 1
# --- Laborator 5, task 1, cer: 1
def lista_produse(request):
    _inregistreaza_accesare(request)
    produse = Produs.objects.select_related('categorie', 'brand', 'imagine_principala').all()
    # --- Laborator 7, task 4 (nivel CRITICAL - locul 1: baza de date inaccesibila)
    try:
        nr_produse = produse.count()
    except DatabaseError as e:
        logger.critical(f"Baza de date este inaccesibilă la listarea produselor: {e}")
        return HttpResponse("Magazinul este temporar indisponibil. Reveniți mai târziu.", status=503)
    # ---
    # --- Laborator 7, task 4 (nivel DEBUG - locul 1)
    logger.debug(f"Listare produse accesată ({nr_produse} produse).")
    # ---
    messages.debug(request, f"[DEBUG] Catalog încărcat: {nr_produse} produse în baza de date.")
    messages.info(request, "Poți sorta produsele sau filtra după taguri direct din această pagină.")
    return _randare_lista_produse(request, produse)
# ---


# --- Laborator 4, task QuerySets, cer: 7, 9
# --- Laborator 5, task 1, cer: 1
def produse_categorie(request, nume_categorie):
    _inregistreaza_accesare(request)
    try:
        categorie = Categorie.objects.get(nume=nume_categorie)
    except Categorie.DoesNotExist:
        # --- Laborator 7, task 4 (nivel ERROR - locul 1)
        logger.error(f"Categoria inexistentă accesată: {nume_categorie}")
        # ---
        messages.error(request, f"Categoria «{nume_categorie}» nu există.")
        return render(request, 'aplicatie_exemplu/eroare_produs.html', {'id_cautat': nume_categorie}, status=404)

    produse = Produs.objects.select_related('categorie', 'brand', 'imagine_principala').filter(categorie=categorie)
    messages.debug(request, f"[DEBUG] Filtru categorie aplicat: {categorie.nume} (ID={categorie.pk}).")
    messages.info(request, f"Vizualizezi produsele din categoria {categorie.nume}.")
    return _randare_lista_produse(request, produse, categorie_curenta=categorie)
# ---


# --- Laborator 4, task QuerySets, cer: 2
# --- Laborator 5, task 1, cer: 1
def detaliu_produs(request, pk):
    _inregistreaza_accesare(request)
    try:
        produs = (
            Produs.objects.select_related('categorie', 'brand', 'imagine_principala')
            .prefetch_related('marimi', 'materiale', 'promotii')
            .get(pk=pk)
        )
    except Produs.DoesNotExist:
        # --- Laborator 7, task 4 (nivel ERROR - locul 2)
        logger.error(f"Produs inexistent accesat: pk={pk}")
        # ---
        messages.error(request, f"Eroare: produsul cu ID-ul {pk} nu există în magazin.")
        return render(request, 'aplicatie_exemplu/eroare_produs.html', {'id_cautat': pk}, status=404)

    if produs.stoc < settings.STOC_MIN:
        messages.warning(request, f"Atenție! Stoc limitat pentru {produs.nume}: doar {produs.stoc} bucăți rămase.")
    else:
        messages.success(request, f"Produsul {produs.nume} este disponibil în stoc ({produs.stoc} buc.).")

    similare_qs = list(
        Produs.objects.select_related('imagine_principala')
        .filter(categorie=produs.categorie)
        .exclude(pk=produs.pk)
    )
    k = min(settings.K_PRODUSE_SIMILARE, len(similare_qs))
    produse_similare = random.sample(similare_qs, k) if k > 0 else []
    # --- Laborator 7, task 4 (nivel DEBUG - locul 2)
    logger.debug(f"Produs {produs.pk}: {k} produse similare alese aleator din {len(similare_qs)}.")
    # ---

    return render(request, 'aplicatie_exemplu/detaliu_produs.html', {
        'produs': produs,
        'stoc_min': settings.STOC_MIN,
        'produse_similare': produse_similare,
    })
# ---


# --- Laborator 1, cer: 4, 5, 6, 7, 9, 10
class Accesare:
    # --- Laborator 1, cer: 4 (variabile de clasa: contorul pentru id si lista tuturor accesarilor)
    contor_id = 0
    lista_accesari = []

    def __init__(self, ip_client, url, cale, parametri={}):
        Accesare.contor_id += 1          # id-ul se autoincrementeaza la fiecare instanta noua
        self.id = Accesare.contor_id
        self.ip_client = ip_client
        self.url = url                   # url-ul complet, cu tot cu query string
        self.cale = cale                 # doar calea paginii, fara parametri
        self.parametri = dict(parametri)
        self.data = datetime.now()       # momentul crearii obiectului
        Accesare.lista_accesari.append(self)
    # ---

    # --- Laborator 1, cer: 5
    def lista_parametri(self):
        rezultat = []
        for cheie, valoare in self.parametri.items():
            if valoare == "" or valoare is None:
                rezultat.append((cheie, None))
            else:
                rezultat.append((cheie, valoare))
        return rezultat
    # ---

    # --- Laborator 1, cer: 6
    def string_url(self):
        return self.url

    def pagina(self):
        return self.cale
    # ---

    # --- Laborator 1, cer: 7, 10
    def calculeaza_data(self, format="%A, %d %B %Y", tip=""):
        # cer 10: parametrul tip ("zi" / "timp" / "") decide ce se afiseaza
        if tip == "timp":
            format = "%H:%M:%S"
        elif tip != "zi":
            format = format + ", %H:%M:%S"

        # cer 7: inlocuim codurile de zi/luna cu denumirile in limba romana
        format = format.replace("%A", ZILE_RO[self.data.weekday()])
        format = format.replace("%B", LUNI_RO[self.data.month])
        format = format.replace("%d", str(self.data.day))
        rezultat = self.data.strftime(format)

        return f"<section><h2>Data și ora</h2><p>{rezultat}</p></section>"
    # ---

    # --- Laborator 1, cer: 9
    def __str__(self):
        return (
            f"id: {self.id} | "
            f"ip_client: {self.ip_client} | "
            f"string_url: {self.string_url()} | "
            f"pagina: {self.pagina()} | "
            f"calculeaza_data: {self.calculeaza_data()} | "
            f"lista_parametri: {self.lista_parametri()}"
        )
    # ---
# ---


# --- Laborator 1, cer: 4, 8, 9 (o accesare noua la fiecare cerere + afisare in consola)
def _inregistreaza_accesare(request):
    accesare = Accesare(
        ip_client=request.ip_client,          # setat de IpMiddleware (cer: 8)
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)
    return accesare
# ---


# --- Laborator 1, cer: 2
# --- Laborator 2, task 2, cer: 2
def index(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/index.html")
# ---


# --- Laborator 1, cer: 2, 3, 7, 10
def info(request):
    accesare = _inregistreaza_accesare(request)

    tip_data = request.GET.get("data", "")
    sectiune_data = accesare.calculeaza_data(tip=tip_data)

    return render(request, "aplicatie_exemplu/info.html", {"sectiune_data": sectiune_data})
# ---


# --- Laborator 2, task 1, cer: 5
def despre(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/despre.html")


def istoric(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/istoric.html")
# ---


# --- Laborator 2, task 2, cer: 1 (cele doua pagini alese de noi + cos_virtual)
def ghid_marimi(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/ghid_marimi.html")


def livrare_retur(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/livrare_retur.html")


def cos_virtual(request):
    _inregistreaza_accesare(request)
    produse_cos = request.session.get("cos_virtual", [])
    return render(request, "aplicatie_exemplu/cos_virtual.html", {
        "produse_cos": produse_cos
    })
# ---


# --- Laborator 2, task 2, cer: 8, 9 (paginile din meniu inca neimplementate, ex: contact)
def in_lucru(request):
    _inregistreaza_accesare(request)
    return render(request, "aplicatie_exemplu/in_lucru.html")
# ---


# --- Laborator 2, task 1, cer: 4 (proprietatile care pot fi coloane in tabel)
PROPRIETATI_ACCESARE = ["id", "ip_client", "url", "cale", "parametri", "data"]
# ---


# --- Laborator 2, task 1, cer: 1, 2, 3, 4, 5
def log(request):
    _inregistreaza_accesare(request)
    toate = Accesare.lista_accesari
    de_afisat = list(toate)
    erori = []

    # --- Laborator 2, task 1, cer: 2 (parametrii iduri si dubluri)
    iduri_brute = request.GET.getlist("iduri")      # getlist: parametrul poate aparea de mai multe ori
    if iduri_brute:
        iduri = []
        for grup in iduri_brute:
            for bucata in grup.split(","):
                if bucata.strip().isdigit():
                    iduri.append(int(bucata))
                elif bucata.strip() != "":
                    erori.append(f"Id invalid: '{bucata}'")
        if request.GET.get("dubluri", "false").lower() != "true":
            iduri = list(dict.fromkeys(iduri))      # elimina dublurile, pastrand ordinea
        dupa_id = {acc.id: acc for acc in toate}
        de_afisat = [dupa_id[i] for i in iduri if i in dupa_id]
    # ---

    # --- Laborator 2, task 1, cer: 1 (parametrul ultimele)
    ultimele = request.GET.get("ultimele")
    if ultimele is not None:
        if ultimele.isdigit():
            n = int(ultimele)
            if n > len(de_afisat):
                erori.append(f"Exista doar {len(de_afisat)} accesari fata de {n} accesari cerute")
            de_afisat = de_afisat[-n:] if n > 0 else []
        else:
            erori.append("Parametrul 'ultimele' trebuie sa fie un numar intreg.")
    # ---

    # --- Laborator 2, task 1, cer: 2, 3 (parametrul accesari: nr / detalii)
    optiuni_accesari = request.GET.getlist("accesari")
    arata_nr = "nr" in optiuni_accesari
    arata_detalii = "detalii" in optiuni_accesari
    # ---

    # --- Laborator 2, task 1, cer: 4 (parametrul tabel: tot / lista de proprietati)
    coloane = None
    tabel = request.GET.get("tabel")
    if tabel is not None:
        if tabel == "tot":
            coloane = PROPRIETATI_ACCESARE
        else:
            cerute = [c.strip() for c in tabel.split(",") if c.strip()]
            for c in cerute:
                if c not in PROPRIETATI_ACCESARE:
                    erori.append(f"Coloana '{c}' nu exista.")
            coloane = [c for c in cerute if c in PROPRIETATI_ACCESARE]
    randuri = None
    if coloane:
        randuri = []
        for acc in de_afisat:
            rand = []
            for c in coloane:
                valoare = getattr(acc, c)           # citeste proprietatea dupa nume
                if c == "data":
                    valoare = valoare.strftime("%d.%m.%Y %H:%M:%S")
                rand.append(valoare)
            randuri.append(rand)
    # ---

    # --- Laborator 2, task 1, cer: 5 (pagina cea mai mult / cea mai putin accesata)
    contor = Counter(acc.cale for acc in toate)     # {cale: numar_accesari}
    cea_mai_accesata = contor.most_common(1)[0]
    cea_mai_putin = min(contor.items(), key=lambda pereche: pereche[1])
    # ---

    return render(request, "aplicatie_exemplu/log.html", {
        "accesari": de_afisat,
        "erori": erori,
        "nr_total": len(toate),
        "arata_nr": arata_nr,
        "arata_detalii": arata_detalii,
        "coloane": coloane,
        "randuri": randuri,
        "parametri_primiti": list(request.GET.keys()),      # cer: 3 (sectiunea Parametri)
        "cea_mai_accesata": cea_mai_accesata,
        "cea_mai_putin": cea_mai_putin,
    })
# ---


# --- Laborator 2, task 1, cer: 5 (ruta re_path /accesare[id])
def detaliu_accesare(request, id):
    for acc in Accesare.lista_accesari:
        if acc.id == int(id):
            return render(request, "aplicatie_exemplu/accesare.html", {"acc": acc})
    raise Http404("Nu exista accesarea cu acest id.")
# ---


# --- Laborator 8, task 1, cer: 3, 4, 5
def raspuns_403(request, titlu="", mesaj_personalizat=""):
    # cer 5: numaram in sesiune de cate ori a ajuns userul pe o pagina 403
    nr_403 = request.session.get("nr_403", 0) + 1
    request.session["nr_403"] = nr_403
    logger.warning(f"Acces interzis (403) la {request.path} de la IP {request.ip_client}.")
    return HttpResponseForbidden(render(request, "aplicatie_exemplu/403.html", {
        "titlu": titlu,
        "mesaj_personalizat": mesaj_personalizat,
        "nr_403": nr_403,
        "n_max_403": settings.N_MAX_403,
    }))


# ruta de test /interzis: duce direct la pagina 403
def interzis(request):
    return raspuns_403(
        request,
        mesaj_personalizat="Aceasta este o pagină de test pentru eroarea 403.",
    )
# ---


# --- Laborator 5, task 4, cer: 1, 3, 10
def adauga_produs(request):
    # --- Laborator 8, task 2, cer: 3 (foloseste template-ul 403 din Laborator 8, task 1)
    if not request.user.has_perm('aplicatie_exemplu.add_produs'):
        return raspuns_403(
            request,
            titlu="Eroare adaugare produse",
            mesaj_personalizat="Nu ai voie să adaugi încălțăminte.",
        )
    # ---

    if request.method == 'POST':
        form = ProdusModelForm(request.POST)
        if form.is_valid():
            # --- Laborator 5, task 4, cer: 10 (salvare cu commit=False)
            produs = form.save(commit=False)
            # --- Laborator 5, task 4, cer: 3 (coloanele pret si in_stoc se calculeaza din campurile aditionale)
            pret_ach = form.cleaned_data['pret_achizitie']
            adaos = form.cleaned_data['adaos_procent']
            produs.pret = (pret_ach * (Decimal('1') + Decimal(adaos) / Decimal('100'))).quantize(Decimal('0.01'))
            produs.in_stoc = produs.stoc > 0
            # ---
            # --- Laborator 7, task 4 (nivel CRITICAL - locul 2: produsul nu se poate salva in baza de date)
            try:
                produs.save()
                form.save_m2m()      # dupa commit=False, relatiile many-to-many se salveaza separat
            except DatabaseError as e:
                logger.critical(f"Produsul {produs.cod_produs} nu a putut fi salvat în baza de date: {e}")
                messages.error(request, "Eroare gravă la salvarea produsului. Eroarea a fost înregistrată în log.")
                return render(request, 'aplicatie_exemplu/adauga_produs.html', {'form': form})
            # ---
            # --- Laborator 7, task 4 (nivel INFO - locul 1)
            logger.info(f"Produs nou adăugat: {produs.nume} (preț={produs.pret} RON).")
            # ---
            messages.success(
                request,
                f"Produsul «{produs.nume}» a fost adăugat cu succes la prețul calculat de {produs.pret} RON!",
            )
            return redirect(produs.get_absolute_url())
        else:
            messages.error(request, "Nu s-a putut salva produsul. Corectați erorile din formular.")
    else:
        form = ProdusModelForm()

    return render(request, 'aplicatie_exemplu/adauga_produs.html', {'form': form})
# ---


# --- Laborator 6, task 2, cer: 5
def _salveaza_date_user_in_sesiune(request, user):
    """Salvează datele utilizatorului (și ale profilului, dacă există) în sesiune."""
    date_user = {
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'telefon': user.telefon,
        'tara': user.tara,
        'judet': user.judet,
        'localitate': user.localitate,
        'strada': user.strada,
    }
    date_profil = None
    try:
        p = user.profil
        date_profil = {
            'data_nasterii': str(p.data_nasterii) if p.data_nasterii else '',
            'marime_preferata': p.marime_preferata if p.marime_preferata is not None else '',
            'bio': p.bio,
        }
    except Profil.DoesNotExist:
        date_profil = None

    request.session['date_user'] = date_user
    request.session['date_profil'] = date_profil
# ---


# --- Laborator 6, task 2, cer: 3
def inregistrare_view(request):
    if request.method == 'POST':
        form = InregistrareForm(request.POST)
        if form.is_valid():
            user = form.save()
            dn = form.cleaned_data.get('data_nasterii')
            marime = form.cleaned_data.get('marime_preferata')
            bio = (form.cleaned_data.get('bio') or '').strip()
            if dn or marime is not None or bio:
                Profil.objects.create(
                    utilizator=user,
                    data_nasterii=dn,
                    marime_preferata=marime,
                    bio=bio,
                )
            # --- Laborator 7, task 4 (nivel INFO - locul 2)
            logger.info(f"Utilizator nou înregistrat: {user.username} ({user.email}).")
            # ---
            messages.success(request, "Contul a fost creat cu succes! Te poți autentifica acum.")
            return redirect('login')
        else:
            messages.error(request, "Formularul de înregistrare conține erori.")
    else:
        form = InregistrareForm()
    return render(request, 'aplicatie_exemplu/inregistrare.html', {'form': form})
# ---


# --- Laborator 6, task 2, cer: 4, 5
def login_view(request):
    if request.method == 'POST':
        form = LoginPersonalizatForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if form.cleaned_data.get('tine_ma_minte'):
                request.session.set_expiry(24 * 60 * 60)   # sesiunea expira dupa o zi (in secunde)
            else:
                request.session.set_expiry(0)              # sesiunea expira la inchiderea browserului

            _salveaza_date_user_in_sesiune(request, user)
            # --- Laborator 7, task 4 (nivel INFO - locul 3)
            logger.info(f"Utilizator autentificat: {user.username}.")
            # ---
            messages.success(request, f"Bine ai revenit, {user.username}!")
            return redirect('profil')
        else:
            # --- Laborator 7, task 4 (nivel WARNING - locul 2)
            logger.warning(f"Tentativă eșuată de autentificare de la IP {request.ip_client}.")
            # ---
            messages.error(request, "Username sau parolă incorectă.")
    else:
        form = LoginPersonalizatForm()
    return render(request, 'aplicatie_exemplu/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Te-ai deconectat cu succes.")
    return redirect('index')
# ---


# --- Laborator 6, task 2, cer: 5
@login_required(login_url='login')
def profil_view(request):
    if 'date_user' not in request.session:
        _salveaza_date_user_in_sesiune(request, request.user)
    return render(request, 'aplicatie_exemplu/profil.html', {
        'date_user': request.session.get('date_user'),
        'date_profil': request.session.get('date_profil'),
    })


@login_required(login_url='login')
def editare_profil_view(request):
    user = request.user
    try:
        profil_existent = user.profil
    except Profil.DoesNotExist:
        profil_existent = None

    if request.method == 'POST':
        form = EditareDateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            dn = form.cleaned_data.get('data_nasterii')
            marime = form.cleaned_data.get('marime_preferata')
            bio = (form.cleaned_data.get('bio') or '').strip()

            if profil_existent:
                profil_existent.data_nasterii = dn
                profil_existent.marime_preferata = marime
                profil_existent.bio = bio
                profil_existent.save()
            elif dn or marime is not None or bio:
                Profil.objects.create(
                    utilizator=user,
                    data_nasterii=dn,
                    marime_preferata=marime,
                    bio=bio,
                )

            _salveaza_date_user_in_sesiune(request, user)
            messages.success(request, "Datele tale au fost actualizate cu succes!")
            return redirect('profil')
        else:
            messages.error(request, "Verifică erorile din formular.")
    else:
        initial_profil = {}
        if profil_existent:
            initial_profil = {
                'data_nasterii': profil_existent.data_nasterii,
                'marime_preferata': profil_existent.marime_preferata,
                'bio': profil_existent.bio,
            }
        form = EditareDateForm(instance=user, initial=initial_profil)

    return render(request, 'aplicatie_exemplu/editare_profil.html', {'form': form})


@login_required(login_url='login')
def schimbare_parola_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Parola a fost schimbată cu succes!")
            return redirect('profil')
        else:
            messages.error(request, "Nu s-a putut schimba parola. Verifică erorile.")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'aplicatie_exemplu/schimbare_parola.html', {'form': form})
# ---


# --- Laborator 7, task 3, cer: 3 (nu face parte din taskurile prezentate)
def test_eroare_admin(request):
    try:
        raise ValueError("Eroare critică simulată în aplicație!")
    except Exception as e:
        # Laborator 7, task 4 (nivel ERROR - locul 3)
        logger.error(f"Eroare prinsă în test_eroare_admin: {e}")
        mail_admins(
            subject="Eroare în afișarea paginii",
            message=f"O eroare a apărut pe server: {e}",
            html_message=f"<p><strong>Eroare!!!</strong> O eroare a apărut pe server: {e}</p>",
            fail_silently=False,
        )
        return HttpResponse("Eroare înregistrată în log și trimisă administratorilor prin mail_admins().")
# ---


# --- Laborator 8, task 3, cer: 5 (nu face parte din taskurile prezentate; foloseste template-ul 403)
def oferta_speciala(request):
    if not request.user.has_perm('aplicatie_exemplu.vizualizeaza_oferta'):
        return raspuns_403(
            request,
            titlu="Eroare afisare oferta",
            mesaj_personalizat="Nu ai voie să vizualizezi oferta.",
        )

    return HttpResponse("<h2>Ofertă specială 50% reducere!</h2><p>Ai permisiunea vizualizeaza_oferta activă!</p>")
# ---


# --- Laborator 8, task 2, cer: 2 (nu face parte din taskurile prezentate)
def init_grupuri(request):
    grup_admin_prod, _ = Group.objects.get_or_create(name='Administratori_produse')
    perm_add = Permission.objects.filter(codename='add_produs').first()
    perm_change = Permission.objects.filter(codename='change_produs').first()
    perm_delete = Permission.objects.filter(codename='delete_produs').first()
    for p in [perm_add, perm_change, perm_delete]:
        if p:
            grup_admin_prod.permissions.add(p)

    grup_vip, _ = Group.objects.get_or_create(name='Clienti_VIP')
    perm_oferta = Permission.objects.filter(codename='vizualizeaza_oferta').first()
    if perm_oferta:
        grup_vip.permissions.add(perm_oferta)

    return HttpResponse("Grupurile Administratori_produse și Clienti_VIP au fost create și configurate cu permisiunile aferente!")
# ---