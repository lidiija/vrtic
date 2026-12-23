-- BAZA PODATAKA: VRTIC

CREATE DATABASE IF NOT EXISTS vrtic
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE vrtic;

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";

-- TABELA DETE
CREATE TABLE IF NOT EXISTS dete (
    sifra_deteta VARCHAR(36) NOT NULL,
    ime VARCHAR(50) NOT NULL,
    prezime VARCHAR(50) NOT NULL,
    jmbg VARCHAR(13) NOT NULL,
    datum_rodjenja DATE NOT NULL,
    pol ENUM('M','Ž','','') NOT NULL,
    adresa VARCHAR(150) DEFAULT NULL,
    PRIMARY KEY (sifra_deteta),
    UNIQUE KEY jmbg (jmbg)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA RODITELJ
CREATE TABLE IF NOT EXISTS roditelj (
    sifra_roditelja VARCHAR(36) NOT NULL,
    broj_roditelja INT NOT NULL AUTO_INCREMENT,
    ime VARCHAR(50) NOT NULL,
    prezime VARCHAR(50) NOT NULL,
    jmbg VARCHAR(13) NOT NULL,
    telefon VARCHAR(20) DEFAULT NULL,
    email VARCHAR(100) DEFAULT NULL,
    adresa VARCHAR(150) DEFAULT NULL,
    PRIMARY KEY (sifra_roditelja),
    UNIQUE KEY broj_roditelja (broj_roditelja),
    UNIQUE KEY jmbg (jmbg)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA RODITELJ_DETE
CREATE TABLE IF NOT EXISTS roditelj_dete (
    sifra_roditelja VARCHAR(36) NOT NULL,
    sifra_deteta VARCHAR(36) NOT NULL,
    PRIMARY KEY (sifra_roditelja, sifra_deteta),
    KEY sifra_deteta (sifra_deteta),
    CONSTRAINT roditelj_dete_ibfk_1
        FOREIGN KEY (sifra_roditelja) REFERENCES roditelj(sifra_roditelja),
    CONSTRAINT roditelj_dete_ibfk_2
        FOREIGN KEY (sifra_deteta) REFERENCES dete(sifra_deteta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA ZAPOSLENI
CREATE TABLE IF NOT EXISTS zaposleni (
    sifra_zaposlenog VARCHAR(36) NOT NULL,
    ime VARCHAR(50) NOT NULL,
    prezime VARCHAR(50) NOT NULL,
    jmbg VARCHAR(13) NOT NULL,
    telefon VARCHAR(20) DEFAULT NULL,
    email VARCHAR(100) DEFAULT NULL,
    radno_mesto VARCHAR(100) NOT NULL,
    PRIMARY KEY (sifra_zaposlenog),
    UNIQUE KEY jmbg (jmbg)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA KORISNIK
CREATE TABLE IF NOT EXISTS korisnik (
    sifra_korisnika VARCHAR(36) NOT NULL,
    email VARCHAR(100) NOT NULL,
    lozinka_hash VARCHAR(255) NOT NULL,
    uloga VARCHAR(30) NOT NULL,
    sifra_roditelja VARCHAR(36) DEFAULT NULL,
    sifra_zaposlenog VARCHAR(36) DEFAULT NULL,
    PRIMARY KEY (sifra_korisnika),
    UNIQUE KEY email (email),
    UNIQUE KEY sifra_roditelja (sifra_roditelja),
    UNIQUE KEY sifra_zaposlenog (sifra_zaposlenog),
    CONSTRAINT korisnik_ibfk_1
        FOREIGN KEY (sifra_roditelja) REFERENCES roditelj(sifra_roditelja),
    CONSTRAINT korisnik_ibfk_2
        FOREIGN KEY (sifra_zaposlenog) REFERENCES zaposleni(sifra_zaposlenog)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA KAPACITET
CREATE TABLE IF NOT EXISTS kapacitet (
    sifra_kapaciteta VARCHAR(36) NOT NULL,
    naziv_grupe VARCHAR(100) NOT NULL,
    broj_mesta INT NOT NULL,
    opis VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (sifra_kapaciteta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA PRIJAVA ZA UPIS
CREATE TABLE IF NOT EXISTS prijava_za_upis (
    sifra_prijave VARCHAR(36) NOT NULL,
    sifra_roditelja VARCHAR(36) NOT NULL,
    sifra_deteta VARCHAR(36) NOT NULL,
    datum_prijave DATE NOT NULL,
    status_prijave VARCHAR(30) NOT NULL,
    napomena VARCHAR(255) DEFAULT NULL,
    sifra_kapaciteta VARCHAR(36) NOT NULL,
    sifra_zaposlenog VARCHAR(36) NOT NULL,
    PRIMARY KEY (sifra_prijave),
    KEY (sifra_roditelja, sifra_deteta),
    KEY (sifra_kapaciteta),
    KEY (sifra_zaposlenog),
    CONSTRAINT prijava_za_upis_ibfk_1
        FOREIGN KEY (sifra_roditelja, sifra_deteta)
        REFERENCES roditelj_dete(sifra_roditelja, sifra_deteta),
    CONSTRAINT prijava_za_upis_ibfk_2
        FOREIGN KEY (sifra_kapaciteta) REFERENCES kapacitet(sifra_kapaciteta),
    CONSTRAINT prijava_za_upis_ibfk_3
        FOREIGN KEY (sifra_zaposlenog) REFERENCES zaposleni(sifra_zaposlenog)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA ODLUKA O UPISU
CREATE TABLE IF NOT EXISTS odluka_o_upisu (
    sifra_odluke VARCHAR(36) NOT NULL,
    sifra_prijave VARCHAR(36) NOT NULL,
    datum_odluke DATE NOT NULL,
    status_odluke VARCHAR(30) NOT NULL,
    razlog_odbijanja VARCHAR(255) DEFAULT NULL,
    obrazlozenje VARCHAR(500) DEFAULT NULL,
    PRIMARY KEY (sifra_odluke),
    KEY (sifra_prijave),
    CONSTRAINT odluka_o_upisu_ibfk_1
        FOREIGN KEY (sifra_prijave) REFERENCES prijava_za_upis(sifra_prijave)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA UGOVOR
CREATE TABLE IF NOT EXISTS ugovor (
    sifra_ugovora VARCHAR(36) NOT NULL,
    sifra_odluke VARCHAR(36) NOT NULL,
    datum_zakljucenja DATE NOT NULL,
    datum_pocetka DATE NOT NULL,
    datum_zavrsetka DATE DEFAULT NULL,
    status_ugovora VARCHAR(30) NOT NULL,
    napomena VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (sifra_ugovora),
    KEY (sifra_odluke),
    CONSTRAINT ugovor_ibfk_1
        FOREIGN KEY (sifra_odluke) REFERENCES odluka_o_upisu(sifra_odluke)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA FAKTURA
CREATE TABLE IF NOT EXISTS faktura (
    sifra_fakture VARCHAR(36) NOT NULL,
    broj_fakture INT NOT NULL AUTO_INCREMENT,
    sifra_ugovora VARCHAR(36) NOT NULL,
    datum_izdavanja DATE NOT NULL,
    datum_dospeca DATE NOT NULL,
    iznos DECIMAL(10,2) NOT NULL,
    status_fakture VARCHAR(30) NOT NULL,
    PRIMARY KEY (sifra_fakture),
    UNIQUE KEY broj_fakture (broj_fakture),
    KEY (sifra_ugovora),
    CONSTRAINT faktura_ibfk_1
        FOREIGN KEY (sifra_ugovora) REFERENCES ugovor(sifra_ugovora)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA UPLATA
CREATE TABLE IF NOT EXISTS uplata (
    sifra_uplate VARCHAR(36) NOT NULL,
    broj_uplate INT NOT NULL AUTO_INCREMENT,
    sifra_fakture VARCHAR(36) NOT NULL,
    datum_uplate DATE NOT NULL,
    nacin_placanja VARCHAR(50) DEFAULT NULL,
    PRIMARY KEY (sifra_uplate),
    UNIQUE KEY broj_uplate (broj_uplate),
    UNIQUE KEY sifra_fakture (sifra_fakture),
    CONSTRAINT uplata_ibfk_1
        FOREIGN KEY (sifra_fakture) REFERENCES faktura(sifra_fakture)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA REFUNDACIJA
CREATE TABLE IF NOT EXISTS refundacija (
    sifra_refundacije VARCHAR(36) NOT NULL,
    broj_refundacije INT NOT NULL AUTO_INCREMENT,
    sifra_uplate VARCHAR(36) NOT NULL,
    datum_refundacije DATE NOT NULL,
    iznos_refundacije DECIMAL(10,2) NOT NULL,
    razlog VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (sifra_refundacije),
    UNIQUE KEY broj_refundacije (broj_refundacije),
    KEY (sifra_uplate),
    CONSTRAINT refundacija_ibfk_1
        FOREIGN KEY (sifra_uplate) REFERENCES uplata(sifra_uplate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA PRIJAVA UPLATE
CREATE TABLE IF NOT EXISTS prijava_uplate (
    sifra_prijave_uplate VARCHAR(36) NOT NULL,
    sifra_fakture VARCHAR(36) NOT NULL,
    datum_uplate DATE NOT NULL,
    nacin_placanja VARCHAR(50) NOT NULL,
    status VARCHAR(30) NOT NULL,
    PRIMARY KEY (sifra_prijave_uplate),
    KEY (sifra_fakture),
    CONSTRAINT prijava_uplate_ibfk_1
        FOREIGN KEY (sifra_fakture) REFERENCES faktura(sifra_fakture)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA EVIDENCIJA PRISUSTVA
CREATE TABLE IF NOT EXISTS evidencija_prisustva (
    sifra_evidencije VARCHAR(36) NOT NULL,
    sifra_deteta VARCHAR(36) NOT NULL,
    datum DATE NOT NULL,
    status_prisustva VARCHAR(30) NOT NULL,
    PRIMARY KEY (sifra_evidencije),
    KEY (sifra_deteta),
    CONSTRAINT fk_evidencija_dete
        FOREIGN KEY (sifra_deteta) REFERENCES dete(sifra_deteta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- TABELA NAJAVA ODSUSTVA
CREATE TABLE IF NOT EXISTS najava_odsustva (
    sifra_najave VARCHAR(36) NOT NULL,
    sifra_deteta VARCHAR(36) NOT NULL,
    datum_od DATE NOT NULL,
    datum_do DATE NOT NULL,
    razlog VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (sifra_najave),
    KEY (sifra_deteta),
    CONSTRAINT fk_najava_dete
        FOREIGN KEY (sifra_deteta) REFERENCES dete(sifra_deteta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
-- TABELA ZAHTEV REFUNDACIJE
CREATE TABLE IF NOT EXISTS zahtev_refundacije (
    sifra_zahteva VARCHAR(36) NOT NULL,
    sifra_roditelja VARCHAR(36) NOT NULL,
    sifra_deteta VARCHAR(36) NOT NULL,
    razlog VARCHAR(100) NOT NULL,
    obrazlozenje VARCHAR(1000) NOT NULL,
    datum_podnosenja DATE NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'Na čekanju',
    napomena_zaposlenog VARCHAR(500) DEFAULT NULL,
    PRIMARY KEY (sifra_zahteva),
    KEY (sifra_roditelja),
    KEY (sifra_deteta),
    CONSTRAINT zahtev_refundacije_ibfk_1
        FOREIGN KEY (sifra_roditelja)
        REFERENCES roditelj(sifra_roditelja),
    CONSTRAINT zahtev_refundacije_ibfk_2
        FOREIGN KEY (sifra_deteta)
        REFERENCES dete(sifra_deteta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;