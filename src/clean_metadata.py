import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META_PATH = os.path.join(BASE_DIR, "data", "metadata_fixed.csv")
EMB_IDS_PATH = os.path.join(BASE_DIR, "embeddings", "ids.csv")
OUT_PATH = os.path.join(BASE_DIR, "data", "metadata_matched.csv")

print(f"📁 Loading metadata from: {META_PATH}")
meta = pd.read_csv(META_PATH, dtype=str)
emb_ids = pd.read_csv(EMB_IDS_PATH, dtype=str)

print(f"🧩 Metadata rows: {len(meta)}")
print(f"🧠 Embedded IDs: {len(emb_ids)}")

# Keep only matching rows
filtered = meta[meta["id"].isin(emb_ids["id"])].copy()
filtered.to_csv(OUT_PATH, index=False)

print(f"✅ Cleaned metadata saved to: {OUT_PATH}")
print(f"✅ Remaining rows: {len(filtered)}")
