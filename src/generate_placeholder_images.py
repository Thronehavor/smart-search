from PIL import Image, ImageDraw, ImageFont
import pandas as pd
import os
import textwrap

# === Paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
CSV_PATH = os.path.join(DATA_DIR, "metadata_fixed.csv")

print(f"📁 Loading metadata: {CSV_PATH}")
df = pd.read_csv(CSV_PATH)
os.makedirs(IMG_DIR, exist_ok=True)

# === Font Setup ===
try:
    font = ImageFont.truetype("arial.ttf", 18)
except:
    font = ImageFont.load_default()

generated = 0

for _, row in df.iterrows():
    pid = str(row.get("id")).strip()
    img_path = os.path.join(IMG_DIR, f"{pid}.jpg")

    if os.path.exists(img_path):
        continue  # Skip existing

    # Build text safely
    name = str(row.get("productDisplayName", "Unknown Product"))
    if name == "nan" or not name.strip():
        name = f"Product {pid}"
    wrapped_text = "\n".join(textwrap.wrap(name, width=22))

    # Create placeholder
    img = Image.new("RGB", (400, 400), color=(40, 40, 40))
    draw = ImageDraw.Draw(img)

    # --- Get text size using modern Pillow method ---
    try:
        bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
    except AttributeError:
        # fallback for older Pillow
        text_w, text_h = draw.textsize(wrapped_text, font=font)

    # Center text
    x = (400 - text_w) / 2
    y = (400 - text_h) / 2

    # Draw text
    draw.multiline_text(
        (x, y),
        wrapped_text,
        fill=(255, 255, 255),
        font=font,
        align="center"
    )

    img.save(img_path)
    generated += 1

print(f"✅ Generated {generated} placeholder images.")
print(f"📂 Saved to: {IMG_DIR}")
