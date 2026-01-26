import pandas as pd
import numpy as np

# Load market entry events
print("Loading market entry events...")
market_entry = pd.read_csv('data/prepared/market_entry.csv')
market_entry['Entry Date'] = pd.to_datetime(market_entry['Entry Date'])

# Extract year and quarter from entry date
market_entry['Entry_Year'] = market_entry['Entry Date'].dt.year
market_entry['Entry_Quarter'] = market_entry['Entry Date'].dt.quarter

print(f"Found {len(market_entry)} market entry events\n")

# Load filtered market data
print("Loading filtered market data...")
market_data = pd.read_csv('data/prepared/market_entry_filtered_data.csv')
print(f"Loaded {len(market_data):,} rows\n")

# Calculate average fare per passenger for each record
market_data['AVG_FARE'] = market_data['MARKET_FARE'] / market_data['PASSENGERS']

# Results storage
results = []

# Process each market entry event
for idx, entry in market_entry.iterrows():
    dest = entry['Destination']
    entry_year = entry['Entry_Year']
    entry_quarter = entry['Entry_Quarter']
    new_carrier = entry['New Carrier']
    entry_origin = entry['Origin Airport']

    print(f"{idx + 1}. {entry_origin} -> {dest} ({new_carrier} entry: Q{entry_quarter} {entry_year})")

    # Calculate quarter before and after
    if entry_quarter == 1:
        before_year = entry_year - 1
        before_quarter = 4
    else:
        before_year = entry_year
        before_quarter = entry_quarter - 1

    if entry_quarter == 4:
        after_year = entry_year + 1
        after_quarter = 1
    else:
        after_year = entry_year
        after_quarter = entry_quarter + 1

    # Filter data for this destination
    dest_data = market_data[market_data['DEST'] == dest]

    # Get data for quarter before
    before_data = dest_data[
        (dest_data['YEAR'] == before_year) &
        (dest_data['QUARTER'] == before_quarter)
    ]

    # Get data for quarter after
    after_data = dest_data[
        (dest_data['YEAR'] == after_year) &
        (dest_data['QUARTER'] == after_quarter)
    ]

    # Calculate averages by origin airport
    result_row = {
        'Destination': dest,
        'Entry_Origin': entry_origin,
        'New_Carrier': new_carrier,
        'Entry_Date': entry['Entry Date'],
        'Entry_Quarter': f"Q{entry_quarter}_{entry_year}",
        'Before_Quarter': f"Q{before_quarter}_{before_year}",
        'After_Quarter': f"Q{after_quarter}_{after_year}",
    }

    # ORD statistics
    ord_before = before_data[before_data['ORIGIN'] == 'ORD']
    ord_after = after_data[after_data['ORIGIN'] == 'ORD']

    if len(ord_before) > 0:
        # Weighted average: sum of fares / sum of passengers
        ord_before_avg = ord_before['MARKET_FARE'].sum() / ord_before['PASSENGERS'].sum()
        ord_before_passengers = ord_before['PASSENGERS'].sum()
    else:
        ord_before_avg = np.nan
        ord_before_passengers = 0

    if len(ord_after) > 0:
        ord_after_avg = ord_after['MARKET_FARE'].sum() / ord_after['PASSENGERS'].sum()
        ord_after_passengers = ord_after['PASSENGERS'].sum()
    else:
        ord_after_avg = np.nan
        ord_after_passengers = 0

    result_row['ORD_Before_Avg_Fare'] = ord_before_avg
    result_row['ORD_Before_Passengers'] = ord_before_passengers
    result_row['ORD_After_Avg_Fare'] = ord_after_avg
    result_row['ORD_After_Passengers'] = ord_after_passengers
    result_row['ORD_Fare_Change'] = ord_after_avg - ord_before_avg
    result_row['ORD_Fare_Change_Pct'] = ((ord_after_avg - ord_before_avg) / ord_before_avg * 100) if not np.isnan(ord_before_avg) and ord_before_avg > 0 else np.nan

    # MDW statistics
    mdw_before = before_data[before_data['ORIGIN'] == 'MDW']
    mdw_after = after_data[after_data['ORIGIN'] == 'MDW']

    if len(mdw_before) > 0:
        mdw_before_avg = mdw_before['MARKET_FARE'].sum() / mdw_before['PASSENGERS'].sum()
        mdw_before_passengers = mdw_before['PASSENGERS'].sum()
    else:
        mdw_before_avg = np.nan
        mdw_before_passengers = 0

    if len(mdw_after) > 0:
        mdw_after_avg = mdw_after['MARKET_FARE'].sum() / mdw_after['PASSENGERS'].sum()
        mdw_after_passengers = mdw_after['PASSENGERS'].sum()
    else:
        mdw_after_avg = np.nan
        mdw_after_passengers = 0

    result_row['MDW_Before_Avg_Fare'] = mdw_before_avg
    result_row['MDW_Before_Passengers'] = mdw_before_passengers
    result_row['MDW_After_Avg_Fare'] = mdw_after_avg
    result_row['MDW_After_Passengers'] = mdw_after_passengers
    result_row['MDW_Fare_Change'] = mdw_after_avg - mdw_before_avg
    result_row['MDW_Fare_Change_Pct'] = ((mdw_after_avg - mdw_before_avg) / mdw_before_avg * 100) if not np.isnan(mdw_before_avg) and mdw_before_avg > 0 else np.nan

    results.append(result_row)

    # Print summary
    print(f"   Before (Q{before_quarter} {before_year}):")
    print(f"      ORD: ${ord_before_avg:.2f} avg fare ({ord_before_passengers:.0f} pax)")
    print(f"      MDW: ${mdw_before_avg:.2f} avg fare ({mdw_before_passengers:.0f} pax)")
    print(f"   After (Q{after_quarter} {after_year}):")
    print(f"      ORD: ${ord_after_avg:.2f} avg fare ({ord_after_passengers:.0f} pax)")
    print(f"      MDW: ${mdw_after_avg:.2f} avg fare ({mdw_after_passengers:.0f} pax)")
    print(f"   Change:")
    print(f"      ORD: ${result_row['ORD_Fare_Change']:.2f} ({result_row['ORD_Fare_Change_Pct']:.1f}%)")
    print(f"      MDW: ${result_row['MDW_Fare_Change']:.2f} ({result_row['MDW_Fare_Change_Pct']:.1f}%)")
    print()

