# Dasbor Analitik Restoran Ranah Rasa

Proyek Akhir Visualisasi Data (DIF61143) — Dr. Derisma, MT.
Rumah Makan Padang Modern fiktif, 3 cabang (Padang, Bukittinggi, Payakumbuh),
data sintetis 17–30 November 2026 (720 order, seed 42).

## Menjalankan dashboard

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app/main.py
```

Buka http://localhost:8501 — 7 halaman (Overview, Orders, Tables, Kitchen,
Inventory, Sales/Reports, Food Cost & Profit), filter tanggal / cabang /
channel / kategori menu, 6 KPI + food waste, dan panel insight otomatis
(5 aturan bisnis Bab I.7).

## Regenerasi data & visualisasi

```bash
.venv/bin/python src/generate_data.py   # data/raw/ + data/clean/
.venv/bin/python src/eda.py             # EDA Bab IV
.venv/bin/python src/make_charts.py     # 8 visualisasi V-01..V-08 ke reports/charts/
```

Ekspor PNG Plotly memakai Kaleido + Chrome for Testing
(`.venv/bin/kaleido_get_chrome` bila belum ada).

## Struktur

```
app/main.py            # dashboard Streamlit
src/generate_data.py   # generator dataset sintetis (seed 42)
src/eda.py             # EDA
src/make_charts.py     # 8 visualisasi V-01..V-08
data/raw/ data/clean/  # dataset (8 tabel)
reports/charts/        # PNG + HTML interaktif visualisasi
BAB_I_Ranah_Rasa.md    # Bab I — Business Understanding
BAB_IV_Ranah_Rasa.md   # Bab IV — Data & EDA
BAB_VI_Visualisasi.md  # Bab VI.3–VI.5 — Visualisasi
```

## Dokumen laporan

- `BAB_I_Ranah_Rasa.md` — profil brand, 5 masalah, 10 pertanyaan bisnis, 7 KPI, 5 aturan insight
- `BAB_IV_Ranah_Rasa.md` — skema, kamus data, EDA, log cleaning
- `BAB_VI_Visualisasi.md` — interpretasi V-01..V-08
