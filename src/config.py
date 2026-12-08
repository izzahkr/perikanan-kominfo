import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_env_file(path):
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        key, separator, value = line.partition("=")
        if not separator or not key.strip():
            continue
        key, value = key.strip(), value.strip()
        if value[:1] in {"'", '"'}:
            quote = value[0]
            closing_quote = value.find(quote, 1)
            value = value[1:closing_quote] if closing_quote >= 0 else value[1:]
        else:
            value = value.split(" #", 1)[0].rstrip()
        os.environ.setdefault(key, value)


_load_env_file(ROOT / ".env")
RAW_DIR = ROOT / "Data" / "raw"
PROCESSED_DIR = ROOT / "Data" / "processed"
OUTPUT_DIR = ROOT / "Output"
REPORT_DIR = OUTPUT_DIR / "reports"
MODEL_DIR = OUTPUT_DIR / "models"
FIG_DIR = OUTPUT_DIR / "figures"

for d in [PROCESSED_DIR, REPORT_DIR, MODEL_DIR, FIG_DIR]:
    d.mkdir(parents=True, exist_ok=True)

PROVINSI_TARGET = "JAWA TIMUR"

# Link sumber data
SUMBER = {
    "produksi_jenis_budidaya": "https://opendata.jatimprov.go.id/dataset/jumlah-produksi-perikanan-budidaya-berdasarkan-jenis-budidaya",
    "rtp": "https://opendata.jatimprov.go.id/dataset/jumlah-rtp-rumah-tangga-perikanan--perusahaan-perikanan-pp-berdasarkan-jenis-budidaya",
    "luas_bersih": "https://opendata.jatimprov.go.id/dataset/luas-bersih-lahan-perikanan-budidaya-berdasarkan-jenis-budidaya",
    "luas_lahan_kkp": "https://portaldata.kkp.go.id/portals/data-statistik/lahan_budidaya/summary",
    "pembudidaya": "https://portaldata.kkp.go.id/portals/data-statistik/budidaya_ikan/summary",
    "ikan_hias": "https://portaldata.kkp.go.id/datainsight/produksi-ikan-hias",
    "pembenihan": "https://portaldata.kkp.go.id/datainsight/produksi-ikan-pembenihan",
    "pembesaran": "https://portaldata.kkp.go.id/datainsight/produksi-ikan-budidaya",
    "bps_kegiatan": "https://jatim.bps.go.id/id/statistics-table/3/WjFab0sxVjVkR3hOVUdjMWNIRnNkbWd3ZWl0bWR6MDkjMw==/produksi-perikanan-budidaya-menurut-kabupaten-kota-dan-jenis-kegiatan-di-provinsi-jawa-timur--2021.html",
    "bps_nilai": "https://jatim.bps.go.id/id/statistics-table/3/Wldsb1EyRktNMDl2VUVSalEzVllaM2xQWTFGTmR6MDkjMw%3D%3D/volume-produksi-dan-nilai-produksi-perikanan-budidaya-menurut-kabupaten-kota-dan-jenis-budidaya-di-provinsi-jawa-timur--2023.html",
}

KOMODITAS_SINONIM = {
    "GURAME; GURAMI": "GURAMI",
    "GURAME": "GURAMI",
    "MAS KOKI": "MAS",
    "UDANG VANAME": "UDANG",
    "LOBSTER PASIR": "LOBSTER AIR LAUT",
    "RUMPUT LAUT EUCHEUMA COTTONII": "RUMPUT LAUT",
    "IKAN LAINNYA": "LAINNYA",
    "BAWAL AIR TAWAR": "BAWAL",
    "LALAWAK": "TAWES",
}

JENIS_BUDIDAYA_STD = {
    "JARING APUNG": "JARING APUNG",
    "JARING APUNG LAUT": "JARING APUNG",
    "JARING APUNG TAWAR": "JARING APUNG",
    "KARAMBA": "KARAMBA",
    "KOLAM": "KOLAM",
    "KOLAM AIR TENANG": "KOLAM",
    "KOLAM AIR DERAS": "KOLAM",
    "LAUT": "LAUT",
    "LAUT LAINNYA": "LAUT",
    "MINA PADI": "MINA PADI",
    "MINAPADI SAWAH": "MINA PADI",
    "MINAPADI (SAWAH)": "MINA PADI",
    "TAMBAK": "TAMBAK",
    "TAMBAK INTENSIF": "TAMBAK",
    "TAMBAK SEMI INTENSIF": "TAMBAK",
    "TAMBAK SEMI INSENTIF": "TAMBAK",
    "TAMBAK SEDERHANA": "TAMBAK",
    "RUMPUT LAUT": "RUMPUT LAUT",
    "JARING TANCAP TAWAR": "JARING TANCAP",
}

# Parameter preprocessing dan pemodelan
CONFIG = {
    "coverage_threshold": 0.90,
    "metric_coverage_min": 0.50,
    "min_metrik_lengkap": 3,
    "min_samples_regression": 10,
    "min_kab_clustering": 10,
    "label_top_share_min": 0.20,
    "outlier_mad_k": 5.0,
    "outlier_iqr_k_fallback": 1.5,
    "suspect_scale_produksi_ton": 100_000,
    "suspect_scale_luas_ha": 100_000,
    "suspect_scale_rtp": 50_000,
}


def _env_value(*names, default=None):
    for name in names:
        value = os.getenv(name)
        if value is not None and value.strip():
            return value.strip()
    return default


def _db_config():
    env_config = {
        "host": _env_value("PG_HOST", "PGHOST"),
        "port": _env_value("PG_PORT", "PGPORT", default="5432"),
        "dbname": _env_value("PG_DBNAME", "PGDATABASE"),
        "user": _env_value("PG_USER", "PGUSER"),
        "password": _env_value("PG_PASSWORD", "PGPASSWORD"),
        "sslmode": _env_value("PGSSLMODE", "PG_SSLMODE"),
    }
    required = ("host", "dbname", "user", "password")
    if any(env_config[key] is not None for key in required):
        missing = [key for key in required if not env_config[key]]
        if missing:
            names = {
                "host": "PG_HOST",
                "dbname": "PG_DBNAME",
                "user": "PG_USER",
                "password": "PG_PASSWORD",
            }
            raise RuntimeError(
                "Konfigurasi PostgreSQL belum lengkap. Isi: "
                + ", ".join(names[key] for key in missing)
                + " pada .env atau environment."
            )
        try:
            env_config["port"] = int(env_config["port"])
        except ValueError as exc:
            raise RuntimeError("PG_PORT harus berupa angka.") from exc
        return env_config

    import streamlit as st
    from streamlit.errors import StreamlitSecretNotFoundError

    try:
        secret_config = dict(st.secrets["db"])
    except (StreamlitSecretNotFoundError, KeyError):
        secret_config = None

    if secret_config is None:
        raise RuntimeError(
            "Konfigurasi PostgreSQL tidak ditemukan. Buat .env dari .env.example "
            "atau atur bagian [db] di .streamlit/secrets.toml."
        )

    missing = [key for key in required if not secret_config.get(key)]
    if missing:
        raise RuntimeError(
            "Konfigurasi [db] di .streamlit/secrets.toml belum lengkap: "
            + ", ".join(missing)
            + "."
        )
    secret_config.setdefault("port", 5432)
    secret_config.setdefault("sslmode", None)
    secret_config["port"] = int(secret_config["port"])
    return secret_config

DB_CONFIG = _db_config()