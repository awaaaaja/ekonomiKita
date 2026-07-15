# 📈 EkonomiKita
### Data Warehouse & Dashboard Ekonomi & Ketenagakerjaan Indonesia (BPS)

> *"Membaca denyut ekonomi daerah — upah, pengangguran, dan kontribusi sektor — dalam satu layar."*

---

## 1. Ringkasan Project

| Item | Detail |
|---|---|
| **Nama Project** | EkonomiKita |
| **Domain** | Data Warehouse & Business Intelligence — Ekonomi Makro & Ketenagakerjaan |
| **Sumber Data** | BPS: Tingkat Pengangguran Terbuka (TPT), UMR/UMP per provinsi, PDRB per sektor |
| **Database** | MySQL 8.x |
| **Backend API** | Node.js (Express) atau Python (FastAPI) — menjembatani MySQL ↔ React |
| **Frontend Dashboard** | **React** (bukan Metabase/Superset) + library chart (Recharts/Chart.js/D3) |
| **ETL** | Python (`stadata` + `pandas`) |
| **Output Utama** | Perbandingan UMP antar provinsi, tren pengangguran, kontribusi sektor ke PDRB |

**Kenapa "EkonomiKita"?** — sederhana, mudah diingat, dan langsung menegaskan bahwa data ini tentang kondisi ekonomi bersama (nasional & daerah).

**Perbedaan penting dari plan sebelumnya**: karena dashboard dibangun dengan **React** (bukan BI tool siap pakai seperti Metabase/Superset), arsitektur butuh **layer tambahan**: sebuah **backend API** yang menjembatani MySQL dengan frontend React. Ini artinya kamu akan membangun sendiri REST API (query SQL → JSON) yang dikonsumsi oleh komponen chart di React.

---

## 2. Tujuan Project

1. Menyatukan tiga indikator ekonomi utama dari BPS (TPT, UMP, PDRB) ke dalam satu data warehouse yang siap dianalisis lintas waktu dan lintas provinsi.
2. Menyediakan dashboard custom (React) yang lebih fleksibel secara visual dibanding BI tool generik — cocok untuk portofolio full-stack.
3. Menjawab pertanyaan seperti:
   - Provinsi mana dengan UMP tertinggi/terendah, dan bagaimana tren kenaikannya per tahun?
   - Bagaimana tren tingkat pengangguran terbuka nasional & per provinsi dari waktu ke waktu?
   - Sektor apa (pertanian, industri, jasa, dll) yang paling berkontribusi ke PDRB tiap provinsi?
   - Apakah ada korelasi antara UMP dan tingkat pengangguran di suatu provinsi?

---

## 3. Arsitektur Sistem (High Level)

```mermaid
flowchart LR
    subgraph SRC["📡 Sumber Data - BPS"]
        A1[TPT - Tingkat\nPengangguran Terbuka]
        A2[UMP/UMR\nper Provinsi]
        A3[PDRB per Sektor\nper Provinsi]
    end

    subgraph EXT["📥 Extraction Layer"]
        B1["stadata client\n(Python - WebAPI BPS resmi)"]
        B2[Raw Landing Zone\nCSV/JSON per periode]
    end

    subgraph ETL["⚙️ ETL Layer"]
        C1[Cleaning &\nStandardisasi Kode Wilayah]
        C2[Mapping Sektor &\nSatuan Nilai]
        C3[Validasi &\nData Quality Check]
    end

    subgraph DWH["🗄️ Data Warehouse - MySQL"]
        D1[(Staging Tables)]
        D2[(Fact & Dimension\nStar Schema)]
    end

    subgraph API["🔌 Backend API Layer"]
        F1["REST API\n(Node.js/Express atau FastAPI)"]
        F2[Endpoint: /ump, /pengangguran,\n/pdrb-sektor, /summary]
    end

    subgraph FE["💻 Frontend - React"]
        G1[Komponen Chart\nRecharts/D3]
        G2[Dashboard Interaktif]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2 --> C1 --> C2 --> C3
    C3 --> D1 --> D2
    D2 --> F1 --> F2 --> G1 --> G2
```

---

## 4. Plan Pengambilan Data (BPS)

### 4.1 Sumber & Metode per Indikator

| Indikator | Sumber BPS | Granularitas | Metode Ambil Data |
|---|---|---|---|
| **TPT (Tingkat Pengangguran Terbuka)** | Survei Angkatan Kerja Nasional (Sakernas) | Per provinsi, semesteran/tahunan | WebAPI BPS (`stadata`) — tabel dinamis kode tertentu |
| **UMP/UMR** | Publikasi Kemnaker/BPS | Per provinsi, tahunan | WebAPI BPS atau tabel statis (kadang perlu input manual jika tidak tersedia di API) |
| **PDRB per Sektor** | PDRB Provinsi Menurut Lapangan Usaha | Per provinsi, per sektor, tahunan | WebAPI BPS — tabel dinamis dengan dimensi sektor |

