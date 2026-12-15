# Queen Juice v1.0

Aplikasi kasir (PoS), pengendalian stok berbasis FEFO, dan Dashboard Owner realtime untuk operasional cafe F&B **Queen Juice**.

## Informasi Pengembang
- **Tim:** TIM-1 — Divani, Nida, dan Guptar
- **Email:** vcorp@gmail.com
- **Pengguna:** Manajemen Cafe F&B, Pemasok Bahan, dan Konsumen

## Struktur Folder
- `app.py` — Aplikasi utama Streamlit (Dashboard Owner, PoS Kasir, Inventory FEFO, Pemasok & Bahan Baku, Resep & BOM)
- `data/` — Basis data CSV: `supplier.csv`, `bahan_baku.csv`, `resep_bom.csv`, `stok.csv`, `penjualan.csv`
- `assets/logo.jpeg` — Logo resmi Queen Juice
- `PRD.pdf` — Product Requirements Document
- `requirements.txt` — Daftar pustaka Python
- `.env` — Penyimpanan token API key Telegram Bot (opsional)

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
