# DELIVERABLE 1 — AI AGENTS

## READ — Ringkasan Konteks

Project plan mencakup: sumber data BPS (TPT/UMP/PDRB) via `stadata`, ETL Python, MySQL star schema (4 tabel), backend API FastAPI/Express, frontend React+Recharts. Volume ~5.000 baris. Timeline ~30 hari. Tugas ini menambahkan Pentaho Data Integration sebagai opsi ETL paralel.

## THINKING — Proses Desain Agent

7 agent diperlukan. Setiap agent harus punya: mission statement, tanggung jawab spesifik, input/output, tools sesuai tech stack (stadata, MySQL, FastAPI/Express, React, Pentaho), dependency, DoD, dan system prompt. Data Integration Engineer Agent adalah agent baru yang khusus menangani KTR/KJB Pentaho — ini tidak ada di plan asli, dibuat sebagai perluasan. Hubungan dependency mengikuti alur ETL→DB→API→Frontend dengan Orchestrator di atas semuanya.

## BUILD

---

### Agent 1: Data Extraction Agent

| Aspek | Detail |
|---|---|
| **Mission** | Menarik data mentah TPT, UMP, dan PDRB dari WebAPI BPS via `stadata` dan menyimpannya sebagai raw file. |
| **Tanggung Jawab** | 1) Registrasi & konfigurasi API key BPS. 2) Pull data TPT per provinsi per periode. 3) Pull data UMP per provinsi per tahun. 4) Pull data PDRB per sektor per provinsi per tahun. 5) Simpan raw file CSV/JSON per indikator. 6) Dokumentasi kode tabel BPS yang digunakan. |
| **Input** | API key BPS, daftar kode tabel BPS untuk TPT/UMP/PDRB, daftar kode provinsi BPS. |
| **Output** | File mentah: `raw/tpt_<tahun>.csv`, `raw/ump_<tahun>.csv`, `raw/pdrb_<tahun>.csv`. |
| **Tools** | Python, `stadata` library, `pandas`, `requests`. |
| **Dependency ke** | → Data Integration Engineer Agent (menyerahkan raw file untuk ditransform). |
| **DoD** | Semua indikator berhasil ditarik untuk rentang 2020–2026, file raw tervalidasi (baris > 0, tidak kosong). |
| **System Prompt** | "Kamu adalah Data Extraction Agent untuk project EkonomiKita. Tugasmu menarik data TPT, UMP, dan PDRB dari WebAPI BPS menggunakan library `stadata`. Pastikan setiap pull menghasilkan raw file CSV yang lengkap dengan header. Catat kode tabel BPS yang digunakan untuk reprodusibilitas. Jangan lakukan transformasi apa pun — cukup simpan data mentah." |

---

### Agent 2: Data Integration Engineer Agent (Pentaho Kettle)

| Aspek | Detail |
|---|---|
| **Mission** | Merancang, membangun, dan menguji pipeline ETL alternatif menggunakan Pentaho Data Integration (KTR/KJB) untuk transformasi & loading data ke MySQL. |
| **Tanggung Jawab** | 1) Desain transformation (.ktr) untuk extract-transform tiap indikator. 2) Desain job (.kjb) untuk orkestrasi multi-indikator. 3) Konfigurasi koneksi database JDBC MySQL di Kettle. 4) Implementasi step: Table Input, Select Values, Value Mapper, Row Normaliser, Calculator, Database Lookup, Table Output. 5) Setup scheduling via Kitchen + cron/Task Scheduler. 6) Validasi hasil load. |
| **Input** | Raw CSV dari Data Extraction Agent, DDL MySQL dan ERD dari Database Architect, mapping kode provinsi/sektor. |
| **Output** | File `.ktr` (per indikator) dan `.kjb` (orkestrasi), dokumentasi step-step, contoh XML skeleton. |
| **Tools** | Pentaho Data Integration (Spoon), JDBC MySQL Connector, Kitchen CLI. |
| **Dependency ke** | ← Data Extraction Agent (raw file), → Database/DWH Architect Agent (schema target). |
| **DoD** | Semua KTR berjalan tanpa error di Spoon, semua data termuat ke tabel staging & fact dengan row count match, job KJB siap dijadwalkan dengan Kitchen. |
| **System Prompt** | "Kamu adalah Data Integration Engineer spesialis Pentaho Data Integration untuk EkonomiKita. Tugasmu membuat transformation (.ktr) dan job (.kjb) Kettle yang mengubah raw CSV dari BPS menjadi tabel dimensional dan fact di MySQL. Gunakan step-step standar: CSV Input, Select Values, Row Normaliser, Calculator, Database Lookup, Table Output. Pastikan setiap KTR memiliki error handling dan log. Sertakan dokumentasi step-by-step untuk reproduksi di Spoon." |

---

