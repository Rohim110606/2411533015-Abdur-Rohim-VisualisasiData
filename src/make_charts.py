"""Membuat 8 visualisasi Ranah Rasa (V-01..V-08) — Bab VI.3-VI.5.
Jalankan dari root proyek dengan venv:  .venv/bin/python src/make_charts.py
Output: reports/charts/V-01_...png (+ .html interaktif untuk grafik Plotly).
Palet brand: marun #7A1E1E, kunyit #E9A426, krem #FFF6E5, hijau #2E6B3A.
"""
import re
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from wordcloud import WordCloud

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "reports" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

MARUN = "#7A1E1E"; KUNYIT = "#E9A426"; KREM = "#FFF6E5"
HIJAU = "#2E6B3A"; MERAH = "#B91C1C"; ABU = "#6B7280"; TEKS = "#1F2937"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": ABU,
                     "axes.labelcolor": TEKS, "text.color": TEKS,
                     "xtick.color": TEKS, "ytick.color": TEKS})
sns.set_theme(style="whitegrid", palette=[MARUN, KUNYIT, HIJAU])

orders = pd.read_csv(BASE / "data/clean/orders.csv")
items = pd.read_csv(BASE / "data/clean/order_items.csv")
menu = pd.read_csv(BASE / "data/clean/menu.csv")
feedback = pd.read_csv(BASE / "data/clean/feedback.csv")
branches = pd.read_csv(BASE / "data/clean/branches.csv")
waste = pd.read_csv(BASE / "data/clean/waste.csv")
orders["tanggal"] = pd.to_datetime(orders["tanggal"])
orders["jam_int"] = orders["jam"].str[:2].astype(int)

def save_plotly(fig, name, title):
    # Jangan timpa judul kaya (dengan <sup>) yang sudah dipasang di figure.
    if not (fig.layout.title and fig.layout.title.text):
        fig.update_layout(title=title)
    fig.update_layout(font=dict(color=TEKS),
                      plot_bgcolor="white", paper_bgcolor="white")
    fig.write_html(str(OUT / f"{name}.html"), include_plotlyjs="cdn")
    fig.write_image(str(OUT / f"{name}.png"), width=1400, height=850, scale=1)
    print(f"{name}.png + .html ok")

# ---------- V-01 Word cloud ulasan (kualitatif, PB-06) ----------
STOP = set("""yang dan di ke dari ini itu untuk dengan pada adalah sebagai juga
saya kami kita kamu dia mereka atau tapi kalau karena saat pas banget
sudah masih belum ada tidak tidaknya nya kah lah pun per""".split())
words = []
for t in feedback["ulasan"].dropna():
    words += [w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 2]
freq = Counter(words)
print("V-01 kata teratas:", freq.most_common(12))
def warna(word, **kw):
    return np.random.choice([MARUN, KUNYIT, HIJAU, "#8A3324"])
wc = WordCloud(width=1400, height=850, background_color="white",
               colormap="Reds", color_func=warna, max_words=80,
               collocations=False).generate_from_frequencies(freq)
fig, ax = plt.subplots(figsize=(14, 8.5))
ax.imshow(wc, interpolation="bilinear"); ax.axis("off")
ax.set_title("V-01 — Kata yang Paling Sering Muncul di Ulasan Pelanggan\n(n = 314 ulasan, 17–30 Nov 2026)",
             fontsize=15, color=MARUN, weight="bold", pad=16)
fig.tight_layout(); fig.savefig(OUT / "V-01_wordcloud_ulasan.png", dpi=130,
                                facecolor="white"); plt.close(fig)
print("V-01 ok — kata teratas:", freq.most_common(5))

# ---------- V-02 Diagram alur proses pesanan (kualitatif, PB-04) ----------
fig, ax = plt.subplots(figsize=(14, 7.4)); ax.set_xlim(0, 14); ax.set_ylim(0, 7.4)
ax.axis("off")
ax.set_title("V-02 — Alur Proses Pesanan: Masuk hingga Pembayaran",
             fontsize=15, color=MARUN, weight="bold", pad=14)
