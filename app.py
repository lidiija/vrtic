from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from sqlalchemy import text, func
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from decimal import Decimal, InvalidOperation
from dotenv import load_dotenv
import os

from models import (
    db, Roditelj, Dete, RoditeljDete,
    PrijavaZaUpis, Kapacitet, Zaposleni,
    OdlukaOUpisu, Ugovor, EvidencijaPrisustva,
    NajavaOdsustva, Faktura, Uplata, PrijavaUplate,
    Refundacija,  Korisnik
)

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

if not app.secret_key:
    raise RuntimeError("SECRET_KEY nije podešen u .env fajlu.")

if not app.config["SQLALCHEMY_DATABASE_URI"]:
    raise RuntimeError("DATABASE_URL nije podešen u .env fajlu.")

db.init_app(app)


def zaposleni_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("uloga") != "zaposleni":
            return redirect(url_for("ulaz_zaposlenog"))
        return f(*args, **kwargs)
    return decorated_function


def roditelj_prijavljen():
    return (
        "korisnik_id" in session
        and session.get("uloga") == "roditelj"
    )

def roditelj_required(f):
    @wraps(f)
    def dekorisana(*args, **kwargs):
        if not roditelj_prijavljen():
            return redirect(url_for("ulaz_roditelja"))
        return f(*args, **kwargs)
    return dekorisana

@app.context_processor
def podaci_prijavljenog_korisnika():
    ime_prezime = None

    if session.get("uloga") == "zaposleni":
        korisnik = db.session.get(
            Korisnik,
            session.get("korisnik_id")
        )

        if korisnik and korisnik.zaposleni:
            ime_prezime = (
                korisnik.zaposleni.ime + " " +
                korisnik.zaposleni.prezime
            )

    return dict(ime_prijavljenog_zaposlenog=ime_prezime)

@app.before_request
def zastiti_administraciju():
    javne_rute = {
        "pocetna",
        "registracija_roditelja",
        "ulaz_roditelja",
        "ulaz_zaposlenog",
        "odjava",
        "moj_portal",
        "static",
        "finansije_roditelja",
        "prijava_deteta_roditelja",
        "prijavi_uplatu_roditelja",
        "moji_ugovori",
        "najava_odsustva_roditelja"
    }

    if request.endpoint is None or request.endpoint in javne_rute:
        return

    if session.get("uloga") != "zaposleni":
        flash("Morate biti prijavljeni kao zaposleni.")
        return redirect(url_for("ulaz_zaposlenog"))


@app.route(
    "/potvrdi-prijavu-uplate/<string:sifra_prijave_uplate>",
    methods=["POST"]
)
@zaposleni_required
def potvrdi_prijavu_uplate(sifra_prijave_uplate):
    prijava = db.session.get(PrijavaUplate, sifra_prijave_uplate)

    if prijava is None or prijava.status != "Na čekanju":
        flash("Prijava nije pronađena ili je već obrađena.")
        return redirect(url_for("uplate"))

    faktura = db.session.get(Faktura, prijava.sifra_fakture)

    if faktura is None:
        flash("Faktura nije pronađena.")
        return redirect(url_for("uplate"))

    if faktura.status_fakture not in ["Neplaćena", "Neplacena"]:
        flash("Faktura više nije neplaćena.")
        return redirect(url_for("uplate"))

    if Uplata.query.filter_by(
        sifra_fakture=faktura.sifra_fakture
    ).first():
        flash("Uplata za ovu fakturu već postoji.")
        return redirect(url_for("uplate"))

    nova_uplata = Uplata(
        sifra_fakture=faktura.sifra_fakture,
        datum_uplate=prijava.datum_uplate,
        nacin_placanja=prijava.nacin_placanja
    )

    faktura.status_fakture = "Plaćena"
    prijava.status = "Potvrđena"

    db.session.add(nova_uplata)
    db.session.commit()

    flash("Uplata je potvrđena i evidentirana.")
    return redirect(url_for("uplate"))


@app.route(
    "/odbij-prijavu-uplate/<string:sifra_prijave_uplate>",
    methods=["POST"]
)
@zaposleni_required
def odbij_prijavu_uplate(sifra_prijave_uplate):
    prijava = db.session.get(PrijavaUplate, sifra_prijave_uplate)

    if prijava is None or prijava.status != "Na čekanju":
        flash("Prijava nije pronađena ili je već obrađena.")
        return redirect(url_for("uplate"))

    prijava.status = "Odbijena"
    db.session.commit()

    flash("Prijava uplate je odbijena.")
    return redirect(url_for("uplate"))

with app.app_context():
    db.create_all()


def proveri_iznos(vrednost):
    try:
        iznos = Decimal(vrednost)
    except (ValueError, InvalidOperation, TypeError):
        return None

    if not iznos.is_finite() or iznos <= 0:
        return None

    if iznos > Decimal("99999999.99"):
        return None

    if iznos != iznos.quantize(Decimal("0.01")):
        return None

    return iznos


