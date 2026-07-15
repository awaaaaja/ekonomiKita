# DELIVERABLE 3 — BUILD PROMPTS

---

### Tahap 1: Setup Struktur Project & Environment

**Konteks**: Fondasi project — folder, dependencies, dan tooling. Posisi: hari 1-2 roadmap.

**Tujuan**: Struktur folder project siap, dependencies terinstal (Python + Pentaho), Git initialized.

**Prompt siap pakai**:
```
Buat struktur folder project EkonomiKita dengan layout berikut:
ekonomi_kita/
├── backend/          (FastAPI)
├── frontend/         (React)
├── etl/
│   ├── python/       (ETL Python scripts)
│   └── pentaho/      (KTR/KJB files)
│       ├── transformations/
│       └── jobs/
├── database/
│   └── schema.sql
├── data/
│   └── raw/          (raw CSV dari BPS)
├── requirements.txt
├── .gitignore
└── README.md

Isi requirements.txt dengan:
fastapi==0.115.0
uvicorn==0.30.0
sqlalchemy==2.0.35
pymysql==1.1.1
pandas==2.2.2
stadata==0.3.0
python-dotenv==1.0.1
pytest==8.3.0
httpx==0.27.0

Buat .gitignore untuk Python (__pycache__, .env, venv/, data/raw/*.csv).

Inisialisasi git repo.

Buat file .env dengan template:
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=ekonomi_dwh
BPS_API_KEY=your_key_here

Catatan: Pentaho Data Integration (Spoon) tidak diinstal via pip — download manual dari
https://sourceforge.net/projects/pentaho/ dan extract ke C:\Pentaho\ .
Pastikan JAVA_HOME mengarah ke JDK 11/17.
```

**Kriteria selesai**:
- [ ] Folder struktur lengkap
- [ ] `pip install -r requirements.txt` berhasil
- [ ] Git repo terinisialisasi
- [ ] .env template siap

**Lanjut ke tahap berikutnya jika**: semua dependency terinstal tanpa error.

---

### Tahap 2: Setup MySQL Schema

**Konteks**: Eksekusi DDL dari project plan. Posisi: hari 3-5 roadmap.

**Tujuan**: Database `ekonomi_dwh` dengan 4 tabel + FK + indeks + seed data.

**Prompt siap pakai**:
```
Buat file database/schema.sql yang berisi:

1. CREATE DATABASE IF NOT EXISTS ekonomi_dwh
2. Tabel dim_provinsi (id_provinsi INT AUTO_INCREMENT PK, nama_provinsi VARCHAR(100) NOT NULL,
   kode_bps VARCHAR(10), pulau VARCHAR(50), latitude DECIMAL(10,6), longitude DECIMAL(10,6),
   UNIQUE KEY uq_provinsi(nama_provinsi))
3. Tabel dim_sektor (id_sektor INT AUTO_INCREMENT PK, nama_sektor VARCHAR(150) NOT NULL,
   kategori_lapangan_usaha VARCHAR(100), kode_klu VARCHAR(20), UNIQUE KEY uq_sektor(nama_sektor))
4. Tabel dim_waktu (id_waktu INT PK, tahun INT NOT NULL, semester INT, periode_label VARCHAR(20))
5. Tabel fact_ekonomi (id_fact BIGINT AUTO_INCREMENT PK, id_provinsi INT NOT NULL,
   id_sektor INT NULL, id_waktu INT NOT NULL, jenis_indikator ENUM('TPT','UMP','PDRB') NOT NULL,
   nilai DECIMAL(15,2) NOT NULL, satuan VARCHAR(30), pertumbuhan_persen DECIMAL(6,2),
   FK ke dim_provinsi, dim_sektor, dim_waktu, indeks di id_provinsi, id_sektor, id_waktu, jenis_indikator)

Buat juga file database/seed.sql yang mengisi:
- dim_waktu: tahun 2020-2026, masing-masing 2 semester (id_waktu format YYYYS: 20201, 20202, ...)
- dim_sektor: 17 sektor standar BPS (Pertanian, Pertambangan, Industri Pengolahan, dll)
- dim_provinsi: 38 provinsi Indonesia dengan kode BPS 2 digit

Sertakan file database/migrate.sh (atau migrate.ps1 untuk Windows) yang menjalankan:
  mysql -u root -p < database/schema.sql
  mysql -u root -p < database/seed.sql
```