steps = [
    (0.5, 5.7, "1. Pelanggan\nmemesan", MARUN),
    (3.0, 5.7, "2. Kasir input\norder + meja", MARUN),
    (5.5, 5.7, "3. Dapur terima\norder", MARUN),
    (8.0, 5.7, "4. Masak per\nstasiun", KUNYIT),
    (10.5, 5.7, "5. Cek kualitas\n& plating", KUNYIT),
    (10.5, 3.1, "6. Saji ke\nmeja", HIJAU),
    (8.0, 3.1, "7. Pelanggan\nmakan", HIJAU),
    (5.5, 3.1, "8. Bayar di\nkasir", HIJAU),
    (3.0, 3.1, "9. Ulasan /\nfeedback", ABU),
]
for i, (x, y, txt, col) in enumerate(steps):
    ax.text(x + 1.0, y + 0.55, txt, ha="center", va="center", fontsize=10,
            color="white" if col != KUNYIT else TEKS, weight="bold",
            bbox=dict(boxstyle="round,pad=0.45", facecolor=col, edgecolor="none"))
    if i < 4:
        ax.annotate("", xy=(x + 2.35, y + 0.55), xytext=(x + 2.05, y + 0.55),
                    arrowprops=dict(arrowstyle="->", color=TEKS, lw=1.6))
    elif i == 4:
        ax.annotate("", xy=(11.5, 4.25), xytext=(11.5, 5.55),
                    arrowprops=dict(arrowstyle="->", color=TEKS, lw=1.6))
    elif 5 <= i < 8:
        ax.annotate("", xy=(x - 0.35, y + 0.55), xytext=(x - 0.05, y + 0.55),
                    arrowprops=dict(arrowstyle="->", color=TEKS, lw=1.6))
    # Langkah 9 tidak dipanah kembali ke langkah 2: ulasan adalah masukan
    # perbaikan layanan, bukan bagian dari alur satu order yang sama.
ax.text(7, 1.7, "Cabang keputusan: bila lauk habis → kasir tawarkan pengganti (langkah 2)  •  "
                "Batas terlambat: persiapan > 20 menit (langkah 4)",
        ha="center", fontsize=10, style="italic", color=ABU)
ax.text(7, 1.0, "Ulasan (langkah 9) menjadi masukan perbaikan layanan untuk kunjungan berikutnya  •  "
                "Stasiun: Dapur Utama (lauk & nasi)  •  Bar/Minuman (teh, jeruk, kopi)",
        ha="center", fontsize=10, color=TEKS)
fig.tight_layout(); fig.savefig(OUT / "V-02_alur_pesanan.png", dpi=130,
                                facecolor="white"); plt.close(fig)
print("V-02 ok")

# ---------- V-03 Bar revenue & margin per menu (kuantitatif, PB-01) ----------
mm = items.merge(menu, on="menu_id")
mm["rev"] = mm.qty * mm.harga_jual
g = mm.groupby(["menu_id", "nama", "harga_jual"], as_index=False).agg(
    revenue=("rev", "sum"), qty=("qty", "sum"))
g = g.merge(menu[["menu_id", "margin_pct"]], on="menu_id")
g = g.sort_values("revenue", ascending=True)
g["warna"] = np.where(g.margin_pct < 25, MERAH, MARUN)
fig = go.Figure(go.Bar(x=g.revenue, y=g.nama, orientation="h",
                       marker_color=g.warna, text=g.margin_pct.round(1).astype(str) + "% margin",
                       textposition="outside"))
fig.add_vline(x=0, line_width=1, line_color=ABU)
fig.update_xaxes(range=[0, 19_500_000])  # ruang untuk label margin di ujung bar terpanjang
fig.update_layout(xaxis_title="Revenue 14 hari (Rp)", yaxis_title="",
                  title="V-03 — Revenue per Menu, dengan Margin di Label<br>"
                        "<sup>Merah = margin &lt; 25% (Rendang, Dendeng). "
                        "Rendang: revenue terbesar tapi margin hanya 22,5%.</sup>")
save_plotly(fig, "V-03_revenue_margin_menu",
            "V-03 — Revenue per Menu dan Margin")

# ---------- V-04 Tren harian + histogram jam (kuantitatif, PB-02) ----------
harian = orders.groupby("tanggal", as_index=False).agg(
    revenue=("total_harga", "sum"), n=("order_id", "count"))
jam_c = orders.groupby("jam_int").size().reset_index(name="n")
fig = make_subplots(rows=2, cols=1, shared_xaxes=False,
                    subplot_titles=("Tren revenue harian (Rp) — akhir pekan lebih tinggi",
                                    "Jumlah order per jam — puncak jam 12, sepi jam 15–16"))
fig.add_trace(go.Scatter(x=harian.tanggal, y=harian.revenue, mode="lines+markers",
                         line=dict(color=MARUN, width=3),
                         marker=dict(size=8, color=KUNYIT, line=dict(color=MARUN, width=1.5)),
                         name="Revenue"), row=1, col=1)
fig.add_trace(go.Bar(x=jam_c.jam_int, y=jam_c.n, marker_color=MARUN, name="Order"), row=2, col=1)
fig.update_xaxes(title_text="Tanggal", row=1, col=1)
fig.update_xaxes(title_text="Jam (WIB)", row=2, col=1)
fig.update_yaxes(title_text="Rp", row=1, col=1)
fig.update_yaxes(title_text="Order", row=2, col=1)
save_plotly(fig, "V-04_tren_harian_jam", "V-04 — Tren Revenue Harian dan Pola Jam Order<br>"
            "<sup>Akhir pekan lebih tinggi; puncak jam 12, sepi jam 15–16.</sup>")

