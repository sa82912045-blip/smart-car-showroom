
import pandas as pd

# Load original dataset
df = pd.read_csv("ml_model/OLX_cars_dataset00.csv")

print("Original records:", len(df))

# Remove duplicate records
df = df.drop_duplicates()

# Select features
features = [
    "Make",
    "Model",
    "Year",
    "KM's driven",
    "Fuel",
    "Transmission"
]

target = "Price"

# Keep required columns
df = df[features + [target]].copy()

# Convert numeric columns
numeric_columns = ["Year", "KM's driven", "Price"]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Clean text columns
text_columns = ["Make", "Model", "Fuel", "Transmission"]

for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

# Remove missing values
df = df.dropna()

# Remove invalid records
df = df[
    (df["Year"] >= 1980) &
    (df["Year"] <= 2026) &
    (df["KM's driven"] >= 0) &
    (df["Price"] > 0)
]

# Save cleaned dataset
df.to_csv("ml_model/cleaned_cars.csv", index=False)

print("\nData cleaning completed!")
print("Cleaned records:", len(df))
print("Columns:", list(df.columns))
print("Saved: ml_model/cleaned_cars.csv")
