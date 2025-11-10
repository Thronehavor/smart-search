import os
import numpy as np
import pandas as pd
import faiss
from sentence_transformers import SentenceTransformer
from PIL import Image
import torch

# === Paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMB_DIR = os.path.join(BASE_DIR, "embeddings")
FAISS_DIR = os.path.join(BASE_DIR, "faiss_index")
META_PATH = os.path.join(BASE_DIR, "data", "metadata_final.csv")

# === Device and Model ===
device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer("clip-ViT-B-32", device=device)

# === Load FAISS index and metadata ===
index_path = os.path.join(FAISS_DIR, "index_flat_ip.idx")
id_map_path = os.path.join(FAISS_DIR, "id_map.csv")

if not os.path.exists(index_path):
    raise FileNotFoundError("❌ FAISS index missing. Run build_faiss.py again!")

if not os.path.exists(id_map_path):
    raise FileNotFoundError("❌ id_map.csv missing. Run build_faiss.py again!")

index = faiss.read_index(index_path)
id_map = pd.read_csv(id_map_path, dtype=str)
meta = pd.read_csv(META_PATH, dtype=str)

# === Normalize ===
def normalize(x):
    x = x.astype("float32")
    return x / (np.linalg.norm(x) + 1e-10)

# === Helper ===
def find_product(pid):
    """Safely find metadata row by product ID"""
    row = meta.loc[meta["id"] == str(pid)]
    if not row.empty:
        return row.iloc[0].to_dict()
    return {"id": pid, "productDisplayName": "Unknown Product"}

# === Text Search ===
def search_text(text, k=5):
    q = model.encode(text, convert_to_numpy=True)
    q = normalize(q)
    D, I = index.search(q.reshape(1, -1), k)
    results = []
    for score, idx in zip(D[0], I[0]):
        pid = str(id_map.iloc[idx].id)
        row = find_product(pid)
        row["score"] = float(score)
        results.append(row)
    return results

# === Image Search ===
def search_image(image_pil, k=5):
    q = model.encode(image_pil, convert_to_numpy=True)
    q = normalize(q)
    D, I = index.search(q.reshape(1, -1), k)
    results = []
    for score, idx in zip(D[0], I[0]):
        pid = str(id_map.iloc[idx].id)
        row = find_product(pid)
        row["score"] = float(score)
        results.append(row)
    return results