**Kriteria selesai**:
- [ ] schema.sql jalan tanpa error di MySQL
- [ ] seed.sql mengisi 38 provinsi, 17 sektor, 14 baris waktu
- [ ] FK constraint aktif
- [ ] ENUM 'TPT', 'UMP', 'PDRB' berfungsi

**Lanjut ke tahap berikutnya jika**: SELECT * dari keempat tabel mengembalikan data seed.

---

### Tahap 3: Bangun Extraction Script (stadata)

**Konteks**: Menarik data mentah dari BPS. Posisi: hari 6-9 roadmap.

**Tujuan**: Script Python yang menarik TPT, UMP, PDRB via stadata dan menyimpan raw CSV.

**Prompt siap pakai**:
```
Buat file etl/python/extract_data.py dengan fungsi-fungsi berikut:

1. extract_tpt(api_key, tahun_list) — menarik data TPT per provinsi untuk daftar tahun
   menggunakan stadata. Parameter: domain='3200' (sesuaikan dengan kode tabel TPT terbaru).
   Simpan ke data/raw/tpt_{tahun}.csv.

2. extract_ump(api_key, tahun_list) — menarik data UMP per provinsi.
   Parameter: domain sesuaikan dengan kode tabel UMP. Simpan ke data/raw/ump_{tahun}.csv.

3. extract_pdrb(api_key, tahun_list) — menarik data PDRB per sektor per provinsi.
   Parameter: domain sesuaikan dengan kode tabel PDRB. Simpan ke data/raw/pdrb_{tahun}.csv.

4. Fungsi main() yang mengekstrak semua indikator untuk tahun 2020-2026.

Catatan teknis:
- Import: import stadata, import pandas as pd, from dotenv import load_dotenv
- Baca BPS_API_KEY dari .env
- Setiap pull dibungkus try/except untuk handle error API
- Logging ke console: "Extracting {indikator} for {tahun}..."
- File CSV header mengikuti struktur response API BPS

Jalankan dengan: python etl/python/extract_data.py

Alternatif (jika stadata bermasalah):
Buat etl/python/extract_data_fallback.py yang menggunakan requests langsung ke
WebAPI BPS (https://webapi.bps.go.id/v1/api/...), parsing JSON response, dan
menyimpan CSV dengan struktur yang sama.
```

**Kriteria selesai**:
- [ ] Script berjalan tanpa error untuk minimal 1 tahun data
- [ ] File CSV ter-generate di data/raw/ dengan header jelas
- [ ] Jumlah baris > 0 untuk tiap file

**Lanjut ke tahap berikutnya jika**: raw CSV tersedia untuk setidaknya 1 indikator.

---

### Tahap 4: Bangun Transformation Logic — Dua Opsi

**Konteks**: Mengubah raw CSV menjadi format panjang (long format) siap load. Posisi: hari 10-12 roadmap.

**Tujuan**: Data ditransform ke format standar (jenis_indikator, nilai, satuan, id_provinsi, id_waktu, id_sektor) plus hitung pertumbuhan_persen.

**Prompt siap pakai — Opsi A (Python)**:
```
Buat file etl/python/transform_load.py dengan fungsi:

1. standardize_provinsi(df, kolom_provinsi) — mapping nama provinsi ke kode_bps,
   join dengan dim_provinsi untuk mendapatkan id_provinsi.
   Load dim_provinsi dari database (via SQLAlchemy/pymysql).

2. reshape_to_long(df_tpt, df_ump, df_pdrb) — mengubah struktur:
   - TPT: kolom [tahun, provinsi, nilai_tpt] → [id_provinsi, id_waktu, jenis_indikator='TPT', nilai, satuan='Persen']
   - UMP: kolom [tahun, provinsi, nilai_ump] → [id_provinsi, id_waktu, jenis_indikator='UMP', nilai, satuan='Rupiah']
   - PDRB: kolom [tahun, provinsi, sektor, nilai_pdrb] → [id_provinsi, id_waktu, id_sektor, jenis_indikator='PDRB', nilai, satuan='Miliar Rupiah']

3. calculate_growth(df) — untuk setiap grup (id_provinsi, jenis_indikator, id_sektor jika PDRB),
   hitung pertumbuhan_persen = (nilai_tahun_ini - nilai_tahun_lalu) / nilai_tahun_lalu * 100.
   Gunakan df.sort_values('id_waktu').groupby().shift(1).

4. data_quality_check(df) — fungsi validasi:
   - nilai tidak NULL
   - nilai >= 0
   - id_provinsi valid (ada di dim_provinsi)
   - id_waktu valid (ada di dim_waktu)
   - Return dict {total_rows, rows_passed, rows_failed, errors}

Simpan hasil transform sebagai data/processed/ekonomi_long.csv untuk audit.
```

