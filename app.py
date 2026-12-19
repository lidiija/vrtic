from flask import Flask, render_template, request, redirect, url_for
from sqlalchemy import text, func
from models import (
    db, Roditelj, Dete, RoditeljDete,
    PrijavaZaUpis, Kapacitet, Zaposleni,
    OdlukaOUpisu, Ugovor, EvidencijaPrisustva,
    NajavaOdsustva, Faktura, Uplata, Refundacija
)
from datetime import datetime
from decimal import Decimal

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:@localhost:3306/vrtic"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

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
@app.route("/fakture", methods=["GET", "POST"])
def fakture():

    if request.method == "POST":
        sifra_ugovora = request.form["sifra_ugovora"]

        datum_izdavanja = datetime.strptime(
            request.form["datum_izdavanja"], "%Y-%m-%d"
        ).date()

        datum_dospeca = datetime.strptime(
            request.form["datum_dospeca"], "%Y-%m-%d"
        ).date()

        iznos = float(request.form["iznos"])

        if datum_dospeca < datum_izdavanja or iznos <= 0:
            return "Datum dospeća ne može biti pre datuma izdavanja, a iznos mora biti pozitivan."

        ugovor = Ugovor.query.filter_by(
            sifra_ugovora=sifra_ugovora,
            status_ugovora="Aktivan"
        ).first()

        if not ugovor:
            return "Faktura se može izdati samo za aktivan ugovor."

        nova_faktura = Faktura(
            sifra_ugovora=sifra_ugovora,
            datum_izdavanja=datum_izdavanja,
            datum_dospeca=datum_dospeca,
            iznos=iznos,
            status_fakture="Neplaćena"
        )

        db.session.add(nova_faktura)
        db.session.commit()

        return redirect(url_for("fakture"))

    # PRETRAGA I FILTRIRANJE FAKTURA

    upit = Faktura.query

    status = request.args.get("status", "")
    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    sifra_fakture = request.args.get("sifra_fakture", "")

    if status:
        upit = upit.filter_by(status_fakture=status)

    if datum_od:
        upit = upit.filter(
            Faktura.datum_izdavanja >= datetime.strptime(
                datum_od, "%Y-%m-%d"
            ).date()
        )

    if datum_do:
        upit = upit.filter(
            Faktura.datum_izdavanja <= datetime.strptime(
                datum_do, "%Y-%m-%d"
            ).date()
        )

    if sifra_fakture:
        upit = upit.filter(
            Faktura.sifra_fakture == int(sifra_fakture)
        )

    sve_fakture = upit.order_by(
        Faktura.datum_izdavanja.desc()
    ).all()

    aktivni_ugovori = Ugovor.query.filter_by(
        status_ugovora="Aktivan"
    ).all()

    return render_template(
        "fakture.html",
        fakture=sve_fakture,
        ugovori=aktivni_ugovori,
        status=status,
        datum_od=datum_od,
        datum_do=datum_do,
        sifra_fakture=sifra_fakture
    )
