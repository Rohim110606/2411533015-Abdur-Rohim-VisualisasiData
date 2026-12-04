"""Generate synthetic dataset for Ranah Rasa — Visualisasi Data DIF61143.
Seed 42, periode 17-30 Nov 2026 (14 hari), target 720 orders.
Raw files contain a few intentional dirty rows (duplicates, missing, outliers,
inconsistent casing) so Bab IV.4 cleaning can be demonstrated; clean files are
the cleaned version. Run: python3 src/generate_data.py
"""
import random
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
rng = np.random.default_rng(SEED)
random.seed(SEED)

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
RAW.mkdir(parents=True, exist_ok=True)
CLEAN.mkdir(parents=True, exist_ok=True)

# ---------- Branches ----------
branches = pd.DataFrame([
    {"branch_id": "BR-01", "nama": "Ranah Rasa Padang", "kota": "Padang",
     "latitude": -0.9471, "longitude": 100.4172, "jumlah_meja": 18},
    {"branch_id": "BR-02", "nama": "Ranah Rasa Bukittinggi", "kota": "Bukittinggi",
     "latitude": -0.3039, "longitude": 100.3671, "jumlah_meja": 12},
    {"branch_id": "BR-03", "nama": "Ranah Rasa Payakumbuh", "kota": "Payakumbuh",
     "latitude": -0.2207, "longitude": 100.6308, "jumlah_meja": 10},
])

# ---------- Menu: harga, food_cost, margin, kategori, stasiun ----------
menu = pd.DataFrame([
    {"menu_id": "M01", "nama": "Rendang Sapi", "kategori": "Lauk Utama", "harga_jual": 28000, "food_cost": 21700, "stasiun": "Dapur Utama"},
    {"menu_id": "M02", "nama": "Dendeng Batokok", "kategori": "Lauk Utama", "harga_jual": 30000, "food_cost": 23500, "stasiun": "Dapur Utama"},
    {"menu_id": "M03", "nama": "Ayam Pop", "kategori": "Lauk Utama", "harga_jual": 22000, "food_cost": 14500, "stasiun": "Dapur Utama"},
    {"menu_id": "M04", "nama": "Ayam Goreng", "kategori": "Lauk Utama", "harga_jual": 20000, "food_cost": 13000, "stasiun": "Dapur Utama"},
    {"menu_id": "M05", "nama": "Gulai Ikan", "kategori": "Lauk Utama", "harga_jual": 24000, "food_cost": 16000, "stasiun": "Dapur Utama"},
    {"menu_id": "M06", "nama": "Gulai Tunjang", "kategori": "Lauk Utama", "harga_jual": 32000, "food_cost": 20000, "stasiun": "Dapur Utama"},
    {"menu_id": "M07", "nama": "Telur Dadar", "kategori": "Lauk Utama", "harga_jual": 12000, "food_cost": 6500, "stasiun": "Dapur Utama"},
    {"menu_id": "M08", "nama": "Sayur Singkong", "kategori": "Sayur", "harga_jual": 10000, "food_cost": 5000, "stasiun": "Dapur Utama"},
    {"menu_id": "M09", "nama": "Nasi Putih", "kategori": "Nasi", "harga_jual": 5000, "food_cost": 2000, "stasiun": "Dapur Utama"},
    {"menu_id": "M10", "nama": "Es Teh Manis", "kategori": "Minuman", "harga_jual": 8000, "food_cost": 2500, "stasiun": "Bar/Minuman"},
    {"menu_id": "M11", "nama": "Es Jeruk", "kategori": "Minuman", "harga_jual": 9000, "food_cost": 3000, "stasiun": "Bar/Minuman"},
    {"menu_id": "M12", "nama": "Kopi", "kategori": "Minuman", "harga_jual": 10000, "food_cost": 3500, "stasiun": "Bar/Minuman"},
    {"menu_id": "M13", "nama": "Kerupuk", "kategori": "Pelengkap", "harga_jual": 3000, "food_cost": 1200, "stasiun": "Dapur Utama"},
    {"menu_id": "M14", "nama": "Air Mineral", "kategori": "Minuman", "harga_jual": 5000, "food_cost": 2000, "stasiun": "Bar/Minuman"},
])
menu["margin_pct"] = (menu.harga_jual - menu.food_cost) / menu.harga_jual * 100

