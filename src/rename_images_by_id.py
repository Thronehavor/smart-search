import os
import pandas as pd
import shutil

# === Paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
CSV_PATH = os.path.join(DATA_DIR, "metadata_fixed.csv")

print(f"📁 Loading metadata from: {CSV_PATH}")
df = pd.read_csv(CSV_PATH)

if "id" not in df.columns:
    raise ValueError("❌ 'id' column not found in metadata_fixed.csv!")

# === Prepare ===
image_files = [f for f in os.listdir(IMG_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
print(f"🖼️ Found {len(image_files)} image files")

# Backup folder
backup_dir = os.path.join(IMG_DIR, "backup_originals")
os.makedirs(backup_dir, exist_ok=True)

renamed = 0
skipped = 0
overwritten = 0

# === Rename images sequentially by ID ===
for i, row in df.iterrows():
    product_id = str(row["id"]).strip()
    new_path = os.path.join(IMG_DIR, f"{product_id}.jpg")

    if i >= len(image_files):
        break  # stop when we run out of images

    old_path = os.path.join(IMG_DIR, image_files[i])

    # Skip if already correctly named
    if os.path.basename(old_path) == f"{product_id}.jpg":
        skipped += 1
        continue

    # If a file with the target name exists, overwrite it safely
    if os.path.exists(new_path):
        overwritten += 1
        os.remove(new_path)

    # Backup original file before rename
    shutil.copy2(old_path, backup_dir)
    os.rename(old_path, new_path)
    renamed += 1

print(f"✅ Renamed {renamed} images")
print(f"🔁 Overwritten: {overwritten}")
print(f"⏩ Skipped already-correct files: {skipped}")
print(f"📂 Backups saved in: {backup_dir}")
print("🎉 Image renaming complete!")
