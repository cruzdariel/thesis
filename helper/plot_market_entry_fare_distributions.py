import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (20, 24)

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
print(f"Loaded {len(market_data):,} rows")

# Filter for nonstop flights only (MARKET_COUPONS == 1)
market_data = market_data[market_data['MARKET_COUPONS'] == 1]
print(f"Filtered to {len(market_data):,} nonstop flights\n")

# Calculate average fare per passenger for each record
market_data['AVG_FARE'] = market_data['MARKET_FARE'] / market_data['PASSENGERS']

# Filter out extreme outliers (fares > $2000 or < $5)
market_data = market_data[(market_data['AVG_FARE'] >= 5) & (market_data['AVG_FARE'] <= 2000)]

# Create subplots - 5 rows, 4 columns
fig, axes = plt.subplots(5, 4, figsize=(20, 24))
axes = axes.flatten()

# Process each market entry event
for idx, entry in market_entry.iterrows():
    dest = entry['Destination']
    entry_year = entry['Entry_Year']
    entry_quarter = entry['Entry_Quarter']
    new_carrier = entry['New Carrier']
    entry_origin = entry['Origin Airport']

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

    # Filter data for ORD to this destination
    dest_data = market_data[(market_data['DEST'] == dest) & (market_data['ORIGIN'] == 'ORD')]

    # Get data for quarter before
    before_data = dest_data[
        (dest_data['YEAR'] == before_year) &
        (dest_data['QUARTER'] == before_quarter)
    ]['AVG_FARE'].values

    # Get data for quarter after
    after_data = dest_data[
        (dest_data['YEAR'] == after_year) &
        (dest_data['QUARTER'] == after_quarter)
    ]['AVG_FARE'].values

    # Prepare data for box plot
    plot_data = []
    labels = []

    if len(before_data) > 0:
        plot_data.append(before_data)
        labels.append(f'Before\nQ{before_quarter} {before_year}')

    if len(after_data) > 0:
        plot_data.append(after_data)
        labels.append(f'After\nQ{after_quarter} {after_year}')

    # Create box plot
    ax = axes[idx]

    if len(plot_data) > 0:
        bp = ax.boxplot(plot_data, labels=labels, patch_artist=True,
                        widths=0.6,
                        medianprops=dict(color='red', linewidth=2),
                        boxprops=dict(facecolor='lightblue', edgecolor='black'),
                        whiskerprops=dict(color='black'),
                        capprops=dict(color='black'))

        # Calculate statistics
        before_median = np.median(before_data) if len(before_data) > 0 else 0
        after_median = np.median(after_data) if len(after_data) > 0 else 0
        median_change = after_median - before_median
        median_pct_change = (median_change / before_median * 100) if before_median > 0 else 0

        before_mean = np.mean(before_data) if len(before_data) > 0 else 0
        after_mean = np.mean(after_data) if len(after_data) > 0 else 0
        mean_change = after_mean - before_mean

        # Title with destination and entry info
        title = f'{entry_origin} → {dest} ({new_carrier} entry Q{entry_quarter} {entry_year})\n'
        title += f'Median: ${before_median:.2f} → ${after_median:.2f} ({median_pct_change:+.1f}%)'
        ax.set_title(title, fontsize=10, fontweight='bold')

        ax.set_ylabel('Average Fare ($)', fontsize=9)
        ax.set_xlabel('Period', fontsize=9)
        ax.tick_params(axis='both', labelsize=8)
        ax.grid(True, alpha=0.3)

        # Add sample size annotations
        if len(before_data) > 0:
            ax.text(1, ax.get_ylim()[0], f'n={len(before_data)}',
                   ha='center', va='top', fontsize=7, color='gray')
        if len(after_data) > 0:
            ax.text(2, ax.get_ylim()[0], f'n={len(after_data)}',
                   ha='center', va='top', fontsize=7, color='gray')
    else:
        ax.text(0.5, 0.5, 'No data available',
               ha='center', va='center', transform=ax.transAxes)
        ax.set_title(f'{entry_origin} → {dest}', fontsize=10)

# Remove empty subplots if any
for idx in range(len(market_entry), len(axes)):
    fig.delaxes(axes[idx])

plt.suptitle('ORD Nonstop Fare Distributions Before and After Market Entry at MDW\n(Box plots show median, quartiles, and outliers - Nonstop flights only)',
             fontsize=16, fontweight='bold', y=0.995)
plt.tight_layout(rect=[0, 0, 1, 0.99])

# Save figure
output_path = 'data/prepared/market_entry_fare_boxplots_nonstop.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nSaved box plot to: {output_path}")

# Also create a summary statistics table
print("\n" + "="*80)
print("SUMMARY STATISTICS FOR ORD NONSTOP FARES")
print("="*80)

summary_stats = []
for idx, entry in market_entry.iterrows():
    dest = entry['Destination']
    entry_year = entry['Entry_Year']
    entry_quarter = entry['Entry_Quarter']
    new_carrier = entry['New Carrier']
    entry_origin = entry['Origin Airport']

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

    # Filter data for ORD to this destination
    dest_data = market_data[(market_data['DEST'] == dest) & (market_data['ORIGIN'] == 'ORD')]

    # Get data for quarter before
    before_data = dest_data[
        (dest_data['YEAR'] == before_year) &
        (dest_data['QUARTER'] == before_quarter)
    ]['AVG_FARE'].values

    # Get data for quarter after
    after_data = dest_data[
        (dest_data['YEAR'] == after_year) &
        (dest_data['QUARTER'] == after_quarter)
    ]['AVG_FARE'].values

    if len(before_data) > 0 and len(after_data) > 0:
        before_median = np.median(before_data)
        after_median = np.median(after_data)
        median_change = after_median - before_median
        median_pct_change = (median_change / before_median * 100)

        before_mean = np.mean(before_data)
        after_mean = np.mean(after_data)
        mean_change = after_mean - before_mean
        mean_pct_change = (mean_change / before_mean * 100)

        summary_stats.append({
            'Destination': dest,
            'Entry_Origin': entry_origin,
            'New_Carrier': new_carrier,
            'Entry_Date': f'Q{entry_quarter} {entry_year}',
            'Before_Median': before_median,
            'After_Median': after_median,
            'Median_Change': median_change,
            'Median_Change_Pct': median_pct_change,
            'Before_Mean': before_mean,
            'After_Mean': after_mean,
            'Mean_Change': mean_change,
            'Mean_Change_Pct': mean_pct_change,
            'Before_N': len(before_data),
            'After_N': len(after_data)
        })

summary_df = pd.DataFrame(summary_stats)
summary_df = summary_df.round(2)

# Save summary statistics
summary_output = 'data/prepared/market_entry_ord_fare_statistics_nonstop.csv'
summary_df.to_csv(summary_output, index=False)
print(f"\nSaved summary statistics to: {summary_output}")

print("\n" + summary_df.to_string(index=False))

# Overall statistics
print("\n" + "="*80)
print("OVERALL STATISTICS")
print("="*80)
print(f"Average median fare change: ${summary_df['Median_Change'].mean():.2f} ({summary_df['Median_Change_Pct'].mean():.1f}%)")
print(f"Average mean fare change: ${summary_df['Mean_Change'].mean():.2f} ({summary_df['Mean_Change_Pct'].mean():.1f}%)")
print(f"Routes with median fare decrease: {(summary_df['Median_Change'] < 0).sum()} out of {len(summary_df)}")
print(f"Routes with mean fare decrease: {(summary_df['Mean_Change'] < 0).sum()} out of {len(summary_df)}")

plt.show()