**Prompt siap pakai — Opsi B (Pentaho KTR — rujuk Deliverable 4)**:
```
Untuk opsi Pentaho Data Integration, buka file KTR yang dirancang di Deliverable 4
(etl/pentaho/transformations/extract_transform_*.ktr) menggunakan Spoon.
Langkah-langkah implementasi ada di spesifikasi step-by-step Deliverable 4.

Secara ringkas, KTR akan:
1. Membaca raw CSV via CSV File Input step
2. Mapping kode provinsi via Database Lookup ke dim_provinsi
3. Reshape ke long format via Row Normaliser
4. Hitung pertumbuhan_persen via Calculator step
5. Load ke staging MySQL via Table Output

Untuk detail step, konfigurasi, dan parameter, lihat Deliverable 4 bagian 4.1 dan 4.3.
```

**Kriteria selesai**:
- [ ] (Python) transform_load.py menghasilkan DataFrame dengan kolom: id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen
- [ ] (Python) Data quality check lulus (0 NULL nilai, 0 nilai negatif)
- [ ] (Pentaho) KTR berjalan di Spoon tanpa error
- [ ] pertumbuhan_persen terhitung benar (validasi manual 1 baris)

**Lanjut ke tahap berikutnya jika**: data transform siap (baik dari Python maupun Pentaho).

---

### Tahap 5: Load ke MySQL

**Konteks**: Memuat data transform ke database. Posisi: hari 13-14 roadmap.

**Tujuan**: Data dimensional dan fact termuat di MySQL.

**Prompt siap pakai — Opsi A (Python)**:
```
Lanjutkan dari etl/python/transform_load.py — tambahkan fungsi:

5. load_dim_tables(engine) — upsert dim_provinsi, dim_sektor, dim_waktu
   (INSERT IGNORE / ON DUPLICATE KEY UPDATE)

6. load_fact_table(engine, df) — insert batch ke fact_ekonomi.
   Gunakan pd.to_sql(if_exists='append', chunksize=100) atau SQLAlchemy bulk insert.

7. verify_load(engine) — query:
   - SELECT COUNT(*) FROM fact_ekonomi — harus >= 4500
   - SELECT COUNT(*) FROM fact_ekonomi WHERE jenis_indikator='TPT' — harus > 0
   - SELECT COUNT(*) FROM fact_ekonomi WHERE nilai IS NULL — harus 0
   - Cek FK: SELECT COUNT(*) FROM fact_ekonomi fe LEFT JOIN dim_provinsi dp ON fe.id_provinsi=dp.id_provinsi WHERE dp.id_provinsi IS NULL — harus 0

Tambahkan fungsi main() yang menjalankan: extract → transform → load → verify.
```

**Prompt siap pakai — Opsi B (Pentaho KTR — rujuk Deliverable 4)**:
```
Untuk opsi Pentaho, lihat Deliverable 4:
- KTR extract_transform_*.ktr sudah mencakup Table Output ke staging
- Job utama (eksekusi_all.kjb) mengorkestrasi:
  1. Truncate staging table
  2. Jalankan KTR per indikator → load ke staging
  3. SQL Script untuk INSERT ke fact_ekonomi FROM staging
  4. Validasi row count

Detail konfigurasi Table Output (host, db, user, password) via variabel Kettle
${DB_HOST}, ${DB_NAME}, ${DB_USER}, ${DB_PASS} — jangan hardcode.

Lihat Deliverable 4 bagian 4.2 (Job) dan 4.4 (koneksi database).
```

**Kriteria selesai**:
- [ ] fact_ekonomi memiliki >= 4500 baris
- [ ] 0 FK violation
- [ ] 0 NULL nilai

**Lanjut ke tahap berikutnya jika**: SELECT * FROM fact_ekonomi LIMIT 10 mengembalikan data dengan semua kolom terisi.

---

### Tahap 6: Setup Backend API (FastAPI)

**Konteks**: REST API penghubung MySQL ke React. Posisi: hari 15-18 roadmap.

**Tujuan**: 5 endpoint FastAPI berfungsi dengan Swagger docs.

