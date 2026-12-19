from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKeyConstraint


db = SQLAlchemy()


class Roditelj(db.Model):
    __tablename__ = "roditelj"

    sifra_roditelja = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    jmbg = db.Column(db.String(13), unique=True, nullable=False)
    telefon = db.Column(db.String(20))
    email = db.Column(db.String(100))
    adresa = db.Column(db.String(150))

    deca = db.relationship("RoditeljDete", back_populates="roditelj")


class Dete(db.Model):
    __tablename__ = "dete"

    sifra_deteta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    jmbg = db.Column(db.String(13), unique=True, nullable=False)
    datum_rodjenja = db.Column(db.Date, nullable=False)
    pol = db.Column(db.String(10))
    adresa = db.Column(db.String(150))

    roditelji = db.relationship("RoditeljDete", back_populates="dete")


class RoditeljDete(db.Model):
    __tablename__ = "roditelj_dete"

    sifra_roditelja = db.Column(
        db.Integer,
        db.ForeignKey("roditelj.sifra_roditelja"),
        primary_key=True
    )

    sifra_deteta = db.Column(
        db.Integer,
        db.ForeignKey("dete.sifra_deteta"),
        primary_key=True
    )

    roditelj = db.relationship("Roditelj", back_populates="deca")
    dete = db.relationship("Dete", back_populates="roditelji")


class PrijavaZaUpis(db.Model):
    __tablename__ = "prijava_za_upis"

    sifra_prijave = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_roditelja = db.Column(db.Integer, nullable=False)
    sifra_deteta = db.Column(db.Integer, nullable=False)

    datum_prijave = db.Column(db.Date, nullable=False)
    status_prijave = db.Column(db.String(30), nullable=False)
    napomena = db.Column(db.String(255))

    sifra_kapaciteta = db.Column(
        db.Integer,
        db.ForeignKey("kapacitet.sifra_kapaciteta"),
        nullable=False
    )

    sifra_zaposlenog = db.Column(
        db.Integer,
        db.ForeignKey("zaposleni.sifra_zaposlenog"),
        nullable=False
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["sifra_roditelja", "sifra_deteta"],
            ["roditelj_dete.sifra_roditelja",
             "roditelj_dete.sifra_deteta"]
        ),
    )


class OdlukaOUpisu(db.Model):
    __tablename__ = "odluka_o_upisu"

    sifra_odluke = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sifra_prijave = db.Column(
        db.Integer,
        db.ForeignKey("prijava_za_upis.sifra_prijave"),
        nullable=False
    )
    datum_odluke = db.Column(db.Date, nullable=False)
    status_odluke = db.Column(db.String(30), nullable=False)
    razlog_odbijanja = db.Column(db.String(255))
    obrazlozenje = db.Column(db.String(500))


class Ugovor(db.Model):
    __tablename__ = "ugovor"

    sifra_ugovora = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sifra_odluke = db.Column(
        db.Integer,
        db.ForeignKey("odluka_o_upisu.sifra_odluke"),
        nullable=False
    )
    datum_zakljucenja = db.Column(db.Date, nullable=False)
    datum_pocetka = db.Column(db.Date, nullable=False)
    datum_zavrsetka = db.Column(db.Date)
    status_ugovora = db.Column(db.String(30), nullable=False)
    napomena = db.Column(db.String(255))


class Kapacitet(db.Model):
    __tablename__ = "kapacitet"

    sifra_kapaciteta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    naziv_grupe = db.Column(db.String(100), nullable=False)
    broj_mesta = db.Column(db.Integer, nullable=False)
    opis = db.Column(db.String(255))


class Zaposleni(db.Model):
    __tablename__ = "zaposleni"

    sifra_zaposlenog = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    jmbg = db.Column(db.String(13), unique=True, nullable=False)
    telefon = db.Column(db.String(20))
    email = db.Column(db.String(100))
    radno_mesto = db.Column(db.String(100), nullable=False)


class EvidencijaPrisustva(db.Model):
    __tablename__ = "evidencija_prisustva"

    sifra_evidencije = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_roditelja = db.Column(db.Integer, nullable=False)
    sifra_deteta = db.Column(db.Integer, nullable=False)

    datum = db.Column(db.Date, nullable=False)
    status_prisustva = db.Column(db.String(30), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(
            ["sifra_roditelja", "sifra_deteta"],
            ["roditelj_dete.sifra_roditelja",
             "roditelj_dete.sifra_deteta"]
        ),
    )


class NajavaOdsustva(db.Model):
    __tablename__ = "najava_odsustva"

    sifra_najave = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_roditelja = db.Column(db.Integer, nullable=False)
    sifra_deteta = db.Column(db.Integer, nullable=False)

    datum_od = db.Column(db.Date, nullable=False)
    datum_do = db.Column(db.Date, nullable=False)
    razlog = db.Column(db.String(255))

    __table_args__ = (
        ForeignKeyConstraint(
            ["sifra_roditelja", "sifra_deteta"],
            ["roditelj_dete.sifra_roditelja",
             "roditelj_dete.sifra_deteta"]
        ),
    )


class Faktura(db.Model):
    __tablename__ = "faktura"

    sifra_fakture = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_ugovora = db.Column(
        db.Integer,
        db.ForeignKey("ugovor.sifra_ugovora"),
        nullable=False
    )

    datum_izdavanja = db.Column(db.Date, nullable=False)
    datum_dospeca = db.Column(db.Date, nullable=False)
    iznos = db.Column(db.Numeric(10, 2), nullable=False)
    status_fakture = db.Column(db.String(30), nullable=False)


class Uplata(db.Model):
    __tablename__ = "uplata"

    sifra_uplate = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_fakture = db.Column(
        db.Integer,
        db.ForeignKey("faktura.sifra_fakture"),
        nullable=False,
        unique=True,
      
    )

    datum_uplate = db.Column(db.Date, nullable=False)
    nacin_placanja = db.Column(db.String(50))


class Refundacija(db.Model):
    __tablename__ = "refundacija"

    sifra_refundacije = db.Column(db.Integer, primary_key=True, autoincrement=True)

    sifra_uplate = db.Column(
        db.Integer,
        db.ForeignKey("uplata.sifra_uplate"),
        nullable=False
    )

    datum_refundacije = db.Column(db.Date, nullable=False)
    iznos_refundacije = db.Column(db.Numeric(10, 2), nullable=False)
    razlog = db.Column(db.String(255))
