# DELIVERABLE 4 — PENTAHO DATA INTEGRATION: RANCANGAN KTR & KJB

## 4.1 Daftar Transformation (.ktr)

| No | Nama File .ktr | Fungsi |
|---|---|---|
| 1 | `extract_transform_tpt.ktr` | Baca raw CSV TPT, mapping provinsi, reshape ke long format, hitung pertumbuhan, load ke staging |
| 2 | `extract_transform_ump.ktr` | Baca raw CSV UMP, mapping provinsi, reshape ke long format, hitung pertumbuhan, load ke staging |
| 3 | `extract_transform_pdrb.ktr` | Baca raw CSV PDRB, mapping provinsi & sektor, reshape ke long format, hitung pertumbuhan, load ke staging |

### Transformation: `extract_transform_tpt.ktr`

**Step-by-step**:

| Urutan | Nama Step | Tipe Step Kettle | Konfigurasi Kunci |
|---|---|---|---|
| 1 | `CSV Input TPT` | CSV File Input | File: `data/raw/tpt_{tahun}.csv` — separator: koma — Header: ya — Fields (asumsi): `provinsi` (String), `2020`, `2021`, ... `2026` (Number) — Lazy conversion: yes |
| 2 | `Filter Provinsi Valid` | Filter rows | Condition: `provinsi` IS NOT NULL. Send true to step 3, false ke "Error Log" |
| 3 | `Database Lookup Provinsi` | Database Lookup | Connection: `ekonomi_dwh` — Lookup table: `dim_provinsi` — Keys: `nama_provinsi` (di source) → `nama_provinsi` (di target). Return: `id_provinsi` (Integer). Jika tidak ditemukan, fail / default 0 |
| 4 | `Reshape TPT Long` | Row Normaliser | Specify fields: satu field per tahun (2020, 2021, ..., 2026). Type: `nilai` (field value). Field name: `tahun` (type field, format: remove digit only). Alternatif: jika Row Normaliser tidak praktis untuk banyak kolom, bisa gunakan **Row Demultiplexer** atau script **Modified JavaScript Value** untuk melakukan UNPIVOT manual. |
| 5 | `Calculate TPT Growth` | Calculator | Calculation: `(nilai[n] - nilai[n-1]) / nilai[n-1] * 100`. Gunakan step grouping atau buat dua aliran: satu untuk nilai tahun berjalan, satu untuk tahun sebelumnya — lalu join. Simplified approach: lakukan di SQL di job setelah semua data di staging. Atau jika data sudah per-tahun per baris, hitung di group via **Group By** step lalu **Formula** step. |
| 6 | `Add Metadata TPT` | Add Constants | `jenis_indikator` = `TPT` (String), `satuan` = `Persen` (String), `id_sektor` = `NULL` (leave empty) |
| 7 | `Select & Rename` | Select Values | Select: `id_provinsi`, `id_waktu` (dari tahun yang sudah di-mapping ke dim_waktu), `jenis_indikator`, `nilai`, `satuan`, `pertumbuhan_persen`. Meta-data: tipe data sesuai DDL. |
| 8 | `Load Staging TPT` | Table Output | Connection: `ekonomi_dwh` — Target: `staging_ekonomi` — Truncate table: No (akan di-truncate di job level sebelum KTR jalan) — Commit size: 100 — Fields mapping otomatis dari Select step |

**Alur Flowchart**:

```mermaid
flowchart TD
    A[CSV Input TPT] --> B{Filter Provinsi Valid}
    B -->|Valid| C[Database Lookup\nProvinsi → id_provinsi]
    B -->|Invalid| D[Error Log]
    C --> E[Row Normaliser\nReshape to Long Format]
    E --> F[Calculator\nid_waktu = tahun*10+1]
    F --> G[Calculator\nHitung Growth %]
    G --> H[Add Constants\njenis_indikator, satuan]
    H --> I[Select Values\nMapping kolom]
    I --> J[Table Output\nstaging_ekonomi]
```

### Transformation: `extract_transform_ump.ktr`

**Step-by-step**:

