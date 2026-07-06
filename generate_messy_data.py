import numpy as np
import pandas as pd
import random

rng = np.random.default_rng(11)
random.seed(11)

N = 500

first_names = ["James","Mary","Robert","Patricia","John","Jennifer","Michael","Linda","David","Barbara",
               "Richard","Susan","Joseph","Jessica","Thomas","Sarah","Charles","Karen","Daniel","Nancy"]
last_names = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
              "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin"]

regions_clean = ["North","South","East","West","Central"]
# messy variants that should be normalized
region_variants = {
    "North": ["North"," north","NORTH","north "],
    "South": ["South","SOUTH"," south","south"],
    "East": ["East","EAST","east "," East"],
    "West": ["West","west","WEST"," West"],
    "Central": ["Central","central","CENTRAL"," central"],
}

categories = ["Electronics","Apparel","Home & Living","Office Supplies","Groceries"]
channels_variants = {
    "Online": ["Online","online","ONLINE","On-line","on line"],
    "Retail Store": ["Retail Store","retail store","Retail store","RETAIL STORE"],
    "Distributor": ["Distributor","distributor","DISTRIBUTOR"],
}

date_formats = ["%Y-%m-%d","%m/%d/%Y","%d-%m-%Y","%Y/%m/%d"]

rows = []
customer_pool = []
for i in range(N):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    name = f"{fn} {ln}"
    customer_pool.append(name)

for i in range(N):
    name = customer_pool[i]
    # inconsistent name casing/whitespace sometimes
    variant_style = random.choice(["normal","upper","lower","extra_space","normal"])
    if variant_style == "upper":
        display_name = name.upper()
    elif variant_style == "lower":
        display_name = name.lower()
    elif variant_style == "extra_space":
        display_name = f"  {name}  "
    else:
        display_name = name

    region_key = random.choice(regions_clean)
    region = random.choice(region_variants[region_key])

    channel_key = random.choice(list(channels_variants.keys()))
    channel = random.choice(channels_variants[channel_key])

    category = random.choice(categories)

    d = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 365)))
    fmt = random.choice(date_formats)
    date_str = d.strftime(fmt)

    qty = int(rng.integers(1, 15))
    price = round(float(rng.uniform(10, 500)), 2)
    revenue = round(qty * price, 2)

    email_local = f"{name.split()[0].lower()}.{name.split()[1].lower()}"
    email = f"{email_local}@example.com"

    phone = f"({rng.integers(200,999)}) {rng.integers(200,999)}-{rng.integers(1000,9999)}"

    age = int(np.clip(rng.normal(40, 12), 18, 80))

    rows.append({
        "CustomerName": display_name,
        "Email": email,
        "Phone": phone,
        "Age": age,
        "Region": region,
        "Category": category,
        "Channel": channel,
        "OrderDate": date_str,
        "Quantity": qty,
        "UnitPrice": price,
        "Revenue": revenue,
    })

df = pd.DataFrame(rows)

# Inject missing values across several columns
for col, frac in [("Email",0.05),("Age",0.06),("Region",0.03),("Phone",0.04),("Category",0.02),("UnitPrice",0.03)]:
    idx = rng.choice(len(df), size=int(len(df)*frac), replace=False)
    df.loc[idx, col] = np.nan

# Inject exact duplicate rows
dup_idx = rng.choice(len(df), size=18, replace=False)
dups = df.loc[dup_idx]
df = pd.concat([df, dups], ignore_index=True)

# Inject near-duplicate customers (same person, slightly different name casing/spacing) - handled via name normalization, not exact dup

# Inject a few invalid/negative values
bad_idx = rng.choice(len(df), size=6, replace=False)
df.loc[bad_idx, "Quantity"] = -1
bad_idx2 = rng.choice(len(df), size=5, replace=False)
df.loc[bad_idx2, "Age"] = rng.integers(150, 200, size=5)

# Inject a few malformed emails
bad_email_idx = rng.choice(len(df), size=7, replace=False)
df.loc[bad_email_idx, "Email"] = df.loc[bad_email_idx, "Email"].apply(lambda e: str(e).replace("@example.com","") if pd.notna(e) else e)

# shuffle rows
df = df.sample(frac=1, random_state=11).reset_index(drop=True)

df.to_csv("raw_sales_data.csv", index=False)
print(df.shape)
print(df.head(10))
print("\nUnique Region values (messy):", df["Region"].unique())
print("\nUnique Channel values (messy):", df["Channel"].unique())