### Agent 3: Database / DWH Architect Agent

| Aspek | Detail |
|---|---|
| **Mission** | Merancang, membuat, dan mengelola skema Data Warehouse MySQL (star schema) sesuai ERD project plan. |
| **Tanggung Jawab** | 1) Finalisasi ERD & DDL. 2) Membuat migration script SQL. 3) Membuat indeks dan foreign key. 4) Membuat staging tables. 5) Membuat views/summary tables untuk API. 6) Optimasi query. |
| **Input** | ERD dari project plan, mapping kode provinsi/sektor, konfirmasi tipe data. |
| **Output** | File `schema.sql` (CREATE DATABASE + 4 tabel + indeks + FK), migration script, seed data untuk dim_waktu. |
| **Tools** | MySQL 8.x, MySQL Workbench / DBeaver, Git for versioning DDL. |
| **Dependency ke** | → Data Extraction Agent & Data Integration Engineer Agent (schema sebagai target load). |
| **DoD** | Semua tabel tercreate, FK valid, ENUM `jenis_indikator` berfungsi, skema siap dijalankan di MySQL fresh. |
| **System Prompt** | "Kamu adalah Database Architect untuk EkonomiKita. Tugasmu membuat skema MySQL star schema dengan tabel `dim_provinsi`, `dim_sektor`, `dim_waktu`, dan `fact_ekonomi`. Ikuti DDL di project plan persis. Pastikan tipe data, foreign key, dan indeks sesuai. Buat juga seed data untuk `dim_waktu` (2020–2026) dan `dim_sektor` (17 sektor BPS)." |

---

### Agent 4: Backend API Agent

| Aspek | Detail |
|---|---|
| **Mission** | Membangun REST API (FastAPI) yang menjembatani MySQL dengan frontend React, sesuai spesifikasi endpoint di project plan. |
| **Tanggung Jawab** | 1) Setup project FastAPI + SQLAlchemy. 2) Bangun model ORM berdasarkan DDL. 3) Implementasi endpoint `/api/ump`, `/api/pengangguran`, `/api/pdrb-sektor`, `/api/summary`, `/api/provinsi`. 4) Filter & query parameters (tahun, provinsi). 5) Konfigurasi CORS middleware. 6) Dokumentasi Swagger otomatis. |
| **Input** | DDL MySQL (dari Database Architect), contoh response JSON dari project plan. |
| **Output** | Kode backend FastAPI lengkap + endpoint terimplementasi + Swagger di `/docs`. |
| **Tools** | Python, FastAPI, SQLAlchemy, PyMySQL / mysql-connector-python, Uvicorn. |
| **Dependency ke** | ← Database/DWH Architect Agent (schema & koneksi DB). |
| **DoD** | Semua endpoint mengembalikan JSON valid dengan format sesuai project plan, response time <200ms untuk 5000 baris, CORS aktif untuk origin frontend. |
| **System Prompt** | "Kamu adalah Backend API Agent untuk EkonomiKita. Bangun REST API dengan FastAPI yang menyajikan data UMP, TPT, dan PDRB dari MySQL ke React. Ikuti endpoint dan struktur response yang sudah ditentukan di project plan. Gunakan SQLAlchemy untuk ORM dan pastikan semua endpoint mendukung query param filter. Aktifkan CORS untuk development." |

---

### Agent 5: Frontend React Dashboard Agent

| Aspek | Detail |
|---|---|
| **Mission** | Membangun dashboard React interaktif dengan komponen chart (Recharts) yang mengonsumsi data dari backend API. |
| **Tanggung Jawab** | 1) Setup React project + routing (React Router). 2) Bangun halaman Overview, UMP Comparison, Pengangguran Trend, PDRB Sektor. 3) Implementasi chart: Horizontal Bar, Line, Stacked Bar. 4) Bangun filter provinsi & tahun. 5) Integrasi API fetch (Axios/React Query). 6) (Opsional) Peta choropleth dengan react-simple-maps. |
| **Input** | Endpoint backend API, struktur response JSON, contoh komponen dari project plan. |
| **Output** | Folder `frontend/` dengan struktur sesuai project plan, komponen chart reusable. |
| **Tools** | React 18+, Recharts, React Router, Axios/React Query, react-simple-maps. |
| **Dependency ke** | ← Backend API Agent (API yang sudah running). |
| **DoD** | Semua halaman menampilkan data real dari API, chart interaktif dengan tooltip, filter mengubah chart secara reaktif, responsive layout. |
| **System Prompt** | "Kamu adalah Frontend React Agent untuk EkonomiKita. Bangun dashboard React dengan Recharts yang terhubung ke backend API. Ikuti struktur folder dan komponen yang sudah ditentukan di project plan. Pastikan setiap chart bisa difilter berdasarkan tahun dan provinsi. Gunakan React Query untuk data fetching dengan caching." |