def procitaj_datum(vrednost):
    try:
        return datetime.strptime(vrednost, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def finansijska_greska(poruka, ruta):
    db.session.rollback()
    flash(poruka, "danger")
    return redirect(url_for(ruta))


def finansijsko_cuvanje(poruka, ruta):
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash(
            "Došlo je do greške prilikom čuvanja podataka.",
            "danger"
        )
        return redirect(url_for(ruta))

    flash(poruka, "success")
    return redirect(url_for(ruta))


@app.route("/")
def pocetna():
    if session.get("uloga") == "roditelj":
        return redirect(url_for("moj_portal"))

    if session.get("uloga") == "zaposleni":
        return redirect(url_for("administracija"))

    return render_template("index.html")

@app.route("/portal-zaposlenog")
@zaposleni_required
def portal_zaposlenog():
    return render_template("portal_zaposlenog.html")

@app.route("/administracija")
def administracija():
    if session.get("uloga") != "zaposleni":
        flash("Morate se prijaviti kao zaposleni.")
        return redirect(url_for("ulaz_zaposlenog"))

    return render_template("administracija.html")

@app.route("/test-baza")
def test_baza():
    db.session.execute(text("SELECT 1"))
    return "Uspešno smo povezali aplikaciju sa bazom vrtic!"


@app.route("/roditelji", methods=["GET", "POST"])
@zaposleni_required
def roditelji():
    svi_roditelji = Roditelj.query.order_by(
        Roditelj.broj_roditelja.asc()
    ).all()

    return render_template(
        "roditelji.html",
        roditelji=svi_roditelji
    )


@app.route("/deca", methods=["GET"])
def deca():
    sva_deca = (
        Dete.query
        .join(
            PrijavaZaUpis,
            Dete.sifra_deteta == PrijavaZaUpis.sifra_deteta
        )
        .join(
            OdlukaOUpisu,
            PrijavaZaUpis.sifra_prijave == OdlukaOUpisu.sifra_prijave
        )
        .filter(OdlukaOUpisu.status_odluke == "Odobrena")
        .distinct()
        .all()
    )

    return render_template(
        "dete.html",
        deca=sva_deca
    )

@app.route("/roditelj-dete", methods=["GET"])
def roditelj_dete():
    sve_veze = RoditeljDete.query.all()

    return render_template(
        "roditelj_dete.html",
        veze=sve_veze
    )


@app.route("/prijave", methods=["GET"])
def prijave():
    sve_prijave = PrijavaZaUpis.query.all()
    veze = RoditeljDete.query.all()

    return render_template(
        "prijava.html",
        prijave=sve_prijave,
        veze=veze
    )

@app.route("/kapaciteti", methods=["GET", "POST"])
def kapaciteti():
    if request.method == "POST":
        try:
            novi_kapacitet = Kapacitet(
                naziv_grupe=request.form["naziv_grupe"],
                broj_mesta=int(request.form["broj_mesta"]),
                opis=request.form.get("opis", "")
            )

            if novi_kapacitet.broj_mesta < 1:
                flash("Broj mesta mora biti najmanje 1.")
                return redirect(url_for("kapaciteti"))

            db.session.add(novi_kapacitet)
            db.session.commit()

            flash("Grupa je uspešno dodata.")

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Grupa nije sačuvana. Proverite unete podatke.")

        return redirect(url_for("kapaciteti"))

    redosled_grupa = {
        "jaslice": 1,
        "mlađa": 2,
        "srednja": 3,
        "starija": 4,
        "predškolska": 5,
        "pripremna predškolska": 6
    }

    svi_kapaciteti = Kapacitet.query.all()

    svi_kapaciteti.sort(
        key=lambda k: redosled_grupa.get(
            k.naziv_grupe.strip().lower(), 99
        )
    )

    broj_dece_po_grupi = {}

    for kapacitet in svi_kapaciteti:
        broj_dece = db.session.query(PrijavaZaUpis).join(
            OdlukaOUpisu,
            PrijavaZaUpis.sifra_prijave == OdlukaOUpisu.sifra_prijave
        ).join(
            Ugovor,
            OdlukaOUpisu.sifra_odluke == Ugovor.sifra_odluke
        ).filter(
            PrijavaZaUpis.sifra_kapaciteta == kapacitet.sifra_kapaciteta,
            OdlukaOUpisu.status_odluke == "Odobrena",
            Ugovor.status_ugovora == "Aktivan"
        ).count()

        broj_dece_po_grupi[kapacitet.sifra_kapaciteta] = broj_dece

    return render_template(
        "kapacitet.html",
        kapaciteti=svi_kapaciteti,
        broj_dece_po_grupi=broj_dece_po_grupi
    )

@app.route("/ukloni-kapacitet", methods=["POST"])
def ukloni_kapacitet():
    try:
        sifra = request.form["sifra_kapaciteta"]

        kapacitet = db.session.get(Kapacitet, sifra)

        if kapacitet is None:
            flash("Izabrana grupa ne postoji.")
            return redirect(url_for("kapaciteti"))

        prijava = PrijavaZaUpis.query.filter_by(
            sifra_kapaciteta=sifra
        ).first()

        if prijava:
            flash(
                "Grupa ne može biti uklonjena jer je povezana "
                "sa prijavom za upis."
            )
            return redirect(url_for("kapaciteti"))

        db.session.delete(kapacitet)
        db.session.commit()

        flash("Grupa je uspešno uklonjena.")

    except (ValueError, IntegrityError):
        db.session.rollback()
        flash("Grupa nije uklonjena. Proverite podatke.")

    return redirect(url_for("kapaciteti"))



@app.route("/zaposleni", methods=["GET", "POST"])
def zaposleni():
    if request.method == "POST":
        try:
            ime = request.form["ime"].strip()
            prezime = request.form["prezime"].strip()
            jmbg = request.form["jmbg"].strip()
            telefon = request.form.get("telefon", "").strip()
            email = request.form.get("email", "").strip().lower()
            radno_mesto = request.form["radno_mesto"].strip()
            lozinka = request.form.get("lozinka", "").strip()

            if not ime or not prezime or not radno_mesto:
                flash("Ime, prezime i radno mesto su obavezni.")
                return redirect(url_for("zaposleni"))

            # Provera imena
            if not all(
                karakter.isalpha() or karakter in " -"
                for karakter in ime
            ):
                flash("Ime može sadržati samo slova, razmake i crtice.")
                return redirect(url_for("zaposleni"))

            # Provera prezimena
            if not all(
                karakter.isalpha() or karakter in " -"
                for karakter in prezime
            ):
                flash("Prezime može sadržati samo slova, razmake i crtice.")
                return redirect(url_for("zaposleni"))

            if len(jmbg) != 13 or not jmbg.isdigit():
                flash("JMBG mora sadržati tačno 13 cifara.")
                return redirect(url_for("zaposleni"))

            if not email or not lozinka:
                flash("E-mail i lozinka za nalog zaposlenog su obavezni.")
                return redirect(url_for("zaposleni"))

            if len(lozinka) < 8:
                flash("Lozinka mora imati najmanje 8 karaktera.")
                return redirect(url_for("zaposleni"))

            if Korisnik.query.filter_by(email=email).first():
                flash("Korisnik sa ovim e-mailom već postoji.")
                return redirect(url_for("zaposleni"))

            novi_zaposleni = Zaposleni(
                ime=ime,
                prezime=prezime,
                jmbg=jmbg,
                telefon=telefon or None,
                email=email,
                radno_mesto=radno_mesto
            )

            db.session.add(novi_zaposleni)
            db.session.flush()

            novi_nalog = Korisnik(
                email=email,
                lozinka_hash=generate_password_hash(lozinka),
                uloga="zaposleni",
                sifra_zaposlenog=novi_zaposleni.sifra_zaposlenog
            )

            db.session.add(novi_nalog)
            db.session.commit()

            flash("Zaposleni i njegov korisnički nalog su uspešno kreirani.")

        except IntegrityError:
            db.session.rollback()
            flash("Zaposleni ili korisnik sa unetim podacima već postoji.")

        except Exception:
            db.session.rollback()
            flash("Došlo je do greške prilikom kreiranja zaposlenog.")

        return redirect(url_for("zaposleni"))

    svi_zaposleni = Zaposleni.query.order_by(
        Zaposleni.prezime,
        Zaposleni.ime
    ).all()

    return render_template(
        "zaposleni.html",
        zaposleni=svi_zaposleni
    )


@app.route("/ukloni-zaposlenog", methods=["POST"])
def ukloni_zaposlenog():
    sifra = request.form.get("sifra_zaposlenog")

    if not sifra:
        flash("Neispravna šifra zaposlenog.")
        return redirect(url_for("zaposleni"))

    zaposleni_objekat = db.session.get(Zaposleni, sifra)

    if zaposleni_objekat is None:
        flash("Izabrani zaposleni ne postoji.")
        return redirect(url_for("zaposleni"))

    prijava = PrijavaZaUpis.query.filter_by(
        sifra_zaposlenog=sifra
    ).first()

    if prijava:
        flash(
            "Zaposleni ne može biti uklonjen jer je povezan "
            "sa prijavom za upis."
        )
        return redirect(url_for("zaposleni"))

    try:
        nalog = Korisnik.query.filter_by(
            sifra_zaposlenog=sifra
        ).first()

        if nalog:
            db.session.delete(nalog)

        db.session.delete(zaposleni_objekat)
        db.session.commit()

        flash("Zaposleni i njegov korisnički nalog su uklonjeni.")

    except IntegrityError:
        db.session.rollback()
        flash("Zaposleni nije uklonjen zbog povezanih podataka.")

    return redirect(url_for("zaposleni"))



@app.route("/odluke", methods=["GET", "POST"])
def odluke():
    if request.method == "POST":
        try:
            sifra_prijave = request.form["sifra_prijave"]

            prijava = db.session.get(
                PrijavaZaUpis,
                sifra_prijave
            )

            if prijava is None:
                flash("Izabrana prijava ne postoji.")
                return redirect(url_for("odluke"))

            if prijava.status_prijave != "Na čekanju":
                flash(
                    "Odluka se može doneti samo za prijavu "
                    "koja je na čekanju."
                )
                return redirect(url_for("odluke"))

            postojeca_odluka = OdlukaOUpisu.query.filter_by(
                sifra_prijave=sifra_prijave
            ).first()

            if postojeca_odluka:
                flash("Za ovu prijavu već postoji odluka.")
                return redirect(url_for("odluke"))

            datum_odluke = procitaj_datum(
                request.form.get("datum_odluke")
            )

            if datum_odluke is None:
                flash("Datum odluke nije ispravan.")
                return redirect(url_for("odluke"))

            status = request.form["status_odluke"]

            if status not in ["Odobrena", "Odbijena"]:
                flash("Izabrani status odluke nije ispravan.")
                return redirect(url_for("odluke"))

            razlog = request.form.get(
                "razlog_odbijanja", ""
            ).strip()

            if status == "Odbijena" and not razlog:
                flash("Morate uneti razlog odbijanja prijave.")
                return redirect(url_for("odluke"))

            nova_odluka = OdlukaOUpisu(
                sifra_prijave=sifra_prijave,
                datum_odluke=datum_odluke,
                status_odluke=status,
                razlog_odbijanja=razlog or None,
                obrazlozenje=request.form.get("obrazlozenje", "")
            )

            prijava.status_prijave = status

            db.session.add(nova_odluka)
            db.session.commit()

            flash("Odluka o upisu je uspešno sačuvana.")

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Odluka nije sačuvana. Proverite unete podatke.")

        return redirect(url_for("odluke"))

    sve_odluke = OdlukaOUpisu.query.all()

    postojece_prijave = [
        odluka.sifra_prijave for odluka in sve_odluke
    ]

    prijave_na_cekanju = PrijavaZaUpis.query.filter_by(
        status_prijave="Na čekanju"
    ).all()

    prijave_na_cekanju = [
        prijava for prijava in prijave_na_cekanju
        if prijava.sifra_prijave not in postojece_prijave
    ]

    veze = RoditeljDete.query.all()

    sve_prijave = PrijavaZaUpis.query.all()

    prijave_po_sifri = {
        prijava.sifra_prijave: prijava
        for prijava in sve_prijave
    }

    return render_template(
        "odluke.html",
        prijave=prijave_na_cekanju,
        odluke=sve_odluke,
        veze=veze,
        prijave_po_sifri=prijave_po_sifri
    )

  

@app.route("/fakture", methods=["GET", "POST"])
def fakture():
    if request.method == "POST":
        try:
            sifra_ugovora = request.form["sifra_ugovora"]
        except (ValueError, KeyError, TypeError):
            return finansijska_greska(
                "Izabrani ugovor nije ispravan.", "fakture"
            )

        datum_izdavanja = procitaj_datum(
            request.form.get("datum_izdavanja")
        )

        datum_dospeca = procitaj_datum(
            request.form.get("datum_dospeca")
        )

        iznos = proveri_iznos(
            request.form.get("iznos")
        )

        if datum_izdavanja is None or datum_dospeca is None:
            return finansijska_greska(
                "Datumi fakture nisu ispravno uneti.", "fakture"
            )

        if datum_dospeca < datum_izdavanja:
            return finansijska_greska(
                "Datum dospeća ne može biti pre datuma izdavanja.",
                "fakture"
            )

        if iznos is None:
            return finansijska_greska(
                "Iznos fakture mora biti ispravan broj veći od nule, "
                "sa najviše dve decimale.",
                "fakture"
            )

        ugovor = Ugovor.query.filter_by(
            sifra_ugovora=sifra_ugovora,
            status_ugovora="Aktivan"
        ).first()

        if not ugovor:
            return finansijska_greska(
                "Faktura se može izdati samo za aktivan ugovor.",
                "fakture"
            )

        nova_faktura = Faktura(
            sifra_ugovora=sifra_ugovora,
            datum_izdavanja=datum_izdavanja,
            datum_dospeca=datum_dospeca,
            iznos=iznos,
            status_fakture="Neplaćena"
        )

        db.session.add(nova_faktura)

        return finansijsko_cuvanje(
            "Faktura je uspešno dodata.", "fakture"
        )

    upit = Faktura.query

    status = request.args.get("status", "")
    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    sifra_fakture = request.args.get("sifra_fakture", "")

    if status:
        upit = upit.filter_by(status_fakture=status)

    if datum_od:
        datum_od_obj = procitaj_datum(datum_od)

        if datum_od_obj is None:
            return finansijska_greska(
                "Početni datum filtera nije ispravan.", "fakture"
            )

        upit = upit.filter(
            Faktura.datum_izdavanja >= datum_od_obj
        )

    if datum_do:
        datum_do_obj = procitaj_datum(datum_do)

        if datum_do_obj is None:
            return finansijska_greska(
                "Krajnji datum filtera nije ispravan.", "fakture"
            )

        upit = upit.filter(
            Faktura.datum_izdavanja <= datum_do_obj
        )

    if sifra_fakture:
        if sifra_fakture.isdigit():
            upit = upit.filter(
                Faktura.broj_fakture == int(sifra_fakture)
            )
        else:
            upit = upit.filter(False)

    sve_fakture = upit.order_by(
        Faktura.broj_fakture.asc()
    ).all()

    aktivni_ugovori = Ugovor.query.filter_by(
        status_ugovora="Aktivan"
    ).all()

    # Povezivanje ugovora sa detetom
    sve_odluke = OdlukaOUpisu.query.all()
    sve_prijave = PrijavaZaUpis.query.all()
    sve_veze = RoditeljDete.query.all()

    odluke_po_sifri = {
        odluka.sifra_odluke: odluka
        for odluka in sve_odluke
    }

    prijave_po_sifri = {
        prijava.sifra_prijave: prijava
        for prijava in sve_prijave
    }

    veze_po_paru = {
        (veza.sifra_roditelja, veza.sifra_deteta): veza
        for veza in sve_veze
    }

    ugovor_deca = {}

    for ugovor in aktivni_ugovori:
        odluka = odluke_po_sifri.get(ugovor.sifra_odluke)

        if odluka:
            prijava = prijave_po_sifri.get(
                odluka.sifra_prijave
            )

            if prijava:
                veza = veze_po_paru.get(
                    (
                        prijava.sifra_roditelja,
                        prijava.sifra_deteta
                    )
                )

                if veza and veza.dete:
                    ugovor_deca[ugovor.sifra_ugovora] = (
                        veza.dete.ime + " " + veza.dete.prezime
                    )
                else:
                    ugovor_deca[ugovor.sifra_ugovora] = (
                        "Dete nije pronađeno"
                    )
            else:
                ugovor_deca[ugovor.sifra_ugovora] = (
                    "Dete nije pronađeno"
                )
        else:
            ugovor_deca[ugovor.sifra_ugovora] = (
                "Dete nije pronađeno"
            )

    sve_uplate = Uplata.query.all()

    uplate_po_fakturi = {
        uplata.sifra_fakture: uplata
        for uplata in sve_uplate
    }

    return render_template(
        "fakture.html",
        fakture=sve_fakture,
        ugovori=aktivni_ugovori,
        ugovor_deca=ugovor_deca,
        status=status,
        datum_od=datum_od,
        datum_do=datum_do,
        sifra_fakture=sifra_fakture,
        uplate_po_fakturi=uplate_po_fakturi
    )


@app.route("/izmeni-fakturu/<string:sifra_fakture>", methods=["POST"])
def izmeni_fakturu(sifra_fakture):
    faktura = Faktura.query.get_or_404(sifra_fakture)

    datum_izdavanja = procitaj_datum(
        request.form.get("datum_izdavanja")
    )

    datum_dospeca = procitaj_datum(
        request.form.get("datum_dospeca")
    )

    if datum_izdavanja is None or datum_dospeca is None:
        return finansijska_greska(
            "Datumi fakture nisu ispravno uneti.", "fakture"
        )

    if datum_dospeca < datum_izdavanja:
        return finansijska_greska(
            "Datum dospeća ne može biti pre datuma izdavanja.",
            "fakture"
        )

    uplata = Uplata.query.filter_by(
        sifra_fakture=sifra_fakture
    ).first()

    if not uplata:
        iznos = proveri_iznos(
            request.form.get("iznos")
        )

        if iznos is None:
            return finansijska_greska(
                "Iznos fakture mora biti ispravan broj veći od nule, "
                "sa najviše dve decimale.",
                "fakture"
            )

        faktura.iznos = iznos

    faktura.datum_izdavanja = datum_izdavanja
    faktura.datum_dospeca = datum_dospeca

    return finansijsko_cuvanje(
        "Faktura je uspešno izmenjena.", "fakture"
    )




@app.route("/uplate", methods=["GET", "POST"])
def uplate():
    if request.method == "POST":
        sifra_fakture = request.form.get("sifra_fakture")

        datum_uplate = procitaj_datum(
            request.form.get("datum_uplate")
        )
        nacin_placanja = request.form.get("nacin_placanja", "")

        if datum_uplate is None:
            return finansijska_greska("Datum uplate nije ispravan.", "uplate")

        dozvoljeni_nacini = ["Gotovina", "Uplata na račun", "Kartica"]

        if nacin_placanja not in dozvoljeni_nacini:
            return finansijska_greska("Način plaćanja nije ispravan.", "uplate")

        faktura = db.session.get(Faktura, sifra_fakture)

        if not faktura:
            return finansijska_greska("Faktura ne postoji.", "uplate")

        if faktura.status_fakture not in ["Neplaćena", "Neplacena"]:
            return finansijska_greska("Faktura nije neplaćena.", "uplate")

        if Uplata.query.filter_by(sifra_fakture=sifra_fakture).first():
            return finansijska_greska("Uplata već postoji.", "uplate")

        nova_uplata = Uplata(
            sifra_fakture=sifra_fakture,
            datum_uplate=datum_uplate,
            nacin_placanja=nacin_placanja
        )

        faktura.status_fakture = "Plaćena"

        db.session.add(nova_uplata)

        return finansijsko_cuvanje(
            "Uplata je uspešno evidentirana.", "uplate"
        )

    upit = db.session.query(Uplata, Faktura).join(
        Faktura,
        Uplata.sifra_fakture == Faktura.sifra_fakture
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    nacin_placanja_filter = request.args.get("nacin_placanja", "")
    sifra_fakture = request.args.get("sifra_fakture", "")

    if datum_od:
        datum = procitaj_datum(datum_od)
        if datum is None:
            return finansijska_greska("Neispravan početni datum.", "uplate")
        upit = upit.filter(Uplata.datum_uplate >= datum)

    if datum_do:
        datum = procitaj_datum(datum_do)
        if datum is None:
            return finansijska_greska("Neispravan krajnji datum.", "uplate")
        upit = upit.filter(Uplata.datum_uplate <= datum)

    if nacin_placanja_filter:
        upit = upit.filter(
            Uplata.nacin_placanja == nacin_placanja_filter
        )

    if sifra_fakture:
        upit = upit.filter(
            Uplata.sifra_fakture == sifra_fakture
        )

    sve_uplate = upit.order_by(
        Uplata.broj_uplate.asc()
    ).all()

    neplacene_fakture = Faktura.query.filter(
        Faktura.status_fakture.in_(["Neplaćena", "Neplacena"])
    ).all()

    prijave_uplata = (
        db.session.query(PrijavaUplate, Faktura)
        .join(
            Faktura,
            PrijavaUplate.sifra_fakture == Faktura.sifra_fakture
        )
        .filter(PrijavaUplate.status == "Na čekanju")
        .order_by(PrijavaUplate.datum_uplate.desc())
        .all()
    )

    return render_template(
        "uplate.html",
        fakture=neplacene_fakture,
        uplate=sve_uplate,
        prijave_uplata=prijave_uplata,
        datum_od=datum_od,
        datum_do=datum_do,
        nacin_placanja_filter=nacin_placanja_filter,
        sifra_fakture=sifra_fakture
    )
@app.route("/izmeni-uplatu/<string:sifra_uplate>", methods=["POST"])
def izmeni_uplatu(sifra_uplate):
    uplata = Uplata.query.get_or_404(sifra_uplate)

    datum_uplate = procitaj_datum(
        request.form.get("datum_uplate")
    )

    nacin_placanja = request.form.get("nacin_placanja", "")

    if datum_uplate is None:
        return finansijska_greska(
            "Uneti datum uplate nije ispravan.", "uplate"
        )

    dozvoljeni_nacini = [
        "Gotovina",
        "Uplata na račun",
        "Kartica"
    ]

    if nacin_placanja not in dozvoljeni_nacini:
        return finansijska_greska(
            "Izabrani način plaćanja nije ispravan.", "uplate"
        )

    postojece_refundacije = Refundacija.query.filter_by(
        sifra_uplate=sifra_uplate
    ).all()

    for refundacija in postojece_refundacije:
        if datum_uplate > refundacija.datum_refundacije:
            return finansijska_greska(
                "Datum uplate ne može biti posle datuma "
                "već evidentirane refundacije.",
                "uplate"
            )

    uplata.datum_uplate = datum_uplate
    uplata.nacin_placanja = nacin_placanja

    return finansijsko_cuvanje(
        "Uplata je uspešno izmenjena.", "uplate"
    )




@app.route("/refundacije", methods=["GET", "POST"])
def refundacije():
    if request.method == "POST":
        try:
            sifra_uplate = request.form["sifra_uplate"]
        except (ValueError, KeyError, TypeError):
            return finansijska_greska(
                "Šifra uplate nije ispravna.", "refundacije"
            )

        datum_refundacije = procitaj_datum(
            request.form.get("datum_refundacije")
        )

        iznos_refundacije = proveri_iznos(
            request.form.get("iznos_refundacije")
        )

        razlog = request.form.get("razlog", "")

        if datum_refundacije is None:
            return finansijska_greska(
                "Datum refundacije nije ispravan.", "refundacije"
            )

        if iznos_refundacije is None:
            return finansijska_greska(
                "Iznos refundacije mora biti ispravan broj veći od nule, "
                "sa najviše dve decimale.",
                "refundacije"
            )

        uplata = db.session.get(Uplata, sifra_uplate)

        if not uplata:
            return finansijska_greska(
                "Izabrana uplata ne postoji.", "refundacije"
            )

        if datum_refundacije < uplata.datum_uplate:
            return finansijska_greska(
                "Datum refundacije ne može biti pre datuma uplate.",
                "refundacije"
            )

        faktura = db.session.get(
            Faktura,
            uplata.sifra_fakture
        )

        if not faktura:
            return finansijska_greska(
                "Faktura povezana sa uplatom ne postoji.",
                "refundacije"
            )

        postojece_refundacije = Refundacija.query.filter_by(
            sifra_uplate=sifra_uplate
        ).all()

        vec_refundirano = sum(
            (r.iznos_refundacije for r in postojece_refundacije),
            Decimal("0.00")
        )

        if (
            vec_refundirano + iznos_refundacije
            > Decimal(str(faktura.iznos))
        ):
            return finansijska_greska(
                "Ukupan iznos refundacije ne može biti veći "
                "od iznosa fakture.",
                "refundacije"
            )

        nova_refundacija = Refundacija(
            sifra_uplate=sifra_uplate,
            datum_refundacije=datum_refundacije,
            iznos_refundacije=iznos_refundacije,
            razlog=razlog
        )

        db.session.add(nova_refundacija)

        return finansijsko_cuvanje(
            "Refundacija je uspešno evidentirana.", "refundacije"
        )

    upit = (
        db.session.query(Refundacija, Uplata, Faktura)
        .join(Uplata, Refundacija.sifra_uplate == Uplata.sifra_uplate)
        .join(Faktura, Uplata.sifra_fakture == Faktura.sifra_fakture)
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    broj_uplate = request.args.get("sifra_uplate", "").strip()

    if datum_od:
        datum_od_obj = procitaj_datum(datum_od)

        if datum_od_obj is None:
            return finansijska_greska(
                "Početni datum filtera nije ispravan.", "refundacije"
            )

        upit = upit.filter(
            Refundacija.datum_refundacije >= datum_od_obj
        )

    if datum_do:
        datum_do_obj = procitaj_datum(datum_do)

        if datum_do_obj is None:
            return finansijska_greska(
                "Krajnji datum filtera nije ispravan.", "refundacije"
            )

        upit = upit.filter(
            Refundacija.datum_refundacije <= datum_do_obj
        )

    if broj_uplate:
        if not broj_uplate.isdigit():
            return finansijska_greska(
                "Broj uplate mora biti ceo broj.", "refundacije"
            )

        upit = upit.filter(
            Uplata.broj_uplate == int(broj_uplate)
        )

    sve_refundacije = upit.order_by(
        Refundacija.broj_refundacije.asc()
    ).all()

    sve_uplate = (
        db.session.query(Uplata, Faktura)
        .join(Faktura, Uplata.sifra_fakture == Faktura.sifra_fakture)
        .order_by(Uplata.broj_uplate.asc())
        .all()
    )

    return render_template(
        "refundacije.html",
        uplate=sve_uplate,
        refundacije=sve_refundacije,
        datum_od=datum_od,
        datum_do=datum_do,
        sifra_uplate=broj_uplate
    )

@app.route("/izmeni-refundaciju/<string:sifra_refundacije>", methods=["POST"])
def izmeni_refundaciju(sifra_refundacije):
    refundacija = Refundacija.query.get_or_404(
        sifra_refundacije
    )

    datum_refundacije = procitaj_datum(
        request.form.get("datum_refundacije")
    )

    iznos_refundacije = proveri_iznos(
        request.form.get("iznos_refundacije")
    )

    razlog = request.form.get("razlog", "")

    if datum_refundacije is None:
        return finansijska_greska(
            "Datum refundacije nije ispravan.", "refundacije"
        )

    if iznos_refundacije is None:
        return finansijska_greska(
            "Iznos refundacije mora biti ispravan broj veći od nule, "
            "sa najviše dve decimale.",
            "refundacije"
        )

    uplata = Uplata.query.get_or_404(
        refundacija.sifra_uplate
    )

    faktura = Faktura.query.get_or_404(
        uplata.sifra_fakture
    )

    if datum_refundacije < uplata.datum_uplate:
        return finansijska_greska(
            "Datum refundacije ne može biti pre datuma uplate.",
            "refundacije"
        )

    ostale_refundacije = Refundacija.query.filter(
        Refundacija.sifra_uplate == refundacija.sifra_uplate,
        Refundacija.sifra_refundacije != sifra_refundacije
    ).all()

    vec_refundirano = sum(
        (r.iznos_refundacije for r in ostale_refundacije),
        Decimal("0.00")
    )

    if (
        vec_refundirano + iznos_refundacije
        > Decimal(str(faktura.iznos))
    ):
        return finansijska_greska(
            "Ukupan iznos refundacija ne može biti veći "
            "od iznosa fakture.",
            "refundacije"
        )

    refundacija.datum_refundacije = datum_refundacije
    refundacija.iznos_refundacije = iznos_refundacije
    refundacija.razlog = razlog

    return finansijsko_cuvanje(
        "Refundacija je uspešno izmenjena.", "refundacije"
    )


@app.route("/prisustvo", methods=["GET", "POST"])
def prisustvo():
    if request.method == "POST":
        sifra_deteta = request.form.get("sifra_deteta")
        datum_unos = request.form.get("datum")
        status = request.form.get("status_prisustva")

        dete = db.session.get(Dete, sifra_deteta)

        if not dete:
            flash("Izabrano dete ne postoji.")
            return redirect(url_for("prisustvo"))

        datum = procitaj_datum(datum_unos)

        if datum is None:
            flash("Unesite ispravan datum.")
            return redirect(url_for("prisustvo"))

        if status not in ["Prisutno", "Odsutno"]:
            flash("Izaberite ispravan status prisustva.")
            return redirect(url_for("prisustvo"))

        postoji = EvidencijaPrisustva.query.filter_by(
            sifra_deteta=sifra_deteta,
            datum=datum
        ).first()

        if postoji:
            flash(
                "Za izabrano dete već postoji evidencija za taj datum."
            )
            return redirect(url_for("prisustvo"))

        nova_evidencija = EvidencijaPrisustva(
            sifra_deteta=sifra_deteta,
            datum=datum,
            status_prisustva=status
        )

        try:
            db.session.add(nova_evidencija)
            db.session.commit()
            flash("Evidencija prisustva je uspešno sačuvana.")
        except (ValueError, IntegrityError):
            db.session.rollback()
            flash(
                "Evidencija nije sačuvana. Proverite unete podatke."
            )

        return redirect(url_for("prisustvo"))

    deca = Dete.query.order_by(
        Dete.prezime,
        Dete.ime
    ).all()

    evidencije = EvidencijaPrisustva.query.order_by(
        EvidencijaPrisustva.datum.desc()
    ).all()

    return render_template(
        "prisustvo.html",
        deca=deca,
        evidencije=evidencije
    )


@app.route("/moje-prisustvo")
@roditelj_required
def prisustvo_roditelja():
    korisnik = db.session.get(
        Korisnik, session["korisnik_id"]
    )

    roditelj = db.session.get(
        Roditelj, korisnik.sifra_roditelja
    )

    if roditelj is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("ulaz_roditelja"))

    deca = Dete.query.join(
        RoditeljDete,
        Dete.sifra_deteta == RoditeljDete.sifra_deteta
    ).filter(
        RoditeljDete.sifra_roditelja == roditelj.sifra_roditelja
    ).all()

    sifre_dece = [dete.sifra_deteta for dete in deca]

    evidencije = EvidencijaPrisustva.query.filter(
        EvidencijaPrisustva.sifra_deteta.in_(sifre_dece)
    ).order_by(
        EvidencijaPrisustva.datum.desc()
    ).all()

    return render_template(
        "prisustvo_roditelja.html",
        deca=deca,
        evidencije=evidencije
    )


@app.route("/moja-najava-odsustva", methods=["GET", "POST"])
@roditelj_required
def najava_odsustva_roditelja():
    korisnik = db.session.get(
        Korisnik, session["korisnik_id"]
    )

    roditelj = db.session.get(
        Roditelj, korisnik.sifra_roditelja
    )

    if roditelj is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("ulaz_roditelja"))

    deca = Dete.query.join(
        RoditeljDete,
        Dete.sifra_deteta == RoditeljDete.sifra_deteta
    ).filter(
        RoditeljDete.sifra_roditelja == roditelj.sifra_roditelja
    ).all()

    if request.method == "POST":
        sifra_deteta = request.form.get("sifra_deteta")
        datum_od_unos = request.form.get("datum_od")
        datum_do_unos = request.form.get("datum_do")
        razlog = request.form.get("razlog")

        dete = next(
            (
                dete for dete in deca
                if dete.sifra_deteta == sifra_deteta
            ),
            None
        )

        if dete is None:
            flash("Izabrano dete nije povezano sa vašim nalogom.")
            return redirect(url_for("najava_odsustva_roditelja"))

        datum_od = procitaj_datum(datum_od_unos)
        datum_do = procitaj_datum(datum_do_unos)

        if datum_od is None or datum_do is None:
            flash("Unesite ispravne datume odsustva.")
            return redirect(url_for("najava_odsustva_roditelja"))

        if datum_do < datum_od:
            flash("Datum završetka ne može biti pre datuma početka.")
            return redirect(url_for("najava_odsustva_roditelja"))

        nova_najava = NajavaOdsustva(
            sifra_deteta=sifra_deteta,
            datum_od=datum_od,
            datum_do=datum_do,
            razlog=razlog
        )

        try:
            db.session.add(nova_najava)
            db.session.commit()
            flash("Najava odsustva je uspešno poslata.")
        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Najava odsustva nije sačuvana.")

        return redirect(url_for("najava_odsustva_roditelja"))

    sifre_dece = [dete.sifra_deteta for dete in deca]

    odsustva_roditelja = NajavaOdsustva.query.filter(
        NajavaOdsustva.sifra_deteta.in_(sifre_dece)
    ).order_by(
        NajavaOdsustva.datum_od.desc()
    ).all()

    return render_template(
        "najava_odsustva_roditelja.html",
        deca=deca,
        odsustva=odsustva_roditelja
    )


@app.route(
    "/izmeni-prisustvo/<string:sifra_evidencije>",
    methods=["GET", "POST"]
)
def izmeni_prisustvo(sifra_evidencije):
    evidencija = db.session.get(
        EvidencijaPrisustva,
        sifra_evidencije
    )

    if not evidencija:
        flash("Evidencija prisustva nije pronađena.")
        return redirect(url_for("prisustvo"))

    if request.method == "POST":
        datum_unos = request.form.get("datum")
        status = request.form.get("status_prisustva")

        datum = procitaj_datum(datum_unos)

        if datum is None:
            flash("Unesite ispravan datum.")
            return redirect(
                url_for(
                    "izmeni_prisustvo",
                    sifra_evidencije=sifra_evidencije
                )
            )

        if status not in ["Prisutno", "Odsutno"]:
            flash("Izaberite ispravan status prisustva.")
            return redirect(
                url_for(
                    "izmeni_prisustvo",
                    sifra_evidencije=sifra_evidencije
                )
            )

        postoji = EvidencijaPrisustva.query.filter(
            EvidencijaPrisustva.sifra_deteta == evidencija.sifra_deteta,
            EvidencijaPrisustva.datum == datum,
            EvidencijaPrisustva.sifra_evidencije != sifra_evidencije
        ).first()

        if postoji:
            flash(
                "Za ovo dete već postoji evidencija "
                "za izabrani datum."
            )
            return redirect(
                url_for(
                    "izmeni_prisustvo",
                    sifra_evidencije=sifra_evidencije
                )
            )

        evidencija.datum = datum
        evidencija.status_prisustva = status

        try:
            db.session.commit()
            flash("Evidencija prisustva je uspešno izmenjena.")
            return redirect(url_for("prisustvo"))
        except (ValueError, IntegrityError):
            db.session.rollback()
            flash(
                "Izmena nije sačuvana. Proverite unete podatke."
            )
            return redirect(
                url_for(
                    "izmeni_prisustvo",
                    sifra_evidencije=sifra_evidencije
                )
            )

    return render_template(
        "izmeni_prisustvo.html",
        evidencija=evidencija
    )




@app.route("/odsustva")
def odsustva():
    odsustva = NajavaOdsustva.query.order_by(
        NajavaOdsustva.datum_od.desc()
    ).all()

    return render_template(
        "odsustvo.html",
        odsustva=odsustva
    )




@app.route("/finansijski-pregled")
def finansijski_pregled():
    sve_fakture = Faktura.query.all()
    sve_uplate = Uplata.query.all()
    sve_refundacije = Refundacija.query.all()

    ukupno_fakturisano = sum(
        (Decimal(str(f.iznos)) for f in sve_fakture),
        Decimal("0.00")
    )

    ukupno_naplaceno = sum(
        (
            Decimal(str(f.iznos))
            for uplata in sve_uplate
            for f in [db.session.get(Faktura, uplata.sifra_fakture)]
            if f is not None
        ),
        Decimal("0.00")
    )

    ukupno_refundirano = sum(
        (Decimal(str(r.iznos_refundacije)) for r in sve_refundacije),
        Decimal("0.00")
    )

    preostalo_za_naplatu = (
        ukupno_fakturisano - ukupno_naplaceno
    )

    return render_template(
        "finansijski_pregled.html",
        ukupno_fakturisano=ukupno_fakturisano,
        ukupno_naplaceno=ukupno_naplaceno,
        ukupno_refundirano=ukupno_refundirano,
        preostalo_za_naplatu=preostalo_za_naplatu,
        broj_faktura=len(sve_fakture),
        broj_uplata=len(sve_uplate),
        broj_refundacija=len(sve_refundacije)
    )


@app.route("/dugovanja")
def dugovanja():
    danas = datetime.today().date()

    dospele_fakture = Faktura.query.filter(
        Faktura.status_fakture.in_(["Neplaćena", "Neplacena"]),
        Faktura.datum_dospeca < danas
    ).order_by(
        Faktura.datum_dospeca.asc()
    ).all()

    ukupno_dugovanje = sum(
        (Decimal(str(f.iznos)) for f in dospele_fakture),
        Decimal("0.00")
    )

    return render_template(
        "dugovanja.html",
        fakture=dospele_fakture,
        ukupno_dugovanje=ukupno_dugovanje,
        danas=danas
    )


@app.route("/ugovori", methods=["GET", "POST"])
def ugovori():
    if request.method == "POST":
        try:
            sifra_odluke = request.form.get("sifra_odluke")

            odluka = db.session.get(
                OdlukaOUpisu,
                sifra_odluke
            )

            if odluka is None:
                flash("Izabrana odluka ne postoji.")
                return redirect(url_for("ugovori"))

            if odluka.status_odluke != "Odobrena":
                flash("Ugovor se može zaključiti samo za odobrenu odluku.")
                return redirect(url_for("ugovori"))

            postojeci_ugovor = Ugovor.query.filter_by(
                sifra_odluke=sifra_odluke
            ).first()

            if postojeci_ugovor:
                flash("Za ovu odluku već postoji ugovor.")
                return redirect(url_for("ugovori"))

            datum_zakljucenja = procitaj_datum(
                request.form.get("datum_zakljucenja")
            )

            datum_pocetka = procitaj_datum(
                request.form.get("datum_pocetka")
            )

            datum_zavrsetka_unos = request.form.get(
                "datum_zavrsetka", ""
            ).strip()

            datum_zavrsetka = None

            if datum_zavrsetka_unos:
                datum_zavrsetka = procitaj_datum(
                    datum_zavrsetka_unos
                )

            if datum_zakljucenja is None or datum_pocetka is None:
                flash("Datum zaključenja i datum početka su obavezni.")
                return redirect(url_for("ugovori"))

            if datum_zavrsetka_unos and datum_zavrsetka is None:
                flash("Datum završetka nije ispravan.")
                return redirect(url_for("ugovori"))

            if datum_pocetka < datum_zakljucenja:
                flash("Datum početka ne može biti pre datuma zaključenja.")
                return redirect(url_for("ugovori"))

            if datum_zavrsetka and datum_zavrsetka < datum_pocetka:
                flash("Datum završetka ne može biti pre datuma početka.")
                return redirect(url_for("ugovori"))

            status = request.form.get("status_ugovora")

            if status not in ["Aktivan", "Završen", "Raskinut"]:
                flash("Izabrani status ugovora nije ispravan.")
                return redirect(url_for("ugovori"))

            novi_ugovor = Ugovor(
                sifra_odluke=sifra_odluke,
                datum_zakljucenja=datum_zakljucenja,
                datum_pocetka=datum_pocetka,
                datum_zavrsetka=datum_zavrsetka,
                status_ugovora=status,
                napomena=request.form.get("napomena", "").strip() or None
            )

            db.session.add(novi_ugovor)
            db.session.commit()

            flash("Ugovor je uspešno sačuvan.")

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Ugovor nije sačuvan. Proverite unete podatke.")

        return redirect(url_for("ugovori"))

    ugovori_lista = Ugovor.query.all()

    sve_odluke = OdlukaOUpisu.query.all()

    odluke = [
        odluka for odluka in sve_odluke
        if odluka.status_odluke == "Odobrena"
    ]

    postojece_sifre = [
        ugovor.sifra_odluke for ugovor in ugovori_lista
    ]

    odluke = [
        odluka for odluka in odluke
        if odluka.sifra_odluke not in postojece_sifre
    ]

    sve_prijave = PrijavaZaUpis.query.all()
    veze = RoditeljDete.query.all()

    odluke_po_sifri = {
        odluka.sifra_odluke: odluka
        for odluka in sve_odluke
    }

    prijave_po_sifri = {
        prijava.sifra_prijave: prijava
        for prijava in sve_prijave
    }

    return render_template(
        "ugovori.html",
        ugovori=ugovori_lista,
        odluke=odluke,
        prijave=sve_prijave,
        veze=veze,
        odluke_po_sifri=odluke_po_sifri,
        prijave_po_sifri=prijave_po_sifri
    )




@app.route("/moji-ugovori")
@roditelj_required
def moji_ugovori():
    korisnik = db.session.get(
        Korisnik, session.get("korisnik_id")
    )

    if korisnik is None or korisnik.sifra_roditelja is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("odjava"))

    ugovori_roditelja = (
        db.session.query(
            Ugovor,
            Dete,
            OdlukaOUpisu,
            PrijavaZaUpis
        )
        .join(
            OdlukaOUpisu,
            Ugovor.sifra_odluke == OdlukaOUpisu.sifra_odluke
        )
        .join(
            PrijavaZaUpis,
            OdlukaOUpisu.sifra_prijave ==
            PrijavaZaUpis.sifra_prijave
        )
        .join(
            Dete,
            PrijavaZaUpis.sifra_deteta == Dete.sifra_deteta
        )
        .filter(
            PrijavaZaUpis.sifra_roditelja ==
            korisnik.sifra_roditelja
        )
        .order_by(Ugovor.datum_zakljucenja.desc())
        .all()
    )

    return render_template(
        "moji_ugovori.html",
        ugovori=ugovori_roditelja
    )



