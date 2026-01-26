import pandas as pd

# Load market entry events
market_entry = pd.read_csv('data/prepared/market_entry.csv')
market_entry['Entry Date'] = pd.to_datetime(market_entry['Entry Date'])

# Get unique destinations
destinations = market_entry['Destination'].unique()
print(f"Found {len(destinations)} unique destinations in market entry events:")
print(sorted(destinations))

# Load merged market data
print("\nLoading merged market data...")
merged_data = pd.read_csv('data/prepared/merged_market_data.csv')
print(f"Total rows in merged data: {len(merged_data):,}")

# Chicago airports
CHICAGO_AIRPORTS = ['ORD', 'MDW']

# Filter for flights from Chicago airports to market entry destinations
print("\nFiltering for Chicago -> Market Entry Destinations...")
filtered_df = merged_data[
    (merged_data['ORIGIN'].isin(CHICAGO_AIRPORTS)) &
    (merged_data['DEST'].isin(destinations))
].copy()

print(f"\nFiltered rows: {len(filtered_df):,}")
print(f"Unique routes: {filtered_df[['ORIGIN', 'DEST']].drop_duplicates().shape[0]}")
print(f"Year range: {filtered_df['YEAR'].min()} to {filtered_df['YEAR'].max()}")
print(f"Quarter range: Q{filtered_df['QUARTER'].min()} to Q{filtered_df['QUARTER'].max()}")

# Save to CSV
output_path = 'data/prepared/market_entry_filtered_data.csv'
print(f"\nSaving filtered data to: {output_path}")
filtered_df.to_csv(output_path, index=False)
print("Done!")

# Print summary statistics
print("\n" + "="*60)
print("SUMMARY BY DESTINATION:")
print("="*60)
summary = filtered_df.groupby('DEST').agg({
    'ORIGIN': lambda x: ', '.join(sorted(x.unique())),
    'YEAR': ['min', 'max'],
    'PASSENGERS': 'sum',
    'MKT_ID': 'count'
}).round(0)
summary.columns = ['Chicago Airports', 'Min Year', 'Max Year', 'Total Passengers', 'Num Records']
summary = summary.sort_index()
print(summary.to_string())

# Detailed breakdown by origin
print("\n" + "="*60)
print("DETAILED BREAKDOWN BY ORIGIN-DESTINATION:")
print("="*60)
detailed = filtered_df.groupby(['ORIGIN', 'DEST']).agg({
    'YEAR': ['min', 'max'],
    'PASSENGERS': 'sum',
    'MKT_ID': 'count'
}).round(0)
detailed.columns = ['Min Year', 'Max Year', 'Total Passengers', 'Num Records']
print(detailed.to_string())
