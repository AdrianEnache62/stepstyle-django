from datetime import datetime
import logging
import random
from decimal import Decimal
from django.conf import settings
from django.core.mail import mail_admins
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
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


# --- Laborator 7, task 4, cer: 2
logger = logging.getLogger('aplicatie_exemplu')
# ---


# --- Laborator 1, cer: 3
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
            # --- Laborator 7, task 4, cer: 1, 2
            logger.warning(f"Tentativă de modificare categorie în URL de la IP {request.ip_client}.")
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
    produse = Produs.objects.select_related('categorie', 'brand', 'imagine_principala').all()
    logger.debug(f"Listare produse accesată ({produse.count()} produse).")
    messages.debug(request, f"[DEBUG] Catalog încărcat: {produse.count()} produse în baza de date.")
    messages.info(request, "Poți sorta produsele sau filtra după taguri direct din această pagină.")
    return _randare_lista_produse(request, produse)
# ---


# --- Laborator 4, task QuerySets, cer: 7, 9
# --- Laborator 5, task 1, cer: 1
def produse_categorie(request, nume_categorie):
    try:
        categorie = Categorie.objects.get(nume=nume_categorie)
    except Categorie.DoesNotExist:
        logger.error(f"Categoria inexistentă accesată: {nume_categorie}")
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
    try:
        produs = (
            Produs.objects.select_related('categorie', 'brand', 'imagine_principala')
            .prefetch_related('marimi', 'materiale', 'promotii')
            .get(pk=pk)
        )
    except Produs.DoesNotExist:
        logger.error(f"Produs inexistent accesat: pk={pk}")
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

    return render(request, 'aplicatie_exemplu/detaliu_produs.html', {
        'produs': produs,
        'stoc_min': settings.STOC_MIN,
        'produse_similare': produse_similare,
    })
# ---


# --- Laborator 1, cer: 3, 4, 5, 6, 7, 9, 10
class Accesare:
    contor_id = 0
    lista_accesari = []

    def __init__(self, ip_client, url, cale, parametri={}):
        Accesare.contor_id += 1
        self.id = Accesare.contor_id
        self.ip_client = ip_client
        self.url = url
        self.cale = cale
        self.parametri = dict(parametri)
        self.data = datetime.now()
        Accesare.lista_accesari.append(self)

    def lista_parametri(self):
        rezultat = []
        for cheie, valoare in self.parametri.items():
            if valoare == "" or valoare is None:
                rezultat.append((cheie, None))
            else:
                rezultat.append((cheie, valoare))
        return rezultat

    def string_url(self):
        return self.url

    def pagina(self):
        return self.cale

    def calculeaza_data(self, tip=""):
        zi_sapt = ZILE_RO[self.data.weekday()]
        luna = LUNI_RO[self.data.month]
        ora = self.data.strftime("%H:%M:%S")

        if tip == "zi":
            rezultat = f"{zi_sapt}, {self.data.day} {luna} {self.data.year}"
        elif tip == "timp":
            rezultat = ora
        else:
            rezultat = f"{zi_sapt}, {self.data.day} {luna} {self.data.year}, {ora}"

        return f"<section><h2>Data si ora </h2><p>{rezultat}</p></section>"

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


# --- Laborator 1, cer: 2, 8, 9
def index(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)
    return render(request, "aplicatie_exemplu/index.html")
# ---


# --- Laborator 1, cer: 2, 8, 9, 10
def info(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)

    tip_data = request.GET.get("data", "")
    sectiune_data = accesare.calculeaza_data(tip_data)

    return render(request, "aplicatie_exemplu/info.html", {"sectiune_data": sectiune_data})
# ---


# --- Laborator 2, task 1, cer: 1, 7
# --- Laborator 2, task 2, cer: 7
def despre(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)
    return render(request, "aplicatie_exemplu/despre.html")
# ---


# --- Laborator 2, task 1, cer: 2, 3, 4, 5, 6, 7
def istoric(request):
    return render(request, "aplicatie_exemplu/istoric.html")


def ghid_marimi(request):
    return render(request, "aplicatie_exemplu/ghid_marimi.html")


def livrare_retur(request):
    return render(request, "aplicatie_exemplu/livrare_retur.html")


