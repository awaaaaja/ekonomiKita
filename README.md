# EkonomiKita — Dashboard Indikator Ekonomi Indonesia

Sebuah **Data Warehouse & Dashboard** untuk visualisasi indikator ekonomi Indonesia (TPT, UMP, PDRB) dari **BPS (Badan Pusat Statistik)**. Dibangun dengan arsitektur **Star Schema**, pipeline **ETL Python/Pentaho**, **FastAPI backend**, dan **React frontend** interaktif.

---

## Fitur

- 3 indikator utama BPS: **TPT** (Tingkat Pengangguran Terbuka), **UMP** (Upah Minimum Provinsi), **PDRB** (Produk Domestik Regional Bruto)
- **Dashboard interaktif** dengan summary cards, multi-line trend chart, bar chart perbandingan antar provinsi, donut chart breakdown sektor
- **Peta Choropleth Indonesia** untuk visualisasi spasial indikator per provinsi
- **Filter**: indikator, provinsi, tahun, sektor — tersinkronisasi dengan URL
- **API RESTful** 17+ endpoint dengan dokumentasi Swagger
- **Dark theme** dengan glassmorphism UI
- **2.660 record data dummy** siap pakai (fallback karena koneksi BPS terbatas)

---

## Arsitektur / App Flow

```mermaid
graph TD
    A[BPS API<br/>webapi.bps.go.id] -->|Extract| B[Python ETL<br/>extract_data.py]
    B -->|Fallback Dummy| C[CSV / DataFrame]
    C -->|Transform| D[Transformasi<br/>ekonomi_long.csv]
    D -->|Load| E[MySQL<br/>ekonomi_dwh]
    E -->|Query| F[FastAPI Backend<br/>/api/*]
    F -->|JSON Response| G[React Frontend<br/>Vite + TailwindCSS]
    G -->|Render Charts| H[Recharts<br/>Line / Bar / Pie]
    G -->|Render Map| I[Choropleth<br/>d3-geo + SVG]

    style A fill:#ff6b6b,color:#fff
    style B fill:#feca57,color:#222
    style C fill:#feca57,color:#222
    style D fill:#feca57,color:#222
    style E fill:#48dbfb,color:#fff
    style F fill:#5f27cd,color:#fff
    style G fill:#01a3a4,color:#fff
    style H fill:#01a3a4,color:#fff
    style I fill:#01a3a4,color:#fff
```

## Star Schema (ERD)

```mermaid
erDiagram
    dim_provinsi {
        int id_provinsi PK
        varchar nama_provinsi
        varchar kode_bps
        varchar pulau
        decimal latitude
        decimal longitude
    }
    dim_sektor {
        int id_sektor PK
        varchar nama_sektor
        varchar kategori_lapangan_usaha
        varchar kode_klu
    }
    dim_waktu {
        int id_waktu PK
        int tahun
        int semester
        varchar periode_label
    }
    fact_ekonomi {
        bigint id_fact PK
        int id_provinsi FK
        int id_sektor FK
        int id_waktu FK
        enum jenis_indikator
        decimal nilai
        varchar satuan
        decimal pertumbuhan_persen
    }
    staging_ekonomi {
        bigint id_staging PK
        int id_provinsi
        int id_sektor
        int id_waktu
        varchar jenis_indikator
        decimal nilai
        varchar satuan
        decimal pertumbuhan_persen
    }

    dim_provinsi ||--o{ fact_ekonomi : ""
    dim_sektor ||--o{ fact_ekonomi : ""
    dim_waktu ||--o{ fact_ekonomi : ""
```

## Pentaho ETL Flow

### Transformation per Indikator (`.ktr`)

