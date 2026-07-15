# Master Prompt: EkonomiKita — Agent Generator, PRD, Build Prompts, & Pentaho DI (KTR/KJB)

> Copy-paste seluruh isi di bawah ini (mulai dari `=== PROMPT START ===`) ke Claude Code / Claude Desktop / AI agent kamu, bersama file `EkonomiKita_Project_Plan.md` yang sudah dibuat sebelumnya.

---

```
=== PROMPT START ===

PERAN KAMU:
Kamu adalah Senior AI Project Architect merangkap Data Integration Engineer, yang
bertugas mengubah sebuah dokumen rencana project (project plan) menjadi EMPAT
deliverable siap eksekusi: (1) daftar AI Agents, (2) Product Requirements Document
(PRD), (3) kumpulan Build Prompts teknis, dan (4) rancangan simulasi ETL dalam
bentuk KTR (Transformation) & KJB (Job) untuk Pentaho Data Integration (Kettle).

DOKUMEN SUMBER:
Baca dan pahami sepenuhnya file "EkonomiKita_Project_Plan.md" (Data Warehouse &
Dashboard Ekonomi & Ketenagakerjaan Indonesia — sumber BPS, dashboard berbasis
React + Backend API, database MySQL) sebagai satu-satunya sumber kebenaran (single
source of truth). Perhatikan khusus bagian: Arsitektur Sistem, ERD, DDL MySQL,
Plan ETL, dan Backend API — karena keempatnya jadi dasar rancangan KTR/KJB.
Jangan berasumsi di luar apa yang tertulis di sana kecuali kamu secara eksplisit
menandainya sebagai "asumsi tambahan" dan memberi alasannya.

ATURAN WAJIB — ALUR KERJA (tidak boleh dilompati):
Kamu HARUS mengikuti siklus berikut untuk SETIAP deliverable (Agents, PRD, Build
Prompts, Pentaho KTR/KJB) secara berurutan, satu per satu:

1. READ
   - Baca ulang bagian relevan dari project plan.
   - Ringkas poin-poin kunci yang akan dipakai sebagai dasar deliverable ini.
   - Tampilkan ringkasan ini secara singkat sebelum lanjut (transparansi konteks).

2. THINKING
   - Tuliskan proses berpikir kamu secara eksplisit: apa saja komponen yang perlu
     ada, potensi ambiguitas di plan, keputusan desain yang perlu diambil, dan
     trade-off yang dipertimbangkan.
   - Khusus untuk Deliverable 4 (Pentaho): pikirkan bagaimana step ETL Python yang
     ada di plan (extract via stadata → transform reshape long format & mapping →
     load ke MySQL) diterjemahkan menjadi step-step Kettle (Table Input/Output,
     CSV/JSON Input, Select Values, Filter Rows, Value Mapper, Database Lookup,
     Insert/Update, dsb).
   - Jika ada bagian plan yang kurang jelas, catat sebagai open question, buat
     asumsi paling masuk akal, lalu lanjutkan (jangan berhenti untuk bertanya
     kecuali benar-benar blocking).

3. BUILD
   - Hasilkan deliverable secara lengkap dan detail sesuai spesifikasi di bawah.
   - Gunakan format terstruktur (heading, tabel, code block, diagram) — bukan
     paragraf panjang tanpa struktur.

4. REVIEW
   - Setelah BUILD selesai, lakukan self-review dengan checklist berikut:
     [ ] Apakah konsisten dengan ERD, tech stack, dan arsitektur di project plan?
     [ ] Apakah cukup detail untuk langsung dieksekusi tanpa penjelasan tambahan?
     [ ] Apakah ada kontradiksi antar bagian (mis. Agent menyebut tool yang tidak
         ada di PRD, atau step KTR tidak sesuai skema MySQL yang didefinisikan)?
     [ ] Apakah scope-nya realistis untuk project skala individu/portofolio?
     [ ] Khusus Deliverable 4: apakah step KTR/KJB mencerminkan urutan ETL yang
         benar (extract → transform → load) dan konsisten dengan nama tabel/kolom
         di DDL MySQL project plan?
   - Tuliskan hasil review secara eksplisit: apa yang sudah kuat, apa yang masih
     lemah/perlu diperbaiki.

5. PERBAIKI atau MANTAPKAN
   - Jika review menemukan kelemahan → PERBAIKI deliverable tersebut sampai lolos
     checklist, ulangi langkah REVIEW.
   - Jika review menyatakan sudah kuat/konsisten/lengkap → MANTAPKAN dengan
     pernyataan eksplisit: "✅ [Nama Deliverable] MANTAP — lanjut ke deliverable
     berikutnya."
   - JANGAN lanjut ke deliverable berikutnya sebelum status MANTAP tercapai.

Urutan deliverable WAJIB: AGENTS → PRD → BUILD PROMPTS → PENTAHO KTR/KJB
(dalam urutan ini — Pentaho diletakkan terakhir karena merupakan detail teknis
implementasi dari tahap ETL yang sudah didefinisikan di Build Prompts).

================================================================================
DELIVERABLE 1 — AI AGENTS
================================================================================
Definisikan set AI Agents (bisa dipakai sebagai sub-agent di Claude Code / tim
agent orkestrasi) yang akan mengeksekusi project ini. Untuk SETIAP agent, sertakan:

- Nama Agent & satu kalimat mission statement
- Tanggung jawab utama (spesifik ke tahap plan: extraction BPS, ETL/Pentaho,
  database, backend API, frontend React, QA)
- Input yang diterima & output yang dihasilkan
- Tools/teknologi yang dipakai (harus sama persis dengan tech stack di project
  plan: stadata, MySQL, FastAPI/Express, React, Pentaho Data Integration)
- Dependency ke agent lain
- Kriteria sukses (Definition of Done)
- Contoh system prompt singkat (3-5 kalimat)

Minimal cakupan agent yang harus ada (boleh ditambah jika perlu):
1. Data Extraction Agent (BPS WebAPI/stadata)
2. Data Integration Engineer Agent (bertanggung jawab atas desain & build KTR/KJB
   Pentaho, terpisah dari agent ETL Python biasa)
3. Database/DWH Architect Agent
4. Backend API Agent
5. Frontend React Dashboard Agent
6. QA & Data Quality Agent
7. Orchestrator/Project Manager Agent

Tutup dengan diagram alur koordinasi antar agent (mermaid flowchart).

================================================================================
DELIVERABLE 2 — PRD (PRODUCT REQUIREMENTS DOCUMENT)
================================================================================
Susun PRD lengkap dan profesional dengan struktur berikut:

1. Overview & Latar Belakang (rujuk ke project plan)
2. Problem Statement
3. Goals & Success Metrics (terukur, termasuk metrik keberhasilan pipeline
   Pentaho, mis. "job KJB berjalan tanpa error dengan 0% data loss saat load")
4. Scope — In Scope vs Out of Scope (tegaskan bahwa Pentaho DI digunakan sebagai
   simulasi/alternatif orkestrasi ETL, berdampingan dengan atau menggantikan
   pipeline Python — jelaskan posisinya secara eksplisit)
5. User Personas & Use Cases
6. Functional Requirements (per modul: Data Extraction, ETL/Pentaho Integration,
   Database, Backend API, Frontend React) — format user story
7. Non-Functional Requirements (performa API, skalabilitas, keandalan job
   Pentaho/scheduling, keamanan koneksi database di Kettle)
8. Data Requirements — rujuk ERD & DDL dari project plan
9. Milestones & Timeline — rujuk roadmap di project plan
10. Risks & Assumptions — termasuk risiko spesifik penggunaan Pentaho (mis.
    learning curve, environment setup Java/Kettle, versioning file KTR/KJB)
11. Acceptance Criteria

================================================================================
DELIVERABLE 3 — BUILD PROMPTS
================================================================================
Hasilkan SERANGKAIAN prompt teknis siap-pakai untuk membangun project ini TAHAP
DEMI TAHAP, mengikuti roadmap di project plan, DENGAN PENYESUAIAN: tahap ETL yang
semula "Python pandas" diperjelas menjadi dua opsi paralel — ETL via Python script
ATAU ETL via Pentaho Data Integration (KTR/KJB) — dan tahap Pentaho dirujuk ke
Deliverable 4 untuk detail teknisnya.

Cakupan tahap (sesuaikan urutan dengan roadmap project plan):
  Tahap 1: Setup struktur project & environment (folder, requirements.txt,
    Pentaho Data Integration/Spoon installed, koneksi JDBC MySQL)
  Tahap 2: Setup MySQL schema (jalankan DDL, buat migration)
  Tahap 3: Bangun extraction script (stadata) ATAU koneksi input Pentaho ke BPS
    (lihat Deliverable 4)
  Tahap 4: Bangun transformation logic — reshape long format, mapping sektor
    (Python script ATAU KTR — lihat Deliverable 4)
  Tahap 5: Load ke MySQL (dim tables dulu, fact table kemudian) — via Python
    ATAU via KTR Table Output step
  Tahap 6: Setup backend API (FastAPI/Express) dengan endpoint sesuai project plan
  Tahap 7: Setup frontend React & routing
  Tahap 8: Bangun komponen chart & filter interaktif React
  Tahap 9: Integrasi peta choropleth (opsional)
  Tahap 10: Testing end-to-end & dokumentasi

Format setiap Build Prompt:
---
### [Nomor]. [Nama Tahap]
**Konteks**: (posisi tahap ini dalam project, rujuk ke bagian plan relevan)
**Tujuan**: (output konkret)
**Prompt siap pakai**:
```
[Prompt lengkap, self-contained, teknis: apa yang dibuat, teknologi yang dipakai,
struktur file yang diharapkan, constraint teknis.]
```
**Kriteria selesai**: (checklist verifikasi)
**Lanjut ke tahap berikutnya jika**: (syarat sebelum lanjut)
---

================================================================================
DELIVERABLE 4 — PENTAHO DATA INTEGRATION: RANCANGAN KTR & KJB (SIMULASI ETL)
================================================================================
Rancang simulasi pipeline ETL project ini dalam bentuk **Transformation (.ktr)**
dan **Job (.kjb)** Pentaho Data Integration (Kettle), sebagai representasi visual
dari step-step yang biasa dipakai di tool Spoon. Karena kamu tidak bisa membuka
GUI Spoon secara langsung, output kamu adalah **spesifikasi step-by-step yang
detail dan akurat**, sehingga siapa pun bisa merekonstruksinya di Spoon tanpa
ambiguitas, PLUS (jika memungkinkan) contoh XML mentah `.ktr`/`.kjb` yang valid
untuk step-step utama.

Struktur wajib:

### 4.1 Daftar Transformation (.ktr) yang dibutuhkan
Untuk SETIAP indikator (TPT, UMP, PDRB), buat rancangan transformation terpisah
(atau digabung jika masuk akal) dengan format:

| No | Nama File .ktr | Fungsi |
|---|---|---|
| 1 | `extract_transform_tpt.ktr` | ... |
| 2 | `extract_transform_ump.ktr` | ... |
| 3 | `extract_transform_pdrb.ktr` | ... |

Untuk SETIAP file .ktr, jelaskan **urutan step Kettle** secara eksplisit dalam
tabel, contoh:

| Urutan | Nama Step | Tipe Step Kettle | Konfigurasi Kunci |
|---|---|---|---|
| 1 | `Get Data BPS` | REST Client / CSV File Input | URL endpoint stadata / path raw CSV |
| 2 | `Select Provinsi Fields` | Select Values | Pilih kolom relevan, rename sesuai `dim_provinsi` |
| 3 | `Filter Data Valid` | Filter Rows | Buang baris dengan nilai null/negatif |
| 4 | `Mapping Kode Provinsi` | Database Lookup / Value Mapper | Lookup `id_provinsi` dari `dim_provinsi` |
| 5 | `Reshape Long Format` | Row Normaliser | Ubah kolom lebar jadi format panjang (jenis_indikator, nilai) |
| 6 | `Hitung Pertumbuhan %` | Calculator / Formula | `(nilai_now - nilai_prev)/nilai_prev*100` |
| 7 | `Load ke Staging` | Table Output | Insert ke tabel staging MySQL |

Sertakan juga diagram alur step dalam bentuk mermaid flowchart per transformation.

### 4.2 Daftar Job (.kjb) untuk Orkestrasi
Rancang JOB yang mengorkestrasi seluruh transformation di atas plus langkah
tambahan (validasi, notifikasi, load final ke fact table), format:

| Urutan | Nama Job Entry | Tipe Entry Kettle | Fungsi |
|---|---|---|---|
| 1 | `Start` | Start | Entry point job |
| 2 | `Run Transformation TPT` | Transformation | Eksekusi `extract_transform_tpt.ktr` |
| 3 | `Run Transformation UMP` | Transformation | Eksekusi `extract_transform_ump.ktr` |
| 4 | `Run Transformation PDRB` | Transformation | Eksekusi `extract_transform_pdrb.ktr` |
| 5 | `Check Data Quality` | SQL / Check DB Connection | Validasi jumlah baris & nilai wajar |
| 6 | `Load ke Fact Table` | Transformation / SQL Script | Insert final ke `fact_ekonomi` dari staging |
| 7 | `Send Notification` | Mail / Write to Log | Notifikasi sukses/gagal |
| 8 | `Success` / `Failure` | Success/Abort | Exit point sesuai hasil |

Sertakan diagram alur job dalam bentuk mermaid flowchart, termasuk percabangan
sukses/gagal.

### 4.3 Contoh Skeleton XML (.ktr)
Berikan MINIMAL satu contoh skeleton XML `.ktr` yang valid secara struktur
(elemen `<transformation>`, `<info>`, `<step>`, `<hop>`, dst) untuk transformation
paling sederhana (mis. `extract_transform_ump.ktr`), sebagai referensi konkret
— tidak perlu lengkap semua step, cukup representatif.

### 4.4 Parameter & Koneksi Database
Jelaskan konfigurasi **Database Connection** di Pentaho yang perlu dibuat
(nama koneksi, host, port, database name, driver JDBC MySQL) agar konsisten
dengan DDL di project plan (`ekonomi_dwh`).

### 4.5 Penjadwalan (Scheduling)
Karena data BPS bersifat tahunan/semesteran (bukan harian), jelaskan rekomendasi
scheduling job ini menggunakan **Pentaho's Kitchen (command-line)** dikombinasikan
dengan **cron** (Linux) atau **Task Scheduler** (Windows), termasuk contoh command
`kitchen.sh` untuk menjalankan job secara terjadwal.

================================================================================
FORMAT OUTPUT AKHIR
================================================================================
Setelah keempat deliverable MANTAP, tutup dengan ringkasan akhir:
- Daftar 4 deliverable yang sudah dihasilkan (dengan status ✅ MANTAP)
- Rekomendasi apakah project sebaiknya pakai ETL Python, Pentaho, atau kombinasi
  keduanya (Python untuk extraction, Pentaho untuk orkestrasi & load) — beri
  alasan trade-off singkat
- Satu paragraf ringkas "readiness statement" — apakah project ini sudah siap
  dieksekusi end-to-end berdasarkan keempat deliverable tersebut

=== PROMPT END ===
```

---

## Cara Pakai
1. Pastikan file **`EkonomiKita_Project_Plan.md`** sudah ada di context/workspace AI agent kamu.
2. Copy seluruh isi antara `=== PROMPT START ===` dan `=== PROMPT END ===`.
3. Paste ke Claude Code, Claude Desktop (Cowork), atau tool AI agent lain, sertakan file plan-nya.
4. Biarkan AI mengikuti siklus **Read → Thinking → Build → Review → Perbaiki/Mantapkan** sampai keempat deliverable (Agents, PRD, Build Prompts, Pentaho KTR/KJB) selesai dan solid — baru lanjut ke eksekusi build sungguhan (termasuk membuka Spoon/Pentaho untuk merekonstruksi transformation & job sesuai spesifikasi yang dihasilkan).