def cos_virtual(request):
    produse_cos = request.session.get("cos_virtual", [])
    return render(request, "aplicatie_exemplu/cos_virtual.html", {
        "produse_cos": produse_cos
    })


def log(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)
    return render(request, "aplicatie_exemplu/log.html", {
        "accesari": Accesare.lista_accesari
    })
# ---


# --- Laborator 2, task 1, cer: 6
# --- Laborator 2, task 2, cer: 10
def in_lucru(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.get_full_path(),
        cale=request.path,
        parametri=request.GET.dict()
    )
    print(accesare)
    return render(request, "aplicatie_exemplu/in_lucru.html")
# ---


# --- Laborator 2, task 1, cer: 9, 10
def afis_cod_promotional(request, cod):
    return HttpResponse(f"<b>Cod promoțional aplicat:</b> {cod}")
# ---


# --- Laborator 5, task 4, cer: 1, 3, 10
# --- Laborator 8, task 1, cer: 1
def adauga_produs(request):
    if not request.user.has_perm('aplicatie_exemplu.add_produs'):
        raspuns = render_to_string(
            'aplicatie_exemplu/403.html',
            {
                'mesaj_eroare': 'Nu ai permisiunea de a adăuga produse în catalog (aplicatie_exemplu.add_produs).',
            },
            request=request,
        )
        return HttpResponseForbidden(raspuns)

    if request.method == 'POST':
        form = ProdusModelForm(request.POST)
        if form.is_valid():
            produs = form.save(commit=False)
            pret_ach = form.cleaned_data['pret_achizitie']
            adaos = form.cleaned_data['adaos_procent']
            produs.pret = (pret_ach * (Decimal('1') + Decimal(adaos) / Decimal('100'))).quantize(Decimal('0.01'))
            produs.in_stoc = produs.stoc > 0
            produs.save()
            form.save_m2m()
            # --- Laborator 7, task 4, cer: 2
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


# --- Laborator 6, task Task, cer: 5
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


# --- Laborator 6, task Task, cer: 3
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
            # --- Laborator 7, task 4, cer: 2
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


# --- Laborator 6, task Task, cer: 4, 5
def login_view(request):
    if request.method == 'POST':
        form = LoginPersonalizatForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if form.cleaned_data.get('tine_ma_minte'):
                request.session.set_expiry(86400)
            else:
                request.session.set_expiry(0)

            _salveaza_date_user_in_sesiune(request, user)
            # --- Laborator 7, task 4, cer: 2
            logger.info(f"Utilizator autentificat: {user.username}.")
            # ---
            messages.success(request, f"Bine ai revenit, {user.username}!")
            return redirect('profil')
        else:
            logger.warning("Tentativă eșuată de autentificare.")
            messages.error(request, "Username sau parolă incorectă.")
    else:
        form = LoginPersonalizatForm()
    return render(request, 'aplicatie_exemplu/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Te-ai deconectat cu succes.")
    return redirect('index')
# ---


# --- Laborator 6, task Task, cer: 5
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


# --- Laborator 7, task 4, cer: 1, 2
def test_eroare_admin(request):
    try:
        raise ValueError("Eroare critică simulată în aplicație!")
    except Exception as e:
        logger.error(f"Eroare prinsă în test_eroare_admin: {e}")
        mail_admins(
            subject="Eroare în afișarea paginii",
            message=f"O eroare a apărut pe server: {e}",
            html_message=f"<p><strong>Eroare!!!</strong> O eroare a apărut pe server: {e}</p>",
            fail_silently=False,
        )
        return HttpResponse("Eroare înregistrată în log și trimisă administratorilor prin mail_admins().")
# ---


# --- Laborator 8, task 1, cer: 2, 3
def oferta_speciala(request):
    if not request.user.has_perm('aplicatie_exemplu.vizualizeaza_oferta'):
        raspuns = render_to_string(
            'aplicatie_exemplu/403.html',
            {
                'mesaj_eroare': 'Nu ai permisiunea de a vizualiza oferta specială (vizualizeaza_oferta).',
            },
            request=request,
        )
        return HttpResponseForbidden(raspuns)

    return HttpResponse("<h2>Ofertă specială 50% reducere!</h2><p>Ai permisiunea vizualizeaza_oferta activă!</p>")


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