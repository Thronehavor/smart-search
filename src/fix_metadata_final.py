import pandas as pd

input_path = "data/metadata_clean.csv"
output_path = "data/metadata_fixed.csv"

print(f"🧹 Final cleaning of: {input_path}")

# Read raw as one column
df = pd.read_csv(input_path, header=None, encoding="utf-8-sig")
print(f"✅ Loaded {len(df)} rows")

# Split first column into 10 parts
split_df = df[0].str.split(",", n=9, expand=True)

# Assign proper column names
split_df.columns = [
    "id",
    "gender",
    "masterCategory",
    "subCategory",
    "articleType",
    "baseColour",
    "season",
    "year",
    "usage",
    "productDisplayName",
]

# Clean whitespace
split_df = split_df.apply(lambda x: x.str.strip())

# Save final fixed CSV
split_df.to_csv(output_path, index=False, encoding="utf-8")
print(f"✅ Cleaned and fixed CSV saved as: {output_path}")
print(f"✅ Columns: {split_df.columns.tolist()}")
print(f"✅ Total rows: {len(split_df)}")