### 4.2 Langkah Teknis
1. Daftar API key di `webapi.bps.go.id` (gratis).
2. Gunakan package Python **`stadata`** untuk pull data terstruktur langsung ke DataFrame, tanpa perlu scraping HTML manual.
3. Simpan hasil pull sebagai raw file per indikator per tahun: `raw/tpt_2022.csv`, `raw/ump_2023.csv`, dst — sebagai arsip & audit trail.
4. Karena data BPS ini **tahunan/semesteran** (bukan harian), volume data jauh lebih kecil dari kasus harga pangan — pipeline bisa dijalankan **on-demand / tahunan**, tidak perlu scheduler harian yang rumit.

### 4.3 Estimasi Volume Data
| Dimensi | Estimasi |
|---|---|
| Rentang waktu | 2020–2026 (±6-7 tahun, tahunan) |
| Jumlah provinsi | 34–38 provinsi |
| Jumlah sektor PDRB | ±17 sektor lapangan usaha standar BPS |
| **Total baris fact_ekonomi (estimasi)** | 7 tahun × 38 provinsi × (1 TPT + 1 UMP + 17 sektor PDRB) ≈ **±5.000 baris** |

> Jauh lebih kecil dari project harga pangan — fokus project ini lebih ke **kualitas desain API & visualisasi React**, bukan skala data besar.

---

## 5. ERD — Star Schema Data Warehouse

```mermaid
erDiagram
    FACT_EKONOMI {
        bigint id_fact PK
        int id_provinsi FK
        int id_sektor FK
        int id_waktu FK
        varchar jenis_indikator
        decimal nilai
        varchar satuan
        decimal pertumbuhan_persen
    }

    DIM_PROVINSI {
        int id_provinsi PK
        varchar nama_provinsi
        varchar kode_bps
        varchar pulau
        decimal latitude
        decimal longitude
    }

    DIM_SEKTOR {
        int id_sektor PK
        varchar nama_sektor
        varchar kategori_lapangan_usaha
        varchar kode_klu
    }

    DIM_WAKTU {
        int id_waktu PK
        int tahun
        int semester
        varchar periode_label
    }

    FACT_EKONOMI }o--|| DIM_PROVINSI : "terjadi di"
    FACT_EKONOMI }o--|| DIM_SEKTOR : "terkait sektor"
    FACT_EKONOMI }o--|| DIM_WAKTU : "pada periode"
```

**Catatan desain:**
- `jenis_indikator` (`TPT`, `UMP`, `PDRB`) membuat satu fact table bisa menampung tiga indikator berbeda — pendekatan **"long format"** ini fleksibel untuk query lintas indikator, tapi butuh filter eksplisit di query API (`WHERE jenis_indikator = 'UMP'`).
- Untuk indikator yang tidak terkait sektor (TPT, UMP), `id_sektor` bisa diisi `NULL` atau id khusus `"N/A"` — pastikan konsisten.
- `pertumbuhan_persen` adalah kolom turunan (dibanding tahun sebelumnya) yang dihitung saat transform, mempercepat chart tren di React tanpa perlu hitung ulang di frontend.

---

## 6. DDL MySQL (Contoh Struktur Tabel)

```sql
CREATE DATABASE IF NOT EXISTS ekonomi_dwh;
USE ekonomi_dwh;

CREATE TABLE dim_provinsi (
    id_provinsi INT AUTO_INCREMENT PRIMARY KEY,
    nama_provinsi VARCHAR(100) NOT NULL,
    kode_bps VARCHAR(10),
    pulau VARCHAR(50),
    latitude DECIMAL(10,6),
    longitude DECIMAL(10,6),
    UNIQUE KEY uq_provinsi (nama_provinsi)
);

CREATE TABLE dim_sektor (
    id_sektor INT AUTO_INCREMENT PRIMARY KEY,
    nama_sektor VARCHAR(150) NOT NULL,
    kategori_lapangan_usaha VARCHAR(100),
    kode_klu VARCHAR(20),
    UNIQUE KEY uq_sektor (nama_sektor)
);

CREATE TABLE dim_waktu (
    id_waktu INT PRIMARY KEY,     -- format YYYYS (mis. 20231 = 2023 semester 1)
    tahun INT NOT NULL,
    semester INT,
    periode_label VARCHAR(20)
);

CREATE TABLE fact_ekonomi (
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
    CONSTRAINT fk_eko_provinsi FOREIGN KEY (id_provinsi) REFERENCES dim_provinsi(id_provinsi),
    CONSTRAINT fk_eko_sektor FOREIGN KEY (id_sektor) REFERENCES dim_sektor(id_sektor),
    CONSTRAINT fk_eko_waktu FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu)
);
```

