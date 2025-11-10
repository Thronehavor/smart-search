import csv
import pandas as pd

input_path = "data/metadata_clean.csv"
output_path = "data/metadata_fixed.csv"

print(f"🧹 Cleaning file: {input_path}")

# Try multiple delimiters
with open(input_path, "r", encoding="utf-8-sig") as f:
    first_line = f.readline()
    if "\t" in first_line:
        delimiter = "\t"
    elif ";" in first_line:
        delimiter = ";"
    else:
        delimiter = ","
    print(f"🔍 Detected delimiter: '{delimiter}'")

# Read raw text safely
rows = []
with open(input_path, "r", encoding="utf-8-sig") as f:
    for line in f:
        # Split on commas but keep quoted text together
        reader = csv.reader([line], delimiter=delimiter, quotechar='"')
        for row in reader:
            # Strip leading/trailing spaces
            clean_row = [cell.strip() for cell in row]
            if any(clean_row):
                rows.append(clean_row)

# Extract header
header = rows[0]
if len(header) == 1 and "," in header[0]:
    header = header[0].split(",")

# Force correct header length (10 columns)
header = header[:10]

# Fix inconsistent row lengths
clean_rows = []
for r in rows[1:]:
    if len(r) < len(header):
        # Pad missing columns with empty strings
        r += [""] * (len(header) - len(r))
    elif len(r) > len(header):
        # Merge extra fields into the last column
        r = r[:len(header)-1] + [",".join(r[len(header)-1:])]
    clean_rows.append(r)

print(f"✅ Parsed {len(clean_rows)} rows with {len(header)} columns")
print("✅ Header:", header)

# Build dataframe safely
df = pd.DataFrame(clean_rows, columns=header)
df.columns = df.columns.str.replace("\ufeff", "", regex=True).str.strip()

# Save final cleaned CSV
df.to_csv(output_path, index=False, encoding="utf-8")
print(f"✅ Cleaned CSV saved to: {output_path}")
