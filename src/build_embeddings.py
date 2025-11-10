import os
import pandas as pd
import numpy as np
from PIL import Image
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import torch
import csv

# === Absolute paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
META_PATH = os.path.join(DATA_DIR, "metadata_fixed.csv")  # ✅ use the cleaned dataset
OUT_DIR = os.path.join(BASE_DIR, "embeddings")
os.makedirs(OUT_DIR, exist_ok=True)

# === Detect delimiter automatically ===
with open(META_PATH, 'r', encoding='utf-8') as f:
    sample = f.read(2048)
    sniffer = csv.Sniffer()
    dialect = sniffer.sniff(sample)
    delimiter = dialect.delimiter

print(f"📁 Loading dataset from: {META_PATH}")
print(f"🔍 Detected delimiter: '{delimiter}'")

# === Load metadata safely ===
try:
    meta = pd.read_csv(META_PATH, sep=delimiter, engine="python", dtype=str)
except Exception as e:
    print(f"⚠️ Normal read failed ({e}). Attempting manual read...")
    with open(META_PATH, "r", encoding="utf-8-sig") as f:
        first_line = f.readline().strip()
        columns = first_line.split(",")
        data = [line.strip().split(",") for line in f.readlines()]
    meta = pd.DataFrame(data, columns=columns)

# === Clean column names ===
meta.columns = meta.columns.str.replace("\ufeff", "", regex=True).str.strip()
print("✅ Cleaned columns:", meta.columns.tolist())
print(f"✅ Loaded {len(meta)} rows")

# === Handle possible missing or malformed 'id' column ===
if "id" not in meta.columns:
    possible_id_col = [c for c in meta.columns if "id" in c.lower()]
    if possible_id_col:
        meta.rename(columns={possible_id_col[0]: "id"}, inplace=True)
        print(f"🩹 Fixed column name: '{possible_id_col[0]}' → 'id'")
    else:
        print("⚠️ No 'id' column found — creating one automatically.")
        meta["id"] = range(1, len(meta) + 1)

# === Device and model setup ===
device = "cuda" if torch.cuda.is_available() else "cpu"
print("🧠 Using device:", device)
model_name = "clip-ViT-B-32"
model = SentenceTransformer(model_name, device=device)

# === Build embeddings ===
image_embeddings = []
text_embeddings = []
ids = []

print("🚀 Starting embedding generation...")
for _, row in tqdm(meta.iterrows(), total=len(meta)):
    pid = str(row["id"]).strip()
    img_path = os.path.join(IMG_DIR, f"{pid}.jpg")

    # Load image safely
    try:
        img = Image.open(img_path).convert("RGB")
    except Exception as e:
        print(f"⚠️ Skipping missing or invalid image {img_path}: {e}")
        continue

    # Build descriptive text for CLIP
    text = (
        f"{row.get('baseColour', '')} {row.get('articleType', '')} "
        f"for {row.get('gender', '')}, used in {row.get('season', '')} season, "
        f"category {row.get('masterCategory', '')} ({row.get('usage', '')}). "
        f"Product name: {row.get('productDisplayName', '')}."
    )

    # Compute embeddings
    img_emb = model.encode(img, convert_to_numpy=True, show_progress_bar=False)
    txt_emb = model.encode(text, convert_to_numpy=True, show_progress_bar=False)

    image_embeddings.append(img_emb)
    text_embeddings.append(txt_emb)
    ids.append(pid)

# === Save results ===
if len(image_embeddings) == 0:
    print("❌ No valid images found. Check your image directory path.")
else:
    image_embeddings = np.vstack(image_embeddings)
    text_embeddings = np.vstack(text_embeddings)
    pd.DataFrame({"id": ids}).to_csv(os.path.join(OUT_DIR, "ids.csv"), index=False)

    np.save(os.path.join(OUT_DIR, "image_embeddings.npy"), image_embeddings)
    np.save(os.path.join(OUT_DIR, "text_embeddings.npy"), text_embeddings)

    print(f"✅ Embeddings saved successfully in: {OUT_DIR}")
    print(f"🧾 Saved files:\n - image_embeddings.npy\n - text_embeddings.npy\n - ids.csv")