# ---------- Tables ----------
tables_rows = []
for _, b in branches.iterrows():
    for i in range(1, int(b.jumlah_meja) + 1):
        tables_rows.append({
            "table_id": f"T-{b.branch_id[-2:]}-{i:02d}",
            "branch_id": b.branch_id,
            "kapasitas": int(rng.choice([2, 4, 4, 6], p=[0.3, 0.5, 0.1, 0.1])),
        })
tables = pd.DataFrame(tables_rows)

# ---------- Orders ----------
dates = pd.date_range("2026-11-17", "2026-11-30", freq="D")
# Orders per day: weekday ~48, weekend (Sabtu/Minggu) ~62 -> total ~720
# 17 Nov 2026 = Selasa. Weekend dates: 21,22,28,29 Nov
orders_per_day = {}
for d in dates:
    base = 62 if d.dayofweek >= 5 else 48
    orders_per_day[d] = int(rng.normal(base, 4))
# Scale to exactly 720
total = sum(orders_per_day.values())
scale = 720 / total
orders_per_day = {d: max(1, round(v * scale)) for d, v in orders_per_day.items()}
# Fix rounding drift
diff = 720 - sum(orders_per_day.values())
d0 = dates[0]
orders_per_day[d0] += diff

hour_weights = {10: 0.04, 11: 0.09, 12: 0.17, 13: 0.11, 14: 0.05, 15: 0.03,
                16: 0.03, 17: 0.05, 18: 0.11, 19: 0.13, 20: 0.09, 21: 0.06, 22: 0.04}
hours = list(hour_weights.keys())
hour_p = np.array([hour_weights[h] for h in hours], dtype=float)
hour_p /= hour_p.sum()

branch_p = {"BR-01": 0.50, "BR-02": 0.29, "BR-03": 0.21}
channel_p = {"dine-in": 0.55, "takeaway": 0.25, "delivery": 0.20}
# Popularitas lauk utama (per orang)
lauk_ids = ["M01", "M02", "M03", "M04", "M05", "M06", "M07"]
lauk_p = np.array([0.24, 0.10, 0.18, 0.16, 0.10, 0.08, 0.14], dtype=float)
lauk_p /= lauk_p.sum()
drink_ids = ["M10", "M11", "M12", "M14"]
drink_p = np.array([0.40, 0.25, 0.20, 0.15], dtype=float)

