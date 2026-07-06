import pandas as pd
import numpy as np
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY="#1F2A44"; BLUE="#2F5597"; GREEN="#2E8B57"; ORANGE="#D9822B"; RED="#C0392B"; GREY="#808080"
plt.rcParams.update({"font.family":"DejaVu Sans"})

raw = pd.read_csv("raw_sales_data.csv")
clean = pd.read_csv("cleaned_sales_data.csv")
with open("cleaning_summary.json") as f:
    summary = json.load(f)
with open("cleaning_log.json") as f:
    log = json.load(f)

# 1. Missing values before vs after
cols = ["Email","Age","Region","Phone","Category","UnitPrice","Quantity"]
missing_before = [raw[c].isna().sum() if c in raw else 0 for c in cols]
missing_after = [clean[c].isna().sum() if c in clean else 0 for c in cols]

x = np.arange(len(cols))
width = 0.35
fig, ax = plt.subplots(figsize=(9,5.5))
ax.bar(x - width/2, missing_before, width, label="Before Cleaning", color=RED)
ax.bar(x + width/2, missing_after, width, label="After Cleaning", color=GREEN)
ax.set_xticks(x)
ax.set_xticklabels(cols, rotation=20, ha="right")
ax.set_ylabel("Missing Value Count")
ax.set_title("Missing Values: Before vs After Cleaning", fontsize=13, fontweight="bold")
ax.legend()
for i, v in enumerate(missing_before):
    ax.text(i - width/2, v + 0.5, str(v), ha="center", fontsize=9)
for i, v in enumerate(missing_after):
    ax.text(i + width/2, v + 0.5, str(v), ha="center", fontsize=9)
fig.tight_layout()
fig.savefig("chart_missing_values.png", dpi=150)
plt.close(fig)

# 2. Region category consolidation (before/after unique value counts)
fig, axes = plt.subplots(1, 2, figsize=(11,5))
raw_region_counts = raw["Region"].astype(str).str.strip().value_counts()
clean_region_counts = clean["Region"].value_counts()

axes[0].barh(raw_region_counts.index[:10], raw_region_counts.values[:10], color=RED)
axes[0].set_title(f"Raw Data: {raw['Region'].nunique()} Region Variants", fontsize=11, fontweight="bold")
axes[0].invert_yaxis()

axes[1].barh(clean_region_counts.index, clean_region_counts.values, color=GREEN)
axes[1].set_title(f"Cleaned Data: {clean['Region'].nunique()} Standardized Regions", fontsize=11, fontweight="bold")
axes[1].invert_yaxis()

fig.suptitle("Region Field: Standardization Impact", fontsize=13, fontweight="bold")
fig.tight_layout(rect=[0,0,1,0.94])
fig.savefig("chart_region_standardization.png", dpi=150)
plt.close(fig)

# 3. Duplicate removal summary
fig, ax = plt.subplots(figsize=(6,5))
labels = ["Original Rows", "Duplicates Removed", "Final Rows"]
values = [summary["original_rows"], summary["rows_removed"], summary["final_rows"]]
colors = [BLUE, RED, GREEN]
bars = ax.bar(labels, values, color=colors)
for b in bars:
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+3, str(b.get_height()), ha="center", fontweight="bold")
ax.set_title("Row Count: Duplicate Removal", fontsize=13, fontweight="bold")
ax.set_ylabel("Number of Rows")
fig.tight_layout()
fig.savefig("chart_duplicates.png", dpi=150)
plt.close(fig)

# 4. Revenue by Category (post-cleaning business summary chart)
cat_rev = clean.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(8,5))
bars = ax.bar(cat_rev.index, cat_rev.values, color=BLUE)
ax.set_title("Total Revenue by Category (Post-Cleaning)", fontsize=13, fontweight="bold")
ax.set_ylabel("Revenue ($)")
plt.xticks(rotation=15, ha="right")
for b in bars:
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+500, f"${b.get_height():,.0f}", ha="center", fontsize=9)
fig.tight_layout()
fig.savefig("chart_revenue_by_category.png", dpi=150)
plt.close(fig)

# 5. Revenue by Region and Channel (business insight chart)
fig, axes = plt.subplots(1, 2, figsize=(11,5))
reg_rev = clean.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
axes[0].bar(reg_rev.index, reg_rev.values, color=ORANGE)
axes[0].set_title("Revenue by Region", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Revenue ($)")
plt.setp(axes[0].get_xticklabels(), rotation=15, ha="right")

chan_rev = clean.groupby("Channel")["Revenue"].sum().sort_values(ascending=False)
axes[1].bar(chan_rev.index, chan_rev.values, color=NAVY)
axes[1].set_title("Revenue by Channel", fontsize=11, fontweight="bold")
plt.setp(axes[1].get_xticklabels(), rotation=15, ha="right")

fig.suptitle("Business Summary (Post-Cleaning)", fontsize=13, fontweight="bold")
fig.tight_layout(rect=[0,0,1,0.94])
fig.savefig("chart_business_summary.png", dpi=150)
plt.close(fig)

print("charts saved")
print("\nData quality score improvement:")
total_cells_before = raw.shape[0]*raw.shape[1]
missing_cells_before = raw.isna().sum().sum()
total_cells_after = clean.shape[0]*clean.shape[1]
missing_cells_after = clean.isna().sum().sum()
print(f"Before: {missing_cells_before}/{total_cells_before} missing ({missing_cells_before/total_cells_before*100:.2f}%)")
print(f"After: {missing_cells_after}/{total_cells_after} missing ({missing_cells_after/total_cells_after*100:.2f}%)")
