# DELIVERABLE 2 — PRODUCT REQUIREMENTS DOCUMENT (PRD)

## 1. Overview & Latar Belakang

**EkonomiKita** adalah proyek Data Warehouse & Business Intelligence yang menyatukan tiga indikator ekonomi makro Indonesia — Tingkat Pengangguran Terbuka (TPT), Upah Minimum Provinsi (UMP), dan Produk Domestik Regional Bruto (PDRB) per sektor — dari sumber resmi Badan Pusat Statistik (BPS) ke dalam satu dashboard React interaktif.

Data BPS bersifat tahunan/semesteran dan tersedia melalui WebAPI resmi (`webapi.bps.go.id`) yang dapat diakses menggunakan library Python `stadata`. Dengan volume data estimasi ~5.000 baris, fokus proyek ini adalah pada **kualitas desain data warehouse, arsitektur API, dan visualisasi dashboard** — bukan skalabilitas data besar.

## 2. Problem Statement

Saat ini, data ekonomi makro Indonesia tersebar di berbagai tabel publikasi BPS dengan format dan granularitas berbeda. Untuk menjawab pertanyaan seperti "Provinsi mana dengan UMP tertinggi?", "Bagaimana tren pengangguran nasional?", atau "Sektor apa yang dominan di Jawa Barat?", pengguna harus mengakses beberapa publikasi terpisah dan melakukan agregasi manual. Belum ada dashboard terpadu berbasis React yang menggabungkan TPT, UMP, dan PDRB dalam satu tampilan dengan kemampuan filter lintas tahun dan provinsi.

Selain itu, pipeline ETL konvensional (Python scripting) tidak memiliki visualisasi alur data yang mudah diaudit — Pentaho Data Integration menawarkan alternatif berbasis GUI yang lebih transparan.

## 3. Goals & Success Metrics

| Goal | Success Metric |
|---|---|
| **Pipeline ETL berjalan end-to-end** | Semua data 2020–2026 termuat ke MySQL dengan 0% data loss (row count match antara raw source dan fact table) |
| **Job Pentaho KJB siap produksi** | KJB berjalan tanpa error di Spoon maupun Kitchen CLI |
| **API cepat dan konsisten** | Response time <200ms untuk semua endpoint dengan 5.000 baris data |
| **Dashboard interaktif** | 4 halaman utama (Overview, UMP, Pengangguran, PDRB) menampilkan data real dari API |
| **Data quality tinggi** | 0 foreign key violation, 0 NULL nilai pada kolom `nilai` faktual |
| **Dokumentasi lengkap** | DDL, endpoint API, dan step Pentaho terdokumentasi |

## 4. Scope

### In Scope

| Modul | Detail |
|---|---|
| Data Extraction | Pull data TPT/UMP/PDRB dari WebAPI BPS via `stadata`, simpan raw CSV |
| ETL — Python | Transform: standardisasi provinsi, mapping sektor, reshape long format, hitung pertumbuhan, load ke MySQL |
| ETL — Pentaho DI | Transformasi paralel menggunakan KTR/KJB sebagai simulasi/alternatif pipeline |
| Database | MySQL star schema: `dim_provinsi`, `dim_sektor`, `dim_waktu`, `fact_ekonomi` |
| Backend API | FastAPI dengan 5 endpoint (`/ump`, `/pengangguran`, `/pdrb-sektor`, `/summary`, `/provinsi`) |
| Frontend React | 4 halaman dashboard + filter interaktif + (opsional) peta choropleth |
| QA | Validasi data, test API, smoke test frontend |

### Out of Scope

- Deployment ke production (Vercel/Railway) — cukup dokumentasi
- Autentikasi pengguna & multi-user — single dashboard
- Data real-time / streaming — data BPS bersifat tahunan
- ETL incremental / CDC — full reload per periode karena volume kecil
- BI tools lain (Metabase, Superset, Tableau) — React murni
- Migrasi dari Pentaho ke Apache Airflow — Pentaho digunakan sebagai opsi utama simulasi

**Posisi Pentaho**: Pentaho Data Integration digunakan sebagai **simulasi/alternatif orkestrasi ETL** berdampingan dengan pipeline Python. Developer dapat memilih salah satu atau kombinasi: Python untuk extraction (karena `stadata` hanya tersedia di Python), Pentaho untuk transform dan load (karena GUI Kettle memudahkan audit mapping). Kedua pipeline harus menghasilkan output yang identik di MySQL.

## 5. User Personas & Use Cases

| Persona | Kebutuhan | Use Case |
|---|---|---|
| **Ekonom/analis daerah** | Membandingkan UMP antar provinsi untuk riset kebijakan | Filter tahun → lihat ranking UMP di bar chart → ekspor insight |
| **Mahasiswa ekonomi** | Melihat tren pengangguran nasional untuk skripsi/tugas | Pilih rentang tahun 2020–2026 → lihat line chart tren TPT |
| **Pengamat kebijakan publik** | Menganalisis sektor dominan per provinsi | Pilih provinsi → lihat stacked bar kontribusi sektor ke PDRB |
| **Rekruter / job seeker** | Menilai potensi ekonomi daerah sebelum pindah | Buka landing → lihat ringkasan KPI (UMP tertinggi, pengangguran terendah) |
| **Developer portofolio** | Memahami arsitektur DWH + full-stack React | Baca dokumentasi → lihat ERD → test API di Swagger → lihat dashboard |