@app.route("/finansijski-izvestaji")
def finansijski_izvestaji():
    izvestaji = {}

    fakture_po_mesecima = db.session.query(
        func.year(Faktura.datum_izdavanja),
        func.month(Faktura.datum_izdavanja),
        func.sum(Faktura.iznos)
    ).group_by(
        func.year(Faktura.datum_izdavanja),
        func.month(Faktura.datum_izdavanja)
    ).all()

    for godina, mesec, iznos in fakture_po_mesecima:
        kljuc = (godina, mesec)

        izvestaji[kljuc] = {
            "fakturisano": Decimal(str(iznos or 0)),
            "naplaceno": Decimal("0.00"),
            "refundirano": Decimal("0.00")
        }

    uplate_po_mesecima = db.session.query(
        func.year(Uplata.datum_uplate),
        func.month(Uplata.datum_uplate),
        func.sum(Faktura.iznos)
    ).join(
        Faktura,
        Uplata.sifra_fakture == Faktura.sifra_fakture
    ).group_by(
        func.year(Uplata.datum_uplate),
        func.month(Uplata.datum_uplate)
    ).all()

    for godina, mesec, iznos in uplate_po_mesecima:
        kljuc = (godina, mesec)

        if kljuc not in izvestaji:
            izvestaji[kljuc] = {
                "fakturisano": Decimal("0.00"),
                "naplaceno": Decimal("0.00"),
                "refundirano": Decimal("0.00")
            }

        izvestaji[kljuc]["naplaceno"] = Decimal(str(iznos or 0))

    refundacije_po_mesecima = db.session.query(
        func.year(Refundacija.datum_refundacije),
        func.month(Refundacija.datum_refundacije),
        func.sum(Refundacija.iznos_refundacije)
    ).group_by(
        func.year(Refundacija.datum_refundacije),
        func.month(Refundacija.datum_refundacije)
    ).all()

    for godina, mesec, iznos in refundacije_po_mesecima:
        kljuc = (godina, mesec)

        if kljuc not in izvestaji:
            izvestaji[kljuc] = {
                "fakturisano": Decimal("0.00"),
                "naplaceno": Decimal("0.00"),
                "refundirano": Decimal("0.00")
            }

        izvestaji[kljuc]["refundirano"] = Decimal(str(iznos or 0))

    redovi = []

    for (godina, mesec), podaci in sorted(
        izvestaji.items(),
        reverse=True
    ):
        neto_naplaceno = (
            podaci["naplaceno"] - podaci["refundirano"]
        )

        redovi.append({
            "godina": godina,
            "mesec": mesec,
            "fakturisano": podaci["fakturisano"],
            "naplaceno": podaci["naplaceno"],
            "refundirano": podaci["refundirano"],
            "neto_naplaceno": neto_naplaceno
        })

    ukupno_fakturisano = sum(
        (red["fakturisano"] for red in redovi),
        Decimal("0.00")
    )

    ukupno_naplaceno = sum(
        (red["naplaceno"] for red in redovi),
        Decimal("0.00")
    )

    ukupno_refundirano = sum(
        (red["refundirano"] for red in redovi),
        Decimal("0.00")
    )

    ukupno_neto = (
        ukupno_naplaceno - ukupno_refundirano
    )

    return render_template(
        "finansijski_izvestaji.html",
        redovi=redovi,
        ukupno_fakturisano=ukupno_fakturisano,
        ukupno_naplaceno=ukupno_naplaceno,
        ukupno_refundirano=ukupno_refundirano,
        ukupno_neto=ukupno_neto
    )