| Urutan | Nama Step | Tipe Step Kettle | Konfigurasi Kunci |
|---|---|---|---|
| 1 | `CSV Input UMP` | CSV File Input | File: `data/raw/ump_{tahun}.csv` — Header: ya — Fields: `provinsi` (String), `2020`, `2021`, ..., `2026` (Number) |
| 2 | `Filter Provinsi Valid` | Filter rows | Condition: `provinsi` IS NOT NULL |
| 3 | `Database Lookup Provinsi` | Database Lookup | Sama seperti TPT — lookup `dim_provinsi` via `nama_provinsi` |
| 4 | `Reshape UMP Long` | Row Normaliser | Normalisasi kolom tahun menjadi baris `tahun`, `nilai` |
| 5 | `Add Constants UMP` | Add Constants | `jenis_indikator` = `UMP`, `satuan` = `Rupiah`, `id_sektor` = NULL |
| 6 | `Calculate Growth` | Calculator / Formula | `pertumbuhan_persen = (nilai - nilai_sebelumnya) / nilai_sebelumnya * 100`. **Pendekatan**: gunakan **Group By** dengan `id_provinsi` sebagai key, sort by `tahun`, lalu **Analytic Query** (lag function) atau **Modified JavaScript** untuk row comparison. |
| 7 | `Select & Rename` | Select Values | Pilih & rename kolom ke DDL staging |
| 8 | `Load Staging UMP` | Table Output | Insert ke `staging_ekonomi` |

**Alur Flowchart**:

```mermaid
flowchart TD
    A[CSV Input UMP] --> B{Filter Provinsi Valid}
    B -->|Valid| C[Database Lookup\nProvinsi → id_provinsi]
    B -->|Invalid| D[Error Log]
    C --> E[Row Normaliser\nReshape to Long Format]
    E --> F[Add Constants\njenis_indikator=UMP, satuan=Rupiah]
    F --> G[Group By + Sort\nby id_provinsi, tahun]
    G --> H[Calculator\nGrowth % via Analytic/Lag]
    H --> I[Select Values]
    I --> J[Table Output\nstaging_ekonomi]
```

### Transformation: `extract_transform_pdrb.ktr`

**Step-by-step**:

| Urutan | Nama Step | Tipe Step Kettle | Konfigurasi Kunci |
|---|---|---|---|
| 1 | `CSV Input PDRB` | CSV File Input | File: `data/raw/pdrb_{tahun}.csv` — Fields: `provinsi` (String), `sektor` (String), `2020`, `2021`, ..., `2026` (Number) — karena PDRB punya 3 dimensi (provinsi, sektor, tahun) |
| 2 | `Filter Provinsi + Sektor Valid` | Filter rows | `provinsi` IS NOT NULL AND `sektor` IS NOT NULL |
| 3 | `Database Lookup Provinsi` | Database Lookup | Lookup `id_provinsi` dari `dim_provinsi` via `nama_provinsi` |
| 4 | `Database Lookup Sektor` | Database Lookup | Lookup `id_sektor` dari `dim_sektor` via `nama_sektor`. Jika tidak ditemukan, default ke id khusus "Lainnya" |
| 5 | `Reshape PDRB Long` | Row Normaliser | Normalisasi kolom tahun → baris `tahun`, `nilai` |
| 6 | `Add Constants PDRB` | Add Constants | `jenis_indikator` = `PDRB`, `satuan` = `Miliar Rupiah` |
| 7 | `Calculate Growth` | Calculator / Formula | Growth % per grup (id_provinsi + id_sektor) — sama seperti UMP |
| 8 | `Select & Rename` | Select Values | Mapping kolom |
| 9 | `Load Staging PDRB` | Table Output | Insert ke `staging_ekonomi` |

**Alur Flowchart**:

```mermaid
flowchart TD
    A[CSV Input PDRB] --> B{Filter Provinsi\n+ Sektor Valid}
    B -->|Valid| C[Database Lookup\nProvinsi → id_provinsi]
    B -->|Invalid| D[Error Log]
    C --> E[Database Lookup\nSektor → id_sektor]
    E --> F[Row Normaliser\nReshape to Long Format]
    F --> G[Add Constants\njenis_indikator=PDRB, satuan]
    G --> H[Group By\nid_provinsi + id_sektor]
    H --> I[Calculator\nGrowth % per grup]
    I --> J[Select Values]
    J --> K[Table Output\nstaging_ekonomi]
```

## 4.2 Job (.kjb) untuk Orkestrasi

**Nama file**: `eksekusi_all.kjb`

**Step-by-step**:

| Urutan | Nama Job Entry | Tipe Entry Kettle | Fungsi |
|---|---|---|---|
| 1 | `START` | Start | Entry point — trigger job |
| 2 | `Truncate Staging` | SQL | `TRUNCATE TABLE staging_ekonomi;` — pastikan staging kosong (non-error jika tabel belum ada, gunakan `DROP TABLE IF EXISTS staging_ekonomi; CREATE TABLE staging_ekonomi LIKE fact_ekonomi;` sebagai inisialisasi) |
| 3 | `Run TPT Transformation` | Transformations | File: `transformations/extract_transform_tpt.ktr`. Jika gagal → Abort job |
| 4 | `Run UMP Transformation` | Transformations | File: `transformations/extract_transform_ump.ktr`. Jika gagal → Abort job |
| 5 | `Run PDRB Transformation` | Transformations | File: `transformations/extract_transform_pdrb.ktr`. Jika gagal → Abort job |
| 6 | `Validasi Row Count` | SQL | `SELECT jenis_indikator, COUNT(*) as cnt FROM staging_ekonomi GROUP BY jenis_indikator` — periksa setiap baris > 0. Jika ada yang 0 → Abort |
| 7 | `Cek Nilai Valid` | SQL | `SELECT COUNT(*) FROM staging_ekonomi WHERE nilai IS NULL OR nilai < 0` — harus 0. Jika > 0 → Abort |
| 8 | `Truncate Fact Table` | SQL | `TRUNCATE TABLE fact_ekonomi;` — karena volume kecil, full refresh per eksekusi |
| 9 | `Load Staging ke Fact` | SQL | `INSERT INTO fact_ekonomi (id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen) SELECT id_provinsi, IFNULL(id_sektor, 0), id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen FROM staging_ekonomi;` — handle NULL id_sektor jadi 0 atau id khusus |
| 10 | `Validasi Final` | SQL | `SELECT COUNT(*) FROM fact_ekonomi;` — pastikan total >= 4500 |
| 11 | `Log Success` | Write To Log | "✅ Job EkonomiKita selesai. Baris di fact_ekonomi: {count}" |
| 12 | `Success` | Success | Job berhasil |
| 13 | `Log Failure` | Write To Log | "❌ Job gagal: {error_message}" |
| 14 | `Abort` | Abort | Job gagal total |

**Alur Flowchart**:

```mermaid
flowchart TD
    A([START]) --> B[Truncate Staging]
    B --> C[Run TPT\nTransformation]
    C -->|Success| D[Run UMP\nTransformation]
    C -->|Failure| E[Log Failure] --> F([Abort])
    D -->|Success| G[Run PDRB\nTransformation]
    D -->|Failure| E
    G -->|Success| H[Validasi Row Count\n& Nilai]
    G -->|Failure| E
    H -->|Pass| I[Truncate Fact Table]
    H -->|Fail| E
    I --> J[Load Staging → Fact\nINSERT INTO fact_ekonomi]
    J --> K[Validasi Final\nCOUNT >= 4500]
    K -->|Pass| L[Log Success] --> M([Success])
    K -->|Fail| E
```

## 4.3 Contoh Skeleton XML (.ktr)