orders_rows, items_rows = [], []
oid = 0
for d in dates:
    for _ in range(orders_per_day[d]):
        oid += 1
        branch = rng.choice(list(branch_p.keys()), p=list(branch_p.values()))
        channel = rng.choice(list(channel_p.keys()), p=list(channel_p.values()))
        hour = int(rng.choice(hours, p=hour_p))
        minute = int(rng.integers(0, 60))
        # Jumlah orang: dine-in lebih besar
        if channel == "dine-in":
            persons = int(rng.choice([1, 2, 2, 3, 3, 4, 5], p=[0.08, 0.22, 0.20, 0.20, 0.15, 0.10, 0.05]))
        elif channel == "takeaway":
            persons = int(rng.choice([1, 2, 2, 3], p=[0.35, 0.35, 0.20, 0.10]))
        else:
            persons = int(rng.choice([1, 2, 2, 3, 4], p=[0.25, 0.35, 0.20, 0.12, 0.08]))
        # Table hanya untuk dine-in
        if channel == "dine-in":
            cand = tables[tables.branch_id == branch].table_id.tolist()
            table_id = str(rng.choice(cand))
        else:
            table_id = None
        # Items: per orang 1 nasi + 1 lauk, minuman ~70% orang, sayur ~40% order, kerupuk ~30%
        # + 45% orang pesan lauk kedua (khas makan Padang: 2 lauk) — ini yang
        # menaikkan rata-rata order dan menurunkan margin keseluruhan ke ~32%.
        items = []
        for _ in range(persons):
            items.append(("M09", 1))  # nasi
            items.append((str(rng.choice(lauk_ids, p=lauk_p)), 1))
            if rng.random() < 0.45:
                items.append((str(rng.choice(lauk_ids, p=lauk_p)), 1))
            if rng.random() < 0.70:
                items.append((str(rng.choice(drink_ids, p=drink_p)), 1))
        if rng.random() < 0.40:
            items.append(("M08", int(rng.integers(1, 3))))
        if rng.random() < 0.30:
            items.append(("M13", int(rng.integers(1, 3))))
        # Agregasi item sejenis dalam satu order
        agg = {}
        for mid, q in items:
            agg[mid] = agg.get(mid, 0) + q
        price = menu.set_index("menu_id").harga_jual
        cost = menu.set_index("menu_id").food_cost
        total_harga = sum(int(price[m]) * q for m, q in agg.items())
        total_cost = sum(int(cost[m]) * q for m, q in agg.items())
        # Prep time: campuran cepat/lambat + efek jam puncak + menu lambat + cabang.
        # Target: rata-rata ~18 mnt, terlambat (>20 mnt) ~14%.
        # Cepat: mean 14,5 mnt (P>20 hanya ~2%); lambat: mean 28 mnt.
        is_peak = hour in (12, 13, 19) or (hour == 11 and minute >= 30)
        slow = rng.random() < (0.08 if is_peak else 0.04)
        if slow:
            prep = float(rng.normal(28, 4))
        else:
            prep = float(rng.normal(14.5, 2.8))
        has_slow_menu = any(m in ("M01", "M02", "M06") for m in agg)
        if has_slow_menu:
            prep += 1.5
        if branch == "BR-03":
            prep += 1.0
        prep = float(np.clip(round(prep), 6, 55))
        delayed = prep > 20
        order_id = f"ORD-{oid:04d}"
        orders_rows.append({
            "order_id": order_id, "branch_id": branch, "table_id": table_id,
            "tanggal": d.strftime("%Y-%m-%d"),
            "jam": f"{hour:02d}:{minute:02d}",
            "channel": channel, "jumlah_orang": persons,
            "total_harga": total_harga, "food_cost_total": total_cost,
            "waktu_persiapan_menit": prep, "terlambat": bool(delayed),
        })
        for mid, q in agg.items():
            items_rows.append({
                "order_id": order_id, "menu_id": mid, "qty": q,
                "subtotal": int(price[mid]) * q,
            })

orders = pd.DataFrame(orders_rows)
order_items = pd.DataFrame(items_rows)

# ---------- Feedback (~320, ~44% order) ----------
fb_text_pos = [
    "Rendangnya enak banget, bumbunya terasa.",
    "Ayam popnya lembut, pelayanan cepat dan ramah.",
    "Rasa masakannya konsisten, tempatnya bersih.",
    "Harga sesuai rasa, porsinya pas.",
    "Gulai tunjangnya juara, pasti balik lagi.",
    "Tempat nyaman buat makan bareng keluarga.",
]
fb_text_mid = [
    "Rasanya enak, tapi antre agak lama pas jam makan siang.",
    "Makanannya oke, cuma parkir agak susah.",
    "Lauknya enak, tapi es tehnya kurang manis.",
    "Pelayanan biasa saja, rasa tetap enak.",
]
fb_text_neg = [
    "Pesanan lama banget datangnya, padahal tidak terlalu ramai.",
    "Rendangnya agak keras hari ini, kecewa.",
    "Harga naik tapi porsi terasa lebih sedikit.",
    "Pelayanannya lambat dan lauk yang dipesan habis.",
]
fb_rows = []
sampled = orders.sample(n=320, random_state=SEED)
for i, (_, o) in enumerate(sampled.iterrows(), start=1):
    # Rating: Padang lebih tinggi, Payakumbuh lebih rendah, terlambat menurunkan rating
    base = 4.7 if o.branch_id == "BR-01" else (4.5 if o.branch_id == "BR-02" else 4.2)
    if o.terlambat:
        base -= 0.5
    r = int(np.clip(round(rng.normal(base, 0.7)), 1, 5))
    # Koreksi realisme (temuan EDA 4 Des 2026): tanpa ini tidak ada rating 1-2 sama sekali.
    # Pesanan terlambat berpeluang 12% mendapat rating 1-2; yang tidak terlambat 2%.
    if o.terlambat and rng.random() < 0.12:
        r = int(rng.choice([1, 2]))
    elif (not o.terlambat) and rng.random() < 0.02:
        r = 2
    if r >= 5:
        txt = str(rng.choice(fb_text_pos))
    elif r == 4:
        txt = str(rng.choice(fb_text_pos + fb_text_mid))
    elif r == 3:
        txt = str(rng.choice(fb_text_mid))
    else:
        txt = str(rng.choice(fb_text_neg))
    fb_rows.append({"feedback_id": f"FB-{i:03d}", "order_id": o.order_id,
                    "branch_id": o.branch_id, "rating": r, "ulasan": txt})