@app.route("/registracija-roditelja", methods=["GET", "POST"])
def registracija_roditelja():
    if request.method == "POST":
        ime = request.form.get("ime", "").strip()
        prezime = request.form.get("prezime", "").strip()
        jmbg = request.form.get("jmbg", "").strip()
        telefon = request.form.get("telefon", "").strip()
        email = request.form.get("email", "").strip().lower()
        adresa = request.form.get("adresa", "").strip()
        lozinka = request.form.get("lozinka", "")
        potvrda = request.form.get("potvrda_lozinke", "")

        if not all([ime, prezime, jmbg, email, lozinka]):
            flash("Popunite sva obavezna polja.")
            return redirect(url_for("registracija_roditelja"))

        # Provera imena
        if not all(
            karakter.isalpha() or karakter in " -"
            for karakter in ime
        ):
            flash("Ime može sadržati samo slova, razmake i crtice.")
            return redirect(url_for("registracija_roditelja"))

        # Provera prezimena
        if not all(
            karakter.isalpha() or karakter in " -"
            for karakter in prezime
        ):
            flash("Prezime može sadržati samo slova, razmake i crtice.")
            return redirect(url_for("registracija_roditelja"))

        if len(jmbg) != 13 or not jmbg.isdigit():
            flash("JMBG mora sadržati tačno 13 cifara.")
            return redirect(url_for("registracija_roditelja"))

        if len(lozinka) < 8:
            flash("Lozinka mora imati najmanje 8 karaktera.")
            return redirect(url_for("registracija_roditelja"))

        if lozinka != potvrda:
            flash("Lozinke se ne podudaraju.")
            return redirect(url_for("registracija_roditelja"))

        if Roditelj.query.filter_by(jmbg=jmbg).first():
            flash("Roditelj sa ovim JMBG-om već postoji.")
            return redirect(url_for("registracija_roditelja"))

        if Korisnik.query.filter_by(email=email).first():
            flash("Ova e-mail adresa već ima nalog.")
            return redirect(url_for("registracija_roditelja"))

        roditelj = Roditelj(
            ime=ime,
            prezime=prezime,
            jmbg=jmbg,
            telefon=telefon or None,
            email=email,
            adresa=adresa or None
        )

        try:
            db.session.add(roditelj)
            db.session.flush()

            korisnik = Korisnik(
                email=email,
                lozinka_hash=generate_password_hash(lozinka),
                uloga="roditelj",
                sifra_roditelja=roditelj.sifra_roditelja
            )

            db.session.add(korisnik)
            db.session.commit()

            flash("Registracija je uspešna. Sada se prijavite.")
            return redirect(url_for("ulaz_roditelja"))

        except IntegrityError:
            db.session.rollback()
            flash("Registracija nije uspela. Proverite podatke.")
            return redirect(url_for("registracija_roditelja"))

    return render_template("registracija_roditelja.html")


