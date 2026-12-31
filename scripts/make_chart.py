# Builds charts/assets_by_provider.png from prospect_list.csv
import csv, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = list(csv.DictReader(open("prospect_list.csv")))
a = collections.defaultdict(float)
for r in rows:
    a[r["Index provider"].replace(" (self-indexed)", "")] += float(r["AUM ($M)"]) / 1000
tot = sum(a.values())
items = sorted(a.items(), key=lambda kv: kv[1])
fig, ax = plt.subplots(figsize=(8, 4), dpi=160)
bars = ax.barh([k for k, _ in items], [v for _, v in items],
               color=["#B91C1C" if k == "S&P DJI" else "#94A3B8" for k, _ in items])
for b, (k, v) in zip(bars, items):
    ax.text(v + 3, b.get_y() + b.get_height() / 2, f"${v:,.1f}B  ({v/tot:.0%})", va="center", fontsize=9)
ax.set_xlabel("Assets tracked ($B)")
ax.set_title("20 Asia & emerging-market ETFs: assets by index provider", loc="left", fontweight="bold")
for s in ["top", "right"]: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig("charts/assets_by_provider.png")
