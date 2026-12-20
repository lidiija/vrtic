from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import text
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


@app.route("/roditelji", methods=["GET", "POST"])
def roditelji():

    if request.method == "POST":

        novi_roditelj = Roditelj(
            ime=request.form["ime"],
            prezime=request.form["prezime"],
            jmbg=request.form["jmbg"],
            telefon=request.form["telefon"],
            email=request.form["email"],
            adresa=request.form["adresa"]
        )

        db.session.add(novi_roditelj)
        db.session.commit()

        return redirect(url_for("roditelji"))

    svi_roditelji = Roditelj.query.all()

    return render_template(
        "roditelji.html",
        roditelji=svi_roditelji
    )

@app.route("/ukloni-roditelja", methods=["POST"])
def ukloni_roditelja():

    sifra = int(request.form["sifra_roditelja"])

    roditelj = db.session.get(Roditelj, sifra)

    if roditelj is None:
        flash("Izabrani roditelj ne postoji.")
        return redirect(url_for("roditelji"))

    veza = RoditeljDete.query.filter_by(
        sifra_roditelja=sifra
    ).first()

    if veza:
        flash("Roditelj ne može biti uklonjen jer je povezan sa jednim ili više dece.")

        return redirect(url_for("roditelji"))

    db.session.delete(roditelj)
    db.session.commit()

    flash("Roditelj je uspešno uklonjen.")

    return redirect(url_for("roditelji"))


@app.route("/deca", methods=["GET", "POST"])
def deca():

    if request.method == "POST":

        novo_dete = Dete(
            ime=request.form["ime"],
            prezime=request.form["prezime"],
            jmbg=request.form["jmbg"],
            datum_rodjenja=request.form["datum_rodjenja"],
            pol=request.form["pol"],
            adresa=request.form["adresa"]
        )

        db.session.add(novo_dete)
        db.session.commit()

        return redirect(url_for("deca"))

    sva_deca = Dete.query.all()

    return render_template(
        "dete.html",
        deca=sva_deca
    )


@app.route("/ukloni-dete", methods=["POST"])
def ukloni_dete():

    sifra = int(request.form["sifra_deteta"])

    dete = db.session.get(Dete, sifra)

    if dete is None:
        flash("Izabrano dete ne postoji.")
        return redirect(url_for("deca"))

    veza = RoditeljDete.query.filter_by(
        sifra_deteta=sifra
    ).first()

    if veza:
        flash("Dete ne može biti uklonjeno jer je povezano sa jednim ili više roditelja.")
        return redirect(url_for("deca"))

    db.session.delete(dete)
    db.session.commit()

    flash("Dete je uspešno uklonjeno.")

    return redirect(url_for("deca"))


@app.route("/roditelj-dete", methods=["GET", "POST"])
def roditelj_dete():

    if request.method == "POST":

        nova_veza = RoditeljDete(
            sifra_roditelja=request.form["sifra_roditelja"],
            sifra_deteta=request.form["sifra_deteta"]
        )

        db.session.add(nova_veza)
        db.session.commit()

        return redirect(url_for("roditelj_dete"))

    svi_roditelji = Roditelj.query.all()
    sva_deca = Dete.query.all()
    sve_veze = RoditeljDete.query.all()

    return render_template(
        "roditelj_dete.html",
        roditelji=svi_roditelji,
        deca=sva_deca,
        veze=sve_veze
    )


@app.route("/ukloni-vezu", methods=["POST"])
def ukloni_vezu():

    sifra_roditelja = int(request.form["sifra_roditelja"])
    sifra_deteta = int(request.form["sifra_deteta"])

    veza = RoditeljDete.query.filter_by(
        sifra_roditelja=sifra_roditelja,
        sifra_deteta=sifra_deteta
    ).first()

    if veza is None:
        flash("Izabrana veza ne postoji.")
        return redirect(url_for("roditelj_dete"))

    evidencija = EvidencijaPrisustva.query.filter_by(
        sifra_roditelja=sifra_roditelja,
        sifra_deteta=sifra_deteta
    ).first()

    odsustvo = NajavaOdsustva.query.filter_by(
        sifra_roditelja=sifra_roditelja,
        sifra_deteta=sifra_deteta
    ).first()

    prijava = PrijavaZaUpis.query.filter_by(
        sifra_roditelja=sifra_roditelja,
        sifra_deteta=sifra_deteta
    ).first()

    if evidencija or odsustvo or prijava:
        flash("Veza ne može biti uklonjena jer postoje prijave za upis, evidencije prisustva ili odsustva.")
        return redirect(url_for("roditelj_dete"))

    db.session.delete(veza)
    db.session.commit()

    flash("Veza roditelja i deteta je uspešno uklonjena.")
    return redirect(url_for("roditelj_dete"))



@app.route("/prijave", methods=["GET", "POST"])
def prijave():

    if request.method == "POST":

        sifre = request.form["veza"].split("-")

        nova_prijava = PrijavaZaUpis(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum_prijave=request.form["datum_prijave"],
            status_prijave=request.form["status_prijave"],
            sifra_kapaciteta=request.form["sifra_kapaciteta"],
            sifra_zaposlenog=request.form["sifra_zaposlenog"],
            napomena=request.form["napomena"]
        )

        db.session.add(nova_prijava)
        db.session.commit()

        return redirect(url_for("prijave"))

    sve_veze = RoditeljDete.query.all()
    svi_kapaciteti = Kapacitet.query.all()
    svi_zaposleni = Zaposleni.query.all()
    sve_prijave = PrijavaZaUpis.query.all()

    return render_template(
        "prijava.html",
        veze=sve_veze,
        kapaciteti=svi_kapaciteti,
        zaposleni=svi_zaposleni,
        prijave=sve_prijave
    )