## 6. Functional Requirements

### FR-01 — Data Extraction (stadata)

| ID | User Story |
|---|---|
| FR-01.1 | Sebagai Data Extraction Agent, saya ingin menarik data TPT per provinsi per tahun dari WebAPI BPS sehingga tersedia raw file untuk ditransform. |
| FR-01.2 | Sebagai Data Extraction Agent, saya ingin menarik data UMP per provinsi per tahun dari WebAPI BPS sehingga tersedia raw file. |
| FR-01.3 | Sebagai Data Extraction Agent, saya ingin menarik data PDRB per sektor per provinsi per tahun dari WebAPI BPS sehingga tersedia raw file. |
| FR-01.4 | Sebagai Data Extraction Agent, saya ingin menyimpan hasil pull sebagai CSV dengan timestamp sehingga tersedia audit trail. |

### FR-02 — ETL / Pentaho Integration

| ID | User Story |
|---|---|
| FR-02.1 | Sebagai Data Integration Engineer, saya ingin membuat transformation (.ktr) untuk tiap indikator yang membaca raw CSV, melakukan standardisasi kode provinsi, dan menghasilkan output terstruktur. |
| FR-02.2 | Sebagai Data Integration Engineer, saya ingin membuat transformation yang mereshape data dari format lebar ke format panjang (jenis_indikator + nilai) sehingga sesuai skema `fact_ekonomi`. |
| FR-02.3 | Sebagai Data Integration Engineer, saya ingin membuat transformation yang menghitung `pertumbuhan_persen` menggunakan Calculator step sehingga siap untuk chart tren. |
| FR-02.4 | Sebagai Data Integration Engineer, saya ingin membuat job (.kjb) yang mengorkestrasi seluruh transformation, validasi, dan load final. |
| FR-02.5 | Sebagai Data Integration Engineer, saya ingin mengkonfigurasi koneksi JDBC MySQL di Kettle sehingga data bisa dimuat ke `ekonomi_dwh`. |

### FR-03 — Database

| ID | User Story |
|---|---|
| FR-03.1 | Sebagai Database Architect, saya ingin membuat database `ekonomi_dwh` dengan 4 tabel sesuai DDL sehingga skema siap dipakai. |
| FR-03.2 | Sebagai Database Architect, saya ingin membuat seed data `dim_waktu` (2020–2026) dan `dim_sektor` (17 sektor BPS) sehingga referensi tersedia. |
| FR-03.3 | Sebagai Database Architect, saya ingin membuat indeks pada kolom FK dan `jenis_indikator` sehingga query API cepat. |

### FR-04 — Backend API

| ID | User Story |
|---|---|
| FR-04.1 | Sebagai Backend Developer, saya ingin endpoint `GET /api/ump` mengembalikan data UMP per provinsi per tahun dengan filter tahun dan provinsi. |
| FR-04.2 | Sebagai Backend Developer, saya ingin endpoint `GET /api/pengangguran` mengembalikan tren TPT nasional/provinsi dengan filter rentang tahun. |
| FR-04.3 | Sebagai Backend Developer, saya ingin endpoint `GET /api/pdrb-sektor` mengembalikan kontribusi sektor ke PDRB per provinsi. |
| FR-04.4 | Sebagai Backend Developer, saya ingin endpoint `GET /api/summary` mengembalikan ringkasan KPI untuk landing dashboard. |
| FR-04.5 | Sebagai Backend Developer, saya ingin endpoint `GET /api/provinsi` mengembalikan daftar provinsi untuk filter dropdown. |
| FR-04.6 | Sebagai Backend Developer, saya ingin CORS middleware aktif sehingga frontend React bisa mengakses API. |

### FR-05 — Frontend React

| ID | User Story |
|---|---|
| FR-05.1 | Sebagai Pengguna, saya ingin melihat halaman Overview yang menampilkan KPI ringkas (UMP tertinggi, TPT terbaru, sektor dominan). |
| FR-05.2 | Sebagai Pengguna, saya ingin melihat halaman Perbandingan UMP dengan Horizontal Bar Chart yang bisa difilter per tahun. |
| FR-05.3 | Sebagai Pengguna, saya ingin melihat halaman Tren Pengangguran dengan Line Chart multi-provinsi yang bisa di-toggle. |
| FR-05.4 | Sebagai Pengguna, saya ingin melihat halaman Kontribusi Sektor PDRB dengan Stacked Bar Chart per provinsi. |
| FR-05.5 | Sebagai Pengguna, saya ingin filter provinsi dan tahun yang mengubah chart secara reaktif. |