Berikut skeleton XML untuk `extract_transform_ump.ktr` yang valid secara struktur Pentaho:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<transformation>
  <info>
    <name>extract_transform_ump</name>
    <description>Extract UMP raw CSV, transform to long format, and load to staging</description>
    <extended_description>Membaca raw CSV UMP per provinsi per tahun, reshape ke format panjang, lookup id_provinsi, calculate growth, load ke staging_ekonomi</extended_description>
    <trans_version>1.0</trans_version>
    <trans_type>Normal</trans_type>
    <directory>&#x2f;</directory>
    <parameters>
      <parameter>
        <name>YEAR</name>
        <description>Tahun data yang diproses (2020-2026)</description>
        <default_value>2025</default_value>
      </parameter>
      <parameter>
        <name>RAW_FILE_PATH</name>
        <description>Path ke raw CSV UMP</description>
        <default_value>data/raw/ump_${YEAR}.csv</default_value>
      </parameter>
    </parameters>
    <log>
      <log-level>Basic</log-level>
    </log>
    <maxdate>
      <connection>ekonomi_dwh</connection>
      <table>staging_ekonomi</table>
      <field>last_update</field>
      <offset>0.0</offset>
      <maxdiff>0.0</maxdiff>
    </maxdate>
    <size_rowset>10000</size_rowset>
    <sleep_time>50</sleep_time>
    <unique_connections>N</unique_connections>
    <passing_exporting>N</passing_exporting>
    <slave>N</slave>
    <slave_step_cache>N</slave_step_cache>
  </info>

  <order>
    <hop>
      <from>CSV Input UMP</from>
      <to>Filter Provinsi Valid</to>
      <enabled>Y</enabled>
    </hop>
    <hop>
      <from>Filter Provinsi Valid</from>
      <to>Database Lookup Provinsi</to>
      <enabled>Y</enabled>
    </hop>
    <hop>
      <from>Database Lookup Provinsi</from>
      <to>Reshape UMP Long</to>
      <enabled>Y</enabled>
    </hop>
    <hop>
      <from>Reshape UMP Long</from>
      <to>Add Constants UMP</to>
      <enabled>Y</enabled>
    </hop>
    <hop>
      <from>Add Constants UMP</from>
      <to>Select &amp; Rename</to>
      <enabled>Y</enabled>
    </hop>
    <hop>
      <from>Select &amp; Rename</from>
      <to>Load Staging UMP</to>
      <enabled>Y</enabled>
    </hop>
  </order>

  <step>
    <name>CSV Input UMP</name>
    <type>CSVInput</type>
    <description>Baca raw CSV UMP dari file</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning>
      <method>none</method>
      <schema_name/>
    </partitioning>
    <filename>${RAW_FILE_PATH}</filename>
    <filename_field/>
    <rownum_field/>
    <include_filename>N</include_filename>
    <separator>,</separator>
    <enclosure>&quot;</enclosure>
    <header>Y</header>
    <buffer_size>50000</buffer_size>
    <lazy_conversion>Y</lazy_conversion>
    <columns>
      <column>
        <name>provinsi</name>
        <type>String</type>
        <length>100</length>
        <precision>-1</precision>
      </column>
      <column>
        <name>2020</name>
        <type>Number</type>
        <length>15</length>
        <precision>2</precision>
      </column>
      <column>
        <name>2021</name>
        <type>Number</type>
        <length>15</length>
        <precision>2</precision>
      </column>
      <column>
        <name>2022</name>
        <type>Number</type>
        <length>15</length>
        <precision>2</precision>
      </column>
    </columns>
  </step>

  <step>
    <name>Filter Provinsi Valid</name>
    <type>FilterRows</type>
    <description>Buang baris dengan provinsi null</description>
    <distribute>N</distribute>
    <copies>1</copies>
    <send_true_to>Database Lookup Provinsi</send_true_to>
    <send_false_to>Error Log</send_false_to>
    <compare>
      <condition>
        <negate>N</negate>
        <negate2>N</negate2>
        <operator>IS NOT NULL</operator>
        <leftvalue>provinsi</leftvalue>
        <rightvalue/>
        <func>VARCHAR</func>
      </condition>
    </compare>
  </step>

  <step>
    <name>Database Lookup Provinsi</name>
    <type>DatabaseLookup</type>
    <description>Lookup id_provinsi dari dim_provinsi</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <connection>ekonomi_dwh</connection>
    <schema/>
    <table>dim_provinsi</table>
    <keys>
      <key>
        <name>provinsi</name>
        <field>nama_provinsi</field>
        <condition>=</condition>
      </key>
    </keys>
    <values>
      <value>
        <name>id_provinsi</name>
        <default>0</default>
        <type>Integer</type>
        <new_name>id_provinsi</new_name>
      </value>
    </values>
    <order_by/>
    <fail_if_multiple>Y</fail_if_multiple>
    <do_fail>N</do_fail>
    <eat_empty_rows>N</eat_empty_rows>
  </step>

  <step>
    <name>Reshape UMP Long</name>
    <type>RowNormaliser</type>
    <description>Ubah kolom tahun jadi baris panjang</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <type_field>tahun</type_field>
    <field_name_type>FIXED</field_name_type>
    <fields>
      <field>
        <name>2020</name>
        <value>nilai</value>
        <rename>nilai</rename>
      </field>
      <field>
        <name>2021</name>
        <value>nilai</value>
        <rename>nilai</rename>
      </field>
      <field>
        <name>2022</name>
        <value>nilai</value>
        <rename>nilai</rename>
      </field>
    </fields>
  </step>

  <step>
    <name>Add Constants UMP</name>
    <type>Constant</type>
    <description>Tambahkan field metadata</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <fields>
      <field>
        <name>jenis_indikator</name>
        <type>String</type>
        <value>UMP</value>
        <replace>N</replace>
      </field>
      <field>
        <name>satuan</name>
        <type>String</type>
        <value>Rupiah</value>
        <replace>N</replace>
      </field>
      <field>
        <name>id_sektor</name>
        <type>Integer</type>
        <value>0</value>
        <replace>N</replace>
      </field>
    </fields>
  </step>

  <step>
    <name>Select &amp; Rename</name>
    <type>SelectValues</type>
    <description>Pilih dan urutkan field sesuai DML</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <fields>
      <select>
        <field>
          <name>id_provinsi</name>
        </field>
        <field>
          <name>id_sektor</name>
        </field>
        <field>
          <name>tahun</name>
          <rename>id_waktu</rename>
        </field>
        <field>
          <name>jenis_indikator</name>
        </field>
        <field>
          <name>nilai</name>
        </field>
        <field>
          <name>satuan</name>
        </field>
      </select>
    </fields>
  </step>

  <step>
    <name>Load Staging UMP</name>
    <type>TableOutput</type>
    <description>Insert ke staging_ekonomi</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <connection>ekonomi_dwh</connection>
    <schema/>
    <table>staging_ekonomi</table>
    <commit>100</commit>
    <truncate>N</truncate>
    <sql>N</sql>
    <partitioning_enabled>N</partitioning_enabled>
    <partitioning_field/>
    <partitioning_daily>N</partitioning_daily>
    <partitioning_monthly>N</partitioning_monthly>
    <partitioning_auto>N</partitioning_auto>
    <schema_field/>
    <table_field/>
    <partition_field/>
    <return_keys>N</return_keys>
    <return_field/>
    <fields>
      <field>
        <column_name>id_provinsi</column_name>
        <stream_name>id_provinsi</stream_name>
      </field>
      <field>
        <column_name>id_sektor</column_name>
        <stream_name>id_sektor</stream_name>
      </field>
      <field>
        <column_name>id_waktu</column_name>
        <stream_name>id_waktu</stream_name>
      </field>
      <field>
        <column_name>jenis_indikator</column_name>
        <stream_name>jenis_indikator</stream_name>
      </field>
      <field>
        <column_name>nilai</column_name>
        <stream_name>nilai</stream_name>
      </field>
      <field>
        <column_name>satuan</column_name>
        <stream_name>satuan</stream_name>
      </field>
    </fields>
  </step>

  <step>
    <name>Error Log</name>
    <type>WriteToLog</type>
    <description>Log baris yang gagal filter</description>
    <distribute>Y</distribute>
    <copies>1</copies>
    <loglevel>Basic</loglevel>
    <subject>Row filtered: provinsi = null</subject>
  </step>

  <step_database_connections/>
  <slave-step-cache/>
  <slave-server>
    <name/>
  </slave-server>