@app.route("/ulaz-roditelja", methods=["GET", "POST"])
def ulaz_roditelja():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        lozinka = request.form.get("lozinka", "")

        korisnik = Korisnik.query.filter_by(email=email).first()

        if korisnik and check_password_hash(
            korisnik.lozinka_hash, lozinka
        ):
            if korisnik.uloga != "roditelj":
                flash("Ova prijava je namenjena roditeljima.")
                return redirect(url_for("ulaz_roditelja"))

            session.clear()
            session["korisnik_id"] = korisnik.sifra_korisnika
            session["uloga"] = korisnik.uloga

            return redirect(url_for("moj_portal"))

        flash("Pogrešna e-mail adresa ili lozinka.")

    return render_template("ulaz_roditelja.html")


@app.route("/odjava")
def odjava():
    session.clear()
    return redirect("/")


@app.route("/ulaz-zaposlenog", methods=["GET", "POST"])
def ulaz_zaposlenog():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        lozinka = request.form.get("lozinka", "")

        korisnik = Korisnik.query.filter_by(email=email).first()

        if korisnik and check_password_hash(
            korisnik.lozinka_hash, lozinka
        ):
            if korisnik.uloga != "zaposleni":
                flash("Ova prijava je namenjena zaposlenima.")
                return redirect(url_for("ulaz_zaposlenog"))

            if korisnik.sifra_zaposlenog is None:
                flash("Nalog nije povezan sa zaposlenim.")
                return redirect(url_for("ulaz_zaposlenog"))

            session.clear()
            session["korisnik_id"] = korisnik.sifra_korisnika
            session["uloga"] = korisnik.uloga

            return redirect(url_for("portal_zaposlenog"))

        flash("Pogrešna e-mail adresa ili lozinka.")

    return render_template("ulaz_zaposlenog.html")