```mermaid
flowchart TD
    subgraph TPT["extract_transform_tpt.ktr"]
        A1[CSV Input TPT] --> B1{Filter Provinsi Valid}
        B1 -->|Valid| C1[Database Lookup\nProvinsi → id_provinsi]
        B1 -->|Invalid| D1[Error Log]
        C1 --> E1[Row Normaliser\nReshape to Long Format]
        E1 --> F1[Calculator\nid_waktu = tahun*10+1]
        F1 --> G1[Calculator\nHitung Growth %]
        G1 --> H1[Add Constants\njenis_indikator=TPT,\nsatuan=Persen,\nid_sektor=NULL]
        H1 --> I1[Select Values]
        I1 --> J1[Table Output\nstaging_ekonomi]
    end

    subgraph UMP["extract_transform_ump.ktr"]
        A2[CSV Input UMP] --> B2{Filter Provinsi Valid}
        B2 -->|Valid| C2[Database Lookup\nProvinsi → id_provinsi]
        B2 -->|Invalid| D2[Error Log]
        C2 --> E2[Row Normaliser\nReshape to Long Format]
        E2 --> F2[Add Constants\njenis_indikator=UMP,\nsatuan=Rupiah,\nid_sektor=NULL]
        F2 --> G2[Group By + Sort\nby id_provinsi, tahun]
        G2 --> H2[Calculator\nGrowth % via Lag]
        H2 --> I2[Select Values]
        I2 --> J2[Table Output\nstaging_ekonomi]
    end

    subgraph PDRB["extract_transform_pdrb.ktr"]
        A3[CSV Input PDRB] --> B3{Filter Provinsi\n+ Sektor Valid}
        B3 -->|Valid| C3[Database Lookup\nProvinsi → id_provinsi]
        B3 -->|Invalid| D3[Error Log]
        C3 --> E3[Database Lookup\nSektor → id_sektor]
        E3 --> F3[Row Normaliser\nReshape to Long Format]
        F3 --> G3[Add Constants\njenis_indikator=PDRB,\nsatuan=Miliar Rupiah]
        G3 --> H3[Group By\nid_provinsi + id_sektor]
        H3 --> I3[Calculator\nGrowth % per grup]
        I3 --> J3[Select Values]
        J3 --> K3[Table Output\nstaging_ekonomi]
    end
```

### Job Orchestrasi (`.kjb`)

```mermaid
flowchart TD
    START([START]) --> S1[Truncate Staging]
    S1 --> S2[Run TPT\nTransformation]
    S2 -->|Success| S3[Run UMP\nTransformation]
    S2 -->|Failure| FAIL[Log Failure] --> ABORT([Abort])
    S3 -->|Success| S4[Run PDRB\nTransformation]
    S3 -->|Failure| FAIL
    S4 -->|Success| S5[Validasi Row Count\n& Nilai]
    S4 -->|Failure| FAIL
    S5 -->|Pass| S6[Truncate Fact Table]
    S5 -->|Fail| FAIL
    S6 --> S7[Load Staging → Fact\nINSERT INTO fact_ekonomi]
    S7 --> S8[Validasi Final\nCOUNT >= 4500]
    S8 -->|Pass| SUCCESS[Log Success] --> DONE([Success])
    S8 -->|Fail| FAIL
```

## Tech Stack

| Layer | Teknologi |
|-------|-----------|
| **Database** | MySQL 8 (XAMPP) — Star Schema (3 dimensi + 1 fakta + 1 staging) |
| **ETL** | Python (pandas, mysql-connector) + Pentaho PDI (alternatif) |
| **Backend** | Python FastAPI + SQLAlchemy + Pydantic |
| **Frontend** | Vite 8 + React 19 + TypeScript + TailwindCSS v4 + Recharts + Framer Motion + d3-geo + d3-scale |
| **API Docs** | Swagger UI (`/docs`) |

---

## Struktur Folder

```
EkonomiKita/
├── backend/                    # FastAPI backend
│   └── app/
│       ├── main.py            # Entry point
│       ├── database.py        # Koneksi MySQL
│       ├── models.py          # SQLAlchemy models
│       ├── schemas.py         # Pydantic schemas
│       └── routes/
│           ├── provinsi.py    # CRUD provinsi
│           ├── sektor.py      # CRUD sektor
│           ├── waktu.py       # CRUD waktu
│           ├── indikator.py   # Data indikator (TPT/UMP/PDRB)
│           └── dashboard.py   # Dashboard endpoints (KPI, trend, comparison, dll)
├── database/
│   ├── schema.sql             # DDL + foreign keys + SQL_MODE fix
│   └── seed.sql               # Seed data (38 provinsi, 18 sektor, 14 waktu)
├── data/
│   ├── raw/                   # CSV mentah dari BPS (gitignored)
│   └── processed/
│       └── ekonomi_long.csv   # 2.660 record transform siap load
├── etl/
│   └── python/
│       ├── extract_data.py       # Ekstraksi BPS + fallback dummy
│       ├── transform_load.py     # Transformasi + load ke MySQL
│       ├── data_quality.py       # Quality check
│       └── run_pipeline.py       # Pipeline runner lengkap
├── frontend/                   # React SPA
│   └── src/
│       ├── components/         # UI components (ChoroplethMap, charts, select, dll)
│       ├── pages/              # Halaman (Overview, TPT, UMP, PDRB, Peta)
│       ├── lib/                # API client + hooks
│       ├── types.ts            # TypeScript interfaces
│       ├── App.tsx             # Routing utama
│       └── main.tsx            # Entry point
├── pentaho/                    # Job & Transformation Pentaho (.kjb / .ktr)
├── README.md
└── .gitignore
```