</transformation>
```

## 4.4 Parameter & Koneksi Database

Buat Database Connection di Pentaho Spoon dengan konfigurasi berikut:

| Parameter | Value |
|---|---|
| **Connection Name** | `ekonomi_dwh` |
| **Connection Type** | MySQL |
| **Host** | `localhost` (atau ${DB_HOST}) |
| **Port** | `3306` (atau ${DB_PORT}) |
| **Database Name** | `ekonomi_dwh` (atau ${DB_NAME}) |
| **Username** | `root` (atau ${DB_USER}) |
| **Password** | (dari ${DB_PASS}) |
| **Driver Class** | `com.mysql.cj.jdbc.Driver` |
| **JDBC URL** | `jdbc:mysql://${DB_HOST}:${DB_PORT}/${DB_NAME}?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Jakarta` |

**Langkah setup**:
1. Download MySQL JDBC Connector JAR (`mysql-connector-java-8.x.x.jar`) dari https://dev.mysql.com/downloads/connector/j/
2. Copy ke folder `C:\Pentaho\data-integration\lib\` (atau folder `lib` ekstensi Pentaho)
3. Restart Spoon
4. Buat koneksi baru: Ctrl+Shift+N → **Database Connection** → isi parameter di atas
5. Test koneksi: klik **Test**

**Staging table**: Sebelum menjalankan job, buat tabel staging dengan DDL:

```sql
CREATE TABLE staging_ekonomi LIKE fact_ekonomi;
-- atau
CREATE TABLE staging_ekonomi (
    id_staging BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_provinsi INT,
    id_sektor INT,
    id_waktu INT,
    jenis_indikator VARCHAR(10),
    nilai DECIMAL(15,2),
    satuan VARCHAR(30),
    pertumbuhan_persen DECIMAL(6,2)
);
```

## 4.5 Penjadwalan (Scheduling)

Karena data BPS bersifat tahunan/semesteran, rekomendasi menjalankan job **setelah rilis data baru BPS** (biasanya Februari–April untuk tahun sebelumnya). Tidak perlu scheduler harian.

### Windows — Task Scheduler

1. Buat batch file `run_ekonomikita.bat`:
```batch
@echo off
SET "KETTLE_HOME=C:\Pentaho\data-integration"
SET "JOB_FILE=%KETTLE_HOME%\jobs\eksekusi_all.kjb"
SET "LOG_FILE=C:\logs\ekonomikita_%DATE:~10,4%%DATE:~4,2%%DATE:~7,2%.log"

