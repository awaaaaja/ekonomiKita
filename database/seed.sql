USE ekonomi_dwh;

-- =============================================================
-- Seed: dim_waktu (2020–2026, masing-masing 2 semester)
-- =============================================================
INSERT INTO dim_waktu (id_waktu, tahun, semester, periode_label) VALUES
(20201, 2020, 1, 'Semester 1 - 2020'),
(20202, 2020, 2, 'Semester 2 - 2020'),
(20211, 2021, 1, 'Semester 1 - 2021'),
(20212, 2021, 2, 'Semester 2 - 2021'),
(20221, 2022, 1, 'Semester 1 - 2022'),
(20222, 2022, 2, 'Semester 2 - 2022'),
(20231, 2023, 1, 'Semester 1 - 2023'),
(20232, 2023, 2, 'Semester 2 - 2023'),
(20241, 2024, 1, 'Semester 1 - 2024'),
(20242, 2024, 2, 'Semester 2 - 2024'),
(20251, 2025, 1, 'Semester 1 - 2025'),
(20252, 2025, 2, 'Semester 2 - 2025'),
(20261, 2026, 1, 'Semester 1 - 2026'),
(20262, 2026, 2, 'Semester 2 - 2026')
ON DUPLICATE KEY UPDATE tahun = VALUES(tahun);

-- =============================================================
-- Seed: dim_provinsi (38 provinsi Indonesia + kode BPS 2 digit)
-- =============================================================
INSERT INTO dim_provinsi (nama_provinsi, kode_bps, pulau, latitude, longitude) VALUES
('Aceh',                    '11', 'Sumatra',   5.5500, 95.3170),
('Sumatera Utara',          '12', 'Sumatra',   3.5900, 98.6700),
('Sumatera Barat',          '13', 'Sumatra',  -0.9500, 100.3600),
('Riau',                    '14', 'Sumatra',   0.5400, 101.4500),
('Jambi',                   '15', 'Sumatra',  -1.5900, 103.6100),
('Sumatera Selatan',        '16', 'Sumatra',  -2.9700, 104.7500),
('Bengkulu',                '17', 'Sumatra',  -3.8000, 102.2600),
('Lampung',                 '18', 'Sumatra',  -5.4500, 105.0200),
('Kep. Bangka Belitung',    '19', 'Sumatra',  -2.7400, 106.4400),
('Kep. Riau',               '21', 'Sumatra',   0.9000, 104.4600),
('DKI Jakarta',             '31', 'Jawa',     -6.2100, 106.8500),
('Jawa Barat',              '32', 'Jawa',     -6.9200, 107.6000),
('Jawa Tengah',             '33', 'Jawa',     -7.1500, 110.1400),
('DI Yogyakarta',           '34', 'Jawa',     -7.8000, 110.3600),
('Jawa Timur',              '35', 'Jawa',     -7.2500, 112.7500),
('Banten',                  '36', 'Jawa',     -6.1200, 106.1500),
('Bali',                    '51', 'Nusa Tenggara', -8.3400, 115.0900),
('Nusa Tenggara Barat',     '52', 'Nusa Tenggara', -8.5900, 116.1000),
('Nusa Tenggara Timur',     '53', 'Nusa Tenggara', -8.6500, 121.3100),
('Kalimantan Barat',        '61', 'Kalimantan', -0.0400, 109.3400),
('Kalimantan Tengah',       '62', 'Kalimantan', -1.6800, 113.3800),
('Kalimantan Selatan',      '63', 'Kalimantan', -3.3300, 114.5900),
('Kalimantan Timur',        '64', 'Kalimantan', -0.5100, 116.9700),
('Kalimantan Utara',        '65', 'Kalimantan',  3.0100, 116.5700),
('Sulawesi Utara',          '71', 'Sulawesi',   1.4900, 124.8400),
('Sulawesi Tengah',         '72', 'Sulawesi',  -1.4300, 120.4500),
('Sulawesi Selatan',        '73', 'Sulawesi',  -5.1500, 119.4300),
('Sulawesi Tenggara',       '74', 'Sulawesi',  -4.0300, 122.5300),
('Gorontalo',               '75', 'Sulawesi',   0.5400, 123.0600),
('Sulawesi Barat',          '76', 'Sulawesi',  -2.6800, 118.8900),
('Maluku',                  '81', 'Maluku',    -3.2400, 128.0900),
('Maluku Utara',            '82', 'Maluku',    -0.7700, 127.3800),
('Papua Barat',             '91', 'Papua',     -1.3400, 133.1700),
('Papua',                   '94', 'Papua',     -4.0700, 138.0500),
('Papua Selatan',           '95', 'Papua',     -6.5000, 140.3000),
('Papua Tengah',            '96', 'Papua',     -3.5000, 136.0000),
('Papua Pegunungan',        '97', 'Papua',     -4.0000, 138.5000),
('Papua Barat Daya',        '98', 'Papua',     -1.1000, 131.5000)
ON DUPLICATE KEY UPDATE kode_bps = VALUES(kode_bps);

-- =============================================================
-- Seed: dim_sektor (17 sektor lapangan usaha BPS + N/A)
-- =============================================================
INSERT INTO dim_sektor (id_sektor, nama_sektor, kategori_lapangan_usaha, kode_klu) VALUES
(0, 'N/A', 'Tidak Berlaku', 'N/A')
ON DUPLICATE KEY UPDATE nama_sektor = nama_sektor;

INSERT INTO dim_sektor (nama_sektor, kategori_lapangan_usaha, kode_klu) VALUES
('Pertanian, Kehutanan, dan Perikanan',                    'Primer', 'A'),
('Pertambangan dan Penggalian',                            'Primer', 'B'),
('Industri Pengolahan',                                     'Sekunder', 'C'),
('Pengadaan Listrik dan Gas',                              'Sekunder', 'D'),
('Pengadaan Air, Pengelolaan Sampah, dan Daur Ulang',     'Sekunder', 'E'),
('Konstruksi',                                              'Sekunder', 'F'),
('Perdagangan Besar dan Eceran',                           'Tersier', 'G'),
('Transportasi dan Pergudangan',                           'Tersier', 'H'),
('Penyediaan Akomodasi dan Makan Minum',                   'Tersier', 'I'),
('Informasi dan Komunikasi',                               'Tersier', 'J'),
('Jasa Keuangan dan Asuransi',                              'Tersier', 'K'),
('Real Estat',                                              'Tersier', 'L'),
('Jasa Perusahaan',                                         'Tersier', 'M,N'),
('Administrasi Pemerintahan',                              'Tersier', 'O'),
('Jasa Pendidikan',                                         'Tersier', 'P'),
('Jasa Kesehatan dan Kegiatan Sosial',                     'Tersier', 'Q'),
('Jasa Lainnya',                                            'Tersier', 'R,S,T,U')
ON DUPLICATE KEY UPDATE kode_klu = VALUES(kode_klu);