@app.route("/uplate", methods=["GET", "POST"])
def uplate():

    if request.method == "POST":
        sifra_fakture = int(request.form["sifra_fakture"])

        datum_uplate = datetime.strptime(
            request.form["datum_uplate"], "%Y-%m-%d"
        ).date()

        nacin_placanja = request.form["nacin_placanja"]

        faktura = Faktura.query.get(sifra_fakture)

        if not faktura:
            return "Izabrana faktura ne postoji."

        if faktura.status_fakture == "Plaćena":
            return "Ova faktura je već plaćena."

        if Uplata.query.filter_by(
            sifra_fakture=sifra_fakture
        ).first():
            return "Za ovu fakturu već postoji evidentirana uplata."

        nova_uplata = Uplata(
            sifra_fakture=sifra_fakture,
            datum_uplate=datum_uplate,
            nacin_placanja=nacin_placanja
        )

        faktura.status_fakture = "Plaćena"

        db.session.add(nova_uplata)
        db.session.commit()

        return redirect(url_for("uplate"))

    # PRETRAGA I FILTRIRANJE UPLATA

    upit = db.session.query(Uplata, Faktura).join(
        Faktura,
        Uplata.sifra_fakture == Faktura.sifra_fakture
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    nacin_placanja_filter = request.args.get("nacin_placanja", "")
    sifra_fakture = request.args.get("sifra_fakture", "")

    if datum_od:
        upit = upit.filter(
            Uplata.datum_uplate >= datetime.strptime(
                datum_od, "%Y-%m-%d"
            ).date()
        )

    if datum_do:
        upit = upit.filter(
            Uplata.datum_uplate <= datetime.strptime(
                datum_do, "%Y-%m-%d"
            ).date()
        )

    if nacin_placanja_filter:
        upit = upit.filter(
            Uplata.nacin_placanja == nacin_placanja_filter
        )

    if sifra_fakture:
        upit = upit.filter(
            Uplata.sifra_fakture == int(sifra_fakture)
        )

    sve_uplate = upit.order_by(
        Uplata.datum_uplate.desc()
    ).all()

    neplacene_fakture = Faktura.query.filter_by(
        status_fakture="Neplaćena"
    ).all()

    return render_template(
        "uplate.html",
        fakture=neplacene_fakture,
        uplate=sve_uplate,
        datum_od=datum_od,
        datum_do=datum_do,
        nacin_placanja_filter=nacin_placanja_filter,
        sifra_fakture=sifra_fakture
    )

@app.route("/refundacije", methods=["GET", "POST"])
def refundacije():

    if request.method == "POST":
        sifra_uplate = int(request.form["sifra_uplate"])

        datum_refundacije = datetime.strptime(
            request.form["datum_refundacije"], "%Y-%m-%d"
        ).date()

        iznos_refundacije = Decimal(
            request.form["iznos_refundacije"]
        )

        razlog = request.form["razlog"]

        uplata = Uplata.query.get(sifra_uplate)

        if not uplata:
            return "Izabrana uplata ne postoji."

        faktura = Faktura.query.get(uplata.sifra_fakture)

        if iznos_refundacije <= 0:
            return "Iznos refundacije mora biti veći od nule."

        postojece_refundacije = Refundacija.query.filter_by(
            sifra_uplate=sifra_uplate
        ).all()

        vec_refundirano = sum(
            (r.iznos_refundacije for r in postojece_refundacije),
            Decimal("0.00")
        )

        if vec_refundirano + iznos_refundacije > Decimal(str(faktura.iznos)):
            return "Ukupan iznos refundacije ne može biti veći od iznosa fakture."

        nova_refundacija = Refundacija(
            sifra_uplate=sifra_uplate,
            datum_refundacije=datum_refundacije,
            iznos_refundacije=iznos_refundacije,
            razlog=razlog
        )

        db.session.add(nova_refundacija)
        db.session.commit()

        return redirect(url_for("refundacije"))

    # PRETRAGA I FILTRIRANJE REFUNDACIJA

    upit = (
        db.session.query(Refundacija, Uplata, Faktura)
        .join(Uplata, Refundacija.sifra_uplate == Uplata.sifra_uplate)
        .join(Faktura, Uplata.sifra_fakture == Faktura.sifra_fakture)
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    sifra_uplate = request.args.get("sifra_uplate", "")

    if datum_od:
        upit = upit.filter(
            Refundacija.datum_refundacije >= datetime.strptime(
                datum_od, "%Y-%m-%d"
            ).date()
        )

    if datum_do:
        upit = upit.filter(
            Refundacija.datum_refundacije <= datetime.strptime(
                datum_do, "%Y-%m-%d"
            ).date()
        )

    if sifra_uplate:
        upit = upit.filter(
            Refundacija.sifra_uplate == int(sifra_uplate)
        )

    sve_refundacije = upit.order_by(
        Refundacija.datum_refundacije.desc()
    ).all()

    sve_uplate = (
        db.session.query(Uplata, Faktura)
        .join(Faktura, Uplata.sifra_fakture == Faktura.sifra_fakture)
        .all()
    )

    return render_template(
        "refundacije.html",
        uplate=sve_uplate,
        refundacije=sve_refundacije,
        datum_od=datum_od,
        datum_do=datum_do,
        sifra_uplate=sifra_uplate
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
            Decimal(str(Faktura.query.get(u.sifra_fakture).iznos))
            for u in sve_uplate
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
        Faktura.status_fakture == "Neplaćena",
        Faktura.datum_dospeca < danas
    ).order_by(Faktura.datum_dospeca.asc()).all()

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

@app.route("/finansijski-izvestaji")
def finansijski_izvestaji():

    # Rečnik u kojem čuvamo finansijske podatke za svaki mesec
    izvestaji = {}

    # 1. Ukupno fakturisano po mesecu izdavanja fakture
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

    # 2. Ukupno naplaćeno po mesecu uplate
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

    # 3. Ukupno refundirano po mesecu refundacije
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

    # Priprema podataka za prikaz na stranici
    redovi = []

    for (godina, mesec), podaci in sorted(izvestaji.items(), reverse=True):
        neto_naplaceno = podaci["naplaceno"] - podaci["refundirano"]

        redovi.append({
            "godina": godina,
            "mesec": mesec,
            "fakturisano": podaci["fakturisano"],
            "naplaceno": podaci["naplaceno"],
            "refundirano": podaci["refundirano"],
            "neto_naplaceno": neto_naplaceno
        })

    # Ukupni iznosi za sve mesece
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

    ukupno_neto = ukupno_naplaceno - ukupno_refundirano

    return render_template(
        "finansijski_izvestaji.html",
        redovi=redovi,
        ukupno_fakturisano=ukupno_fakturisano,
        ukupno_naplaceno=ukupno_naplaceno,
        ukupno_refundirano=ukupno_refundirano,
        ukupno_neto=ukupno_neto
    )


if __name__ == "__main__":
    app.run(debug=True)