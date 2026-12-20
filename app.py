from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import text
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
import os
from models import (
    db, Roditelj, Dete, RoditeljDete,
    PrijavaZaUpis, Kapacitet, Zaposleni,
    OdlukaOUpisu, Ugovor, EvidencijaPrisustva,
    NajavaOdsustva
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

with app.app_context():
    db.create_all()


@app.route("/")
def pocetna():
    return render_template("index.html")


@app.route("/test-baza")
def test_baza():
    db.session.execute(text("SELECT 1"))
    return "Uspesno smo povezali aplikaciju sa bazom vrtic!"



@app.route("/roditelji", methods=["GET"])
def roditelji():

    svi_roditelji = Roditelj.query.all()

    return render_template(
        "roditelji.html",
        roditelji=svi_roditelji
    )


@app.route("/deca", methods=["GET"])
def deca():

    sva_deca = Dete.query.all()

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
                opis=request.form["opis"]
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

    svi_kapaciteti = Kapacitet.query.all()

    return render_template(
        "kapacitet.html",
        kapaciteti=svi_kapaciteti
    )






@app.route("/ukloni-kapacitet", methods=["POST"])
def ukloni_kapacitet():

    try:
        sifra = int(request.form["sifra_kapaciteta"])

        kapacitet = db.session.get(Kapacitet, sifra)

        if kapacitet is None:
            flash("Izabrana grupa ne postoji.")
            return redirect(url_for("kapaciteti"))

        prijava = PrijavaZaUpis.query.filter_by(
            sifra_kapaciteta=sifra
        ).first()

        if prijava:
            flash("Grupa ne može biti uklonjena jer je povezana sa prijavom za upis.")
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
            email = request.form.get("email", "").strip()
            radno_mesto = request.form["radno_mesto"].strip()

            if not ime or not prezime or not radno_mesto:
                flash("Ime, prezime i radno mesto su obavezni.")
                return redirect(url_for("zaposleni"))

            if len(jmbg) != 13 or not jmbg.isdigit():
                flash("JMBG mora sadržati tačno 13 cifara.")
                return redirect(url_for("zaposleni"))

            novi_zaposleni = Zaposleni(
                ime=ime,
                prezime=prezime,
                jmbg=jmbg,
                telefon=telefon or None,
                email=email or None,
                radno_mesto=radno_mesto
            )

            db.session.add(novi_zaposleni)
            db.session.commit()

            flash("Zaposleni je uspešno dodat.")

        except IntegrityError:
            db.session.rollback()
            flash("Zaposleni sa unetim JMBG-om već postoji.")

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

    try:
        sifra = int(request.form["sifra_zaposlenog"])
    except (ValueError, KeyError):
        flash("Neispravna šifra zaposlenog.")
        return redirect(url_for("zaposleni"))

    zaposleni = Zaposleni.query.get(sifra)

    if zaposleni is None:
        flash("Izabrani zaposleni ne postoji.")
        return redirect(url_for("zaposleni"))

    prijava = PrijavaZaUpis.query.filter_by(
        sifra_zaposlenog=sifra
    ).first()

    if prijava:
        flash("Zaposleni ne može biti uklonjen jer je povezan sa prijavom za upis.")
        return redirect(url_for("zaposleni"))

    db.session.delete(zaposleni)
    db.session.commit()

    flash("Zaposleni je uspešno uklonjen.")
    return redirect(url_for("zaposleni"))



@app.route("/odluke", methods=["GET", "POST"])
def odluke():

    if request.method == "POST":
        try:
            sifra_prijave = int(request.form["sifra_prijave"])

            prijava = db.session.get(
                PrijavaZaUpis,
                sifra_prijave
            )

            if prijava is None:
                flash("Izabrana prijava ne postoji.")
                return redirect(url_for("odluke"))

            if prijava.status_prijave != "Na čekanju":
                flash("Odluka se može doneti samo za prijavu koja je na čekanju.")
                return redirect(url_for("odluke"))

            postojeca_odluka = OdlukaOUpisu.query.filter_by(
                sifra_prijave=sifra_prijave
            ).first()

            if postojeca_odluka:
                flash("Za ovu prijavu već postoji odluka.")
                return redirect(url_for("odluke"))

            datum_odluke = datetime.strptime(
                request.form["datum_odluke"],
                "%Y-%m-%d"
            ).date()

            status = request.form["status_odluke"]

            if status not in ["Odobrena", "Odbijena"]:
                flash("Izabrani status odluke nije ispravan.")
                return redirect(url_for("odluke"))

            razlog = request.form["razlog_odbijanja"].strip()

            if status == "Odbijena" and not razlog:
                flash("Morate uneti razlog odbijanja prijave.")
                return redirect(url_for("odluke"))

            nova_odluka = OdlukaOUpisu(
                sifra_prijave=sifra_prijave,
                datum_odluke=datum_odluke,
                status_odluke=status,
                razlog_odbijanja=razlog or None,
                obrazlozenje=request.form["obrazlozenje"]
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

    return render_template(
        "odluke.html",
        prijave=prijave_na_cekanju,
        odluke=sve_odluke
    )


@app.route("/ugovori", methods=["GET", "POST"])
def ugovori():

    if request.method == "POST":
        try:
            sifra_odluke = int(request.form["sifra_odluke"])

            odluka = db.session.get(
                OdlukaOUpisu,
                sifra_odluke
            )

            if odluka is None:
                flash("Izabrana odluka ne postoji.")
                return redirect(url_for("ugovori"))

            if odluka.status_odluke != "Odobrena":
                flash("Ugovor se može napraviti samo za odobrenu odluku.")
                return redirect(url_for("ugovori"))

            postojeci_ugovor = Ugovor.query.filter_by(
                sifra_odluke=sifra_odluke
            ).first()

            if postojeci_ugovor:
                flash("Za ovu odluku već postoji ugovor.")
                return redirect(url_for("ugovori"))

            datum_zakljucenja = datetime.strptime(
                request.form["datum_zakljucenja"],
                "%Y-%m-%d"
            ).date()

            datum_pocetka = datetime.strptime(
                request.form["datum_pocetka"],
                "%Y-%m-%d"
            ).date()

            datum_zavrsetka = None

            if request.form["datum_zavrsetka"]:
                datum_zavrsetka = datetime.strptime(
                    request.form["datum_zavrsetka"],
                    "%Y-%m-%d"
                ).date()

            status = request.form["status_ugovora"]

            if status not in ["Aktivan", "Završen", "Raskinut"]:
                flash("Izabrani status ugovora nije ispravan.")
                return redirect(url_for("ugovori"))

            if datum_pocetka < datum_zakljucenja:
                flash("Datum početka ne može biti pre datuma zaključenja.")
                return redirect(url_for("ugovori"))

            if datum_zavrsetka and datum_zavrsetka < datum_pocetka:
                flash("Datum završetka ne može biti pre datuma početka.")
                return redirect(url_for("ugovori"))

            novi_ugovor = Ugovor(
                sifra_odluke=sifra_odluke,
                datum_zakljucenja=datum_zakljucenja,
                datum_pocetka=datum_pocetka,
                datum_zavrsetka=datum_zavrsetka,
                status_ugovora=status,
                napomena=request.form["napomena"]
            )

            db.session.add(novi_ugovor)
            db.session.commit()

            flash("Ugovor je uspešno sačuvan.")

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Ugovor nije sačuvan. Proverite unete podatke.")

        return redirect(url_for("ugovori"))

    svi_ugovori = Ugovor.query.all()

    postojece_odluke = [
        ugovor.sifra_odluke for ugovor in svi_ugovori
    ]

    dostupne_odluke = OdlukaOUpisu.query.filter_by(
        status_odluke="Odobrena"
    ).all()

    dostupne_odluke = [
        odluka for odluka in dostupne_odluke
        if odluka.sifra_odluke not in postojece_odluke
    ]

    return render_template(
        "ugovori.html",
        odluke=dostupne_odluke,
        ugovori=svi_ugovori
    )


@app.route("/prisustvo", methods=["GET", "POST"])
def prisustvo():

    if request.method == "POST":
        try:
            sifre = request.form["veza"].split("-")

            if len(sifre) != 2:
                raise ValueError

            sifra_roditelja = int(sifre[0])
            sifra_deteta = int(sifre[1])

            datum = datetime.strptime(
                request.form["datum"], "%Y-%m-%d"
            ).date()

            status = request.form["status_prisustva"]

            if status not in ["Prisutno", "Odsutno"]:
                raise ValueError

            veza = db.session.get(
                RoditeljDete,
                (sifra_roditelja, sifra_deteta)
            )

            if veza is None:
                flash("Izabrana veza roditelja i deteta ne postoji.")
                return redirect(url_for("prisustvo"))

            postoji = EvidencijaPrisustva.query.filter_by(
                sifra_roditelja=sifra_roditelja,
                sifra_deteta=sifra_deteta,
                datum=datum
            ).first()

            if postoji:
                flash("Prisustvo za ovo dete je već evidentirano za izabrani datum.")
                return redirect(url_for("prisustvo"))

            nova_evidencija = EvidencijaPrisustva(
                sifra_roditelja=sifra_roditelja,
                sifra_deteta=sifra_deteta,
                datum=datum,
                status_prisustva=status
            )

            db.session.add(nova_evidencija)
            db.session.commit()

            flash("Evidencija prisustva je uspešno sačuvana.")

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Evidencija nije sačuvana. Proverite unete podatke.")

        return redirect(url_for("prisustvo"))

    sve_veze = RoditeljDete.query.all()
    sve_evidencije = EvidencijaPrisustva.query.all()

    return render_template(
        "prisustvo.html",
        veze=sve_veze,
        evidencije=sve_evidencije
    )


@app.route("/ukloni-prisustvo", methods=["POST"])
@app.route("/izmeni-prisustvo/<int:sifra_evidencije>", methods=["GET", "POST"])
def izmeni_prisustvo(sifra_evidencije):

    evidencija = db.session.get(
        EvidencijaPrisustva,
        sifra_evidencije
    )

    if evidencija is None:
        flash("Izabrana evidencija prisustva ne postoji.")
        return redirect(url_for("prisustvo"))

    if request.method == "POST":
        try:
            datum = datetime.strptime(
                request.form["datum"], "%Y-%m-%d"
            ).date()

            status = request.form["status_prisustva"]

            if status not in ["Prisutno", "Odsutno"]:
                raise ValueError

            postoji = EvidencijaPrisustva.query.filter(
                EvidencijaPrisustva.sifra_roditelja == evidencija.sifra_roditelja,
                EvidencijaPrisustva.sifra_deteta == evidencija.sifra_deteta,
                EvidencijaPrisustva.datum == datum,
                EvidencijaPrisustva.sifra_evidencije != sifra_evidencije
            ).first()

            if postoji:
                flash("Za ovo dete već postoji evidencija za izabrani datum.")
                return redirect(url_for(
                    "izmeni_prisustvo",
                    sifra_evidencije=sifra_evidencije
                ))

            evidencija.datum = datum
            evidencija.status_prisustva = status

            db.session.commit()

            flash("Evidencija prisustva je uspešno izmenjena.")
            return redirect(url_for("prisustvo"))

        except (ValueError, IntegrityError):
            db.session.rollback()
            flash("Izmena nije sačuvana. Proverite unete podatke.")

    return render_template(
        "izmeni_prisustvo.html",
        evidencija=evidencija
    )


@app.route("/odsustva", methods=["GET"])
def odsustva():

    sva_odsustva = NajavaOdsustva.query.all()
    sve_veze = RoditeljDete.query.all()

    return render_template(
        "odsustvo.html",
        odsustva=sva_odsustva,
        veze=sve_veze
    )



if __name__ == "__main__":
    app.run(debug=True)