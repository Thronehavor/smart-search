import pandas as pd
import os

# Define the path to your metadata file
META_PATH = os.path.join("data", "metadata.csv")

# Try to read the file using tab separator first, then comma
try:
    df = pd.read_csv(META_PATH, sep="\t", on_bad_lines='skip')
    print("Loaded as TAB-separated file.")
except Exception as e:
    print("Tab read failed, trying comma. Reason:", e)
    df = pd.read_csv(META_PATH, sep=",", on_bad_lines='skip')
    print("Loaded as COMMA-separated file.")

print("✅ Loaded:", len(df), "rows")

# Drop completely empty rows
df = df.dropna(how='all')

# Save clean CSV as comma-separated
CLEAN_PATH = os.path.join("data", "metadata_clean.csv")
df.to_csv(CLEAN_PATH, index=False)
print("✅ Clean CSV saved as:", CLEAN_PATH)