**Prompt siap pakai**:
```
Buat backend API FastAPI dengan struktur:

backend/
├── main.py
├── config.py
├── models.py
├── schemas.py
├── database.py
└── routers/
    ├── ump.py
    ├── pengangguran.py
    ├── pdrb_sektor.py
    ├── summary.py
    └── provinsi.py

Isi file:

1. config.py: load DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME dari .env
   via python-dotenv. Export DATABASE_URL = f"mysql+pymysql://{user}:{pass}@{host}:{port}/{db}"

2. database.py: SQLAlchemy engine + SessionLocal + Base (declarative base)

3. models.py: ORM class untuk dim_provinsi, dim_sektor, dim_waktu, fact_ekonomi
   (cocokkan dengan DDL — gunakan __tablename__ persis dengan nama tabel)

4. schemas.py: Pydantic models untuk response:
   - UmpResponse(indikator: str, tahun: int, data: List[UmpItem])
   - UmpItem(provinsi: str, nilai: float, satuan: str, pertumbuhan_persen: float)
   - serupa untuk PengangguranResponse, PdrbResponse, SummaryResponse, ProvinsiItem

5. Router /ump: GET /api/ump?tahun=2025&provinsi=Jawa+Barat
   Query: SELECT dp.nama_provinsi, fe.nilai, fe.satuan, fe.pertumbuhan_persen
   FROM fact_ekonomi fe JOIN dim_provinsi dp ON fe.id_provinsi=dp.id_provinsi
   WHERE fe.jenis_indikator='UMP' AND fe.id_waktu LIKE '{tahun}%'
   [AND dp.nama_provinsi = :provinsi]

6. Router /pengangguran: GET /api/pengangguran?tahun_mulai=2020&tahun_akhir=2026
   Sama dengan filter tahun range, jenis_indikator='TPT'

7. Router /pdrb-sektor: GET /api/pdrb-sektor?provinsi=DKI+Jakarta&tahun=2025
   Join dengan dim_sektor, jenis_indikator='PDRB'

8. Router /summary: GET /api/summary
   - UMP tertinggi + provinsi
   - TPT terbaru
   - Sektor PDRB dominan nasional

9. Router /provinsi: GET /api/provinsi
   SELECT id_provinsi, nama_provinsi FROM dim_provinsi ORDER BY nama_provinsi

10. main.py: create FastAPI app, include all routers, CORS middleware (allow all origins
    untuk development), mount di /api prefix. Run via uvicorn.

Aktifkan: python -m uvicorn backend.main:app --reload
Verifikasi: buka http://localhost:8000/docs
```

**Kriteria selesai**:
- [ ] GET /api/provinsi mengembalikan daftar provinsi
- [ ] GET /api/ump mengembalikan data UMP
- [ ] GET /api/pengangguran mengembalikan data TPT
- [ ] GET /api/pdrb-sektor mengembalikan data PDRB
- [ ] GET /api/summary mengembalikan KPI
- [ ] Swagger docs aktif di /docs
- [ ] Semua response JSON sesuai format contoh di project plan

**Lanjut ke tahap berikutnya jika**: Semua endpoint return HTTP 200 dengan data.

---

### Tahap 7: Setup Frontend React & Routing

**Konteks**: Fondasi dashboard React. Posisi: hari 19-20 roadmap.

**Tujuan**: Project React dengan routing 4 halaman dan struktur folder sesuai plan.

**Prompt siap pakai**:
```
Buat React project dengan Vite (npm create vite@latest frontend -- --template react).

Struktur folder final:
frontend/
├── src/
│   ├── components/
│   │   ├── charts/
│   │   ├── filters/
│   │   └── layout/
│   ├── pages/
│   ├── services/
│   ├── hooks/
│   ├── App.jsx
│   └── main.jsx
├── package.json
└── vite.config.js

Instal dependencies:
npm install recharts react-router-dom axios @tanstack/react-query

Buat:

1. App.jsx: React Router dengan 4 route:
   - / → Overview
   - /ump → UmpComparison
   - /pengangguran → PengangguranTrend
   - /pdrb → PdrbSektor

2. components/layout/Navbar.jsx: navigasi atas dengan link ke 4 halaman
   (gunakan react-router Link / NavLink)

3. components/layout/Sidebar.jsx: sidebar (opsional, bisa kosong dulu)

4. services/api.js: fungsi-fungsi fetch:
   - fetchUmp(tahun, provinsi) → GET /api/ump
   - fetchPengangguran(tahunMulai, tahunAkhir) → GET /api/pengangguran
   - fetchPdrbSektor(provinsi, tahun) → GET /api/pdrb-sektor
   - fetchSummary() → GET /api/summary
   - fetchProvinsi() → GET /api/provinsi
   Gunakan Axios dengan baseURL dari env variable VITE_API_URL.

5. hooks/useEkonomiData.js: custom hook wrapping React Query useQuery
   untuk tiap endpoint dengan staleTime 5 menit.

6. components/filters/ProvinsiFilter.jsx: dropdown provinsi dari API
7. components/filters/TahunFilter.jsx: dropdown tahun (2020-2026)

Buat 4 halaman sebagai placeholder (sementara tampilkan teks "Halaman {nama}"):
- pages/Overview.jsx
- pages/UmpComparison.jsx
- pages/PengangguranTrend.jsx
- pages/PdrbSektor.jsx

Konfigurasi Vite proxy di vite.config.js untuk development:
server.proxy: { '/api': 'http://localhost:8000' }

Jalankan: npm run dev
Verifikasi: 4 halaman bisa dinavigasi via navbar.
```

