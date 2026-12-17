from django.db import models
from django.urls import reverse
from django.contrib.postgres.fields import ArrayField
from django.contrib.auth.models import AbstractUser


# --- Laborator 3, task 1, cer: 1, 2, 4, 6, 7, 9
# --- Laborator 3, task 2, cer: 2
# --- Laborator 4, task QuerySets, cer: 8
class Categorie(models.Model):
    nume = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            'unique': "Există deja o categorie cu acest nume.",
            'blank': "Numele categoriei nu poate fi gol.",
            'max_length': "Numele categoriei nu poate depăși 100 de caractere.",
        },
    )
    icon = models.CharField(
        max_length=50,
        default='fa-shoe-prints',
        help_text="Clasă FontAwesome (ex: fa-running, fa-socks, fa-shoe-prints).",
    )
    descriere = models.TextField(null=True, blank=True)
    culoare = models.CharField(
        max_length=20,
        default='#333333',
        blank=True,
        help_text="Cod hex pentru eticheta categoriei (ex: #1a2b3c).",
    )
    # --- Laborator 2, task 3, cer: 2 (al cincilea atribut al categoriei, ales de noi)
    sezon = models.CharField(
        max_length=20,
        default='Tot anul',
        help_text="Sezonul recomandat pentru produsele din categorie (ex: Vară, Iarnă, Tot anul).",
    )
    # ---

    class Meta:
        ordering = ['nume']
        verbose_name = "Categorie"
        verbose_name_plural = "Categorii"
        # --- Laborator 8, task 3, cer: 1 (nu face parte din taskurile prezentate)
        permissions = [
            ("vizualizeaza_oferta", "Poate vizualiza oferta specială pentru clienți fideli"),
        ]
        # ---

    def __str__(self):
        return self.nume
# ---


# --- Laborator 3, task 1, cer: 1, 2, 3, 4, 9, 10, 12
# --- Laborator 3, task 2, cer: 2
class Brand(models.Model):
    nume = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            'unique': "Acest brand este deja înregistrat.",
            'blank': "Numele brandului este obligatoriu.",
        },
    )
    tara_origine = models.CharField(max_length=100)
    an_fondare = models.PositiveIntegerField(null=True, blank=True)
    website = models.URLField(
        null=True,
        blank=True,
        error_messages={
            'invalid': "Introduceți un URL valid (ex: https://www.exemplu.ro).",
        },
    )
    logo = models.ImageField(upload_to='branduri/', null=True, blank=True)

    class Meta:
        ordering = ['nume']
        verbose_name = "Brand"
        verbose_name_plural = "Branduri"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(an_fondare__gte=1800) | models.Q(an_fondare__isnull=True),
                name='an_fondare_valid',
                violation_error_message="Anul fondării trebuie să fie cel puțin 1800.",
            ),
        ]

    def __str__(self):
        return f"{self.nume} ({self.tara_origine})"
# ---


# --- Laborator 3, task 1, cer: 1, 12
# --- Laborator 3, task 2, cer: 2
class ImaginePrincipala(models.Model):
    imagine = models.ImageField(upload_to='produse/')
    alt_text = models.CharField(max_length=150, null=True, blank=True)

    class Meta:
        verbose_name = "Imagine principală"
        verbose_name_plural = "Imagini principale"

    def __str__(self):
        return self.alt_text if self.alt_text else self.imagine.name
# ---


# --- Laborator 3, task 1, cer: 2, 4, 7, 10
# --- Laborator 3, task 2, cer: 2
class Marime(models.Model):
    marime_eu = models.PositiveIntegerField(unique=True)
    lungime_talpa_cm = models.FloatField(
        help_text="Lungimea interioară a tălpii în centimetri (ex: 26.5).",
    )

    class Meta:
        ordering = ['marime_eu']
        verbose_name = "Mărime"
        verbose_name_plural = "Mărimi"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(marime_eu__gte=16) & models.Q(marime_eu__lte=52),
                name='marime_eu_valida',
                violation_error_message="Mărimea EU trebuie să fie între 16 și 52.",
            ),
            models.CheckConstraint(
                condition=models.Q(lungime_talpa_cm__gt=0),
                name='lungime_talpa_pozitiva',
                violation_error_message="Lungimea tălpii trebuie să fie un număr pozitiv.",
            ),
        ]

    def __str__(self):
        return f"EU {self.marime_eu} ({self.lungime_talpa_cm} cm)"
# ---


# --- Laborator 3, task 1, cer: 2, 4, 6
# --- Laborator 3, task 2, cer: 2
class Material(models.Model):
    nume = models.CharField(max_length=100, unique=True)
    rezistent_apa = models.BooleanField(default=False)

    class Meta:
        ordering = ['nume']
        verbose_name = "Material"
        verbose_name_plural = "Materiale"

    def __str__(self):
        return self.nume
