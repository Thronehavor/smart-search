import os
import pandas as pd
from tqdm import tqdm

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
UNUSED_DIR = os.path.join(DATA_DIR, "images_unused_final")
META_PATH = os.path.join(DATA_DIR, "metadata_fixed.csv")
EMB_IDS_PATH = os.path.join(BASE_DIR, "embeddings", "ids.csv")
OUT_PATH = os.path.join(DATA_DIR, "metadata_final.csv")

os.makedirs(UNUSED_DIR, exist_ok=True)

print("📁 Loading metadata and embeddings...")
meta = pd.read_csv(META_PATH, dtype=str)
emb_ids = pd.read_csv(EMB_IDS_PATH, dtype=str)

# ✅ Find intersection
common_ids = set(meta["id"]) & set(emb_ids["id"])
print(f"🧩 Common IDs found: {len(common_ids)}")

# ✅ Keep only rows with both metadata + embedding + existing image
valid_rows = []
for _, row in tqdm(meta.iterrows(), total=len(meta)):
    pid = str(row["id"])
    img_path = os.path.join(IMG_DIR, f"{pid}.jpg")
    if pid in common_ids and os.path.exists(img_path):
        valid_rows.append(row)

cleaned = pd.DataFrame(valid_rows)
cleaned.to_csv(OUT_PATH, index=False)
print(f"✅ Saved final metadata: {OUT_PATH}")
print(f"✅ Remaining rows: {len(cleaned)}")

# ✅ Move unused images
img_files = [f for f in os.listdir(IMG_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
moved_count = 0
for f in tqdm(img_files, desc="🧹 Moving unused images"):
    pid = os.path.splitext(f)[0]
    if pid not in set(cleaned["id"].astype(str)):
        os.rename(os.path.join(IMG_DIR, f), os.path.join(UNUSED_DIR, f))
        moved_count += 1

print(f"✅ Moved {moved_count} unused images to: {UNUSED_DIR}")
print("🎯 Final dataset cleaned and ready.")