**Kriteria selesai**:
- [ ] `npm run dev` berjalan tanpa error
- [ ] 4 halaman bisa diakses via routing
- [ ] Navbar menampilkan link navigasi
- [ ] Proxy API ke backend berfungsi

**Lanjut ke tahap berikutnya jika**: Routing dan navigasi work.

---

### Tahap 8: Bangun Komponen Chart & Filter Interaktif

**Konteks**: Inti dashboard — komponen chart Recharts yang terkoneksi API. Posisi: hari 21-26 roadmap.

**Tujuan**: 4 halaman dengan chart interaktif dan filter.

**Prompt siap pakai**:
```
Lengkapi 4 halaman dengan komponen chart Recharts:

1. pages/Overview.jsx:
   - Panggil fetchSummary()
   - Tampilkan 3 KPI Card:
     * "UMP Tertinggi" dengan nilai dan nama provinsi
     * "TPT Nasional Terbaru" dengan persentase
     * "Sektor Dominan" dengan nama sektor
   - Styling: grid 3 kolom, card dengan shadow

2. pages/UmpComparison.jsx:
   - Tambahkan TahunFilter (default: tahun terbaru)
   - Panggil fetchUmp(tahun)
   - UmpBarChart.jsx: ResponsiveContainer + BarChart (horizontal)
     * Sumbu Y: nama provinsi
     * Sumbu X: nilai UMP
     * Tooltip: provinsi, nilai (format Rupiah), pertumbuhan_persen
     * Bar warna biru gradient

3. pages/PengangguranTrend.jsx:
   - Tambahkan ProvinsiFilter (multi-select, default: semua/nasional)
   - Tambahkan TahunFilter (range)
   - Panggil fetchPengangguran(tahunMulai, tahunAkhir)
   - PengangguranLineChart.jsx: ResponsiveContainer + LineChart
     * Sumbu X: tahun
     * Sumbu Y: TPT (%)
     * Multi line: satu line per provinsi terpilih
     * Tooltip: provinsi, tahun, nilai
     * Legend di bawah chart
     * Warna berbeda per provinsi (gunakan recharts preset colors)

4. pages/PdrbSektor.jsx:
   - Tambahkan ProvinsiFilter (single select)
   - Tambahkan TahunFilter (default: terbaru)
   - Panggil fetchPdrbSektor(provinsi, tahun)
   - PdrbSektorChart.jsx: ResponsiveContainer + StackedBarChart
     * Sumbu X: kategori sektor (agregasi)
     * Sumbu Y: persentase kontribusi
     * Stacked bar per sektor
     * Tooltip: sektor, kontribusi, persentase

5. components/filters/ProvinsiFilter.jsx:
   - Dropdown dari daftar provinsi (fetchProvinsi saat mount)
   - Props: value, onChange, multiple (boolean)
   - Styling: react-select atau native select dengan CSS

6. components/filters/TahunFilter.jsx:
   - Dropdown tahun 2020-2026 (atau range slider)
   - Props: value, onChange, range (boolean untuk range mode)

Pastikan setiap chart menggunakan useEkonomiData.js hook dan refetch
saat filter berubah (dependency array di React Query queryKey).

Gunakan CSS Modules atau Tailwind CSS (pilih salah satu, konsisten).
```

**Kriteria selesai**:
- [ ] Overview menampilkan KPI real dari API
- [ ] UMP Bar Chart menampilkan ranking provinsi dan bisa filter tahun
- [ ] Pengangguran Line Chart menampilkan multi-provinsi trend
- [ ] PDRB Stacked Bar Chart menampilkan kontribusi sektor
- [ ] Filter provinsi dan tahun mengubah chart
- [ ] Tooltip berfungsi di semua chart