# ---


# --- Laborator 3, task 1, cer: 4, 6, 7, 9, 10
# --- Laborator 3, task 2, cer: 2
class Promotie(models.Model):
    nume = models.CharField(max_length=120)
    procent_reducere = models.PositiveIntegerField(
        default=10,
        help_text="Procentul de reducere aplicat, între 1 și 90.",
        error_messages={
            'invalid': "Introduceți un număr întreg valid pentru procentul de reducere.",
        },
    )
    data_inceput = models.DateField()
    data_sfarsit = models.DateField()

    class Meta:
        ordering = ['-data_inceput']
        verbose_name = "Promoție"
        verbose_name_plural = "Promoții"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(procent_reducere__gte=1) & models.Q(procent_reducere__lte=90),
                name='procent_reducere_valid',
                violation_error_message="Procentul de reducere trebuie să fie între 1% și 90%.",
            ),
        ]

    def __str__(self):
        return f"{self.nume} (-{self.procent_reducere}%)"
# ---


# --- Laborator 3, task 1, cer: 1, 2, 4, 5, 6, 7, 8, 9, 10, 11
# --- Laborator 3, task 2, cer: 2
# --- Laborator 4, task QuerySets, cer: 2, 4
# --- Laborator 9, task 1 (get_absolute_url si data_adaugarii sunt folosite de GenericSitemap)
class Produs(models.Model):
    class GenChoices(models.TextChoices):
        BARBATI = 'barbati', 'Bărbați'
        FEMEI = 'femei', 'Femei'
        COPII = 'copii', 'Copii'
        UNISEX = 'unisex', 'Unisex'

    nume = models.CharField(max_length=100)
    # --- Laborator 4, task QuerySets, cer: 4
    stoc = models.PositiveIntegerField(default=10)
    taguri = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True,
        help_text="Cuvinte cheie separate prin virgulă (ex: sport, piele, vara).",
    )
    # ---
    cod_produs = models.CharField(
        max_length=50,
        unique=True,
        help_text="Cod unic intern al produsului (ex: NK-AIR-001).",
        error_messages={
            'unique': "Există deja un produs cu acest cod.",
            'blank': "Codul produsului este obligatoriu.",
            'max_length': "Codul produsului nu poate depăși 50 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Prețul de vânzare în RON (valoare pozitivă).",
        error_messages={
            'invalid': "Introduceți un preț valid (ex: 249.99).",
            'max_digits': "Prețul nu poate depăși 8 cifre în total.",
            'max_decimal_places': "Prețul poate avea maxim 2 zecimale.",
        },
    )
    gen = models.CharField(
        max_length=10,
        choices=GenChoices.choices,
        default=GenChoices.UNISEX,
    )
    in_stoc = models.BooleanField(default=True)
    data_adaugarii = models.DateTimeField(auto_now_add=True)

    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name='produse',
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produse',
    )
    imagine_principala = models.OneToOneField(
        ImaginePrincipala,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produs',
    )
    marimi = models.ManyToManyField(Marime, blank=True, related_name='produse')
    materiale = models.ManyToManyField(Material, blank=True, related_name='produse')
    promotii = models.ManyToManyField(Promotie, blank=True, related_name='produse')

    class Meta:
        ordering = ['nume']
        verbose_name = "Produs"
        verbose_name_plural = "Produse"
        # --- Laborator 3, task 1, cer: 10
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name='pret_pozitiv',
                violation_error_message="Prețul produsului trebuie să fie strict pozitiv.",
            ),
        ]
        # ---
        # --- Laborator 3, task 1, cer: 11
        indexes = [
            models.Index(fields=['nume'], name='produs_nume_idx'),
            models.Index(fields=['pret'], name='produs_pret_idx'),
            models.Index(fields=['gen', 'in_stoc'], name='produs_gen_stoc_idx'),
        ]
        # ---

    # --- Laborator 4, task QuerySets, cer: 2 / Laborator 9, task 1 (adresa paginii proprii a produsului)
    def get_absolute_url(self):
        return reverse("detaliu_produs", args=[self.pk])
    # ---

    def __str__(self):
        return f"{self.nume} ({self.cod_produs}) - {self.pret} RON"
# ---


# --- Laborator 5, task 3, cer: 1 (departamente, folosite si in Laborator 6 pentru Angajat)
class Departament(models.Model):
    nume = models.CharField(max_length=100, unique=True)
    sef = models.ForeignKey(
        'Angajat',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='departamente_conduse',
    )

    class Meta:
        verbose_name = "Departament"
        verbose_name_plural = "Departamente"

    def __str__(self):
        return self.nume


