# Aplikasi Queen Juice v1.0
# Pengembang TIM-1: Divani, Nida dan Guptar (vcorp@gmail.com)
# Pengguna: Manajemen Cafe F&B, Pemasok Bahan, dan Konsumen

import os
from datetime import date
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# Muat variabel lingkungan dari file .env (misal token Telegram Bot)
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# Konfigurasi halaman utama Streamlit
st.set_page_config(
    page_title="Queen Juice v1.0",
    page_icon="🍊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Gaya CSS ringan agar tampilan PoS menyerupai desain kasir tablet modern
st.markdown(
    """
    <style>
    .produk-inisial {
        background-color: #F48C72;
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 700;
        text-align: center;
        padding: 26px 0;
        border-radius: 12px;
        margin-bottom: 6px;
    }
    .produk-nama {
        font-weight: 600;
        font-size: 14px;
        color: #222222;
        margin-bottom: 2px;
    }
    .produk-harga {
        font-size: 12px;
        color: #777777;
        margin-bottom: 8px;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #EAEAEA;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .kpi-label {
        font-size: 12px;
        color: #666666;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 22px;
        font-weight: 700;
        color: #3D155F;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_DIR = "data"
LOGO_PATH = os.path.join("assets", "logo.jpeg")


# Fungsi memuat seluruh tabel CSV dari folder data/
def muat_data():
    supplier = pd.read_csv(os.path.join(DATA_DIR, "supplier.csv"))
    bahan = pd.read_csv(os.path.join(DATA_DIR, "bahan_baku.csv"))
    resep = pd.read_csv(os.path.join(DATA_DIR, "resep_bom.csv"))
    stok = pd.read_csv(os.path.join(DATA_DIR, "stok.csv"))
    penjualan = pd.read_csv(os.path.join(DATA_DIR, "penjualan.csv"))
    return supplier, bahan, resep, stok, penjualan


# Fungsi menghitung HPP per produk dari resep_bom dan bahan_baku
def hitung_hpp_produk(resep_df, bahan_df):
    gabung = resep_df.merge(
        bahan_df[["id_bahan", "harga_per_satuan"]],
        on="id_bahan",
        how="left",
    )
    gabung["biaya_bahan"] = gabung["jumlah_kebutuhan"] * gabung["harga_per_satuan"]
    hpp_df = (
        gabung.groupby(["id_produk", "nama_produk", "kategori", "harga_jual"], as_index=False)[
            "biaya_bahan"
        ]
        .sum()
        .rename(columns={"biaya_bahan": "hpp"})
    )
    hpp_df["food_cost_persen"] = (hpp_df["hpp"] / hpp_df["harga_jual"]) * 100
    return hpp_df


# Fungsi membuat inisial 1-2 huruf untuk kartu produk PoS
def buat_inisial(nama_produk):
    kata = nama_produk.strip().split()
    if len(kata) == 1:
        return kata[0][0].upper()
    return (kata[0][0] + kata[1][0]).upper()


# Inisialisasi keranjang belanja PoS di session_state
if "keranjang" not in st.session_state:
    st.session_state.keranjang = {}
if "kategori_aktif" not in st.session_state:
    st.session_state.kategori_aktif = "Semua"
if "nama_pelanggan" not in st.session_state:
    st.session_state.nama_pelanggan = "Umum"

supplier_df, bahan_df, resep_df, stok_df, penjualan_df = muat_data()
hpp_df = hitung_hpp_produk(resep_df, bahan_df)

# Sidebar navigasi aplikasi
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    st.title("Queen Juice v1.0")
    st.caption("TIM-1: Divani, Nida & Guptar")
    st.caption("Email: vcorp@gmail.com")
    menu = st.radio(
        "Menu Navigasi",
        [
            "Dashboard Owner",
            "PoS Kasir",
            "Inventory (FEFO)",
            "Pemasok & Bahan Baku",
            "Resep & BOM",
        ],
    )
    st.markdown("---")
    st.caption("Peran: Manajemen Cafe F&B, Pemasok Bahan, Konsumen")

# =========================================================
# HALAMAN 1: DASHBOARD OWNER REALTIME
# =========================================================
if menu == "Dashboard Owner":
    st.header("Dashboard Owner Realtime — Queen Juice v1.0")

    # Merge HPP dengan penjualan.csv untuk menghitung total HPP dan total penjualan
    jual_hpp = penjualan_df.merge(
        hpp_df[["id_produk", "hpp"]],
        on="id_produk",
        how="left",
    )
    jual_hpp["total_hpp"] = jual_hpp["qty"] * jual_hpp["hpp"]

    total_hpp = jual_hpp["total_hpp"].sum()
    total_penjualan = jual_hpp["total_penjualan"].sum()
    food_cost_pct = (total_hpp / total_penjualan * 100) if total_penjualan > 0 else 0.0

    # Hitung metrik KPI operasional lainnya
    total_stok = stok_df["jumlah_stok"].sum()
    total_waste = stok_df["jumlah_waste"].sum()
    waste_pct = (total_waste / (total_stok + total_waste) * 100) if (total_stok + total_waste) > 0 else 0.0
    stockout_freq = int((stok_df["jumlah_stok"] <= 0).sum())
    nilai_stok_rata = max(float((stok_df["jumlah_stok"] * 30).sum()), 1.0)
    inventory_turnover = total_hpp / nilai_stok_rata
    lead_time_rata = float(supplier_df["lead_time_hari"].mean())

    hari_ini = pd.Timestamp(date.today())
    stok_kpi = stok_df.copy()
    stok_kpi["tgl_kadaluarsa_dt"] = pd.to_datetime(stok_kpi["tgl_kadaluarsa"])
    stok_kpi["sisa_hari"] = (stok_kpi["tgl_kadaluarsa_dt"] - hari_ini).dt.days
    dead_and_near = int(
        ((stok_kpi["status_stok"] == "Dead Stock") | (stok_kpi["sisa_hari"] < 5)).sum()
    )

    # Tampilkan peringatan Food Cost sesuai ambang batas
    if food_cost_pct > 40:
        st.error("Food Cost Tinggi! Cek harga supplier atau kurangi porsi")
    elif food_cost_pct < 35:
        st.success(f"Food Cost sehat dan terkendali ({food_cost_pct:.1f}%).")
    else:
        st.warning(f"Food Cost berada di zona waspada ({food_cost_pct:.1f}%).")

    # Tampilkan 6 KPI Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Food Cost %</div>'
            f'<div class="kpi-value">{food_cost_pct:.1f}%</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Waste %</div>'
            f'<div class="kpi-value">{waste_pct:.1f}%</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Stockout Frequency</div>'
            f'<div class="kpi-value">{stockout_freq} item</div></div>',
            unsafe_allow_html=True,
        )

    c4, c5, c6 = st.columns(3)
    with c4:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Inventory Turnover</div>'
            f'<div class="kpi-value">{inventory_turnover:.2f}x</div></div>',
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Lead Time Supplier</div>'
            f'<div class="kpi-value">{lead_time_rata:.1f} hari</div></div>',
            unsafe_allow_html=True,
        )
    with c6:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Dead Stock & Near Expired</div>'
            f'<div class="kpi-value">{dead_and_near} batch</div></div>',
            unsafe_allow_html=True,
        )

    # Grafik: Bar chart Food Cost per produk & Line chart tren Food Cost 7 hari
    g1, g2 = st.columns(2)
    with g1:
        st.subheader("Food Cost (%) per Produk")
        bar_data = hpp_df.set_index("nama_produk")["food_cost_persen"]
        st.bar_chart(bar_data, color="#E04F5F")

    with g2:
        st.subheader("Tren Food Cost 7 Hari Terakhir")
        tren = (
            jual_hpp.groupby("tanggal", as_index=False)[["total_hpp", "total_penjualan"]]
            .sum()
            .sort_values("tanggal")
        )
        tren["food_cost_persen"] = (tren["total_hpp"] / tren["total_penjualan"]) * 100
        st.line_chart(tren.set_index("tanggal")["food_cost_persen"], color="#3D155F")

    # Tabel rekomendasi produk dengan Food Cost tertinggi
    st.subheader("Rekomendasi Optimasi Food Cost")
    rekom = hpp_df.sort_values("food_cost_persen", ascending=False).copy()

    def buat_saran(nilai):
        if nilai > 45:
            return "Negosiasi ulang harga supplier & evaluasi takaran buah"
        if nilai > 40:
            return "Sesuaikan porsi topping/buah atau naikkan harga jual Rp1.000-Rp2.000"
        if nilai >= 35:
            return "Pantau fluktuasi harga bahan musiman"
        return "Pertahankan resep & jadikan menu promo utama"

    rekom["saran_aksi"] = rekom["food_cost_persen"].apply(buat_saran)
    st.dataframe(
        rekom[["id_produk", "nama_produk", "hpp", "harga_jual", "food_cost_persen", "saran_aksi"]].rename(
            columns={
                "id_produk": "ID",
                "nama_produk": "Produk",
                "hpp": "HPP (Rp)",
                "harga_jual": "Harga Jual (Rp)",
                "food_cost_persen": "Food Cost (%)",
                "saran_aksi": "Saran Aksi",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

# =========================================================
# HALAMAN 2: POINT OF SALE (PoS) KASIR
# =========================================================
elif menu == "PoS Kasir":
    kiri, kanan = st.columns([2.2, 1.1])

    with kiri:
        # Baris pencarian produk di bagian atas
        cari = st.text_input("Cari produk disini", placeholder="Cari produk disini", label_visibility="collapsed")

        # Filter produk berdasarkan pencarian dan kategori
        produk_list = hpp_df.copy()
        if st.session_state.kategori_aktif != "Semua":
            produk_list = produk_list[produk_list["kategori"] == st.session_state.kategori_aktif]
        if cari:
            produk_list = produk_list[
                produk_list["nama_produk"].str.contains(cari, case=False, na=False)
            ]

        # Grid kartu produk (3 kolom agar rapi di layar desktop & tablet)
        kolom_grid = st.columns(3)
        for idx, (_, row) in enumerate(produk_list.iterrows()):
            col = kolom_grid[idx % 3]
            with col:
                inisial = buat_inisial(row["nama_produk"])
                st.markdown(
                    f'<div class="produk-inisial">{inisial}</div>'
                    f'<div class="produk-nama">{row["nama_produk"]}</div>'
                    f'<div class="produk-harga">Rp {int(row["harga_jual"]):,}</div>'.replace(",", "."),
                    unsafe_allow_html=True,
                )
                if st.button("Tambah", key=f"add_{row['id_produk']}", use_container_width=True):
                    pid = row["id_produk"]
                    if pid in st.session_state.keranjang:
                        st.session_state.keranjang[pid]["qty"] += 1
                    else:
                        st.session_state.keranjang[pid] = {
                            "nama": row["nama_produk"],
                            "harga": int(row["harga_jual"]),
                            "qty": 1,
                        }
                    st.rerun()

        # Tombol filter kategori di bagian bawah seperti tampilan PoS referensi
        st.markdown("---")
        daftar_kategori = ["Semua"] + sorted(hpp_df["kategori"].unique().tolist())
        kat_cols = st.columns(len(daftar_kategori))
        for i, kat in enumerate(daftar_kategori):
            tipe = "primary" if st.session_state.kategori_aktif == kat else "secondary"
            if kat_cols[i].button(kat, key=f"kat_{kat}", type=tipe, use_container_width=True):
                st.session_state.kategori_aktif = kat
                st.rerun()

    with kanan:
        st.markdown("### Detail Pesanan")
        t1, t2, t3 = st.columns(3)
        if t1.button("Pelanggan", use_container_width=True):
            st.session_state.nama_pelanggan = "Member Queen"
        if t2.button("Manual", use_container_width=True):
            st.session_state.nama_pelanggan = "Pesanan Manual"
        if t3.button("Bersihkan", use_container_width=True):
            st.session_state.keranjang = {}
            st.rerun()

        st.caption(f"Pelanggan: {st.session_state.nama_pelanggan}")
        st.markdown("---")

        total_tagihan = 0
        if not st.session_state.keranjang:
            st.info("Ups, Keranjang Kosong!")
        else:
            for pid, item in list(st.session_state.keranjang.items()):
                subtotal = item["harga"] * item["qty"]
                total_tagihan += subtotal
                b1, b2, b3 = st.columns([2, 1, 1])
                b1.write(f"**{item['nama']}**  \nRp {subtotal:,}".replace(",", "."))
                b2.write(f"x{item['qty']}")
                if b3.button("−", key=f"kurang_{pid}"):
                    if item["qty"] > 1:
                        st.session_state.keranjang[pid]["qty"] -= 1
                    else:
                        del st.session_state.keranjang[pid]
                    st.rerun()

        st.markdown("---")
        st.markdown(f"**Total Tagihan: Rp {total_tagihan:,}**".replace(",", "."))
        a1, a2 = st.columns(2)
        if a1.button("Simpan", use_container_width=True):
            st.warning("Pesanan sementara disimpan.")
        if a2.button("Bayar", type="primary", use_container_width=True):
            if total_tagihan == 0:
                st.warning("Tambahkan produk ke keranjang terlebih dahulu.")
            else:
                baru = []
                nomor_awal = len(penjualan_df) + 1
                for idx, (pid, item) in enumerate(st.session_state.keranjang.items()):
                    baru.append({
                        "id_transaksi": f"TRX-{nomor_awal + idx:04d}",
                        "tanggal": str(date.today()),
                        "id_produk": pid,
                        "nama_produk": item["nama"],
                        "qty": item["qty"],
                        "harga_satuan": item["harga"],
                        "total_penjualan": item["harga"] * item["qty"],
                        "metode_bayar": "QRIS",
                        "pelanggan": st.session_state.nama_pelanggan,
                    })
                penjualan_baru = pd.concat([penjualan_df, pd.DataFrame(baru)], ignore_index=True)
                penjualan_baru.to_csv(os.path.join(DATA_DIR, "penjualan.csv"), index=False)
                st.session_state.keranjang = {}
                st.success("Pembayaran berhasil dicatat ke penjualan.csv!")
                st.rerun()

# =========================================================
# HALAMAN 3: INVENTORY DENGAN LOGIKA FEFO
# =========================================================
elif menu == "Inventory (FEFO)":
    st.header("Manajemen Inventory — Metode FEFO")
    st.caption("Stok diurutkan berdasarkan tanggal kadaluarsa terdekat (ascending).")

    fefo_df = stok_df.copy()
    fefo_df["tgl_kadaluarsa_dt"] = pd.to_datetime(fefo_df["tgl_kadaluarsa"])
    fefo_df = fefo_df.sort_values("tgl_kadaluarsa_dt", ascending=True).reset_index(drop=True)
    fefo_df["sisa_hari"] = (fefo_df["tgl_kadaluarsa_dt"] - pd.Timestamp(date.today())).dt.days

    # Tampilkan peringatan merah untuk sisa_hari < 2
    kritis = fefo_df[fefo_df["sisa_hari"] < 2]
    if not kritis.empty:
        daftar_kritis = ", ".join(kritis["nama_bahan"].tolist())
        st.error(f"HARUS DIPAKAI HARI INI — Bahan kritis (< 2 hari): {daftar_kritis}")

    # Pewarnaan baris: merah jika sisa_hari < 2, kuning jika < 5 hari
    def warnai_baris_fefo(row):
        if row["sisa_hari"] < 2:
            return ["background-color: #FFCDD2; color: #7F0000; font-weight: 600"] * len(row)
        if row["sisa_hari"] < 5:
            return ["background-color: #FFF9C4; color: #6D4C00; font-weight: 600"] * len(row)
        return [""] * len(row)

    kolom_tampil = [
        "id_batch",
        "nama_bahan",
        "jumlah_stok",
        "satuan",
        "tgl_kadaluarsa",
        "sisa_hari",
        "status_stok",
    ]
    st.dataframe(
        fefo_df[kolom_tampil].style.apply(warnai_baris_fefo, axis=1),
        use_container_width=True,
        hide_index=True,
    )

# =========================================================
# HALAMAN 4: PEMASOK & BAHAN BAKU
# =========================================================
elif menu == "Pemasok & Bahan Baku":
    st.header("Data Pemasok & Bahan Baku")
    st.subheader("Daftar Pemasok")
    st.dataframe(supplier_df, use_container_width=True, hide_index=True)
    st.subheader("Daftar Bahan Baku")
    st.dataframe(bahan_df, use_container_width=True, hide_index=True)

# =========================================================
# HALAMAN 5: RESEP & BILL OF MATERIALS (BOM)
# =========================================================
else:
    st.header("Resep Produk & Bill of Materials (BOM)")
    st.dataframe(resep_df, use_container_width=True, hide_index=True)
    st.subheader("Ringkasan HPP per Produk")
    st.dataframe(hpp_df, use_container_width=True, hide_index=True)
