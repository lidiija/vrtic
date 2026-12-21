-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 21, 2026 at 07:44 PM
-- Server version: 10.11.20-MariaDB
-- PHP Version: 8.2.36

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `vrtic`
--

-- --------------------------------------------------------

--
-- Table structure for table `dete`
--

CREATE TABLE IF NOT EXISTS `dete` (
  `sifra_deteta` varchar(36) NOT NULL,
  `ime` varchar(50) NOT NULL,
  `prezime` varchar(50) NOT NULL,
  `jmbg` varchar(13) NOT NULL,
  `datum_rodjenja` date NOT NULL,
  `pol` enum('M','Ž','','') NOT NULL,
  `adresa` varchar(150) DEFAULT NULL,
  PRIMARY KEY (`sifra_deteta`),
  UNIQUE KEY `jmbg` (`jmbg`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `dete`
--

INSERT INTO `dete` (`sifra_deteta`, `ime`, `prezime`, `jmbg`, `datum_rodjenja`, `pol`, `adresa`) VALUES
('23b4545f-06b4-4241-86ff-31c43590b4d5', 'Luka', 'Petrović', '0404015777123', '2015-04-04', '', 'Vojvode Stepe 12, Beograd');

-- --------------------------------------------------------

--
-- Table structure for table `evidencija_prisustva`
--

CREATE TABLE IF NOT EXISTS `evidencija_prisustva` (
  `sifra_evidencije` varchar(36) NOT NULL,
  `sifra_deteta` varchar(36) NOT NULL,
  `datum` date NOT NULL,
  `status_prisustva` varchar(30) NOT NULL,
  PRIMARY KEY (`sifra_evidencije`),
  KEY `fk_evidencija_dete` (`sifra_deteta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `faktura`
--

CREATE TABLE IF NOT EXISTS `faktura` (
  `sifra_fakture` varchar(36) NOT NULL,
  `sifra_ugovora` varchar(36) NOT NULL,
  `datum_izdavanja` date NOT NULL,
  `datum_dospeca` date NOT NULL,
  `iznos` decimal(10,2) NOT NULL,
  `status_fakture` varchar(30) NOT NULL,
  PRIMARY KEY (`sifra_fakture`),
  KEY `faktura_ibfk_1` (`sifra_ugovora`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `faktura`
--

INSERT INTO `faktura` (`sifra_fakture`, `sifra_ugovora`, `datum_izdavanja`, `datum_dospeca`, `iznos`, `status_fakture`) VALUES
('291d83fb-a733-48ef-b31f-00b74ac12703', '9f42481e-c55a-4d2a-95ee-ec99b8474867', '2026-12-21', '2026-12-31', 12000.00, 'Neplaćena');

-- --------------------------------------------------------

--
-- Table structure for table `kapacitet`
--

CREATE TABLE IF NOT EXISTS `kapacitet` (
  `sifra_kapaciteta` varchar(36) NOT NULL,
  `naziv_grupe` varchar(100) NOT NULL,
  `broj_mesta` int(11) NOT NULL,
  `opis` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`sifra_kapaciteta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `kapacitet`
--

INSERT INTO `kapacitet` (`sifra_kapaciteta`, `naziv_grupe`, `broj_mesta`, `opis`) VALUES
('751a6dc7-891c-45b1-b9f9-50a8a87c2383', 'Starija vaspitna grupa', 25, 'Deca uzrasta od 5 do 7 godina'),
('7db40398-a893-40bf-a41f-5cdd1708fa97', 'Mlađa vaspitna grupa', 20, 'Deca uzrasta od 2 do 3 godine'),
('a91ca2a0-5a8c-4021-9ea1-29a3027d8bb3', 'Jaslena grupa', 15, 'Deca uzrasta od 1 do 2 godine'),
('f039b667-fcdd-416f-bf48-bdeef5ff48ee', 'Srednja vaspitna grupa', 25, 'Deca uzrasta od 3 do 4 godine');

-- --------------------------------------------------------

--
-- Table structure for table `korisnik`
--

CREATE TABLE IF NOT EXISTS `korisnik` (
  `sifra_korisnika` varchar(36) NOT NULL,
  `email` varchar(100) NOT NULL,
  `lozinka_hash` varchar(255) NOT NULL,
  `uloga` varchar(30) NOT NULL,
  `sifra_roditelja` varchar(36) DEFAULT NULL,
  `sifra_zaposlenog` varchar(36) DEFAULT NULL,
  PRIMARY KEY (`sifra_korisnika`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `sifra_roditelja` (`sifra_roditelja`),
  UNIQUE KEY `sifra_zaposlenog` (`sifra_zaposlenog`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `korisnik`
--

INSERT INTO `korisnik` (`sifra_korisnika`, `email`, `lozinka_hash`, `uloga`, `sifra_roditelja`, `sifra_zaposlenog`) VALUES
('20e96ea4-f9cb-4ff6-b1a3-46a303902111', 'nikola.p@gmail.com', 'scrypt:32768:8:1$rEwYIBZLGe5yJUIe$3dc3d1ed81d81cd2f7ec755f8eb6d05222b9d7d43c25fa527af40f4f8f13ac0a979da0f866eb263bc6cdab11e3d6a1471209e1e3896ae6136c08ea7c4ada27e5', 'zaposleni', NULL, '0ccd048d-b2fb-4a4c-8b96-76811fe7eb0d'),
('36574d7b-9990-4db8-abd4-3e106076effa', 'ana.petrovic@gmail.com', 'scrypt:32768:8:1$LNf2dPCRQkqtPpgu$78d0761dee0775d65e50565f3e277d1a7eeeddd770fbc3575f0b67206184ee957dd6138313d85ae53e185a0734f6ab0405e055cd12a20c97d5336932ca3f3760', 'roditelj', '9d7a91a5-c8f9-41bb-b9f0-bc0e52260909', NULL),
('62223e56-3221-4ee3-b448-e93bfd6748ea', 'marko.jovanovic@gmail.com', 'scrypt:32768:8:1$YUuCqrdkNASBFeT9$e4d2069bd38d5d0f1d5f0487b29119bc811940fc3090c8576f87ca0625e3cc727502369afe907cc69a4ee0baf12f9105b303cb48759a0e5509f5d95bfd4976a5', 'roditelj', 'a877d893-b7d5-429c-a777-af2650dfab1e', NULL),
('78e28d52-4d67-4774-b052-2bc07f0d0dc9', 'marija.ilic@gmail.com', 'scrypt:32768:8:1$Ltlg69mQCfeatj6z$deea8dae40d657fdca0152092dce377397694e8f34f73f27bc3c4e1abe83f7aa93af621564125ffffc85a0d3ce5bd995fcdb630d30d3d089c28b1ae58273d2c3', 'zaposleni', NULL, 'bd42e240-ab59-4d46-abb8-9c348f6fece0'),
('950cb515-4837-4748-9437-239b5bbce310', 'milica.jovanovic@example.com', 'scrypt:32768:8:1$CfZ4itCDLlR6ZjJ9$2f1ecd505e07d30b9699b8f7b43182dbd8fc50c03a0055ffa4333b36056bd6540890d0cfea183cb20a5dce26062f4d24774ce7ef9834897756e4314e67b94ce6', 'zaposleni', NULL, '6'),
('b84bd423-398d-4ad7-b0d9-f2bd5ec1ac61', 'ivana.trifunovic@gmail.com', 'scrypt:32768:8:1$sgJtoRFr6eeHot4s$531e50dd5c49a6d640402f5e200094e5da3f42a0dbe0979d121c41861351f509c0a29241085d50e2d10425bb2523100c656c32ad7ccf8a77ba1c719f839ef0be', 'roditelj', 'ce9684fd-b2c5-42b7-9c05-5ce8bdcdcdf9', NULL),
('fee2291c-0317-4042-a0b9-33e1ae35bd95', 'jelena.test@example.com', 'scrypt:32768:8:1$36bvB8D7ad9qniFP$55cb1ae2f3431b593330a7656affac0baf4164f2afbfee5fd52d2ec424390ca4b570d8e3042b7b3cafa23ed6a70b08438d987f4b9d6491401f59b837b3a0e9fe', 'zaposleni', NULL, '0020a7cc-affa-42eb-8344-f731ffa6c231');

-- --------------------------------------------------------

--
-- Table structure for table `najava_odsustva`
--

CREATE TABLE IF NOT EXISTS `najava_odsustva` (
  `sifra_najave` varchar(36) NOT NULL,
  `sifra_deteta` varchar(36) NOT NULL,
  `datum_od` date NOT NULL,
  `datum_do` date NOT NULL,
  `razlog` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`sifra_najave`),
  KEY `fk_najava_dete` (`sifra_deteta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `odluka_o_upisu`
--

CREATE TABLE IF NOT EXISTS `odluka_o_upisu` (
  `sifra_odluke` varchar(36) NOT NULL,
  `sifra_prijave` varchar(36) NOT NULL,
  `datum_odluke` date NOT NULL,
  `status_odluke` varchar(30) NOT NULL,
  `razlog_odbijanja` varchar(255) DEFAULT NULL,
  `obrazlozenje` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`sifra_odluke`),
  KEY `odluka_o_upisu_ibfk_1` (`sifra_prijave`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `odluka_o_upisu`
--

INSERT INTO `odluka_o_upisu` (`sifra_odluke`, `sifra_prijave`, `datum_odluke`, `status_odluke`, `razlog_odbijanja`, `obrazlozenje`) VALUES
('76f49fef-6938-40c1-9eeb-6450be8044c2', '26162ac1-bd3a-4bdc-ad35-2c538d6709b4', '2026-12-21', 'Odobrena', NULL, '');

-- --------------------------------------------------------

--
-- Table structure for table `prijava_uplate`
--

CREATE TABLE IF NOT EXISTS `prijava_uplate` (
  `sifra_prijave_uplate` varchar(36) NOT NULL,
  `sifra_fakture` varchar(36) NOT NULL,
  `datum_uplate` date NOT NULL,
  `nacin_placanja` varchar(50) NOT NULL,
  `status` varchar(30) NOT NULL,
  PRIMARY KEY (`sifra_prijave_uplate`),
  KEY `sifra_fakture` (`sifra_fakture`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `prijava_uplate`
--

INSERT INTO `prijava_uplate` (`sifra_prijave_uplate`, `sifra_fakture`, `datum_uplate`, `nacin_placanja`, `status`) VALUES
('7b470fc2-3362-49fb-9b91-4a540db82de2', '291d83fb-a733-48ef-b31f-00b74ac12703', '2026-12-21', 'Uplata na račun', 'Na čekanju');

-- --------------------------------------------------------

--
-- Table structure for table `prijava_za_upis`
--

CREATE TABLE IF NOT EXISTS `prijava_za_upis` (
  `sifra_prijave` varchar(36) NOT NULL,
  `sifra_roditelja` varchar(36) NOT NULL,
  `sifra_deteta` varchar(36) NOT NULL,
  `datum_prijave` date NOT NULL,
  `status_prijave` varchar(30) NOT NULL,
  `napomena` varchar(255) DEFAULT NULL,
  `sifra_kapaciteta` varchar(36) NOT NULL,
  `sifra_zaposlenog` varchar(36) NOT NULL,
  PRIMARY KEY (`sifra_prijave`),
  KEY `prijava_za_upis_ibfk_1` (`sifra_roditelja`,`sifra_deteta`),
  KEY `prijava_za_upis_ibfk_2` (`sifra_kapaciteta`),
  KEY `prijava_za_upis_ibfk_3` (`sifra_zaposlenog`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `prijava_za_upis`
--

INSERT INTO `prijava_za_upis` (`sifra_prijave`, `sifra_roditelja`, `sifra_deteta`, `datum_prijave`, `status_prijave`, `napomena`, `sifra_kapaciteta`, `sifra_zaposlenog`) VALUES
('26162ac1-bd3a-4bdc-ad35-2c538d6709b4', 'ce9684fd-b2c5-42b7-9c05-5ce8bdcdcdf9', '23b4545f-06b4-4241-86ff-31c43590b4d5', '2026-12-21', 'Odobrena', '', '7db40398-a893-40bf-a41f-5cdd1708fa97', '0020a7cc-affa-42eb-8344-f731ffa6c231');

-- --------------------------------------------------------

--
-- Table structure for table `refundacija`
--

CREATE TABLE IF NOT EXISTS `refundacija` (
  `sifra_refundacije` varchar(36) NOT NULL,
  `sifra_uplate` varchar(36) NOT NULL,
  `datum_refundacije` date NOT NULL,
  `iznos_refundacije` decimal(10,2) NOT NULL,
  `razlog` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`sifra_refundacije`),
  KEY `refundacija_ibfk_1` (`sifra_uplate`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `roditelj`
--

CREATE TABLE IF NOT EXISTS `roditelj` (
  `sifra_roditelja` varchar(36) NOT NULL,
  `ime` varchar(50) NOT NULL,
  `prezime` varchar(50) NOT NULL,
  `jmbg` varchar(13) NOT NULL,
  `telefon` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `adresa` varchar(150) DEFAULT NULL,
  PRIMARY KEY (`sifra_roditelja`),
  UNIQUE KEY `jmbg` (`jmbg`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `roditelj`
--

INSERT INTO `roditelj` (`sifra_roditelja`, `ime`, `prezime`, `jmbg`, `telefon`, `email`, `adresa`) VALUES
('9d7a91a5-c8f9-41bb-b9f0-bc0e52260909', 'Ana', 'Petrović', '0101990712345', '0601234567', 'ana.petrovic@gmail.com', 'Nemanjina 15, Beograd'),
('a877d893-b7d5-429c-a777-af2650dfab1e', 'Marko', 'Jovanović', '1505990712346', '0612345678', 'marko.jovanovic@gmail.com', 'Karađorđeva 22, Beograd'),
('ce9684fd-b2c5-42b7-9c05-5ce8bdcdcdf9', 'Ivana', 'Trifunović', '1205980712345', '0641234567', 'ivana.trifunovic@gmail.com', 'Vojvode Stepe 12,Beograd');

-- --------------------------------------------------------

--
-- Table structure for table `roditelj_dete`
--

CREATE TABLE IF NOT EXISTS `roditelj_dete` (
  `sifra_roditelja` varchar(36) NOT NULL,
  `sifra_deteta` varchar(36) NOT NULL,
  PRIMARY KEY (`sifra_roditelja`,`sifra_deteta`),
  KEY `roditelj_dete_ibfk_2` (`sifra_deteta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `roditelj_dete`
--

INSERT INTO `roditelj_dete` (`sifra_roditelja`, `sifra_deteta`) VALUES
('ce9684fd-b2c5-42b7-9c05-5ce8bdcdcdf9', '23b4545f-06b4-4241-86ff-31c43590b4d5');

-- --------------------------------------------------------

--
-- Table structure for table `ugovor`
--

CREATE TABLE IF NOT EXISTS `ugovor` (
  `sifra_ugovora` varchar(36) NOT NULL,
  `sifra_odluke` varchar(36) NOT NULL,
  `datum_zakljucenja` date NOT NULL,
  `datum_pocetka` date NOT NULL,
  `datum_zavrsetka` date DEFAULT NULL,
  `status_ugovora` varchar(30) NOT NULL,
  `napomena` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`sifra_ugovora`),
  KEY `ugovor_ibfk_1` (`sifra_odluke`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `ugovor`
--

INSERT INTO `ugovor` (`sifra_ugovora`, `sifra_odluke`, `datum_zakljucenja`, `datum_pocetka`, `datum_zavrsetka`, `status_ugovora`, `napomena`) VALUES
('9f42481e-c55a-4d2a-95ee-ec99b8474867', '76f49fef-6938-40c1-9eeb-6450be8044c2', '2026-12-21', '2027-01-09', NULL, 'Aktivan', '');

-- --------------------------------------------------------

--
-- Table structure for table `uplata`
--

CREATE TABLE IF NOT EXISTS `uplata` (
  `sifra_uplate` varchar(36) NOT NULL,
  `sifra_fakture` varchar(36) NOT NULL,
  `datum_uplate` date NOT NULL,
  `nacin_placanja` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`sifra_uplate`),
  UNIQUE KEY `sifra_fakture` (`sifra_fakture`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `zaposleni`
--

CREATE TABLE IF NOT EXISTS `zaposleni` (
  `sifra_zaposlenog` varchar(36) NOT NULL,
  `ime` varchar(50) NOT NULL,
  `prezime` varchar(50) NOT NULL,
  `jmbg` varchar(13) NOT NULL,
  `telefon` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `radno_mesto` varchar(100) NOT NULL,
  PRIMARY KEY (`sifra_zaposlenog`),
  UNIQUE KEY `jmbg` (`jmbg`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `zaposleni`
--

INSERT INTO `zaposleni` (`sifra_zaposlenog`, `ime`, `prezime`, `jmbg`, `telefon`, `email`, `radno_mesto`) VALUES
('0020a7cc-affa-42eb-8344-f731ffa6c231', 'Jelena', 'Nikolić', '0202990712346', '060333444', 'jelena.test@example.com', 'Vaspitač'),
('0ccd048d-b2fb-4a4c-8b96-76811fe7eb0d', 'Nikola', 'Pavlović', '0505990712349', '060666777', 'nikola.p@gmail.com', 'Pedagog'),
('6', 'Milica', 'Jovanović', '1201990712345', '0601234567', 'milica.jovanovic@example.com', 'Direktor'),
('bd42e240-ab59-4d46-abb8-9c348f6fece0', 'Marija', 'Ilić', '0404990712348', '060222333', 'marija.ilic@gmail.com', 'Vaspitač');

--
-- Constraints for dumped tables
--

--
-- Constraints for table `evidencija_prisustva`
--
ALTER TABLE `evidencija_prisustva`
  ADD CONSTRAINT `fk_evidencija_dete` FOREIGN KEY (`sifra_deteta`) REFERENCES `dete` (`sifra_deteta`);

--
-- Constraints for table `faktura`
--
ALTER TABLE `faktura`
  ADD CONSTRAINT `faktura_ibfk_1` FOREIGN KEY (`sifra_ugovora`) REFERENCES `ugovor` (`sifra_ugovora`);

--
-- Constraints for table `korisnik`
--
ALTER TABLE `korisnik`
  ADD CONSTRAINT `korisnik_ibfk_1` FOREIGN KEY (`sifra_roditelja`) REFERENCES `roditelj` (`sifra_roditelja`),
  ADD CONSTRAINT `korisnik_ibfk_2` FOREIGN KEY (`sifra_zaposlenog`) REFERENCES `zaposleni` (`sifra_zaposlenog`);

--
-- Constraints for table `najava_odsustva`
--
ALTER TABLE `najava_odsustva`
  ADD CONSTRAINT `fk_najava_dete` FOREIGN KEY (`sifra_deteta`) REFERENCES `dete` (`sifra_deteta`);

--
-- Constraints for table `odluka_o_upisu`
--
ALTER TABLE `odluka_o_upisu`
  ADD CONSTRAINT `odluka_o_upisu_ibfk_1` FOREIGN KEY (`sifra_prijave`) REFERENCES `prijava_za_upis` (`sifra_prijave`);

--
-- Constraints for table `prijava_uplate`
--
ALTER TABLE `prijava_uplate`
  ADD CONSTRAINT `prijava_uplate_ibfk_1` FOREIGN KEY (`sifra_fakture`) REFERENCES `faktura` (`sifra_fakture`);

--
-- Constraints for table `prijava_za_upis`
--
ALTER TABLE `prijava_za_upis`
  ADD CONSTRAINT `prijava_za_upis_ibfk_1` FOREIGN KEY (`sifra_roditelja`,`sifra_deteta`) REFERENCES `roditelj_dete` (`sifra_roditelja`, `sifra_deteta`),
  ADD CONSTRAINT `prijava_za_upis_ibfk_2` FOREIGN KEY (`sifra_kapaciteta`) REFERENCES `kapacitet` (`sifra_kapaciteta`),
  ADD CONSTRAINT `prijava_za_upis_ibfk_3` FOREIGN KEY (`sifra_zaposlenog`) REFERENCES `zaposleni` (`sifra_zaposlenog`);

--
-- Constraints for table `refundacija`
--
ALTER TABLE `refundacija`
  ADD CONSTRAINT `refundacija_ibfk_1` FOREIGN KEY (`sifra_uplate`) REFERENCES `uplata` (`sifra_uplate`);

--
-- Constraints for table `roditelj_dete`
--
ALTER TABLE `roditelj_dete`
  ADD CONSTRAINT `roditelj_dete_ibfk_1` FOREIGN KEY (`sifra_roditelja`) REFERENCES `roditelj` (`sifra_roditelja`),
  ADD CONSTRAINT `roditelj_dete_ibfk_2` FOREIGN KEY (`sifra_deteta`) REFERENCES `dete` (`sifra_deteta`);

--
-- Constraints for table `ugovor`
--
ALTER TABLE `ugovor`
  ADD CONSTRAINT `ugovor_ibfk_1` FOREIGN KEY (`sifra_odluke`) REFERENCES `odluka_o_upisu` (`sifra_odluke`);

--
-- Constraints for table `uplata`
--
ALTER TABLE `uplata`
  ADD CONSTRAINT `uplata_ibfk_1` FOREIGN KEY (`sifra_fakture`) REFERENCES `faktura` (`sifra_fakture`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
