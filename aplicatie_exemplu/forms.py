import re
from datetime import date
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
from django import forms
from .models import Categorie, Brand, Marime, Material, Promotie, Produs
from decimal import Decimal


# --- Laborator 5, task 2, cer: 1, 2, 4, 6
class FiltruProduseForm(forms.Form):
    nume = forms.CharField(
        required=False,
        label="Nume produs",
        widget=forms.TextInput(attrs={'placeholder': 'Caută după nume...'}),
    )
    cod_produs = forms.CharField(
        required=False,
        label="Cod produs",
        widget=forms.TextInput(attrs={'placeholder': 'Ex: NK-AM90'}),
    )
    pret_min = forms.DecimalField(
        required=False,
        label="Preț minim (RON)",
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': '0'}),
    )
    pret_max = forms.DecimalField(
        required=False,
        label="Preț maxim (RON)",
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': '2000'}),
    )
    stoc_min_filtru = forms.IntegerField(
        required=False,
        label="Stoc minim",
        widget=forms.NumberInput(attrs={'placeholder': '0'}),
    )
    in_stoc = forms.ChoiceField(
        required=False,
        label="Disponibilitate",
        choices=[('', 'Toate'), ('da', 'În stoc'), ('nu', 'Epuizat')],
    )
    gen = forms.ChoiceField(
        required=False,
        label="Gen",
        choices=[('', 'Toate')] + list(Produs._meta.get_field('gen').choices),
    )
    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all(),
        required=False,
        empty_label="Toate categoriile",
        label="Categorie",
    )
    brand = forms.ModelChoiceField(
        queryset=Brand.objects.all(),
        required=False,
        empty_label="Toate brandurile",
        label="Brand",
    )
    marime = forms.ModelChoiceField(
        queryset=Marime.objects.all(),
        required=False,
        empty_label="Orice mărime",
        label="Mărime",
    )
    material = forms.ModelChoiceField(
        queryset=Material.objects.all(),
        required=False,
        empty_label="Orice material",
        label="Material",
    )
    promotie = forms.ModelChoiceField(
        queryset=Promotie.objects.all(),
        required=False,
        empty_label="Orice promoție",
        label="Promoție",
    )
    data_dupa = forms.DateField(
        required=False,
        label="Adăugat după data",
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    tag_filtru = forms.CharField(
        required=False,
        label="Tag",
        widget=forms.TextInput(attrs={'placeholder': 'Ex: piele'}),
    )
    # --- Laborator 5, task 2, cer: 7, 8
    prod_per_pag = forms.ChoiceField(
        required=False,
        label="Produse / pagină",
        choices=[('6', '6'), ('12', '12'), ('18', '18')],
        initial='6',
    )
    coloane = forms.ChoiceField(
        required=False,
        label="Coloane afișare",
        choices=[('1', '1 coloană'), ('2', '2 coloane'), ('3', '3 coloane')],
        initial='3',
    )
    # ---

    # --- Laborator 5, task 2, cer: 9
    def __init__(self, *args, categorie_fixa=None, **kwargs):
        super().__init__(*args, **kwargs)
        if categorie_fixa is not None:
            self.fields['categorie'].initial = categorie_fixa.pk
            self.fields['categorie'].widget = forms.HiddenInput(
                attrs={'readonly': 'readonly'}
            )
    # ---

    # --- Laborator 5, task 2, cer: 5
    def clean_pret_min(self):
        val = self.cleaned_data.get('pret_min')
        if val is not None and val < 0:
            raise forms.ValidationError("Prețul minim nu poate fi un număr negativ.")
        return val

    def clean_pret_max(self):
        val = self.cleaned_data.get('pret_max')
        if val is not None and val < 0:
            raise forms.ValidationError("Prețul maxim nu poate fi un număr negativ.")
        return val

    def clean_stoc_min_filtru(self):
        val = self.cleaned_data.get('stoc_min_filtru')
        if val is not None and val < 0:
            raise forms.ValidationError("Stocul minim trebuie să fie cel puțin 0.")
        return val

    def clean_data_dupa(self):
        val = self.cleaned_data.get('data_dupa')
        if val is not None and val > date.today():
            raise forms.ValidationError("Nu poți filtra produse adăugate în viitor.")
        return val

    def clean(self):
        cleaned = super().clean()
        p_min = cleaned.get('pret_min')
        p_max = cleaned.get('pret_max')
        if p_min is not None and p_max is not None and p_min > p_max:
            raise forms.ValidationError(
                "Prețul minim nu poate fi mai mare decât prețul maxim."
            )
        return cleaned
    # ---
# ---


# --- Laborator 5, task 4, cer: 7, 8 (functii de validare definite extern, date prin parametrul validators)
def valideaza_fara_caractere_interzise(value):
    """Validator extern 1 (folosit pe două câmpuri: nume și descriere)."""
    if value and any(ch in value for ch in ('@', '#', '$', '%', '^')):
        raise ValidationError("Textul nu poate conține caractere speciale (@, #, $, %, ^).")


def valideaza_lungime_minima_3(value):
    """Validator extern 2 (aplicat împreună cu primul pe câmpul nume, în ordine specifică)."""
    if value and len(value.strip()) < 3:
        raise ValidationError("Valoarea trebuie să aibă cel puțin 3 caractere.")
# ---


# --- Laborator 5, task 4, cer: 1, 2, 3, 4, 8, 9
class ProdusModelForm(forms.ModelForm):
    # --- Laborator 5, task 4, cer: 7 (ordinea din lista validators = ordinea in care se aplica functiile)
    nume = forms.CharField(
        max_length=100,
        label="Denumire produs încălțăminte",
        validators=[valideaza_lungime_minima_3, valideaza_fara_caractere_interzise],
        error_messages={
            'required': 'Denumirea produsului este obligatorie.',
            'max_length': 'Denumirea produsului este prea lungă.',
        },
    )
    descriere = forms.CharField(
        required=False,
        label="Descriere",
        widget=forms.Textarea(attrs={'rows': 4}),
        validators=[valideaza_fara_caractere_interzise],
    )
    # ---

    # --- Laborator 5, task 4, cer: 3 (inputuri aditionale, care nu exista in tabel; din ele se calculeaza coloana pret)
    pret_achizitie = forms.DecimalField(
        label="Preț de achiziție de la furnizor (RON)",
        max_digits=8,
        decimal_places=2,
        help_text="Introduceți prețul de bază plătit furnizorului (fără adaos).",
        error_messages={
            'required': 'Prețul de achiziție este obligatoriu.',
            'invalid': 'Introduceți o sumă numerică validă pentru prețul de achiziție.',
        },
    )
    adaos_procent = forms.IntegerField(
        label="Adaos comercial (%)",
        help_text="Procentul de adaos adăugat la prețul de achiziție (între 5% și 200%).",
        error_messages={
            'required': 'Procentul de adaos comercial este obligatoriu.',
            'invalid': 'Introduceți un număr întreg valid pentru adaos.',
        },
    )
    # ---

    class Meta:
        # --- Laborator 5, task 4, cer: 1, 2 (modelul + coloanele afisate; lipsesc pret, in_stoc, taguri, imagine, promotii)
        model = Produs
        fields = [
            'nume',
            'cod_produs',
            'descriere',
            'stoc',
            'gen',
            'categorie',
            'brand',
            'marimi',
            'materiale',
        ]
        # --- Laborator 5, task 4, cer: 4 (etichete personalizate)
        labels = {
            'cod_produs': 'Cod unic SKU',
            'stoc': 'Cantitate inițială în stoc',
        }
        # --- Laborator 5, task 4, cer: 9 (help_text)
        help_texts = {
            'cod_produs': 'Format recomandat: XX-YYYY-001 (doar litere mari, cifre și cratimă).',
            'stoc': 'Dacă stocul este 0, produsul va fi marcat automat ca epuizat.',
        }
        # --- Laborator 5, task 4, cer: 8 (mesaje de eroare personalizate)
        error_messages = {
            'categorie': {
                'required': 'Alegeți categoria produsului.',
                'invalid_choice': 'Categoria aleasă nu există.',
            },
            'cod_produs': {
                'required': 'Codul unic al produsului este obligatoriu.',
                'unique': 'Există deja un produs cu acest cod unic în baza de date.',
            },
            'stoc': {
                'required': 'Introduceți cantitatea disponibilă în stoc.',
                'invalid': 'Stocul trebuie să fie un număr întreg.',
            },
        }

    # --- Laborator 5, task 4, cer: 5 (validare proprie pe camp: metode clean_<numeCamp>)
    def clean_pret_achizitie(self):
        val = self.cleaned_data.get('pret_achizitie')
        if val is not None and val <= 0:
            raise ValidationError("Prețul de achiziție trebuie să fie strict mai mare decât 0 RON.")
        return val

    def clean_adaos_procent(self):
        val = self.cleaned_data.get('adaos_procent')
        if val is not None and not (5 <= val <= 200):
            raise ValidationError("Adaosul comercial trebuie să fie cuprins între 5% și 200%.")
        return val

    def clean_cod_produs(self):
        cod = self.cleaned_data.get('cod_produs', '').strip()
        if not re.fullmatch(r'[A-Z0-9\-]+', cod):
            raise ValidationError("Codul produsului trebuie să conțină doar litere mari, cifre și cratimă.")
        return cod
    # ---

    # --- Laborator 5, task 4, cer: 6 (validare la nivelul intregului formular: pret_achizitie + adaos_procent)
    def clean(self):
        cleaned = super().clean()
        pret_ach = cleaned.get('pret_achizitie')
        adaos = cleaned.get('adaos_procent')
        if pret_ach is not None and adaos is not None:
            pret_final = pret_ach * (Decimal('1') + Decimal(adaos) / Decimal('100'))
            if pret_final > Decimal('5000'):
                raise ValidationError(
                    f"Prețul final calculat ({pret_final:.2f} RON) depășește plafonul maxim de 5000 RON al magazinului."
                )
        return cleaned
    # ---
# ---


# --- Laborator 6, task 2, cer: 3
class InregistrareForm(UserCreationForm):
    # Câmpuri opționale din Profil
    data_nasterii = forms.DateField(
        required=False,
        label="Data nașterii (opțional)",
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    marime_preferata = forms.IntegerField(
        required=False,
        min_value=18,
        max_value=52,
        label="Mărime preferată EU (opțional)",
    )
    bio = forms.CharField(
        required=False,
        label="Despre mine / Bio (opțional)",
        widget=forms.Textarea(attrs={'rows': 3}),
    )

    class Meta:
        model = CustomUser
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'telefon',
            'tara',
            'judet',
            'localitate',
            'strada',
            'password1',
            'password2',
        ]
        labels = {
            'first_name': 'Prenume',
            'last_name': 'Nume',
            'email': 'E-mail',
            'telefon': 'Telefon',
            'tara': 'Țară',
            'judet': 'Județ',
            'localitate': 'Localitate',
            'strada': 'Stradă',
        }

    def clean_telefon(self):
        tel = (self.cleaned_data.get('telefon') or '').strip()
        if tel and not re.fullmatch(r'\+?\d{10,15}', tel):
            raise ValidationError("Telefonul trebuie să conțină 10-15 cifre (opțional cu '+' la început).")
        return tel

    def clean_tara(self):
        tara = (self.cleaned_data.get('tara') or '').strip()
        if len(tara) < 2 or not re.fullmatch(r'[A-Za-zĂÂÎȘȚăâîșț\s\-]+', tara):
            raise ValidationError("Țara trebuie să conțină doar litere (minim 2 caractere).")
        return tara

    def clean_judet(self):
        judet = (self.cleaned_data.get('judet') or '').strip()
        if judet:
            if not judet[0].isupper():
                raise ValidationError("Județul trebuie să înceapă cu literă mare.")
            if not re.fullmatch(r'[A-Za-zĂÂÎȘȚăâîșț\s\-]+', judet):
                raise ValidationError("Județul poate conține doar litere, spații și cratime.")
        return judet
# ---


# --- Laborator 6, task 2, cer: 4
class LoginPersonalizatForm(AuthenticationForm):
    tine_ma_minte = forms.BooleanField(
        required=False,
        label="Ține-mă logat timp de 1 zi",
    )
# ---


# --- Laborator 6, task 2, cer: 5
class EditareDateForm(forms.ModelForm):
    data_nasterii = forms.DateField(
        required=False,
        label="Data nașterii",
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    marime_preferata = forms.IntegerField(
        required=False,
        min_value=18,
        max_value=52,
        label="Mărime preferată EU",
    )
    bio = forms.CharField(
        required=False,
        label="Despre mine / Bio",
        widget=forms.Textarea(attrs={'rows': 3}),
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'telefon', 'tara', 'judet', 'localitate', 'strada']
        labels = {
            'first_name': 'Prenume',
            'last_name': 'Nume',
            'email': 'E-mail',
            'telefon': 'Telefon',
            'tara': 'Țară',
            'judet': 'Județ',
            'localitate': 'Localitate',
            'strada': 'Stradă',
        }
# ---