@app.route("/promena-lozinke", methods=["GET", "POST"])
def promena_lozinke():
    if session.get("uloga") != "zaposleni":
        flash("Morate biti prijavljeni kao zaposleni.")
        return redirect(url_for("ulaz_zaposlenog"))

    korisnik = db.session.get(
        Korisnik, session.get("korisnik_id")
    )

    if korisnik is None or korisnik.uloga != "zaposleni":
        session.clear()
        flash("Korisnički nalog nije pronađen.")
        return redirect(url_for("ulaz_zaposlenog"))

    if request.method == "POST":
        stara_lozinka = request.form.get("stara_lozinka", "")
        nova_lozinka = request.form.get("nova_lozinka", "")
        potvrda = request.form.get("potvrda_lozinke", "")

        if not check_password_hash(
            korisnik.lozinka_hash, stara_lozinka
        ):
            flash("Stara lozinka nije ispravna.")
            return redirect(url_for("promena_lozinke"))

        if len(nova_lozinka) < 8:
            flash("Nova lozinka mora imati najmanje 8 karaktera.")
            return redirect(url_for("promena_lozinke"))

        if nova_lozinka != potvrda:
            flash("Nove lozinke se ne podudaraju.")
            return redirect(url_for("promena_lozinke"))

        if nova_lozinka == stara_lozinka:
            flash("Nova lozinka mora biti drugačija od stare.")
            return redirect(url_for("promena_lozinke"))

        korisnik.lozinka_hash = generate_password_hash(nova_lozinka)
        db.session.commit()

        flash("Lozinka je uspešno promenjena.")
        return redirect(url_for("administracija"))

    return render_template("promena_lozinke.html")




