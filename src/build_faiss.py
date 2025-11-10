import os
import numpy as np
import pandas as pd
import faiss

# === Paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMB_DIR = os.path.join(BASE_DIR, "embeddings")
FAISS_DIR = os.path.join(BASE_DIR, "faiss_index")
os.makedirs(FAISS_DIR, exist_ok=True)

IMG_EMB_PATH = os.path.join(EMB_DIR, "image_embeddings.npy")
TXT_EMB_PATH = os.path.join(EMB_DIR, "text_embeddings.npy")
IDS_PATH = os.path.join(EMB_DIR, "ids.csv")

print(f"📦 Loading embeddings from: {EMB_DIR}")

# === Check for missing files ===
for path in [IMG_EMB_PATH, TXT_EMB_PATH, IDS_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Missing {os.path.basename(path)}. Run build_embeddings.py first!")

# === Load ===
img_emb = np.load(IMG_EMB_PATH)
txt_emb = np.load(TXT_EMB_PATH)
ids = pd.read_csv(IDS_PATH, dtype=str)

print(f"✅ Loaded {img_emb.shape[0]} embeddings with dimension {img_emb.shape[1]}")

# === Normalize ===
def normalize(x):
    x = x.astype('float32')
    return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-10)

img_emb = normalize(img_emb)
txt_emb = normalize(txt_emb)

# === Build FAISS Index ===
dim = img_emb.shape[1]
index = faiss.IndexFlatIP(dim)  # Inner Product (cosine-like)

print("⚙️ Building FAISS index...")
index.add(img_emb)
print(f"✅ Added {index.ntotal} image embeddings")

# === Save index ===
index_path = os.path.join(FAISS_DIR, "index_flat_ip.idx")
faiss.write_index(index, index_path)

# === Save id mapping ===
id_map_path = os.path.join(FAISS_DIR, "id_map.csv")
ids.to_csv(id_map_path, index=False)

print(f"✅ FAISS index saved to: {index_path}")
print(f"✅ ID map saved to: {id_map_path}")
print("🎯 Index build complete.")
