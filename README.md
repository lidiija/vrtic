# eVrtić – Informacioni sistem za upravljanje vrtićem

## Opis projekta

**Naziv projekta:** eVrtić – Informacioni sistem za upravljanje vrtićem

**Članovi tima:**
- Danijela Jakovljević
- Lidija Petrić

eVrtić je informacioni sistem namenjen lakšem upravljanju svakodnevnim poslovima predškolske ustanove. Omogućava centralizovano vođenje podataka o deci, roditeljima, zaposlenima, upisima, prisustvu i finansijama. Cilj aplikacije je da pojednostavi administrativne poslove, olakša evidenciju i unapredi komunikaciju između roditelja i vrtića.

## Realizovane funkcionalnosti

- Registracija i prijava roditelja i zaposlenih.
- Različiti korisnički pristupi u zavisnosti od uloge.
- Evidencija dece, roditelja i zaposlenih.
- Podnošenje i obrada zahteva za upis dece.
- Organizacija dece po grupama.
- Evidencija ugovora i prisustva dece.
- Najava odsustva putem roditeljskog portala.
- Kreiranje i pregled faktura.
- Evidencija uplata i refundacija.
- Pregled finansijskih podataka i izveštaja.
- Roditeljski portal za pregled informacija o detetu i finansijama.
- Portal zaposlenog za obavljanje odgovarajućih poslova.

## Korišćene tehnologije

| Tehnologija | Uloga |
|---|---|
| Python | Programska logika aplikacije |
| Flask | Razvoj web aplikacije i obrada zahteva |
| HTML | Struktura web stranica |
| CSS | Izgled i stilizovanje stranica |
| Jinja2 | Dinamički prikaz podataka |
| SQLAlchemy | Rad sa bazom podataka |
| MariaDB/MySQL | Čuvanje podataka |
| Werkzeug | Zaštita i provera lozinki |
| python-dotenv | Učitavanje konfiguracionih podataka |

## Osnovni obim i opcione nadogradnje

**Osnovni obim projekta:**
- Povezivanje aplikacije sa bazom podataka.
- Registracija i prijava korisnika.
- Evidencija dece, roditelja i zaposlenih.
- Obrada zahteva za upis.
- Organizacija dece u grupe.
- Evidencija prisustva.
- Upravljanje ugovorima.

**Opcione nadogradnje:**
- Roditeljski i zaposleni portal.
- Najava odsustva.
- Upravljanje fakturama i uplatama.
- Evidencija refundacija.
- Finansijski pregledi i izveštaji.

## Najvažniji procesi

| Proces | Ekrani | Podaci |
|---|---|---|
| Registracija i prijava | Registracija i prijava korisnika | Korisnici, roditelji |
| Upis deteta | Forma za upis, administracija upisa | Deca, roditelji, zahtevi |
| Evidencija dece | Spisak dece | Deca, grupe, roditelji |
| Evidencija zaposlenih | Zaposleni | Zaposleni, korisnički nalozi |
| Upravljanje ugovorima | Pregled ugovora | Ugovori, deca, roditelji |
| Evidencija prisustva | Prisustvo | Deca, datumi, statusi |
| Najava odsustva | Roditeljski portal | Deca, najave odsustva |
| Finansije | Finansije roditelja i administracije | Fakture, uplate, refundacije |

## Pokretanje projekta

Za pokretanje projekta potrebno je imati instaliran Python, MariaDB ili MySQL server i Git, ukoliko se projekat preuzima sa GitHub-a.

**GitHub repozitorijum:**  
https://github.com/lidiija/vrtic

**Grana projekta:** `main`

Projekat se preuzima komandom:

```bash
git clone https://github.com/lidiija/vrtic.git
```

U folderu projekta kreira se virtuelno okruženje:

```powershell
python -m venv venv
```

Aktiviranje okruženja:

```powershell
.\venv\Scripts\Activate.ps1
```

Instalacija potrebnih biblioteka:

```bash
pip install -r requirements.txt
```

## Konfiguracija i baza podataka

Pre pokretanja aplikacije potrebno je pokrenuti MariaDB/MySQL server i kreirati bazu podataka.

U `.env` datoteci potrebno je podesiti podatke za povezivanje sa bazom, u skladu sa konfiguracijom aplikacije. Ova datoteka sadrži poverljive podatke i ne postavlja se na GitHub.

**Naziv baze podataka:** Uneti stvarni naziv baze iz projekta.

**Kreiranje tabela:** Navesti da li se tabele kreiraju putem SQLAlchemy modela ili učitavanjem datoteke `shema.sql`.

## Korisnički nalozi i testiranje

Roditelji mogu kreirati nalog putem registracije, dok se nalozi zaposlenih kreiraju u skladu sa predviđenim načinom rada aplikacije.

**Probni nalozi:** Navesti korisnička imena i lozinke ako postoje.

Ukoliko ne postoje automatizovani testovi, aplikacija se proverava ručnim isprobavanjem glavnih funkcionalnosti: registracije i prijave, upisa deteta, obrade zahteva, evidencije prisustva, najave odsustva i finansijskih funkcionalnosti.

## Pokretanje aplikacije

Aplikacija se pokreće komandom:

```bash
python app.py
```

Nakon pokretanja, aplikaciji se pristupa putem adrese:

http://127.0.0.1:5000/

## Poznata ograničenja

- Za rad aplikacije neophodno je lokalno podešavanje servera baze podataka.
- Korisnici moraju imati odgovarajuće naloge i dozvole za pristup funkcionalnostima.
- Aplikacija je namenjena upravljanju poslovima predškolske ustanove i ne predstavlja zamenu za profesionalni računovodstveni sistem.

## Izvori i korišćeni materijali

Tokom izrade projekta korišćeni su:

- [Python dokumentacija](https://docs.python.org/3/)
- [Flask dokumentacija](https://flask.palletsprojects.com/)
- [SQLAlchemy dokumentacija](https://docs.sqlalchemy.org/)
- [MariaDB dokumentacija](https://mariadb.com/kb/en/documentation/)
- [MDN Web dokumentacija za HTML i CSS](https://developer.mozilla.org/)
- AI alati za pomoć pri razumevanju koda, otklanjanju grešaka i doradi pojedinih delova aplikacije.