@app.route("/prijavi-uplatu/<string:sifra_fakture>", methods=["POST"])
@roditelj_required
def prijavi_uplatu_roditelja(sifra_fakture):
    korisnik = db.session.get(
        Korisnik, session.get("korisnik_id")
    )

    if korisnik is None or korisnik.sifra_roditelja is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("odjava"))

    sifra_roditelja = korisnik.sifra_roditelja

    faktura = (
        db.session.query(Faktura)
        .join(Ugovor, Faktura.sifra_ugovora == Ugovor.sifra_ugovora)
        .join(OdlukaOUpisu, Ugovor.sifra_odluke == OdlukaOUpisu.sifra_odluke)
        .join(PrijavaZaUpis, OdlukaOUpisu.sifra_prijave == PrijavaZaUpis.sifra_prijave)
        .filter(
            Faktura.sifra_fakture == sifra_fakture,
            PrijavaZaUpis.sifra_roditelja == sifra_roditelja
        )
        .first()
    )

    if faktura is None:
        flash("Faktura nije pronađena.")
        return redirect(url_for("finansije_roditelja"))

    if faktura.status_fakture not in ["Neplaćena", "Neplacena"]:
        flash("Ova faktura nije neplaćena.")
        return redirect(url_for("finansije_roditelja"))

    if Uplata.query.filter_by(sifra_fakture=sifra_fakture).first():
        flash("Uplata za ovu fakturu već postoji.")
        return redirect(url_for("finansije_roditelja"))

    postojeca_prijava = PrijavaUplate.query.filter_by(
        sifra_fakture=sifra_fakture,
        status="Na čekanju"
    ).first()

    if postojeca_prijava:
        flash("Prijava uplate već čeka potvrdu.")
        return redirect(url_for("finansije_roditelja"))

    datum_uplate = procitaj_datum(
        request.form.get("datum_uplate")
    )
    nacin_placanja = request.form.get("nacin_placanja", "")

    if datum_uplate is None:
        flash("Datum uplate nije ispravan.")
        return redirect(url_for("finansije_roditelja"))

    if nacin_placanja not in ["Gotovina", "Uplata na račun", "Kartica"]:
        flash("Izaberite ispravan način plaćanja.")
        return redirect(url_for("finansije_roditelja"))

    nova_prijava = PrijavaUplate(
        sifra_fakture=sifra_fakture,
        datum_uplate=datum_uplate,
        nacin_placanja=nacin_placanja,
        status="Na čekanju"
    )

    db.session.add(nova_prijava)
    db.session.commit()

    flash("Prijava uplate je poslata i čeka potvrdu vrtića.")
    return redirect(url_for("finansije_roditelja"))




@app.route("/finansije-roditelja")
@roditelj_required
def finansije_roditelja():
    korisnik = db.session.get(
        Korisnik, session.get("korisnik_id")
    )

    if korisnik is None or korisnik.sifra_roditelja is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("odjava"))

    sifra_roditelja = korisnik.sifra_roditelja

    fakture = (
        db.session.query(Faktura)
        .join(
            Ugovor,
            Faktura.sifra_ugovora == Ugovor.sifra_ugovora
        )
        .join(
            OdlukaOUpisu,
            Ugovor.sifra_odluke == OdlukaOUpisu.sifra_odluke
        )
        .join(
            PrijavaZaUpis,
            OdlukaOUpisu.sifra_prijave ==
            PrijavaZaUpis.sifra_prijave
        )
        .filter(
            PrijavaZaUpis.sifra_roditelja == sifra_roditelja
        )
        .order_by(Faktura.datum_izdavanja.desc())
        .all()
    )

    uplate_po_fakturi = {}
    prijave_po_fakturi = {}
    refundacije_po_fakturi = {}

    for faktura in fakture:
        uplata = Uplata.query.filter_by(
            sifra_fakture=faktura.sifra_fakture
        ).first()

        uplate_po_fakturi[faktura.sifra_fakture] = uplata

        prijave_po_fakturi[faktura.sifra_fakture] = (
            PrijavaUplate.query.filter_by(
                sifra_fakture=faktura.sifra_fakture
            ).order_by(
                PrijavaUplate.datum_uplate.desc()
            ).all()
        )

        refundacije = []

        if uplata:
            refundacije = Refundacija.query.filter_by(
                sifra_uplate=uplata.sifra_uplate
            ).all()

        refundacije_po_fakturi[faktura.sifra_fakture] = refundacije

    return render_template(
        "finansije_roditelja.html",
        fakture=fakture,
        uplate_po_fakturi=uplate_po_fakturi,
        prijave_po_fakturi=prijave_po_fakturi,
        refundacije_po_fakturi=refundacije_po_fakturi
    )




