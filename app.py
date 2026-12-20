
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import text, func
from models import (
    db, Roditelj, Dete, RoditeljDete,
    PrijavaZaUpis, Kapacitet, Zaposleni,
    OdlukaOUpisu, Ugovor, EvidencijaPrisustva,
    NajavaOdsustva, Faktura, Uplata, Refundacija
)
from datetime import datetime
from decimal import Decimal, InvalidOperation


app = Flask(__name__)

app.config["SECRET_KEY"] = "vrtic-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:@localhost:3306/vrtic"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


def proveri_iznos(vrednost):
    try:
        iznos = Decimal(vrednost)
    except (ValueError, InvalidOperation, TypeError):
        return None

    if not iznos.is_finite():
        return None

    if iznos <= 0:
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
        flash("Došlo je do greške prilikom čuvanja podataka.", "danger")
        return redirect(url_for(ruta))

    flash(poruka, "success")
    return redirect(url_for(ruta))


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
        datum_rodjenja = procitaj_datum(
            request.form["datum_rodjenja"]
        )

        if datum_rodjenja is None:
            return "Datum rodjenja nije ispravan."

        novo_dete = Dete(
            ime=request.form["ime"],
            prezime=request.form["prezime"],
            jmbg=request.form["jmbg"],
            datum_rodjenja=datum_rodjenja,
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

        datum_prijave = procitaj_datum(
            request.form["datum_prijave"]
        )

        if datum_prijave is None:
            return "Datum prijave nije ispravan."

        nova_prijava = PrijavaZaUpis(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum_prijave=datum_prijave,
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
        datum_odluke = procitaj_datum(
            request.form["datum_odluke"]
        )

        if datum_odluke is None:
            return "Datum odluke nije ispravan."

        nova_odluka = OdlukaOUpisu(
            sifra_prijave=request.form["sifra_prijave"],
            datum_odluke=datum_odluke,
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
        datum_zakljucenja = procitaj_datum(
            request.form["datum_zakljucenja"]
        )

        datum_pocetka = procitaj_datum(
            request.form["datum_pocetka"]
        )

        datum_zavrsetka = None

        if request.form["datum_zavrsetka"]:
            datum_zavrsetka = procitaj_datum(
                request.form["datum_zavrsetka"]
            )

        if (
            datum_zakljucenja is None
            or datum_pocetka is None
            or (
                request.form["datum_zavrsetka"]
                and datum_zavrsetka is None
            )
        ):
            return "Datumi ugovora nisu ispravno uneti."

        if datum_zavrsetka and datum_zavrsetka < datum_pocetka:
            return "Datum zavrsetka ne moze biti pre datuma pocetka."

        novi_ugovor = Ugovor(
            sifra_odluke=request.form["sifra_odluke"],
            datum_zakljucenja=datum_zakljucenja,
            datum_pocetka=datum_pocetka,
            datum_zavrsetka=datum_zavrsetka,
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
        try:
            sifra_ugovora = int(request.form["sifra_ugovora"])
        except (ValueError, KeyError, TypeError):
            return finansijska_greska("Izabrani ugovor nije ispravan.", "fakture")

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
            return finansijska_greska("Datumi fakture nisu ispravno uneti.", "fakture")

        if datum_dospeca < datum_izdavanja:
            return finansijska_greska("Datum dospeća ne može biti pre datuma izdavanja.", "fakture")

        if iznos is None:
            return finansijska_greska("Iznos fakture mora biti ispravan broj veći od nule, sa najviše dve decimale.", "fakture")

        ugovor = Ugovor.query.filter_by(
            sifra_ugovora=sifra_ugovora,
            status_ugovora="Aktivan"
        ).first()

        if not ugovor:
            return finansijska_greska("Faktura se može izdati samo za aktivan ugovor.", "fakture")

        nova_faktura = Faktura(
            sifra_ugovora=sifra_ugovora,
            datum_izdavanja=datum_izdavanja,
            datum_dospeca=datum_dospeca,
            iznos=iznos,
            status_fakture="Neplaćena"
        )

        db.session.add(nova_faktura)

        return finansijsko_cuvanje("Faktura je uspešno dodata.", "fakture")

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
            return finansijska_greska("Početni datum filtera nije ispravan.", "fakture")

        upit = upit.filter(
            Faktura.datum_izdavanja >= datum_od_obj
        )

    if datum_do:
        datum_do_obj = procitaj_datum(datum_do)

        if datum_do_obj is None:
            return finansijska_greska("Krajnji datum filtera nije ispravan.", "fakture")

        upit = upit.filter(
            Faktura.datum_izdavanja <= datum_do_obj
        )

    if sifra_fakture:
        try:
            sifra_fakture_broj = int(sifra_fakture)
        except ValueError:
            return finansijska_greska("Šifra fakture nije ispravna.", "fakture")

        upit = upit.filter(
            Faktura.sifra_fakture == sifra_fakture_broj
        )

    sve_fakture = upit.order_by(
        Faktura.datum_izdavanja.desc()
    ).all()

    aktivni_ugovori = Ugovor.query.filter_by(
        status_ugovora="Aktivan"
    ).all()

    sve_uplate = Uplata.query.all()

    uplate_po_fakturi = {
        uplata.sifra_fakture: uplata
        for uplata in sve_uplate
    }

    return render_template(
        "fakture.html",
        fakture=sve_fakture,
        ugovori=aktivni_ugovori,
        status=status,
        datum_od=datum_od,
        datum_do=datum_do,
        sifra_fakture=sifra_fakture,
        uplate_po_fakturi=uplate_po_fakturi
    )


@app.route("/izmeni-fakturu/<int:sifra_fakture>", methods=["POST"])
def izmeni_fakturu(sifra_fakture):
    faktura = Faktura.query.get_or_404(sifra_fakture)

    datum_izdavanja = procitaj_datum(
        request.form.get("datum_izdavanja")
    )

    datum_dospeca = procitaj_datum(
        request.form.get("datum_dospeca")
    )

    if datum_izdavanja is None or datum_dospeca is None:
        return finansijska_greska("Datumi fakture nisu ispravno uneti.", "fakture")

    if datum_dospeca < datum_izdavanja:
        return finansijska_greska("Datum dospeća ne može biti pre datuma izdavanja.", "fakture")

    uplata = Uplata.query.filter_by(
        sifra_fakture=sifra_fakture
    ).first()

    if not uplata:
        iznos = proveri_iznos(
            request.form.get("iznos")
        )

        if iznos is None:
            return finansijska_greska("Iznos fakture mora biti ispravan broj veći od nule, sa najviše dve decimale.", "fakture")

        faktura.iznos = iznos

    faktura.datum_izdavanja = datum_izdavanja
    faktura.datum_dospeca = datum_dospeca

    return finansijsko_cuvanje("Faktura je uspešno izmenjena.", "fakture")


@app.route("/uplate", methods=["GET", "POST"])
def uplate():
    if request.method == "POST":
        try:
            sifra_fakture = int(request.form["sifra_fakture"])
        except (ValueError, KeyError, TypeError):
            return finansijska_greska("Šifra fakture nije ispravna.", "uplate")

        datum_uplate = procitaj_datum(
            request.form.get("datum_uplate")
        )

        nacin_placanja = request.form.get("nacin_placanja", "")

        if datum_uplate is None:
            return finansijska_greska("Datum uplate nije ispravan.", "uplate")

        dozvoljeni_nacini = [
            "Gotovina",
            "Uplata na račun",
            "Kartica"
        ]

        if nacin_placanja not in dozvoljeni_nacini:
            return finansijska_greska("Izabrani način plaćanja nije ispravan.", "uplate")

        faktura = Faktura.query.get(sifra_fakture)

        if not faktura:
            return finansijska_greska("Izabrana faktura ne postoji.", "uplate")

        if faktura.status_fakture not in ["Neplaćena", "Neplacena"]:
            return finansijska_greska("Uplata se može evidentirati samo za neplaćenu fakturu.", "uplate")

        if Uplata.query.filter_by(
            sifra_fakture=sifra_fakture
        ).first():
            return finansijska_greska("Za ovu fakturu već postoji evidentirana uplata.", "uplate")

        nova_uplata = Uplata(
            sifra_fakture=sifra_fakture,
            datum_uplate=datum_uplate,
            nacin_placanja=nacin_placanja
        )

        faktura.status_fakture = "Plaćena"

        db.session.add(nova_uplata)

        return finansijsko_cuvanje("Uplata je uspešno evidentirana.", "uplate")

    upit = db.session.query(Uplata, Faktura).join(
        Faktura,
        Uplata.sifra_fakture == Faktura.sifra_fakture
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    nacin_placanja_filter = request.args.get("nacin_placanja", "")
    sifra_fakture = request.args.get("sifra_fakture", "")

    if datum_od:
        datum_od_obj = procitaj_datum(datum_od)

        if datum_od_obj is None:
            return finansijska_greska("Početni datum filtera nije ispravan.", "uplate")

        upit = upit.filter(
            Uplata.datum_uplate >= datum_od_obj
        )

    if datum_do:
        datum_do_obj = procitaj_datum(datum_do)

        if datum_do_obj is None:
            return finansijska_greska("Krajnji datum filtera nije ispravan.", "uplate")

        upit = upit.filter(
            Uplata.datum_uplate <= datum_do_obj
        )

    if nacin_placanja_filter:
        upit = upit.filter(
            Uplata.nacin_placanja == nacin_placanja_filter
        )

    if sifra_fakture:
        try:
            sifra_fakture_broj = int(sifra_fakture)
        except ValueError:
            return finansijska_greska("Šifra fakture nije ispravna.", "uplate")

        upit = upit.filter(
            Uplata.sifra_fakture == sifra_fakture_broj
        )

    sve_uplate = upit.order_by(
        Uplata.datum_uplate.desc()
    ).all()

    neplacene_fakture = Faktura.query.filter(
        Faktura.status_fakture.in_(["Neplaćena", "Neplacena"])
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


@app.route("/izmeni-uplatu/<int:sifra_uplate>", methods=["POST"])
def izmeni_uplatu(sifra_uplate):
    uplata = Uplata.query.get_or_404(sifra_uplate)

    datum_uplate = procitaj_datum(
        request.form.get("datum_uplate")
    )

    nacin_placanja = request.form.get("nacin_placanja", "")

    if datum_uplate is None:
        return finansijska_greska("Uneti datum uplate nije ispravan.", "uplate")

    dozvoljeni_nacini = [
        "Gotovina",
        "Uplata na račun",
        "Kartica"
    ]

    if nacin_placanja not in dozvoljeni_nacini:
        return finansijska_greska("Izabrani način plaćanja nije ispravan.", "uplate")

    postojece_refundacije = Refundacija.query.filter_by(
        sifra_uplate=sifra_uplate
    ).all()

    for refundacija in postojece_refundacije:
        if datum_uplate > refundacija.datum_refundacije:
            return finansijska_greska("Datum uplate ne može biti posle datuma već evidentirane refundacije.", "uplate")

    uplata.datum_uplate = datum_uplate
    uplata.nacin_placanja = nacin_placanja

    return finansijsko_cuvanje("Uplata je uspešno izmenjena.", "uplate")


@app.route("/refundacije", methods=["GET", "POST"])
def refundacije():
    if request.method == "POST":
        try:
            sifra_uplate = int(request.form["sifra_uplate"])
        except (ValueError, KeyError, TypeError):
            return finansijska_greska("Šifra uplate nije ispravna.", "refundacije")

        datum_refundacije = procitaj_datum(
            request.form.get("datum_refundacije")
        )

        iznos_refundacije = proveri_iznos(
            request.form.get("iznos_refundacije")
        )

        razlog = request.form.get("razlog", "")

        if datum_refundacije is None:
            return finansijska_greska("Datum refundacije nije ispravan.", "refundacije")

        if iznos_refundacije is None:
            return finansijska_greska("Iznos refundacije mora biti ispravan broj veći od nule, sa najviše dve decimale.", "refundacije")

        uplata = Uplata.query.get(sifra_uplate)

        if not uplata:
            return finansijska_greska("Izabrana uplata ne postoji.", "refundacije")

        if datum_refundacije < uplata.datum_uplate:
            return finansijska_greska("Datum refundacije ne može biti pre datuma uplate.", "refundacije")

        faktura = Faktura.query.get(uplata.sifra_fakture)

        if not faktura:
            return finansijska_greska("Faktura povezana sa uplatom ne postoji.", "refundacije")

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
            return finansijska_greska("Ukupan iznos refundacije ne može biti veći od iznosa fakture.", "refundacije")

        nova_refundacija = Refundacija(
            sifra_uplate=sifra_uplate,
            datum_refundacije=datum_refundacije,
            iznos_refundacije=iznos_refundacije,
            razlog=razlog
        )

        db.session.add(nova_refundacija)

        return finansijsko_cuvanje("Refundacija je uspešno evidentirana.", "refundacije")

    upit = (
        db.session.query(Refundacija, Uplata, Faktura)
        .join(Uplata, Refundacija.sifra_uplate == Uplata.sifra_uplate)
        .join(Faktura, Uplata.sifra_fakture == Faktura.sifra_fakture)
    )

    datum_od = request.args.get("datum_od", "")
    datum_do = request.args.get("datum_do", "")
    sifra_uplate = request.args.get("sifra_uplate", "")

    if datum_od:
        datum_od_obj = procitaj_datum(datum_od)

        if datum_od_obj is None:
            return finansijska_greska("Početni datum filtera nije ispravan.", "refundacije")

        upit = upit.filter(
            Refundacija.datum_refundacije >= datum_od_obj
        )

    if datum_do:
        datum_do_obj = procitaj_datum(datum_do)

        if datum_do_obj is None:
            return finansijska_greska("Krajnji datum filtera nije ispravan.", "refundacije")

        upit = upit.filter(
            Refundacija.datum_refundacije <= datum_do_obj
        )

    if sifra_uplate:
        try:
            sifra_uplate_broj = int(sifra_uplate)
        except ValueError:
            return finansijska_greska("Šifra uplate nije ispravna.", "refundacije")

        upit = upit.filter(
            Refundacija.sifra_uplate == sifra_uplate_broj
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


@app.route("/izmeni-refundaciju/<int:sifra_refundacije>", methods=["POST"])
def izmeni_refundaciju(sifra_refundacije):
    refundacija = Refundacija.query.get_or_404(sifra_refundacije)

    datum_refundacije = procitaj_datum(
        request.form.get("datum_refundacije")
    )

    iznos_refundacije = proveri_iznos(
        request.form.get("iznos_refundacije")
    )

    razlog = request.form.get("razlog", "")

    if datum_refundacije is None:
        return finansijska_greska("Datum refundacije nije ispravan.", "refundacije")

    if iznos_refundacije is None:
        return finansijska_greska("Iznos refundacije mora biti ispravan broj veći od nule, sa najviše dve decimale.", "refundacije")

    uplata = Uplata.query.get_or_404(
        refundacija.sifra_uplate
    )

    faktura = Faktura.query.get_or_404(
        uplata.sifra_fakture
    )

    if datum_refundacije < uplata.datum_uplate:
        return finansijska_greska("Datum refundacije ne može biti pre datuma uplate.", "refundacije")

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
        return finansijska_greska("Ukupan iznos refundacija ne može biti veći od iznosa fakture.", "refundacije")

    refundacija.datum_refundacije = datum_refundacije
    refundacija.iznos_refundacije = iznos_refundacije
    refundacija.razlog = razlog

    return finansijsko_cuvanje("Refundacija je uspešno izmenjena.", "refundacije")


@app.route("/prisustvo", methods=["GET", "POST"])
def prisustvo():
    if request.method == "POST":
        sifre = request.form["veza"].split("-")

        datum = procitaj_datum(
            request.form["datum"]
        )

        if datum is None:
            return "Datum prisustva nije ispravan."

        nova_evidencija = EvidencijaPrisustva(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum=datum,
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

        datum_od = procitaj_datum(
            request.form["datum_od"]
        )

        datum_do = procitaj_datum(
            request.form["datum_do"]
        )

        if datum_od is None or datum_do is None:
            return "Datumi odsustva nisu ispravno uneti."

        if datum_do < datum_od:
            return "Datum zavrsetka odsustva ne moze biti pre pocetnog datuma."

        nova_najava = NajavaOdsustva(
            sifra_roditelja=int(sifre[0]),
            sifra_deteta=int(sifre[1]),
            datum_od=datum_od,
            datum_do=datum_do,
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
            Decimal(str(f.iznos))
            for uplata in sve_uplate
            for f in [Faktura.query.get(uplata.sifra_fakture)]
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


if __name__ == "__main__":
    app.run(debug=True)
