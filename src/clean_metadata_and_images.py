import os
import shutil
import pandas as pd
from tqdm import tqdm

# === Paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
UNUSED_DIR = os.path.join(DATA_DIR, "images_unused")
META_PATH = os.path.join(DATA_DIR, "metadata_fixed.csv")
EMB_IDS_PATH = os.path.join(BASE_DIR, "embeddings", "ids.csv")
OUT_META_PATH = os.path.join(DATA_DIR, "metadata_matched.csv")

# === Create output folder ===
os.makedirs(UNUSED_DIR, exist_ok=True)

# === Load data ===
print(f"📁 Loading metadata: {META_PATH}")
meta = pd.read_csv(META_PATH, dtype=str)
emb_ids = pd.read_csv(EMB_IDS_PATH, dtype=str)

print(f"🧩 Metadata rows: {len(meta)}")
print(f"🧠 Embedded IDs: {len(emb_ids)}")

# === Keep only embedded rows ===
filtered = meta[meta["id"].isin(emb_ids["id"])].copy()
filtered.to_csv(OUT_META_PATH, index=False)
print(f"✅ Saved cleaned metadata: {OUT_META_PATH}")
print(f"✅ Remaining rows: {len(filtered)}")

# === Move unused images ===
print("🧹 Moving unused images...")
meta_ids = set(filtered["id"].astype(str))
img_files = [f for f in os.listdir(IMG_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png"))]

moved_count = 0
for f in tqdm(img_files, desc="Moving unused images"):
    try:
        pid = os.path.splitext(f)[0]
        if pid not in meta_ids:
            src = os.path.join(IMG_DIR, f)
            dst = os.path.join(UNUSED_DIR, f)
            shutil.move(src, dst)
            moved_count += 1
    except Exception as e:
        print(f"⚠️ Error moving {f}: {e}")

print(f"✅ Moved {moved_count} unused images to: {UNUSED_DIR}")
print("🎯 Cleanup complete — project is now fully synchronized.")