---

## 7. Plan ETL (Extract – Transform – Load)

```mermaid
flowchart TD
    subgraph EXTRACT["1️⃣ EXTRACT"]
        E1["Pull data via stadata\n(TPT, UMP, PDRB)"]
    end

    subgraph TRANSFORM["2️⃣ TRANSFORM"]
        T1[Standardisasi nama\n& kode provinsi]
        T2[Mapping sektor ke\ndim_sektor standar]
        T3[Reshape ke format\nlong: jenis_indikator, nilai]
        T4[Hitung pertumbuhan_persen\nvs tahun sebelumnya]
        T5[Data Quality Check:\nnilai tidak negatif, provinsi valid]
    end

    subgraph LOAD["3️⃣ LOAD"]
        L1[Load ke staging table MySQL]
        L2[Upsert dim tables\nprovinsi, sektor, waktu]
        L3[Insert ke fact_ekonomi]
        L4[Refresh summary table\nper indikator per tahun]
    end

    E1 --> T1 --> T2 --> T3 --> T4 --> T5
    T5 --> L1 --> L2 --> L3 --> L4
```

### 7.1 Catatan Teknis Transform
- **Reshape ke long format** penting karena TPT, UMP, dan PDRB punya struktur asli yang berbeda-beda di BPS — perlu disatukan ke skema `fact_ekonomi` yang generik (`jenis_indikator` + `nilai`).
- Karena data tahunan, `pertumbuhan_persen` dihitung sederhana: `(nilai_tahun_ini - nilai_tahun_lalu) / nilai_tahun_lalu * 100`, per kombinasi provinsi+indikator(+sektor jika PDRB).

---

## 8. Backend API Layer (Penghubung MySQL ↔ React)

Karena dashboard di React tidak bisa langsung query MySQL dari browser, kamu butuh **REST API** sebagai perantara.

### 8.1 Rancangan Endpoint

| Endpoint | Method | Fungsi | Contoh Query Params |
|---|---|---|---|
| `/api/ump` | GET | Data UMP per provinsi per tahun | `?tahun=2025&provinsi=Jawa+Barat` |
| `/api/pengangguran` | GET | Tren TPT nasional/provinsi | `?tahun_mulai=2020&tahun_akhir=2026` |
| `/api/pdrb-sektor` | GET | Kontribusi sektor ke PDRB per provinsi | `?provinsi=DKI+Jakarta&tahun=2025` |
| `/api/summary` | GET | Ringkasan KPI untuk landing dashboard | — |
| `/api/provinsi` | GET | Daftar provinsi (untuk filter dropdown) | — |

### 8.2 Tech Stack Backend (pilih salah satu)

| Opsi | Kelebihan |
|---|---|
| **Node.js + Express + mysql2** | Satu bahasa (JS) dengan frontend React — mudah maintain, cocok kalau ingin full-stack JS portfolio |
| **Python + FastAPI + SQLAlchemy** | Konsisten dengan bahasa ETL (Python), auto-generate dokumentasi API (Swagger) |

> Rekomendasi: **FastAPI**, karena satu bahasa dengan ETL/pandas, dan dapat dokumentasi API otomatis (`/docs`) — nilai plus untuk portofolio.

### 8.3 Contoh Struktur Response API

```json
{
  "indikator": "UMP",
  "tahun": 2025,
  "data": [
    { "provinsi": "DKI Jakarta", "nilai": 5396761, "satuan": "Rupiah", "pertumbuhan_persen": 3.4 },
    { "provinsi": "Jawa Barat", "nilai": 2181157, "satuan": "Rupiah", "pertumbuhan_persen": 2.9 }
  ]
}
```

---

## 9. Rancangan Dashboard (React)

### 9.1 Struktur Halaman/Komponen

| Halaman | Isi | Komponen Chart (Recharts/D3) |
|---|---|---|
| **Overview** | KPI ringkas: UMP tertinggi, TPT nasional terbaru, sektor dominan PDRB | KPI Card |
| **Perbandingan UMP Antar Provinsi** | Ranking UMP semua provinsi, filter per tahun | Horizontal Bar Chart |
| **Tren Pengangguran** | TPT nasional & per provinsi dari waktu ke waktu | Line Chart (multi-provinsi toggle) |
| **Kontribusi Sektor ke PDRB** | Persentase kontribusi tiap sektor per provinsi | Stacked Bar Chart / Donut Chart |
| **Peta Interaktif (opsional)** | Choropleth map Indonesia — warna berdasarkan indikator terpilih | React + `react-simple-maps` atau `d3-geo` |

### 9.2 Struktur Folder React (Rekomendasi)