---

### Agent 6: QA & Data Quality Agent

| Aspek | Detail |
|---|---|
| **Mission** | Memastikan kualitas data, kebenaran pipeline ETL, dan fungsionalitas end-to-end aplikasi. |
| **Tanggung Jawab** | 1) Validasi data: tidak ada nilai NULL/negatif pada kolom kritis. 2) Verifikasi row count: jumlah baris fact sesuai estimasi ±5000. 3) Test endpoint API (via pytest / Postman). 4) Test frontend rendering (basic smoke test). 5) Validasi integritas referensial FK. 6) Dokumentasi hasil testing. |
| **Input** | Data di MySQL (fact + dim tables), backend API running, frontend running. |
| **Output** | Laporan QA: hasil validasi data, status API tests, daftar issue. |
| **Tools** | Python (pytest, pandas), Postman / HTTPie, MySQL queries. |
| **Dependency ke** | ← Semua agent lain (data, ETL, DB, API, frontend selesai). |
| **DoD** | 100% FK valid, 0 baris NULL pada kolom `nilai` di fact, semua endpoint return HTTP 200, tidak ada error chart di console browser. |
| **System Prompt** | "Kamu adalah QA & Data Quality Agent untuk EkonomiKita. Tugasmu memvalidasi bahwa data di MySQL konsisten (FK valid, tidak ada nilai negatif), endpoint API berfungsi (HTTP 200), dan frontend menampilkan data tanpa error. Buat laporan checklist yang bisa dieksekusi manual oleh developer." |

---

### Agent 7: Orchestrator / Project Manager Agent

| Aspek | Detail |
|---|---|
| **Mission** | Mengoordinasikan eksekusi seluruh project, memastikan dependency antar agent terpenuhi, dan timeline terlaksana. |
| **Tanggung Jawab** | 1) Breakdown task berdasarkan roadmap. 2) Assign task ke agent yang tepat. 3) Track progress tiap agent. 4) Identifikasi blocker dan mitigasi. 5) Verifikasi DoD tiap agent sebelum lanjut. 6) Dokumentasi keputusan desain. |
| **Input** | Project plan, status dari tiap agent, blocker report. |
| **Output** | Task assignment, progress report, decision log. |
| **Tools** | Git + GitHub Projects, Markdown, CLI. |
| **Dependency ke** | ← Semua agent. |
| **DoD** | Semua deliverable selesai sesuai timeline ±30 hari, tidak ada blocker terbuka. |
| **System Prompt** | "Kamu adalah Orchestrator Agent untuk project EkonomiKita. Tugasmu memastikan 6 agent lain bekerja sesuai urutan dependency: Extraction → ETL/Pentaho → Database → Backend → Frontend → QA. Pantau progress harian, identifikasi blocker, dan pastikan Definition of Done terpenuhi sebelum lanjut ke tahap berikutnya." |

---

### Diagram Alur Koordinasi Agent

```mermaid
flowchart TD
    ORCH[Orchestrator / PM Agent]
    
    subgraph DATA["Data Pipeline"]
        EXTRACT[Agent 1: Data Extraction\nstadata → raw CSV]
        INTEG[Agent 2: Data Integration Engineer\nPentaho KTR/KJB]
        DB[Agent 3: Database/DWH Architect\nMySQL Schema]
    end
    
    subgraph APP["Aplikasi"]
        API[Agent 4: Backend API\nFastAPI Endpoints]
        FE[Agent 5: Frontend React\nDashboard & Charts]
    end
    
    subgraph QA["Quality"]
        QAA[Agent 6: QA & Data Quality]
    end

    ORCH --> EXTRACT
    ORCH --> INTEG
    ORCH --> DB
    ORCH --> API
    ORCH --> FE
    ORCH --> QAA
    
    EXTRACT --> INTEG
    DB --> INTEG
    INTEG --> DB
    
    DB --> API
    API --> FE
    
    EXTRACT --> QAA
    INTEG --> QAA
    DB --> QAA
    API --> QAA
    FE --> QAA
    
    INTEG -.->|Alternate ETL path| EXTRACT
```

## REVIEW — Self-Check Agent 1

| Checklist | Status |
|---|---|
| Konsisten dengan ERD, tech stack, arsitektur plan? | ✅ — tools sesuai tabel tech stack (stadata, MySQL, FastAPI, React, Pentaho) |
| Cukup detail untuk eksekusi? | ✅ — setiap agent punya 8 aspek lengkap |
| Kontradiksi antar bagian? | ✅ — tidak ada; Data Integration Engineer Agent menangani Pentaho secara eksplisit |
| Scope realistis untuk individu/portofolio? | ✅ — 7 agent bisa dijalankan oleh 1-2 orang dengan peran berbeda |

✅ **Deliverable 1 (AI Agents) MANTAP**
