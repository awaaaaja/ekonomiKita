CREATE DATABASE IF NOT EXISTS ekonomi_dwh
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ekonomi_dwh;

-- =============================================================
-- Tabel Dimensi: Provinsi
-- =============================================================
CREATE TABLE IF NOT EXISTS dim_provinsi (
    id_provinsi INT AUTO_INCREMENT PRIMARY KEY,
    nama_provinsi VARCHAR(100) NOT NULL,
    kode_bps VARCHAR(10),
    pulau VARCHAR(50),
    latitude DECIMAL(10,6),
    longitude DECIMAL(10,6),
    UNIQUE KEY uq_provinsi (nama_provinsi)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================
-- Tabel Dimensi: Sektor Ekonomi
-- =============================================================
CREATE TABLE IF NOT EXISTS dim_sektor (
    id_sektor INT AUTO_INCREMENT PRIMARY KEY,
    nama_sektor VARCHAR(150) NOT NULL,
    kategori_lapangan_usaha VARCHAR(100),
    kode_klu VARCHAR(20),
    UNIQUE KEY uq_sektor (nama_sektor)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================
-- Tabel Dimensi: Waktu
-- =============================================================
CREATE TABLE IF NOT EXISTS dim_waktu (
    id_waktu INT PRIMARY KEY,       -- format YYYYS (mis. 20231 = 2023 semester 1)
    tahun INT NOT NULL,
    semester INT,
    periode_label VARCHAR(20)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================
-- Tabel Fakta: Ekonomi (star schema)
-- =============================================================
CREATE TABLE IF NOT EXISTS fact_ekonomi (
    id_fact BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_provinsi INT NOT NULL,
    id_sektor INT NULL,
    id_waktu INT NOT NULL,
    jenis_indikator ENUM('TPT', 'UMP', 'PDRB') NOT NULL,
    nilai DECIMAL(15,2) NOT NULL,
    satuan VARCHAR(30),
    pertumbuhan_persen DECIMAL(6,2),
    KEY idx_provinsi (id_provinsi),
    KEY idx_sektor (id_sektor),
    KEY idx_waktu (id_waktu),
    KEY idx_jenis (jenis_indikator),
    CONSTRAINT fk_eko_provinsi FOREIGN KEY (id_provinsi)
        REFERENCES dim_provinsi(id_provinsi)
        ON UPDATE CASCADE,
    CONSTRAINT fk_eko_sektor FOREIGN KEY (id_sektor)
        REFERENCES dim_sektor(id_sektor)
        ON UPDATE CASCADE,
    CONSTRAINT fk_eko_waktu FOREIGN KEY (id_waktu)
        REFERENCES dim_waktu(id_waktu)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================
-- Tabel Staging untuk ETL Pentaho
-- =============================================================
CREATE TABLE IF NOT EXISTS staging_ekonomi (
    id_staging BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_provinsi INT,
    id_sektor INT,
    id_waktu INT,
    jenis_indikator VARCHAR(10),
    nilai DECIMAL(15,2),
    satuan VARCHAR(30),
    pertumbuhan_persen DECIMAL(6,2),
    KEY idx_stg_provinsi (id_provinsi),
    KEY idx_stg_jenis (jenis_indikator)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================
-- Entry khusus untuk NULL id_sektor (TPT & UMP)
-- =============================================================
SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';
INSERT INTO dim_sektor (id_sektor, nama_sektor, kategori_lapangan_usaha, kode_klu)
VALUES (0, 'N/A', 'Tidak Berlaku', 'N/A')
ON DUPLICATE KEY UPDATE nama_sektor = nama_sektor;
SET SQL_MODE='';