@app.route("/prijavi-dete", methods=["GET", "POST"])
@roditelj_required
def prijava_deteta_roditelja():
    korisnik = db.session.get(
        Korisnik, session.get("korisnik_id")
    )

    if korisnik is None or korisnik.sifra_roditelja is None:
        flash("Nalog roditelja nije pronađen.")
        return redirect(url_for("odjava"))

    roditelj = db.session.get(
        Roditelj, korisnik.sifra_roditelja
    )

    if roditelj is None:
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("odjava"))

    grupe = Kapacitet.query.order_by(
        Kapacitet.naziv_grupe
    ).all()

    if request.method == "POST":
        try:
            ime = request.form.get("ime", "").strip()
            prezime = request.form.get("prezime", "").strip()
            jmbg = request.form.get("jmbg", "").strip()
            datum_unos = request.form.get(
                "datum_rodjenja", ""
            ).strip()
            pol = request.form.get("pol", "")
            adresa = request.form.get("adresa", "").strip()
            napomena = request.form.get("napomena", "").strip()
            sifra_kapaciteta = request.form.get("sifra_kapaciteta")

            if not all([
                ime, prezime, jmbg,
                datum_unos, sifra_kapaciteta
            ]):
                flash("Popunite sva obavezna polja.")
                return redirect(url_for("prijava_deteta_roditelja"))

            # Provera imena deteta
            if not all(
                karakter.isalpha() or karakter in " -"
                for karakter in ime
            ):
                flash("Ime deteta može sadržati samo slova, razmake i crtice.")
                return redirect(url_for("prijava_deteta_roditelja"))

            # Provera prezimena deteta
            if not all(
                karakter.isalpha() or karakter in " -"
                for karakter in prezime
            ):
                flash("Prezime deteta može sadržati samo slova, razmake i crtice.")
                return redirect(url_for("prijava_deteta_roditelja"))

            if len(jmbg) != 13 or not jmbg.isdigit():
                flash("JMBG deteta mora imati 13 cifara.")
                return redirect(url_for("prijava_deteta_roditelja"))

            if pol not in ["", "Muški", "Ženski"]:
                flash("Izabrani pol nije ispravan.")
                return redirect(url_for("prijava_deteta_roditelja"))

            datum_rodjenja = datetime.strptime(
                datum_unos, "%d.%m.%Y."
            ).date()

            if datum_rodjenja > datetime.now().date():
                flash("Datum rođenja ne može biti u budućnosti.")
                return redirect(url_for("prijava_deteta_roditelja"))

            grupa = db.session.get(
                Kapacitet, sifra_kapaciteta
            )

            if grupa is None:
                flash("Izabrana grupa ne postoji.")
                return redirect(url_for("prijava_deteta_roditelja"))

            if grupa.broj_mesta <= 0:
                flash("Izabrana grupa trenutno nema raspoloživih mesta.")
                return redirect(url_for("prijava_deteta_roditelja"))

            dete = Dete.query.filter_by(jmbg=jmbg).first()

            if dete is not None:
                if (
                    dete.ime.lower() != ime.lower()
                    or dete.prezime.lower() != prezime.lower()
                    or dete.datum_rodjenja != datum_rodjenja
                ):
                    flash("Podaci se ne podudaraju sa postojećim detetom.")
                    return redirect(url_for("prijava_deteta_roditelja"))

                veza = db.session.get(
                    RoditeljDete,
                    (roditelj.sifra_roditelja, dete.sifra_deteta)
                )

                if veza is None:
                    flash(
                        "Dete je već evidentirano u sistemu. "
                        "Za povezivanje sa vašim nalogom obratite se vrtiću."
                    )
                    return redirect(url_for("prijava_deteta_roditelja"))

                prethodne_prijave = PrijavaZaUpis.query.filter_by(
                    sifra_roditelja=roditelj.sifra_roditelja,
                    sifra_deteta=dete.sifra_deteta
                ).all()

                for prethodna in prethodne_prijave:
                    odluka = OdlukaOUpisu.query.filter_by(
                        sifra_prijave=prethodna.sifra_prijave
                    ).first()

                    if prethodna.status_prijave == "Odbijena":
                        continue

                    if odluka and odluka.status_odluke == "Odbijena":
                        continue

                    flash(
                        "Za ovo dete već postoji prijava "
                        "koja nije odbijena."
                    )
                    return redirect(url_for("moj_portal"))

            broj_upisane_dece = (
                db.session.query(
                    func.count(
                        func.distinct(PrijavaZaUpis.sifra_deteta)
                    )
                )
                .select_from(Ugovor)
                .join(
                    OdlukaOUpisu,
                    Ugovor.sifra_odluke == OdlukaOUpisu.sifra_odluke
                )
                .join(
                    PrijavaZaUpis,
                    OdlukaOUpisu.sifra_prijave ==
                    PrijavaZaUpis.sifra_prijave
                )
                .filter(
                    PrijavaZaUpis.sifra_kapaciteta ==
                    grupa.sifra_kapaciteta,
                    Ugovor.status_ugovora == "Aktivan"
                )
                .scalar()
            )

            if broj_upisane_dece >= grupa.broj_mesta:
                flash(
                    "Izabrana grupa je popunjena. Izaberite drugu grupu."
                )
                return redirect(url_for("prijava_deteta_roditelja"))

            broj_prijava = (
                db.session.query(
                    PrijavaZaUpis.sifra_zaposlenog,
                    func.count(
                        PrijavaZaUpis.sifra_prijave
                    ).label("broj")
                )
                .group_by(
                    PrijavaZaUpis.sifra_zaposlenog
                )
                .subquery()
            )

            zaposleni = (
                Zaposleni.query
                .filter(
                    Zaposleni.radno_mesto.in_([
                        "Vaspitač",
                        "Pedagog",
                        "Sekretarica"
                    ])
                )
                .outerjoin(
                    broj_prijava,
                    Zaposleni.sifra_zaposlenog ==
                    broj_prijava.c.sifra_zaposlenog
                )
                .order_by(
                    func.coalesce(broj_prijava.c.broj, 0),
                    Zaposleni.ime
                )
                .first()
            )

            if zaposleni is None:
                flash(
                    "Trenutno nema zaposlenih koji mogu obraditi prijavu."
                )
                return redirect(url_for("prijava_deteta_roditelja"))

            if dete is None:
                dete = Dete(
                    ime=ime,
                    prezime=prezime,
                    jmbg=jmbg,
                    datum_rodjenja=datum_rodjenja,
                    pol=pol,
                    adresa=adresa
                )

                db.session.add(dete)
                db.session.flush()

            veza = db.session.get(
                RoditeljDete,
                (roditelj.sifra_roditelja, dete.sifra_deteta)
            )

            if veza is None:
                db.session.add(
                    RoditeljDete(
                        sifra_roditelja=roditelj.sifra_roditelja,
                        sifra_deteta=dete.sifra_deteta
                    )
                )
                db.session.flush()

            nova_prijava = PrijavaZaUpis(
                sifra_roditelja=roditelj.sifra_roditelja,
                sifra_deteta=dete.sifra_deteta,
                datum_prijave=datetime.now().date(),
                status_prijave="Na čekanju",
                napomena=napomena,
                sifra_kapaciteta=grupa.sifra_kapaciteta,
                sifra_zaposlenog=zaposleni.sifra_zaposlenog
            )

            db.session.add(nova_prijava)
            db.session.commit()

            flash("Prijava deteta je uspešno poslata.")
            return redirect(url_for("moj_portal"))

        except ValueError:
            db.session.rollback()
            flash(
                "Datum nije ispravan. Unesite ga u formatu dd.mm.gggg."
            )

        except IntegrityError as e:
            db.session.rollback()
            print("GREŠKA BAZE:", str(e.orig))
            flash(
                "Prijava nije uspela. Proverite podatke i pokušajte ponovo."
            )

        except Exception as e:
            db.session.rollback()
            print("GREŠKA PRIJAVE:", repr(e))
            flash(
                "Došlo je do greške prilikom prijave. Pokušajte ponovo."
            )

        return redirect(url_for("prijava_deteta_roditelja"))

    return render_template(
        "prijava_deteta_roditelja.html",
        grupe=grupe
    )

    
@app.route("/moj-portal")
@roditelj_required
def moj_portal():
    korisnik = db.session.get(
        Korisnik, session["korisnik_id"]
    )

    if korisnik is None or korisnik.sifra_roditelja is None:
        session.clear()
        flash("Nalog roditelja nije ispravno povezan.")
        return redirect(url_for("ulaz_roditelja"))

    roditelj = db.session.get(
        Roditelj, korisnik.sifra_roditelja
    )

    if roditelj is None:
        session.clear()
        flash("Podaci o roditelju nisu pronađeni.")
        return redirect(url_for("ulaz_roditelja"))

    deca = Dete.query.join(
        RoditeljDete,
        Dete.sifra_deteta == RoditeljDete.sifra_deteta
    ).filter(
        RoditeljDete.sifra_roditelja == roditelj.sifra_roditelja
    ).all()

    odluke_po_detetu = {}

    for dete in deca:
        prijave = PrijavaZaUpis.query.filter_by(
            sifra_roditelja=roditelj.sifra_roditelja,
            sifra_deteta=dete.sifra_deteta
        ).all()

        odluke = []

        for prijava in prijave:
            odluka = OdlukaOUpisu.query.filter_by(
                sifra_prijave=prijava.sifra_prijave
            ).first()

            if odluka:
                odluke.append(odluka)

        odluke_po_detetu[dete.sifra_deteta] = odluke

    return render_template(
        "moj_portal.html",
        roditelj=roditelj,
        deca=deca,
        odluke_po_detetu=odluke_po_detetu
    )


if __name__ == "__main__":
    app.run(debug=True)

