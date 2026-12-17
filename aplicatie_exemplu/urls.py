from django.urls import path, re_path
from . import views

urlpatterns = [
    # --- Laborator 1, cer: 2, 3, 10
    path("", views.index, name="index"),
    path("info/", views.info, name="info"),
    # ---

    # --- Laborator 2, task 1, cer: 1, 5
    path("log/", views.log, name="log"),
    path("despre/", views.despre, name="despre"),
    path("istoric/", views.istoric, name="istoric"),
    # ruta cu expresie regulata: /accesare1, /accesare25 ... (\d+ = una sau mai multe cifre)
    re_path(r"^accesare(?P<id>\d+)/?$", views.detaliu_accesare, name="accesare"),
    # ---

    # --- Laborator 2, task 2, cer: 1, 9
    path("ghid-marimi/", views.ghid_marimi, name="ghid_marimi"),
    path("livrare-retur/", views.livrare_retur, name="livrare_retur"),
    path("cos-virtual/", views.cos_virtual, name="cos_virtual"),
    # pagina de contact nu este inca implementata -> randeaza in_lucru.html
    path("contact/", views.in_lucru, name="contact"),
    # ---

    # --- Laborator 4, task QuerySets, cer: 1, 2, 7
    path("produse/", views.lista_produse, name="produse"),
    path("produs/<int:pk>/", views.detaliu_produs, name="detaliu_produs"),
    path("categorii/<str:nume_categorie>/", views.produse_categorie, name="produse_categorie"),
    # ---

    # --- Laborator 5, task 4, cer: 1
    path("adauga-produs/", views.adauga_produs, name="adauga_produs"),
    # ---

    # --- Laborator 6, task 2, cer: 3, 4, 5
    path("inregistrare/", views.inregistrare_view, name="inregistrare"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profil/", views.profil_view, name="profil"),
    path("profil/editare/", views.editare_profil_view, name="editare_profil"),
    path("profil/schimbare-parola/", views.schimbare_parola_view, name="schimbare_parola"),
    # ---

    # --- Laborator 8, task 1 (ruta de test pentru pagina 403)
    path("interzis/", views.interzis, name="interzis"),
    # ---

    # --- Rute din taskuri care NU fac parte din prezentare (Laborator 7 task 3, Laborator 8 task 2 si 3)
    path("test-eroare/", views.test_eroare_admin, name="test_eroare_admin"),
    path("oferta/", views.oferta_speciala, name="oferta_speciala"),
    path("init-grupuri/", views.init_grupuri, name="init_grupuri"),
    # ---
]
