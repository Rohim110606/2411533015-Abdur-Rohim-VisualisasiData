"""EDA Ranah Rasa — mereproduksi semua angka di BAB_IV_Ranah_Rasa.md.
Jalankan dari root proyek:  python3 src/eda.py
Membaca data/raw/ dan data/clean/, mencetak info/describe dan pemeriksaan
kualitas data. Tidak mengubah file apa pun.
"""
import pandas as pd

BASE = "data"
for name in ["branches", "menu", "tables", "orders", "order_items",
             "inventory", "feedback", "waste"]:
    raw = pd.read_csv(f"{BASE}/raw/{name}.csv")
    clean = pd.read_csv(f"{BASE}/clean/{name}.csv")
    print(f"{name}: raw {raw.shape} -> clean {clean.shape} | "
          f"missing raw {int(raw.isna().sum().sum())} "
          f"| duplikat raw {int(raw.duplicated().sum())}")

o = pd.read_csv(f"{BASE}/clean/orders.csv")
print("\norders.describe():")
print(o[["total_harga", "food_cost_total",
         "waktu_persiapan_menit", "jumlah_orang"]].describe().round(1))
print("\nchannel:\n", o.channel.value_counts(normalize=True).round(3))
print("\nper cabang:\n", o.groupby("branch_id").agg(
    n=("order_id", "count"), revenue=("total_harga", "sum"),
    prep=("waktu_persiapan_menit", "mean"),
    terlambat=("terlambat", "mean")).round(2))
print("\nper jam:\n", o.jam.str[:2].value_counts().sort_index())
f = pd.read_csv(f"{BASE}/clean/feedback.csv")
print("\nrating:\n", f.rating.describe().round(2))
print(f.rating.value_counts().sort_index())
print("\nrating terlambat vs tidak:")
print(f.merge(o[["order_id", "terlambat"]], on="order_id")
      .groupby("terlambat").rating.mean().round(2))
inv = pd.read_csv(f"{BASE}/clean/inventory.csv")
print("\nstok kritis:\n",
      inv[inv.stok < inv.stok_minimum][["nama_bahan", "stok", "stok_minimum"]])
w = pd.read_csv(f"{BASE}/clean/waste.csv")
print("\nwaste keseluruhan: "
      f"{w.terbuang_porsi.sum() / w.dimasak_porsi.sum() * 100:.1f}%")
