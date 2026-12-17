@ECHO OFF
REM --- Laborator 6, task 2, cer: 1
REM Script batch care face backup-ul bazei de date: genereaza comenzi INSERT
REM pentru toate tabelele proprii (cele provenite din modelele din models.py).

SET PATH=%PATH%;C:\Program Files\PostgreSQL\18\bin
SET BACKUP_FILE=backup_inserts.sql

REM stergem backup-ul vechi, pentru ca mai jos adaugam la fisier cu >>
IF EXIST %BACKUP_FILE% DEL %BACKUP_FILE%

REM parola userului bazei de date, ca sa nu mai fie ceruta la fiecare tabel
SET PGPASSWORD=parola_stepstyle

ECHO Realizam procesarea tabelelor

REM Ordinea conteaza la restaurare: intai tabelele de care depind celelalte (chei straine).
REM Numele unui tabel = numele aplicatiei + "_" + numele modelului.
(FOR %%t IN (
    "aplicatie_exemplu_categorie"
    "aplicatie_exemplu_brand"
    "aplicatie_exemplu_imagineprincipala"
    "aplicatie_exemplu_marime"
    "aplicatie_exemplu_material"
    "aplicatie_exemplu_promotie"
    "aplicatie_exemplu_produs"
    "aplicatie_exemplu_produs_marimi"
    "aplicatie_exemplu_produs_materiale"
    "aplicatie_exemplu_produs_promotii"
    "aplicatie_exemplu_customuser"
    "aplicatie_exemplu_profil"
    "aplicatie_exemplu_departament"
    "aplicatie_exemplu_angajat"
    "aplicatie_exemplu_tipmesaj"
    "aplicatie_exemplu_tipmesaj_departamente"
    "aplicatie_exemplu_comanda"
    "aplicatie_exemplu_produscomanda"
    "aplicatie_exemplu_review"
    "aplicatie_exemplu_voucher"
    "aplicatie_exemplu_produsfavorit"
) DO (
    ECHO Tabelul %%t
    pg_dump --column-inserts --data-only --inserts -h localhost -U stepstyle_user -p 5432 --schema django -d stepstyle_db -t %%t >> %BACKUP_FILE%
))

SET PGPASSWORD=

ECHO Backup creat in %BACKUP_FILE%
REM ---
