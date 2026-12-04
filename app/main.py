"""Dasbor Analitik Ranah Rasa — Visualisasi Data (DIF61143).
Jalankan dari root proyek:  .venv/bin/streamlit run app/main.py
Data: data/clean/ (seed 42, 17-30 Nov 2026, 720 order).
Halaman: Overview, Orders, Tables, Kitchen, Inventory, Sales/Reports,
Food Cost & Profit. Filter: tanggal, cabang, channel, kategori menu.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
MARUN = "#7A1E1E"
KUNYIT = "#E9A426"
HIJAU = "#2E6B3A"
MERAH = "#B91C1C"
ABU = "#6B7280"

st.set_page_config(page_title="Ranah Rasa — Dasbor Analitik",
                   page_icon="🍛", layout="wide")


@st.cache_data
def load_data():
    d = {}
    for name in ["branches", "menu", "tables", "orders", "order_items",
                 "inventory", "feedback", "waste"]:
        d[name] = pd.read_csv(BASE / "data" / "clean" / f"{name}.csv")
    d["orders"]["tanggal"] = pd.to_datetime(d["orders"]["tanggal"])
    d["orders"]["jam_int"] = d["orders"]["jam"].str[:2].astype(int)
    d["waste"]["tanggal"] = pd.to_datetime(d["waste"]["tanggal"])
    d["menu"]["margin_pct"] = ((d["menu"]["harga_jual"] - d["menu"]["food_cost"])
                               / d["menu"]["harga_jual"] * 100)
    return d


data = load_data()
orders_all, items_all = data["orders"], data["order_items"]
menu, branches = data["menu"], data["branches"]

# ---------------- Sidebar: filter ----------------
st.sidebar.title("🍛 Ranah Rasa")
st.sidebar.caption("Raso Minang, Cepat Disajikan")
st.sidebar.markdown("---")
page = st.sidebar.radio("Halaman", ["Overview", "Orders", "Tables", "Kitchen",
                                    "Inventory", "Sales / Reports",
                                    "Food Cost & Profit"])
st.sidebar.markdown("---")
st.sidebar.subheader("Filter")
dmin, dmax = orders_all.tanggal.min(), orders_all.tanggal.max()
tgl = st.sidebar.date_input("Tanggal", value=(dmin.date(), dmax.date()),
                            min_value=dmin.date(), max_value=dmax.date())
cabang_opt = st.sidebar.multiselect("Cabang", branches.branch_id.tolist(),
                                    default=branches.branch_id.tolist(),
                                    format_func=lambda b: branches.set_index("branch_id").loc[b, "nama"])
channel_opt = st.sidebar.multiselect("Channel", ["dine-in", "takeaway", "delivery"],
                                     default=["dine-in", "takeaway", "delivery"])
kat_opt = st.sidebar.multiselect("Kategori menu", sorted(menu.kategori.unique()),
                                 default=sorted(menu.kategori.unique()))

if isinstance(tgl, tuple) and len(tgl) == 2:
    t0, t1 = pd.to_datetime(tgl[0]), pd.to_datetime(tgl[1])
else:
    t0 = t1 = pd.to_datetime(tgl)
mask = ((orders_all.tanggal >= t0) & (orders_all.tanggal <= t1)
        & orders_all.branch_id.isin(cabang_opt)
        & orders_all.channel.isin(channel_opt))
if set(kat_opt) != set(menu.kategori.unique()):
    menu_ids = menu[menu.kategori.isin(kat_opt)].menu_id
    order_dengan_kat = items_all[items_all.menu_id.isin(menu_ids)].order_id.unique()
    mask &= orders_all.order_id.isin(order_dengan_kat)
orders = orders_all[mask].copy()
items = items_all[items_all.order_id.isin(orders.order_id)].copy()
feedback = data["feedback"][data["feedback"].order_id.isin(orders.order_id)].copy()
waste = data["waste"][(data["waste"].tanggal >= t0) & (data["waste"].tanggal <= t1)].copy()
st.sidebar.markdown("---")
st.sidebar.caption(f"Menampilkan {len(orders)} dari 720 order • "
                   f"{t0.date()} s.d. {t1.date()}")

# ---------------- KPI & insight ----------------
rev = int(orders.total_harga.sum())
cost = int(orders.food_cost_total.sum())
n_order = len(orders)
prep_mean = float(orders.waktu_persiapan_menit.mean()) if n_order else 0.0
delay_pct = float(orders.terlambat.mean() * 100) if n_order else 0.0
margin = (rev - cost) / rev * 100 if rev else 0.0
waste_pct = (waste.terbuang_porsi.sum() / waste.dimasak_porsi.sum() * 100
             if waste.dimasak_porsi.sum() else 0.0)
dine = orders[orders.channel == "dine-in"]
tot_meja = int(branches[branches.branch_id.isin(cabang_opt)].jumlah_meja.sum())
if len(dine) and tot_meja:
    occ = (dine.groupby(["tanggal", "branch_id"]).table_id.nunique()
           .groupby("branch_id").mean())
    occ_pct = float((occ / branches.set_index("branch_id").jumlah_meja).mean() * 100)
else:
    occ_pct = 0.0


def insight_rules():
    """5 aturan bisnis Bab I.7, dievaluasi pada data terfilter."""
    out = []
    mm = items.merge(menu, on="menu_id")
    mm["rev_item"] = mm.qty * mm.harga_jual
    g = mm.groupby("nama").agg(rev=("rev_item", "sum"))
    g["margin"] = mm.groupby("nama").apply(
        lambda x: (x.rev_item.sum() - (x.qty * x.food_cost).sum()) / x.rev_item.sum() * 100,
        include_groups=False)
    rendah = g[g.margin < 25]
    if len(rendah):
        out.append(("🔴", "Low Margin Alert",
                    f"{len(rendah)} menu bermargin < 25%: "
                    + ", ".join(f"{i} ({m:.1f}%)" for i, m in rendah.margin.items())
                    + ". Evaluasi harga / food cost."))
    if delay_pct > 10:
        out.append(("🔴", "Delay Spike Alert",
                    f"Pesanan terlambat {delay_pct:.1f}% (> 10%). "
                    "Tambah staf dapur jam 11.30–13.30."))
    kritis = data["inventory"][data["inventory"].stok < data["inventory"].stok_minimum]
    if len(kritis):
        out.append(("🟠", "Critical Stock Alert",
                    "Stok di bawah minimum: "
                    + ", ".join(f"{r.nama_bahan} ({r.stok}/{r.stok_minimum} {r.satuan})"
                                for r in kritis.itertuples())
                    + ". Pesan hari ini."))
    if waste_pct > 5:
        out.append(("🟠", "High Waste Alert",
                    f"Food waste {waste_pct:.1f}% (> 5%). "
                    "Kurangi jumlah masak lauk 10–15%."))
    if occ_pct < 60:
        out.append(("🟡", "Low Occupancy Alert",
                    f"Okupansi {occ_pct:.1f}% (< 60%). "
                    "Aktifkan promo jam sepi 15.00–17.00."))
    if not out:
        out.append(("🟢", "Semua normal",
                    "Tidak ada aturan insight yang terpicu pada filter saat ini."))
    return out


def kpi_row():
    c = st.columns(6)
    c[0].metric("Total Revenue", f"Rp {rev/1e6:.1f} jt")
    c[1].metric("Total Orders", f"{n_order}")
    c[2].metric("Rata-rata Persiapan", f"{prep_mean:.1f} mnt")
    c[3].metric("Pesanan Terlambat", f"{delay_pct:.1f}%")
    c[4].metric("Okupansi Meja", f"{occ_pct:.1f}%")
    c[5].metric("Profit Margin", f"{margin:.1f}%")
    st.caption(f"Food waste pada periode terfilter: {waste_pct:.1f}% "
               f"(target < 5%) • Rata-rata order Rp "
               f"{rev/max(n_order,1):,.0f}".replace(",", "."))


def panel_insight():
    st.subheader("💡 Panel Insight Otomatis")
    for icon, judul, isi in insight_rules():
        msg = f"{icon} **{judul}** — {isi}"
        if icon in ("🔴", "🟠"):
            st.warning(msg)
        else:
            st.info(msg)


# ---------------- Halaman ----------------
st.title(f"Ranah Rasa — {page}")
st.caption("Dasbor Analitik Restoran • Visualisasi Data (DIF61143) • "
           "Data sintetis 17–30 Nov 2026")

if page == "Overview":
    kpi_row()
    panel_insight()
    c1, c2 = st.columns(2)
    with c1:
        harian = orders.groupby("tanggal", as_index=False).agg(
            revenue=("total_harga", "sum"))
        fig = px.line(harian, x="tanggal", y="revenue", markers=True,
                      title="Tren Revenue Harian",
                      color_discrete_sequence=[MARUN])
        fig.update_traces(marker=dict(color=KUNYIT, size=8,
                                      line=dict(color=MARUN, width=1.5)))
        st.plotly_chart(fig, width="stretch")
    with c2:
        per_br = orders.groupby("branch_id").total_harga.sum().reset_index()
        per_br["nama"] = per_br.branch_id.map(
            branches.set_index("branch_id").nama)
        fig = px.bar(per_br, x="nama", y="total_harga",
                     title="Revenue per Cabang",
                     color_discrete_sequence=[MARUN])
        st.plotly_chart(fig, width="stretch")
    c1, c2 = st.columns(2)
    with c1:
        jam_c = orders.groupby("jam_int").size().reset_index(name="n")
        fig = px.bar(jam_c, x="jam_int", y="n", title="Order per Jam (WIB)",
                     color_discrete_sequence=[MARUN])
        st.plotly_chart(fig, width="stretch")
    with c2:
        bstat = orders.groupby("branch_id").agg(
            revenue=("total_harga", "sum"), n=("order_id", "count")).reset_index()
        bmap = branches.merge(bstat, on="branch_id")
        fig = px.scatter_map(bmap, lat="latitude", lon="longitude",
                             size="revenue", hover_name="nama",
                             map_style="open-street-map", zoom=7,
                             center={"lat": -0.55, "lon": 100.45},
                             title="Peta Cabang (ukuran = revenue)")
        st.plotly_chart(fig, width="stretch")

elif page == "Orders":
    kpi_row()
    st.subheader("Daftar Order (terfilter)")
    st.dataframe(orders.sort_values("tanggal", ascending=False),
                 width="stretch", height=350)
    c1, c2 = st.columns(2)
    with c1:
        fig = px.pie(orders, names="channel", values="total_harga",
                     title="Revenue per Channel",
                     color_discrete_sequence=[MARUN, KUNYIT, HIJAU])
        st.plotly_chart(fig, width="stretch")
    with c2:
        fig = px.histogram(orders, x="waktu_persiapan_menit", nbins=18,
                           title="Distribusi Waktu Persiapan (menit)",
                           color_discrete_sequence=[MARUN])
        fig.add_vline(x=20, line_dash="dash", line_color=MERAH,
                      annotation_text="Batas terlambat 20 mnt")
        st.plotly_chart(fig, width="stretch")

elif page == "Tables":
    kpi_row()
    st.subheader("Okupansi Meja per Jam × Cabang")
    st.caption("Nilai = rata-rata per hari, % meja berbeda yang terpakai pada jam itu. "
               "Definisi ini berbeda dengan KPI okupansi harian (49,4%).")
    rows = []
    for (br, h), grp in dine.groupby(["branch_id", "jam_int"]):
        per_hari = grp.groupby("tanggal").table_id.nunique()
        tot = int(branches.set_index("branch_id").loc[br, "jumlah_meja"])
        rows.append({"Cabang": br, "Jam": h,
                     "Okupansi %": round(per_hari.mean() / tot * 100, 1)})
    heat = pd.DataFrame(rows).pivot(index="Cabang", columns="Jam",
                                    values="Okupansi %") if rows else pd.DataFrame()
    if not heat.empty:
        fig = px.imshow(heat, text_auto=".1f", aspect="auto",
                        color_continuous_scale=[[0, "#FFF6E5"], [0.5, KUNYIT],
                                                [1, MARUN]],
                        title="Heatmap Okupansi per Jam")
        st.plotly_chart(fig, width="stretch")
    st.subheader("Daftar Meja")
    st.dataframe(data["tables"], width="stretch", height=300)

elif page == "Kitchen":
    kpi_row()
    panel_insight()
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(orders, x="branch_id", y="waktu_persiapan_menit",
                     title="Waktu Persiapan per Cabang",
                     color_discrete_sequence=[MARUN])
        fig.add_hline(y=20, line_dash="dash", line_color=MERAH)
        st.plotly_chart(fig, width="stretch")
    with c2:
        wmenu = waste.merge(menu[["menu_id", "nama"]], on="menu_id")
        wsum = wmenu.groupby("nama").agg(
            dimasak=("dimasak_porsi", "sum"),
            terbuang=("terbuang_porsi", "sum")).reset_index()
        wsum["waste %"] = wsum.terbuang / wsum.dimasak * 100
        fig = px.bar(wsum.sort_values("waste %", ascending=False),
                     x="nama", y="waste %", title="Food Waste per Lauk (%)",
                     color_discrete_sequence=[KUNYIT])
        st.plotly_chart(fig, width="stretch")
    st.subheader("Order Terlambat (> 20 menit)")
    st.dataframe(orders[orders.terlambat].sort_values(
        "waktu_persiapan_menit", ascending=False),
        width="stretch", height=300)

elif page == "Inventory":
    panel_insight()
    inv = data["inventory"].copy()
    inv["status"] = np.where(inv.stok < inv.stok_minimum, "🔴 KRITIS",
                             np.where(inv.stok < inv.stok_minimum * 1.5,
                                      "🟡 Waspada", "🟢 Aman"))
    st.subheader("Stok Bahan")
    st.dataframe(inv, width="stretch", height=400)
    st.metric("Bahan di bawah stok minimum",
              int((inv.stok < inv.stok_minimum).sum()))
    st.metric("Food waste periode terfilter", f"{waste_pct:.1f}%")

elif page == "Sales / Reports":
    kpi_row()
    mm = items.merge(menu, on="menu_id")
    mm["rev"] = mm.qty * mm.harga_jual
    g = mm.groupby("nama", as_index=False).agg(revenue=("rev", "sum"),
                                               qty=("qty", "sum"))
    g = g.sort_values("revenue", ascending=False)
    fig = px.bar(g, x="nama", y="revenue", title="Revenue per Menu",
                 color_discrete_sequence=[MARUN])
    st.plotly_chart(fig, width="stretch")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Word Cloud Ulasan")
        st.image(str(BASE / "reports" / "charts" / "V-01_wordcloud_ulasan.png"),
                 caption="Kata paling sering di 314 ulasan (V-01)")
        st.metric("Rating rata-rata", f"{feedback.rating.mean():.2f}"
                  if len(feedback) else "-")
    with c2:
        st.subheader("Distribusi Rating")
        if len(feedback):
            fig = px.histogram(feedback, x="rating", nbins=5,
                               title="Rating Pelanggan (1–5)",
                               color_discrete_sequence=[HIJAU])
            st.plotly_chart(fig, width="stretch")
        st.dataframe(feedback.groupby("branch_id").rating.mean().round(2)
                     .rename("rating rata-rata"), width="stretch")

elif page == "Food Cost & Profit":
    kpi_row()
    panel_insight()
    mm = items.merge(menu, on="menu_id")
    mm["rev"] = mm.qty * mm.harga_jual
    mm["cst"] = mm.qty * mm.food_cost
    g = mm.groupby(["nama", "harga_jual"], as_index=False).agg(
        revenue=("rev", "sum"), cost=("cst", "sum"))
    g["margin %"] = (g.revenue - g.cost) / g.revenue * 100
    g = g.sort_values("margin %")
    fig = px.bar(g, x="nama", y="margin %", title="Margin per Menu (%)",
                 color="margin %",
                 color_continuous_scale=[[0, MERAH], [0.4, KUNYIT], [1, HIJAU]])
    fig.add_hline(y=25, line_dash="dash", line_color=MERAH,
                  annotation_text="Batas margin 25%")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(g.sort_values("revenue", ascending=False),
                 width="stretch")
    fb_menu = feedback.merge(items, on="order_id").merge(
        menu[["menu_id", "nama", "harga_jual"]], on="menu_id")
    r = fb_menu.groupby(["nama", "harga_jual"], as_index=False).agg(
        rating=("rating", "mean"), qty=("qty", "sum"))
    fig = px.scatter(r, x="harga_jual", y="rating", size="qty",
                     hover_name="nama",
                     title="Harga vs Rating per Menu (V-06, ukuran = qty)",
                     color_discrete_sequence=[MARUN])
    st.plotly_chart(fig, width="stretch")
    st.caption("Catatan: rating adalah per order, diteruskan ke semua menu di "
               "order itu — angka per menu adalah pendekatan (lihat Bab VI).")
