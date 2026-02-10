import os
import json
import pandas as pd
from datetime import datetime

DATA_DIR = "data"
BUNDLES_PATH = os.path.join(DATA_DIR, "bundles.csv")
PURCHASES_PATH = os.path.join(DATA_DIR, "purchases.json")


def ensure_data_folder():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_bundles():
    ensure_data_folder()

    if not os.path.exists(BUNDLES_PATH):
        raise FileNotFoundError(f"bundles.csv not found at {BUNDLES_PATH}")

    df = pd.read_csv(BUNDLES_PATH)

    df["type"] = df["type"].str.lower().str.strip()
    df["price"] = df["price"].astype(float)
    df["data_gb"] = df["data_gb"].astype(float)
    df["voice_minutes"] = df["voice_minutes"].astype(float)
    df["validity_days"] = df["validity_days"].astype(int)

    return df


def load_purchases():
    ensure_data_folder()

    if not os.path.exists(PURCHASES_PATH):
        return []

    try:
        with open(PURCHASES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_purchase(bundle_name, price):
    ensure_data_folder()

    purchases = load_purchases()

    purchases.append({
        "bundle": bundle_name,
        "price": float(price),
        "timestamp": datetime.now().isoformat()
    })

    with open(PURCHASES_PATH, "w", encoding="utf-8") as f:
        json.dump(purchases, f, indent=4)


def filter_bundles(df, bundle_type=None, max_price=None, validity_days=None):
    filtered = df.copy()

    if bundle_type:
        filtered = filtered[filtered["type"] == bundle_type]

    if max_price is not None:
        filtered = filtered[filtered["price"] <= max_price]

    if validity_days is not None:
        filtered = filtered[filtered["validity_days"] == validity_days]

    return filtered.sort_values(by="price")