@app.route("/kapaciteti", methods=["GET", "POST"])
def kapaciteti():

    if request.method == "POST":

        novi_kapacitet = Kapacitet(
            naziv_grupe=request.form["naziv_grupe"],
            broj_mesta=request.form["broj_mesta"],
            opis=request.form["opis"]
        )

        db.session.add(novi_kapacitet)
        db.session.commit()

        return redirect(url_for("kapaciteti"))

    svi_kapaciteti = Kapacitet.query.all()

    return render_template(
        "kapacitet.html",
        kapaciteti=svi_kapaciteti
    )

@app.route("/ukloni-kapacitet", methods=["POST"])
def ukloni_kapacitet():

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

    return redirect(url_for("kapaciteti"))



@app.route("/zaposleni", methods=["GET", "POST"])
def zaposleni():

    if request.method == "POST":

        novi_zaposleni = Zaposleni(
            ime=request.form["ime"],
            prezime=request.form["prezime"],
            jmbg=request.form["jmbg"],
            telefon=request.form["telefon"],
            email=request.form["email"],
            radno_mesto=request.form["radno_mesto"]
        )

        db.session.add(novi_zaposleni)
        db.session.commit()

        return redirect(url_for("zaposleni"))

    svi_zaposleni = Zaposleni.query.all()

    return render_template(
        "zaposleni.html",
        zaposleni=svi_zaposleni
    )

@app.route("/ukloni-zaposlenog", methods=["POST"])
def ukloni_zaposlenog():

    sifra = int(request.form["sifra_zaposlenog"])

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

        nova_odluka = OdlukaOUpisu(
            sifra_prijave=request.form["sifra_prijave"],
            datum_odluke=request.form["datum_odluke"],
            status_odluke=request.form["status_odluke"],
            razlog_odbijanja=request.form["razlog_odbijanja"],
            obrazlozenje=request.form["obrazlozenje"]
        )

        db.session.add(nova_odluka)
        db.session.commit()

        return redirect(url_for("odluke"))

    sve_prijave = PrijavaZaUpis.query.all()
    sve_odluke = OdlukaOUpisu.query.all()

    return render_template(
        "odluke.html",
        prijave=sve_prijave,
        odluke=sve_odluke
    )

@app.route("/ugovori", methods=["GET", "POST"])
def ugovori():

    if request.method == "POST":

        novi_ugovor = Ugovor(
            sifra_odluke=request.form["sifra_odluke"],
            datum_zakljucenja=request.form["datum_zakljucenja"],
            datum_pocetka=request.form["datum_pocetka"],
            datum_zavrsetka=request.form["datum_zavrsetka"] or None,
            status_ugovora=request.form["status_ugovora"],
            napomena=request.form["napomena"]
        )

        db.session.add(novi_ugovor)
        db.session.commit()

        return redirect(url_for("ugovori"))

    sve_odluke = OdlukaOUpisu.query.all()
    svi_ugovori = Ugovor.query.all()

    return render_template(
        "ugovori.html",
        odluke=sve_odluke,
        ugovori=svi_ugovori
    )

@app.route("/prisustvo", methods=["GET", "POST"])
def prisustvo():

    if request.method == "POST":

        sifre = request.form["veza"].split("-")

        nova_evidencija = EvidencijaPrisustva(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum=request.form["datum"],
            status_prisustva=request.form["status_prisustva"]
        )

        db.session.add(nova_evidencija)
        db.session.commit()

        return redirect(url_for("prisustvo"))

    sve_veze = RoditeljDete.query.all()
    sve_evidencije = EvidencijaPrisustva.query.all()

    return render_template(
        "prisustvo.html",
        veze=sve_veze,
        evidencije=sve_evidencije
    )

@app.route("/ukloni-prisustvo", methods=["POST"])
def ukloni_prisustvo():

    sifra = int(request.form["sifra_evidencije"])

    evidencija = db.session.get(EvidencijaPrisustva, sifra)

    if evidencija is None:
        flash("Izabrana evidencija prisustva ne postoji.")
        return redirect(url_for("prisustvo"))

    db.session.delete(evidencija)
    db.session.commit()

    flash("Evidencija prisustva je uspešno uklonjena.")

    return redirect(url_for("prisustvo"))

@app.route("/odsustva", methods=["GET", "POST"])
def odsustva():

    if request.method == "POST":

        sifre = request.form["veza"].split("-")

        nova_najava = NajavaOdsustva(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum_od=request.form["datum_od"],
            datum_do=request.form["datum_do"],
            razlog=request.form["razlog"]
        )

        db.session.add(nova_najava)
        db.session.commit()

        return redirect(url_for("odsustva"))

    sve_veze = RoditeljDete.query.all()
    sva_odsustva = NajavaOdsustva.query.all()

    return render_template(
        "odsustvo.html",
        veze=sve_veze,
        odsustva=sva_odsustva
    )

@app.route("/ukloni-odsustvo", methods=["POST"])
def ukloni_odsustvo():

    sifra = int(request.form["sifra_najave"])

    odsustvo = db.session.get(NajavaOdsustva, sifra)

    if odsustvo is None:
        flash("Izabrana najava odsustva ne postoji.")
        return redirect(url_for("odsustva"))

    db.session.delete(odsustvo)
    db.session.commit()

    flash("Najava odsustva je uspešno uklonjena.")

    return redirect(url_for("odsustva"))


if __name__ == "__main__":
    app.run(debug=True)