feedback = pd.DataFrame(fb_rows)

# ---------- Inventory ----------
inventory = pd.DataFrame([
    {"item_id": "B01", "nama_bahan": "Daging Sapi", "stok": 18, "stok_minimum": 20, "satuan": "kg", "harga_bahan_per_satuan": 130000},
    {"item_id": "B02", "nama_bahan": "Ayam Kampung", "stok": 25, "stok_minimum": 15, "satuan": "kg", "harga_bahan_per_satuan": 45000},
    {"item_id": "B03", "nama_bahan": "Ikan", "stok": 8, "stok_minimum": 10, "satuan": "kg", "harga_bahan_per_satuan": 55000},
    {"item_id": "B04", "nama_bahan": "Tunjang", "stok": 12, "stok_minimum": 8, "satuan": "kg", "harga_bahan_per_satuan": 60000},
    {"item_id": "B05", "nama_bahan": "Telur", "stok": 120, "stok_minimum": 60, "satuan": "butir", "harga_bahan_per_satuan": 2000},
    {"item_id": "B06", "nama_bahan": "Singkong", "stok": 30, "stok_minimum": 15, "satuan": "kg", "harga_bahan_per_satuan": 8000},
    {"item_id": "B07", "nama_bahan": "Beras", "stok": 150, "stok_minimum": 50, "satuan": "kg", "harga_bahan_per_satuan": 13000},
    {"item_id": "B08", "nama_bahan": "Cabai Merah", "stok": 6, "stok_minimum": 8, "satuan": "kg", "harga_bahan_per_satuan": 40000},
    {"item_id": "B09", "nama_bahan": "Bawang Merah", "stok": 10, "stok_minimum": 6, "satuan": "kg", "harga_bahan_per_satuan": 35000},
    {"item_id": "B10", "nama_bahan": "Santan", "stok": 40, "stok_minimum": 20, "satuan": "liter", "harga_bahan_per_satuan": 15000},
    {"item_id": "B11", "nama_bahan": "Teh", "stok": 5, "stok_minimum": 3, "satuan": "kg", "harga_bahan_per_satuan": 60000},
    {"item_id": "B12", "nama_bahan": "Jeruk", "stok": 15, "stok_minimum": 10, "satuan": "kg", "harga_bahan_per_satuan": 12000},
    {"item_id": "B13", "nama_bahan": "Kopi", "stok": 4, "stok_minimum": 5, "satuan": "kg", "harga_bahan_per_satuan": 90000},
    {"item_id": "B14", "nama_bahan": "Kerupuk", "stok": 200, "stok_minimum": 100, "satuan": "pcs", "harga_bahan_per_satuan": 1200},
    {"item_id": "B15", "nama_bahan": "Minyak Goreng", "stok": 25, "stok_minimum": 10, "satuan": "liter", "harga_bahan_per_satuan": 18000},
    {"item_id": "B16", "nama_bahan": "Air Mineral", "stok": 120, "stok_minimum": 48, "satuan": "botol", "harga_bahan_per_satuan": 2000},
])

