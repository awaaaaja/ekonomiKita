# migrate.ps1 — Migration script untuk EkonomiKita
# Jalankan: powershell -ExecutionPolicy Bypass -File database/migrate.ps1

param(
    [string]$User = "root",
    [string]$Password = "",
    [string]$Host = "localhost",
    [string]$Port = "3306"
)

$MySqlDir = "C:\Program Files\MySQL\MySQL Server 8.0\bin"
$MySql = if (Test-Path "$MySqlDir\mysql.exe") { "$MySqlDir\mysql.exe" } else { "mysql" }

$Cred = if ($Password) { "-u$User -p$Password" } else { "-u$User" }
$Conn = "-h$Host -P$Port"

Write-Host "=== EkonomiKita — Migration ===" -ForegroundColor Cyan
Write-Host "Target: $Host`:$Port" -ForegroundColor Gray

# --- Step 1: Jalankan schema (DDL) ---
Write-Host "[1/2] Menjalankan schema.sql..." -ForegroundColor Yellow
$SchemaFile = Join-Path $PSScriptRoot "schema.sql"
if (Test-Path $SchemaFile) {
    & $MySql $Cred $Conn < $SchemaFile
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  -> Schema berhasil" -ForegroundColor Green
    } else {
        Write-Host "  -> ERROR: Schema gagal!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  -> File schema.sql tidak ditemukan!" -ForegroundColor Red
    exit 1
}

# --- Step 2: Jalankan seed ---
Write-Host "[2/2] Menjalankan seed.sql..." -ForegroundColor Yellow
$SeedFile = Join-Path $PSScriptRoot "seed.sql"
if (Test-Path $SeedFile) {
    & $MySql $Cred $Conn < $SeedFile
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  -> Seed berhasil" -ForegroundColor Green
    } else {
        Write-Host "  -> ERROR: Seed gagal!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  -> File seed.sql tidak ditemukan!" -ForegroundColor Red
    exit 1
}

# --- Step 3: Verifikasi ---
Write-Host "[Verifikasi] Memeriksa tabel..." -ForegroundColor Yellow
$VerifyQueries = @"
USE ekonomi_dwh;
SELECT 'dim_provinsi' AS tabel, COUNT(*) AS baris FROM dim_provinsi
UNION ALL
SELECT 'dim_sektor', COUNT(*) FROM dim_sektor
UNION ALL
SELECT 'dim_waktu', COUNT(*) FROM dim_waktu;
"@
& $MySql $Cred $Conn -e $VerifyQueries

Write-Host "=== Migration selesai! ===" -ForegroundColor Cyan