# ---------- V-05 Histogram + box plot waktu persiapan (kuantitatif, PB-04) ----------
# Koreksi pemetaan: di Bab I tertulis PB-07, yang benar PB-04 (keterlambatan dapur).
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
sns.histplot(data=orders, x="waktu_persiapan_menit", bins=18, kde=True,
             color=MARUN, ax=axes[0])
axes[0].axvline(20, color=MERAH, ls="--", lw=2, label="Batas terlambat (20 mnt)")
axes[0].axvline(16.9, color=KUNYIT, ls="-", lw=2, label="Rata-rata 16,9 mnt")
axes[0].set_title("Distribusi waktu persiapan", weight="bold", color=MARUN)
axes[0].set_xlabel("Waktu persiapan (menit)"); axes[0].legend()
sns.boxplot(data=orders, x="branch_id", y="waktu_persiapan_menit",
            hue="branch_id", palette=[MARUN, KUNYIT, HIJAU], legend=False, ax=axes[1])
axes[1].axhline(20, color=MERAH, ls="--", lw=1.5)
axes[1].set_title("Waktu persiapan per cabang", weight="bold", color=MARUN)
axes[1].set_xlabel("Cabang (BR-01 Padang, BR-02 Bukittinggi, BR-03 Payakumbuh)")
axes[1].set_ylabel("Waktu persiapan (menit)")
fig.suptitle("V-05 — Waktu Persiapan: Sebagian Besar di Bawah 20 Menit, Ekor Panjang ke Kanan",
             fontsize=14, color=MARUN, weight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(OUT / "V-05_hist_box_prep.png", dpi=130, facecolor="white"); plt.close(fig)
print("V-05 ok — prep mean 16,9, median 16, terlambat 11,7%")

# ---------- V-06 Scatter harga vs rating per menu (kuantitatif, PB-10) ----------
# Rating adalah per order, bukan per menu: rating order diteruskan ke semua
# menu di order itu (pendekatan, dicatat sebagai keterbatasan di Bab VI).
fb_menu = feedback.merge(items, on="order_id").merge(
    menu[["menu_id", "nama", "harga_jual", "margin_pct"]], on="menu_id")
r = fb_menu.groupby(["menu_id", "nama", "harga_jual", "margin_pct"], as_index=False).agg(
    rating=("rating", "mean"), n=("rating", "count"), qty=("qty", "sum"))
r["warna"] = np.where(r.margin_pct < 25, MERAH, MARUN)
fig, ax = plt.subplots(figsize=(12, 7))
sns.scatterplot(data=r, x="harga_jual", y="rating", size="qty", sizes=(120, 900),
                hue="warna", palette={"#B91C1C": MERAH, "#7A1E1E": MARUN},
                legend=False, ax=ax, edgecolor="white", linewidth=1)
for _, row in r.iterrows():
    ax.annotate(row.nama, (row.harga_jual, row.rating), fontsize=9,
                xytext=(6, 4), textcoords="offset points")
ax.set_xlabel("Harga jual (Rp)"); ax.set_ylabel("Rating rata-rata (1–5, dari order yang memuat menu itu)")
ax.set_title("V-06 — Harga vs Rating per Menu\n(ukuran titik = qty terjual; merah = margin < 25%)",
             fontsize=14, color=MARUN, weight="bold")
ax.set_ylim(3.9, 4.7); ax.grid(True, alpha=0.3)
fig.tight_layout(); fig.savefig(OUT / "V-06_scatter_harga_rating.png", dpi=130,
                                facecolor="white"); plt.close(fig)
print("V-06 ok — korelasi harga-rating:", round(r.harga_jual.corr(r.rating), 2))
r.to_csv(OUT / "V-06_rating_per_menu.csv", index=False)

# ---------- V-07 Heatmap okupansi per jam × cabang (kuantitatif, PB-05) ----------
# Okupansi jam = rata-rata per hari (% meja berbeda yang terpakai pada jam itu).
dine = orders[orders.channel == "dine-in"]
tot_meja = {"BR-01": 18, "BR-02": 12, "BR-03": 10}
rows = []
for (br, h), grp in dine.groupby(["branch_id", "jam_int"]):
    per_hari = grp.groupby("tanggal").table_id.nunique()
    rows.append({"branch_id": br, "jam": h,
                 "okupansi_pct": per_hari.mean() / tot_meja[br] * 100,
                 "order_per_hari": len(grp) / 14})
heat = pd.DataFrame(rows).pivot(index="branch_id", columns="jam", values="okupansi_pct")
fig = go.Figure(go.Heatmap(z=heat.values, x=[f"{c:02d}.00" for c in heat.columns],
                           y=["Padang (BR-01)", "Bukittinggi (BR-02)", "Payakumbuh (BR-03)"],
                           colorscale=[[0, "#FFF6E5"], [0.5, "#E9A426"], [1, "#7A1E1E"]],
                           colorbar=dict(title="Meja terpakai (%)"),
                           text=np.round(heat.values, 1), texttemplate="%{text}%"))
fig.update_layout(xaxis_title="Jam (WIB)", title="V-07 — Okupansi Meja per Jam × Cabang<br>"
                  "<sup>Rata-rata per hari, % meja berbeda yang terpakai pada jam itu. "
                  "Puncak jam 12; jam 15–16 hampir kosong.</sup>")
save_plotly(fig, "V-07_heatmap_okupansi", "V-07 — Okupansi Meja per Jam dan Cabang<br>"
            "<sup>Rata-rata per hari, % meja berbeda yang terpakai pada jam itu. "
            "Puncak jam 12; jam 15–16 hampir kosong.</sup>")
heat.to_csv(OUT / "V-07_okupansi_per_jam.csv")

# ---------- V-08 Peta cabang (geografis, PB-03) ----------
bstat = orders.groupby("branch_id").agg(revenue=("total_harga", "sum"),
                                        n=("order_id", "count")).reset_index()
bmap = branches.merge(bstat, on="branch_id")
bmap = bmap.merge(feedback.groupby("branch_id").rating.mean().rename("rating"),
                  on="branch_id")
bmap["label"] = (bmap.nama + "<br>Revenue Rp " +
                 (bmap.revenue / 1e6).round(1).astype(str) + " jt<br>" +
                 bmap.n.astype(str) + " order • rating " +
                 bmap.rating.round(2).astype(str))
fig = px.scatter_map(bmap, lat="latitude", lon="longitude", size="revenue",
                     color="rating", color_continuous_scale=[[0, KUNYIT], [1, MARUN]],
                     hover_name="nama", hover_data={"latitude": False, "longitude": False,
                                                    "revenue": True, "n": True, "rating": ":.2f"},
                     map_style="open-street-map", zoom=7,
                     center={"lat": -0.55, "lon": 100.45}, size_max=55)
fig.update_layout(title="V-08 — Peta Cabang Ranah Rasa di Sumatera Barat<br>"
                        "<sup>Ukuran titik = revenue 14 hari; warna = rating rata-rata. "
                        "Padang terbesar, Payakumbuh terkecil.</sup>")
# HTML interaktif (peta OSM asli) — selalu bisa dibuat tanpa Chrome.
fig.write_html(str(OUT / "V-08_peta_cabang.html"), include_plotlyjs="cdn")
print("V-08 HTML ok")
# PNG statis: kaleido gagal merender tile Mapbox (Error 525: Map error), jadi
# versi PNG dibuat dengan matplotlib sebagai peta skematik berbasis koordinat
# yang sama — posisi relatif antar kota tetap benar, tanpa tile basemap.
fig2, ax = plt.subplots(figsize=(12, 8))
ax.set_facecolor("#EAF2F8")
lon_min, lon_max = 100.25, 100.75
lat_min, lat_max = -1.05, -0.15
ax.set_xlim(lon_min, lon_max); ax.set_ylim(lat_min, lat_max)
ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
ax.grid(True, color="white", linewidth=1.2); ax.set_axisbelow(True)
for _, r in bmap.iterrows():
    ax.scatter(r.longitude, r.latitude, s=r.revenue / 45000, c=[MARUN],
               alpha=0.85, edgecolors="white", linewidths=2, zorder=5)
    ax.annotate(f"{r.nama}\nRp {r.revenue/1e6:.1f} jt • {int(r.n)} order • rating {r.rating:.2f}",
                (r.longitude, r.latitude), fontsize=11, weight="bold",
                xytext=(14, 10), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                          edgecolor=MARUN, alpha=0.95))
ax.set_title("V-08 — Peta Cabang Ranah Rasa di Sumatera Barat (skematik)\n"
             "Ukuran titik = revenue 14 hari. Versi interaktif dengan basemap OSM: V-08_peta_cabang.html",
             fontsize=13, color=MARUN, weight="bold")
fig2.tight_layout(); fig2.savefig(OUT / "V-08_peta_cabang.png", dpi=130,
                                  facecolor="white"); plt.close(fig2)
print("V-08 PNG skematik ok")

print("\nSemua 8 visualisasi selesai di", OUT)
for f in sorted(OUT.glob("V-*.png")):
    print(" -", f.name, f.stat().st_size // 1024, "KB")
