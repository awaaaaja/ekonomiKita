@echo off
REM ============================================
REM EkonomiKita — Migration Script (Windows)
REM ============================================
REM Usage: migrate.bat [mysql_path] [user] [pass] [host] [port]
REM   mysql_path: path to mysql.exe (default: mysql — must be in PATH)
REM   user: MySQL username (default: root)
REM   pass: MySQL password (default: none)
REM   host: MySQL host (default: localhost)
REM   port: MySQL port (default: 3306)
REM ============================================
setlocal

set MYSQL=%~1
if "%MYSQL%"=="" set MYSQL=mysql

set DB_USER=%~2
if "%DB_USER%"=="" set DB_USER=root

set DB_PASS=%~3
set DB_HOST=%~4
if "%DB_HOST%"=="" set DB_HOST=localhost

set DB_PORT=%~5
if "%DB_PORT%"=="" set DB_PORT=3306

REM Check MySQL CLI
where /q "%MYSQL%" 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] MySQL CLI tidak ditemukan.
    echo   Cari di: C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe
    echo   Atau instal MySQL dari: https://dev.mysql.com/downloads/installer/
    echo.
    echo   Contoh: migrate.bat "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql"
    exit /b 1
)

if "%DB_PASS%"=="" (
    set CRED=-u%DB_USER%
) else (
    set CRED=-u%DB_USER% -p%DB_PASS%
)
set CONN=-h%DB_HOST% -P%DB_PORT%

echo === EkonomiKita - Migration ===
echo MySQL: %MYSQL%
echo Target: %DB_USER%@%DB_HOST%:%DB_PORT%
echo.

REM Step 1: schema.sql
echo [1/3] schema.sql...
%MYSQL% %CRED% %CONN% < "%~dp0schema.sql"
if %ERRORLEVEL% neq 0 ( echo [ERROR] Schema gagal & exit /b 1 )
echo   OK

REM Step 2: seed.sql
echo [2/3] seed.sql...
%MYSQL% %CRED% %CONN% < "%~dp0seed.sql"
if %ERRORLEVEL% neq 0 ( echo [ERROR] Seed gagal & exit /b 1 )
echo   OK

REM Step 3: verifikasi
echo [3/3] Verifikasi...
echo USE ekonomi_dwh; SELECT COUNT(*) AS provinsi FROM dim_provinsi; SELECT COUNT(*) AS sektor FROM dim_sektor; SELECT COUNT(*) AS waktu FROM dim_waktu; | %MYSQL% %CRED% %CONN% -t
if %ERRORLEVEL% neq 0 ( echo [ERROR] Verifikasi gagal & exit /b 1 )

echo.
echo === Migration selesai! ===

endlocal