# Create DataFrame
results_df = pd.DataFrame(results)

# Round numeric columns for display
numeric_cols = results_df.select_dtypes(include=[np.number]).columns
results_df[numeric_cols] = results_df[numeric_cols].round(2)

# Save to CSV
output_path = 'data/prepared/market_entry_fare_analysis.csv'
results_df.to_csv(output_path, index=False)
print(f"\nSaved results to: {output_path}")

# Display summary statistics
print("\n" + "="*80)
print("SUMMARY STATISTICS")
print("="*80)
print(f"\nAverage fare changes:")
print(f"  ORD: ${results_df['ORD_Fare_Change'].mean():.2f} ({results_df['ORD_Fare_Change_Pct'].mean():.1f}%)")
print(f"  MDW: ${results_df['MDW_Fare_Change'].mean():.2f} ({results_df['MDW_Fare_Change_Pct'].mean():.1f}%)")

print(f"\nRoutes with fare decreases:")
print(f"  ORD: {(results_df['ORD_Fare_Change'] < 0).sum()} out of {len(results_df)}")
print(f"  MDW: {(results_df['MDW_Fare_Change'] < 0).sum()} out of {len(results_df)}")

# Display the dataframe
print("\n" + "="*80)
print("DETAILED RESULTS")
print("="*80)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)
print(results_df.to_string(index=False))
