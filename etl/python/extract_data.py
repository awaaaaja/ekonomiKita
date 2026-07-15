import os
import logging
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BPS_API_KEY", "")
RAW_DIR = "data/raw"
TAHUN_RANGE = list(range(2020, 2027))  # 2020–2026

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

os.makedirs(RAW_DIR, exist_ok=True)


def extract_tpt(api_key, tahun_list):
    """Extract TPT (Tingkat Pengangguran Terbuka) per provinsi per tahun."""
    from stadata import Client

    client = Client(api_key)
    # TODO: Ganti domain & var sesuai kode tabel TPT dari BPS WebAPI
    # Cari domain: client.list_dynamictable()
    # Domain TPT biasanya terkait tabel Sakernas (ketenagakerjaan)
    DOMAIN_TPT = "1900"  # placeholder — ganti dengan kode domain sebenarnya
    VAR_TPT = "1"        # placeholder — ganti dengan kode variabel TPT

    for tahun in tahun_list:
        log.info(f"Extracting TPT for {tahun}...")
        try:
            df = client.view_dynamictable(domain=DOMAIN_TPT, var=VAR_TPT, th=str(tahun))
            if df is None or df.empty:
                log.warning(f"  No data for TPT {tahun}")
                continue
            fname = f"{RAW_DIR}/tpt_{tahun}.csv"
            df.to_csv(fname, index=False)
            log.info(f"  Saved {len(df)} rows -> {fname}")
        except Exception as e:
            log.error(f"  Failed TPT {tahun}: {e}")


def extract_ump(api_key, tahun_list):
    """Extract UMP/UMR (Upah Minimum Provinsi) per provinsi per tahun."""
    from stadata import Client

    client = Client(api_key)
    # TODO: Ganti domain & var sesuai kode tabel UMP
    # Data UMP bisa dari publikasi BPS atau Kemnaker
    DOMAIN_UMP = "1900"  # placeholder
    VAR_UMP = "2"        # placeholder

    for tahun in tahun_list:
        log.info(f"Extracting UMP for {tahun}...")
        try:
            df = client.view_dynamictable(domain=DOMAIN_UMP, var=VAR_UMP, th=str(tahun))
            if df is None or df.empty:
                log.warning(f"  No data for UMP {tahun}")
                continue
            fname = f"{RAW_DIR}/ump_{tahun}.csv"
            df.to_csv(fname, index=False)
            log.info(f"  Saved {len(df)} rows -> {fname}")
        except Exception as e:
            log.error(f"  Failed UMP {tahun}: {e}")


def extract_pdrb(api_key, tahun_list):
    """Extract PDRB per sektor per provinsi per tahun."""
    from stadata import Client

    client = Client(api_key)
    # TODO: Ganti domain & var sesuai kode tabel PDRB
    # PDRB biasanya domain 1900+ dengan dimensi sektor
    DOMAIN_PDRB = "1900"  # placeholder
    VAR_PDRB = "3"        # placeholder

    for tahun in tahun_list:
        log.info(f"Extracting PDRB for {tahun}...")
        try:
            df = client.view_dynamictable(domain=DOMAIN_PDRB, var=VAR_PDRB, th=str(tahun))
            if df is None or df.empty:
                log.warning(f"  No data for PDRB {tahun}")
                continue
            fname = f"{RAW_DIR}/pdrb_{tahun}.csv"
            df.to_csv(fname, index=False)
            log.info(f"  Saved {len(df)} rows -> {fname}")
        except Exception as e:
            log.error(f"  Failed PDRB {tahun}: {e}")


def main():
    if not API_KEY or API_KEY == "your_key_here":
        log.error(
            "BPS_API_KEY belum diisi di .env.\n"
            "Daftar API key gratis di: https://webapi.bps.go.id/"
        )
        return

    log.info("=== EkonomiKita — Data Extraction ===")
    log.info(f"Tahun: {TAHUN_RANGE[0]}–{TAHUN_RANGE[-1]}")

    extract_tpt(API_KEY, TAHUN_RANGE)
    extract_ump(API_KEY, TAHUN_RANGE)
    extract_pdrb(API_KEY, TAHUN_RANGE)

    log.info("=== Extraction selesai ===")


if __name__ == "__main__":
    main()