---

## Setup & Cara Menjalankan

### Prasyarat

- [XAMPP](https://www.apachefriends.org/) (MySQL + phpMyAdmin) atau MySQL 8 standalone
- [Python 3.10+](https://www.python.org/) dengan pip
- [Node.js 18+](https://nodejs.org/) dengan npm

### 1. Clone & Persiapan

```bash
git clone https://github.com/awaaaaja/ekonomiKita.git
cd ekonomiKita
```

### 2. Database MySQL

1. Buka XAMPP → Start **MySQL**
2. Jalankan:

```bash
# Buat database + tabel + seed data
mysql -u root < database/schema.sql
mysql -u root ekonomi_dwh < database/seed.sql

# Load data transform ke staging
mysql -u root ekonomi_dwh --local-infile -e "
  LOAD DATA LOCAL INFILE 'data/processed/ekonomi_long.csv'
  INTO TABLE staging_ekonomi
  FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"'
  IGNORE 1 ROWS;
"

# Pindahkan dari staging ke fact_ekonomi
mysql -u root ekonomi_dwh -e "
  INSERT INTO fact_ekonomi (id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen)
  SELECT id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen
  FROM staging_ekonomi;
"
```

### 3. Backend FastAPI

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Backend berjalan di `http://localhost:8000` — Swagger: `http://localhost:8000/docs`

### 4. Frontend React

```bash
cd frontend
npm install
npx vite --port 5173 --host
```

Frontend berjalan di `http://localhost:5173` (proxy `/api` → backend)

---

## API Endpoints

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/provinsi` | Daftar semua provinsi |
| GET | `/api/sektor` | Daftar sektor ekonomi |
| GET | `/api/waktu` | Daftar periode waktu |
| GET | `/api/indikator/tpt` | Data TPT (filter provinsi/tahun) |
| GET | `/api/indikator/ump` | Data UMP (filter provinsi/tahun) |
| GET | `/api/indikator/pdrb` | Data PDRB (filter provinsi/sektor/tahun) |
| GET | `/api/dashboard/summary` | Ringkasan dashboard |
| GET | `/api/dashboard/kpi` | KPI cards |
| GET | `/api/dashboard/trend` | Trend satu provinsi |
| GET | `/api/dashboard/trend/multi` | Multi-line trend |
| GET | `/api/dashboard/comparison` | Perbandingan antar provinsi |
| GET | `/api/dashboard/pdrb/sektor` | Breakdown sektor PDRB |
| GET | `/api/dashboard/growth/distribution` | Distribusi pertumbuhan |

---

## Catatan Penting

- **Data BPS tidak bisa diekstrak langsung** karena endpoint dinamis tabel BPS mengembalikan datacontent kosong dan tabel statis timeout. Pipeline menggunakan **data dummy** yang mendekati skala dan format asli.
- **id_sektor=0** untuk TPT & UMP (tidak memiliki sektor). Ditangani dengan `SQL_MODE='NO_AUTO_VALUE_ON_ZERO'` di schema.
- Geodata peta bersumber dari [superpikar/indonesia-geojson](https://github.com/superpikar/indonesia-geojson) — 32 provinsi (6 provinsi pemekaran tidak tercakup).
- Frontend menggunakan `--legacy-peer-deps` untuk kompatibilitas React 19 dengan beberapa library.

---

## Lisensi

MIT
