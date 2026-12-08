# Project Analisis Data


## Struktur
- `data/raw/`: letakkan file Excel asli di sini (misalnya 46 file `.xlsx`).
- `data/processed/`: hasil cleaning dalam format CSV.
- `src/`: fungsi inti yang dipakai skrip.
- `scripts/`: skrip pipeline untuk cleaning, EDA, clustering, dan regresi.
- `app/streamlit_app.py`: dashboard Streamlit sederhana.
- `output/`: laporan, model, dan visualisasi.

## Instalasi
Disarankan memakai virtual environment.

### Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Linux/macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Cara menjalankan
1. Salin `.env.example` menjadi `.env`, lalu isi host, nama database, pengguna, dan kata sandi PostgreSQL. Jangan commit `.env`.
2. Salin semua file Excel mentah ke `Data/raw/`.
3. Jalankan cleaning:
   ```bash
   python scripts/01_cleaning.py
   ```
4. Buat ringkasan EDA:
   ```bash
   python scripts/02_eda_features.py
   ```
5. Jalankan clustering interaktif:
   ```bash
   python scripts/03_clustering.py
   ```
6. Jalankan regresi interaktif:
   ```bash
   python scripts/04_regression.py
   ```
7. Jalankan dashboard:
   ```bash
   streamlit run app/streamlit_app.py
   ```


