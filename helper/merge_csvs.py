import pandas as pd
import glob
import os

# Get all CSV files in the db1b directory
csv_files = glob.glob('/Users/dariel/Projects/thesis/data/raw/db1b/*.csv')

# Sort files to ensure consistent ordering
csv_files.sort()

print(f"Found {len(csv_files)} CSV files to merge")

# Read and concatenate all CSV files
dfs = []
for i, file in enumerate(csv_files, 1):
    print(f"Reading file {i}/{len(csv_files)}: {os.path.basename(file)}")
    df = pd.read_csv(file)
    dfs.append(df)

# Concatenate all dataframes
print("\nMerging all dataframes...")
merged_df = pd.concat(dfs, ignore_index=True)

print(f"Total rows in merged data: {len(merged_df):,}")
print(f"Total columns: {len(merged_df.columns)}")

# Save to prepared directory
output_path = '/Users/dariel/Projects/thesis/data/prepared/merged_market_data.csv'
print(f"\nSaving merged data to: {output_path}")
merged_df.to_csv(output_path, index=False)

print("Done!")