**Lanjut ke tahap berikutnya jika**: Semua halaman menampilkan data real dengan chart interaktif.

---

### Tahap 9: Peta Choropleth (Opsional)

**Konteks**: Visualisasi geografis. Posisi: hari 27-28 roadmap (opsional, bisa dilewati).

**Tujuan**: Peta Indonesia dengan warna berdasarkan indikator.

**Prompt siap pakai**:
```
Jika waktu memungkinkan, tambahkan halaman peta interaktif:

1. Install: npm install react-simple-maps d3-scale

2. Buat pages/PetaIndikator.jsx
3. Buat components/charts/ChoroplethMap.jsx:
   - Gunakan react-simple-maps: ComposableMap, Geographies, Geography
   - Gunakan GeoJSON Indonesia (dari https://github.com/okto/indonesia-geojson/tree/master/indonesia-province-simple.json
     — simpan di public/ atau src/data/)
   - Warna berdasarkan nilai indikator menggunakan d3-scale (scaleQuantize)
   - Tooltip: nama provinsi + nilai saat hover

4. Filter: pilih indikator (UMP/TPT/PDRB), pilih tahun

5. Integrasi di routing App.jsx: /peta → PetaIndikator

Catatan: Jika GeoJSON terlalu kompleks, tampilkan placeholder "Peta (dalam pengembangan)".
```

**Kriteria selesai**:
- [ ] Peta Indonesia muncul dengan warna
- [ ] Hover menampilkan tooltip nilai
- [ ] Filter mengubah warna peta

**Lanjut ke tahap berikutnya jika**: Peta opsional — boleh dilewati jika waktu terbatas.

---

### Tahap 10: Testing End-to-End & Dokumentasi

**Konteks**: Finalisasi — memastikan semua komponen berfungsi. Posisi: hari 29-33 roadmap.

**Tujuan**: QA lulus, dokumentasi lengkap.

**Prompt siap pakai**:
```
1. Testing Backend:
   Buat backend/tests/test_api.py dengan pytest:
   - test_read_provinsi — GET /api/provinsi → 200, list length > 0
   - test_read_ump — GET /api/ump?tahun=2025 → 200, data tidak kosong
   - test_read_pengangguran — GET /api/pengangguran?tahun_mulai=2020&tahun_akhir=2026 → 200
   - test_read_pdrb — GET /api/pdrb-sektor?provinsi=DKI+Jakarta&tahun=2025 → 200
   - test_read_summary — GET /api/summary → 200, contains keys ump_tertinggi, tpt_terbaru, sektor_dominan
   - test_filter_provinsi — GET /api/ump?provinsi=Jawa+Barat → filter works
   Jalankan: pytest backend/tests/ -v

2. Testing Data Quality:
   Buat etl/python/validate_data.py:
   - Query MySQL: COUNT baris per jenis_indikator
   - Cek FK integrity
   - Cek NULL values
   - Cek nilai negatif
   - Output tabel summary

3. Testing Frontend (basic):
   - Buka setiap halaman di browser
   - Console: tidak boleh ada error
   - Network tab: semua API call sukses

4. Dokumentasi:
   Buat README.md dengan:
   - Deskripsi project
   - Tech stack
   - Cara setup (install, config .env, DDL, ETL, API, frontend)
   - Screenshot dashboard (setelah semua berfungsi)
   - Link ke Swagger /docs
   - Struktur folder
   - Catatan Pentaho: letak file .ktr/.kjb, cara jalanin di Spoon, cara schedule dengan Kitchen
```

**Kriteria selesai**:
- [ ] pytest backend lulus > 4 test
- [ ] Data quality check: 0 error
- [ ] Frontend: 0 console error
- [ ] README terdokumentasi lengkap

**Lanjut ke tahap berikutnya jika**: Semua test lulus.

---

## REVIEW — Self-Check Build Prompts

| Checklist | Status |
|---|---|
| Konsisten dengan ERD, tech stack, arsitektur plan? | ✅ |
| Cukup detail untuk eksekusi? | ✅ — setiap prompt punya file path, import, struktur kode |
| Kontradiksi antar bagian? | ✅ — tahap ETL menyediakan opsi Python & Pentaho dengan rujukan jelas |
| Scope realistis untuk individu/portofolio? | ✅ |

✅ **Deliverable 3 (Build Prompts) MANTAP**