# ---------- Waste log (pendukung KPI Food Waste) ----------
# Per hari per lauk utama: porsi dimasak vs terbuang. Waste % ~4-9%.
waste_rows = []
for d in dates:
    for mid in lauk_ids:
        dimasak = int(rng.integers(25, 70))
        pct = float(np.clip(rng.normal(0.065, 0.02), 0.02, 0.12))
        waste_rows.append({"tanggal": d.strftime("%Y-%m-%d"), "menu_id": mid,
                           "dimasak_porsi": dimasak,
                           "terbuang_porsi": round(dimasak * pct),
                           "waste_pct": round(pct * 100, 1)})
waste = pd.DataFrame(waste_rows)

# ---------- RAW: inject small dirty data for Bab IV.4 ----------
orders_raw = orders.copy()
order_items_raw = order_items.copy()
feedback_raw = feedback.copy()

# 1) 5 baris duplikat order (duplikat penuh)
orders_raw = pd.concat([orders_raw, orders_raw.sample(5, random_state=7)], ignore_index=True)
# 2) 3 outlier waktu persiapan tidak wajar (120, 145, 98 menit) — ganti 3 baris
idx_out = orders_raw.sample(3, random_state=11).index
orders_raw.loc[idx_out, "waktu_persiapan_menit"] = [120, 145, 98]
# 3) Format channel tidak konsisten: 12 baris "Dine-In" / "TAKEAWAY"
idx_case = orders_raw.sample(12, random_state=13).index
orders_raw.loc[idx_case, "channel"] = orders_raw.loc[idx_case, "channel"].str.replace(
    "dine-in", "Dine-In").str.replace("takeaway", "TAKEAWAY")
# 4) 6 rating kosong di feedback raw
idx_nan = feedback_raw.sample(6, random_state=17).index
feedback_raw.loc[idx_nan, "rating"] = np.nan
# 5) 4 duplikat order_items
order_items_raw = pd.concat([order_items_raw, order_items_raw.sample(4, random_state=19)], ignore_index=True)

for name, df in [("branches", branches), ("menu", menu), ("tables", tables),
                 ("orders", orders_raw), ("order_items", order_items_raw),
                 ("inventory", inventory), ("feedback", feedback_raw),
                 ("waste", waste)]:
    df.to_csv(RAW / f"{name}.csv", index=False)

# ---------- CLEAN ----------
orders_c = orders_raw.copy()
# hapus duplikat penuh; outlier prep > 60 menit di-cap ke 60 (bukan dibuang,
# agar jumlah order tetap 720); samakan channel ke huruf kecil
orders_c = orders_c.drop_duplicates()
orders_c["waktu_persiapan_menit"] = orders_c.waktu_persiapan_menit.clip(upper=60)
orders_c["channel"] = orders_c.channel.str.lower()
orders_c["terlambat"] = orders_c.waktu_persiapan_menit > 20
order_items_c = order_items_raw.drop_duplicates().copy()
feedback_c = feedback_raw.dropna(subset=["rating"]).copy()
feedback_c["rating"] = feedback_c.rating.astype(int)

for name, df in [("branches", branches), ("menu", menu), ("tables", tables),
                 ("orders", orders_c), ("order_items", order_items_c),
                 ("inventory", inventory), ("feedback", feedback_c),
                 ("waste", waste)]:
    df.to_csv(CLEAN / f"{name}.csv", index=False)

print(f"RAW orders: {len(orders_raw)} (termasuk 5 duplikat) -> CLEAN orders: {len(orders_c)}")
print(f"RAW order_items: {len(order_items_raw)} -> CLEAN: {len(order_items_c)}")
print(f"RAW feedback: {len(feedback_raw)} (6 rating kosong) -> CLEAN: {len(feedback_c)}")
print(f"Total revenue (clean): Rp {orders_c.total_harga.sum():,}")
print(f"Rata-rata order: Rp {orders_c.total_harga.mean():,.0f}")
print(f"Rata-rata prep: {orders_c.waktu_persiapan_menit.mean():.1f} mnt | Terlambat: {orders_c.terlambat.mean()*100:.1f}%")
print(f"Profit margin: {(1 - orders_c.food_cost_total.sum()/orders_c.total_harga.sum())*100:.1f}%")
print(f"Rating rata-rata: {feedback_c.rating.mean():.2f}")
print("Revenue per cabang:")
print(orders_c.groupby('branch_id').total_harga.agg(['sum','count']))