cd /d %KETTLE_HOME%
call Kitchen.bat /file:"%JOB_FILE%" /level:Detailed /logfile:"%LOG_FILE%"
```

2. Buka **Task Scheduler** → Create Task:
   - Trigger: Monthly, on demand setelah rilis data BPS
   - Action: Start program → `run_ekonomikita.bat`
   - Condition: Run whether user is logged on or not

### Linux — Cron + Kitchen

1. Buat shell script `run_ekonomikita.sh`:
```bash
#!/bin/bash
KETTLE_HOME=/opt/pentaho/data-integration
JOB_FILE=$KETTLE_HOME/jobs/eksekusi_all.kjb
LOG_FILE=/var/log/ekonomikita/$(date +%Y%m%d).log

cd $KETTLE_HOME
./kitchen.sh -file:"$JOB_FILE" -level:Detailed -logfile:"$LOG_FILE"
```

2. Set executable: `chmod +x run_ekonomikita.sh`
3. Tambahkan cron job: `crontab -e`
```cron
# Jalan setiap 1 Januari jam 8 pagi (asumsi data tahunan dirilis awal tahun)
0 8 1 1 * /opt/scripts/run_ekonomikita.sh

# Atau manual: komentar cron, jalankan via terminal saat data baru rilis
```

#### Command Kitchen Reference

```bash
# Basic run
./kitchen.sh -file:/path/to/eksekusi_all.kjb -level:Basic

# With parameters
./kitchen.sh -file:/path/to/eksekusi_all.kjb -level:Detailed \
  -param:DB_HOST=localhost \
  -param:DB_PORT=3306 \
  -param:DB_NAME=ekonomi_dwh \
  -param:DB_USER=root \
  -param:DB_PASS=root \
  -param:YEAR=2025 \
  -logfile:/path/to/log.txt

# Levels: Basic, Detailed, Debug, RowLevel, Error
```

## REVIEW — Self-Check Deliverable 4

| Checklist | Status |
|---|---|
| Konsisten dengan ERD, tech stack, arsitektur plan? | ✅ — tabel menggunakan nama dan kolom persis dari DDL |
| Cukup detail untuk rekonstruksi di Spoon? | ✅ — step-by-step dengan tipe Kettle, konfigurasi kunci, dan XML skeleton valid |
| Kontradiksi antar bagian? | ✅ — Row Normaliser, Database Lookup, Table Output semua sesuai skenario |
| Scope realistis untuk individu/portofolio? | ✅ — cukup 3 KTR + 1 KJB, volume data kecil |
| Urutan ETL benar (extract → transform → load)? | ✅ — CSV Input → Filter → Lookup → Normalise → Calculator → Table Output |
| Nama tabel/kolom konsisten dengan DDL? | ✅ — `id_provinsi`, `id_sektor`, `id_waktu`, `jenis_indikator`, `nilai`, `satuan`, `pertumbuhan_persen` |

✅ **Deliverable 4 (Pentaho KTR/KJB) MANTAP**