## 7. Non-Functional Requirements

| Kategori | Requirement | Target |
|---|---|---|
| **Performa API** | Response time untuk seluruh endpoint | <200ms (rata-rata) |
| **Performa Frontend** | First Contentful Paint (FCP) | <3 detik |
| **Skalabilitas** | Kemampuan menambah tahun data baru | Tanpa perubahan kode (cukup seed dim_waktu + data baru) |
| **Keandalan Pentaho** | Job KJB berjalan tanpa error | 100% success rate di lingkungan target |
| **Keamanan DB** | Koneksi JDBC MySQL di Kettle | Credential via parameter/variable, tidak hardcode di file .ktr |
| **Portabilitas** | File .ktr/.kjb bisa dibuka di Spoon versi 9.x | Tanpa error kompatibilitas |
| **Dokumentasi** | Swagger API docs | Tersedia di `/docs` |

## 8. Data Requirements

Mengacu sepenuhnya pada ERD dan DDL di project plan (Bagian 5 & 6):

| Tabel | Estimasi Baris | Sumber |
|---|---|---|
| `dim_provinsi` | 38 | Kode BPS + nama provinsi |
| `dim_sektor` | 17 | Kategori lapangan usaha BPS |
| `dim_waktu` | 14 | 2020–2026 (2 semester/tahun) |
| `fact_ekonomi` | ~5.000 | Hasil ETL dari TPT + UMP + PDRB |

Detail kolom, tipe data, foreign key, dan constraint mengacu persis ke DDL di Section 6 project plan.

## 9. Milestones & Timeline

Mengacu roadmap Gantt chart di Section 10 project plan:

| Milestone | Target Hari | Deliverable |
|---|---|---|
| M1 — Setup & Desain | H+5 | API key BPS, ERD final, DDL siap |
| M2 — ETL Selesai | H+14 | Data termuat di MySQL (via Python dan/atau Pentaho) |
| M3 — API Selesai | H+22 | 5 endpoint berfungsi, Swagger aktif |
| M4 — Frontend Selesai | H+30 | 4 halaman dashboard + filter interaktif |
| M5 — Testing & Dokumentasi | H+33 | QA lulus, dokumentasi lengkap |

## 10. Risks & Assumptions

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Data UMP tidak lengkap di WebAPI BPS | Gap data untuk beberapa tahun/provinsi | Gunakan sumber alternatif (Kemnaker) atau fallback manual |
| **Learning curve Pentaho (Java/Kettle)** | Keterlambatan desain KTR/KJB | Mulai dengan transformation sederhana (UMP), gunakan template XML yang disediakan |
| **Environment setup Pentaho** | Java versi tidak kompatibel | Gunakan Pentaho 9.x dengan Java 11/17 yang sudah teruji |
| **CORS issue** | Frontend tidak bisa fetch API | Aktifkan CORS middleware sejak awal |
| **Peta choropleth kompleks** | Over-scope untuk portofolio | Tandai sebagai opsional, prioritaskan 4 halaman utama |
| **Versioning file .ktr/.kjb** | XML binary sulit di-diff | Simpan di Git, beri komentar untuk tiap perubahan |

**Asumsi**:
1. Tabel BPS untuk TPT, UMP, dan PDRB tersedia di WebAPI BPS (domain `webapi.bps.go.id`).
2. Data dimulai dari tahun 2020 hingga tahun terbaru (2026).
3. Developer memiliki akses ke lingkungan Windows/Linux dengan Java Runtime untuk Pentaho.
4. Jumlah provinsi menggunakan 38 provinsi (standar BPS terkini).

## 11. Acceptance Criteria

| Kriteria | Detail |
|---|---|
| **AC-01** | Database `ekonomi_dwh` tercreate dengan 4 tabel + FK + indeks |
| **AC-02** | Pipeline ETL (Python atau Pentaho) berhasil memuat data ke fact_ekonomi minimal 4.500 baris |
| **AC-03** | Semua endpoint API mengembalikan HTTP 200 dengan format JSON sesuai contoh |
| **AC-04** | Frontend menampilkan 4 halaman tanpa error, chart muncul dengan data |
| **AC-05** | Filter provinsi dan tahun berfungsi dan mengupdate chart |
| **AC-06** | File KTR/KJB Pentaho dapat dibuka di Spoon tanpa error |
| **AC-07** | Dokumentasi Swagger aktif di `/docs` |
| **AC-08** | Tidak ada FK violation di MySQL setelah load |

## REVIEW — Self-Check PRD

| Checklist | Status |
|---|---|
| Konsisten dengan ERD, tech stack, arsitektur plan? | ✅ |
| Cukup detail untuk eksekusi? | ✅ — FR dan NFR spesifik |
| Kontradiksi antar bagian? | ✅ — tidak ada; posisi Pentaho dijelaskan eksplisit di Scope |
| Scope realistis untuk individu/portofolio? | ✅ |

✅ **Deliverable 2 (PRD) MANTAP**