class TipMesaj(models.Model):
    nume = models.CharField(max_length=50, unique=True)
    min_zile_asteptare = models.PositiveIntegerField(default=2)
    departamente = models.ManyToManyField(Departament, related_name='tipuri_mesaje')

    class Meta:
        verbose_name = "Tip mesaj"
        verbose_name_plural = "Tipuri mesaje"

    def __str__(self):
        return f"{self.nume} (min {self.min_zile_asteptare} zile)"
# ---


# --- Laborator 6, task 2, cer: 2 (utilizator personalizat: User-ul implicit + 5 campuri suplimentare)
class CustomUser(AbstractUser):
    telefon = models.CharField(max_length=20, blank=True, default='')
    tara = models.CharField(max_length=100, blank=True, default='România')
    judet = models.CharField(max_length=100, blank=True, default='')
    localitate = models.CharField(max_length=100, blank=True, default='')
    strada = models.CharField(max_length=200, blank=True, default='')

    class Meta:
        verbose_name = "Utilizator"
        verbose_name_plural = "Utilizatori"

    def __str__(self):
        return self.username


# --- Laborator 6, task 2, cer: 2, 3 (campurile optionale ale utilizatorului; relatie one-to-one cu CustomUser)
class Profil(models.Model):
    utilizator = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='profil',
    )
    data_nasterii = models.DateField(null=True, blank=True)
    marime_preferata = models.PositiveIntegerField(null=True, blank=True)
    bio = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profile"

    def __str__(self):
        return f"Profil: {self.utilizator.username}"
# ---


# --- Laborator 6, task 2, cer: 2 (Angajat, Comanda, ProdusComanda, Review, Voucher, ProdusFavorit)
class Angajat(models.Model):
    utilizator = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='angajat')
    departament = models.ForeignKey(Departament, on_delete=models.SET_NULL, null=True, related_name='angajati')
    functie = models.CharField(max_length=80)
    salariu = models.DecimalField(max_digits=8, decimal_places=2)
    data_angajarii = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "Angajat"
        verbose_name_plural = "Angajați"

    def __str__(self):
        return f"{self.utilizator.username} - {self.functie}"


class Comanda(models.Model):
    STATUS_CHOICES = [
        ('noua', 'Nouă'),
        ('procesare', 'În procesare'),
        ('expediata', 'Expediată'),
        ('livrata', 'Livrată'),
        ('anulata', 'Anulată'),
    ]
    utilizator = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comenzi')
    produse = models.ManyToManyField(Produs, through='ProdusComanda', related_name='comenzi')
    data_inregistrare = models.DateTimeField(auto_now_add=True)
    prin_curier = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='noua')
    adresa_livrare = models.CharField(max_length=200)

    class Meta:
        verbose_name = "Comandă"
        verbose_name_plural = "Comenzi"

    def __str__(self):
        return f"Comanda #{self.pk} ({self.utilizator.username})"


class ProdusComanda(models.Model):
    comanda = models.ForeignKey(Comanda, on_delete=models.CASCADE)
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE)
    cantitate = models.PositiveIntegerField(default=1)      # numarul de bucati din produs in comanda

    class Meta:
        unique_together = ('comanda', 'produs')
        verbose_name = "Produs din comandă"
        verbose_name_plural = "Produse din comenzi"

    def __str__(self):
        return f"{self.cantitate} x {self.produs.nume} (comanda #{self.comanda.pk})"


class Review(models.Model):
    utilizator = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviewuri')
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE, related_name='reviewuri')
    rating = models.PositiveSmallIntegerField()
    comentariu = models.TextField()
    data_adaugare = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Review"
        verbose_name_plural = "Review-uri"

    def __str__(self):
        return f"Review {self.rating}/5 - {self.produs.nume}"


class Voucher(models.Model):
    utilizator = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='vouchere')
    cod = models.CharField(max_length=30, unique=True)
    procent_reducere = models.PositiveSmallIntegerField()
    data_expirare = models.DateField()
    folosit = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Voucher"
        verbose_name_plural = "Vouchere"

    def __str__(self):
        return f"{self.cod} (-{self.procent_reducere}%)"


class ProdusFavorit(models.Model):
    utilizator = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='favorite')
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE, related_name='favorit_de')
    data_adaugare = models.DateTimeField(auto_now_add=True)
    notita = models.CharField(max_length=150, blank=True, default='')

    class Meta:
        unique_together = ('utilizator', 'produs')
        verbose_name = "Produs favorit"
        verbose_name_plural = "Produse favorite"

    def __str__(self):
        return f"{self.utilizator.username} ❤ {self.produs.nume}"
# ---