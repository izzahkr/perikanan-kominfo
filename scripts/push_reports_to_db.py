"""Dorong semua laporan di Output/reports (termasuk regression_formula.csv) ke tabel model_reports.

Dashboard di hosting membaca laporan dari database lebih dulu, jadi jalankan ini sekali
setelah rumus regresi diperbarui (atau cukup jalankan Upload Data di dashboard).

    python scripts/push_reports_to_db.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import REPORT_DIR
from src.db import save_reports

if __name__ == "__main__":
    save_reports(REPORT_DIR)