```
frontend/
├── src/
│   ├── components/
│   │   ├── charts/
│   │   │   ├── UmpBarChart.jsx
│   │   │   ├── PengangguranLineChart.jsx
│   │   │   └── PdrbSektorChart.jsx
│   │   ├── filters/
│   │   │   ├── ProvinsiFilter.jsx
│   │   │   └── TahunFilter.jsx
│   │   └── layout/
│   │       ├── Navbar.jsx
│   │       └── Sidebar.jsx
│   ├── pages/
│   │   ├── Overview.jsx
│   │   ├── UmpComparison.jsx
│   │   ├── PengangguranTrend.jsx
│   │   └── PdrbSektor.jsx
│   ├── services/
│   │   └── api.js          # fungsi fetch ke backend API
│   ├── hooks/
│   │   └── useEkonomiData.js
│   └── App.jsx
```

### 9.3 Alur Interaksi Pengguna (App Flow)

```mermaid
flowchart TD
    U1([User buka Dashboard React]) --> U2[Landing: Overview\nfetch /api/summary]
    U2 --> U3{Pilih Menu}
    U3 -->|Perbandingan UMP| U4[fetch /api/ump\nrender Bar Chart]
    U3 -->|Tren Pengangguran| U5[fetch /api/pengangguran\nrender Line Chart]
    U3 -->|Kontribusi Sektor| U6[fetch /api/pdrb-sektor\nrender Stacked Chart]
    U4 --> U7[User ubah filter\ntahun/provinsi]
    U5 --> U7
    U6 --> U7
    U7 --> U8[Re-fetch API dengan\nquery param baru]
    U8 --> U9[Update chart\nsecara reaktif]
```

---

## 10. Timeline Implementasi (Roadmap)

```mermaid
gantt
    title Roadmap Project EkonomiKita
    dateFormat  YYYY-MM-DD
    section Persiapan
    Daftar API key BPS & eksplorasi stadata   :done, a1, 2026-07-15, 2d
    Desain ERD & skema MySQL                  :a2, after a1, 3d
    section ETL
    Bangun script extract via stadata         :b1, after a2, 4d
    Transform: reshape long format & mapping  :b2, after b1, 3d
    Load ke MySQL & validasi                  :b3, after b2, 2d
    section Backend API
    Setup FastAPI/Express project             :c1, after b3, 2d
    Bangun endpoint UMP/TPT/PDRB              :c2, after c1, 4d
    Testing API (Swagger/Postman)             :c3, after c2, 2d
    section Frontend React
    Setup React project & routing             :d1, after c3, 2d
    Bangun komponen chart (Recharts)          :d2, after d1, 6d
    Bangun filter interaktif & peta           :d3, after d2, 4d
    section Finalisasi
    Testing end-to-end & dokumentasi          :e1, after d3, 3d
    Deploy (Vercel/Netlify + backend hosting) :e2, after e1, 2d
```

---

## 11. Tantangan & Mitigasi

| Tantangan | Mitigasi |
|---|---|
| Data UMP tidak selalu tersedia lengkap di WebAPI BPS | Kombinasikan dengan publikasi resmi Kemnaker/Permenaker sebagai sumber tambahan |
| Struktur data TPT/UMP/PDRB berbeda-beda dari BPS | Standardisasi ke skema "long format" saat transform (lihat bagian 7.1) |
| Membangun backend API dari nol butuh effort lebih vs BI tool siap pakai | Gunakan FastAPI (auto-docs) untuk mempercepat development & testing |
| Peta choropleth Indonesia di React cukup kompleks | Gunakan library siap pakai (`react-simple-maps` + GeoJSON Indonesia dari sumber publik) |
| CORS antara React (frontend) & backend API | Konfigurasi CORS middleware dengan benar di FastAPI/Express sejak awal |

---

## 12. Tech Stack Ringkas

| Layer | Tools |
|---|---|
| Sumber Data | BPS WebAPI (`stadata`) |
| ETL | Python (`pandas`, `stadata`) |
| Data Warehouse | MySQL 8.x |
| Backend API | FastAPI (Python) atau Express (Node.js) |
| Frontend Dashboard | **React** + Recharts/D3 + `react-simple-maps` |
| State/Data Fetching | React Query / Axios |
| Deployment | Frontend: Vercel/Netlify — Backend: Railway/Render — DB: PlanetScale/self-hosted |
| Version Control | Git + GitHub |

---

## 13. Langkah Selanjutnya

Kalau mau lanjut eksekusi, saya bisa bantu buatkan:
1. **Script Python ETL lengkap** (dari `stadata` sampai load ke MySQL)
2. **Backend API lengkap** (FastAPI/Express dengan seluruh endpoint di atas)
3. **Komponen React dashboard** siap pakai (bisa saya buatkan preview interaktifnya langsung)
4. **Master Prompt** (seperti project sebelumnya) untuk generate Agents, PRD, dan Build Prompts project ini

Mau mulai dari bagian mana?
