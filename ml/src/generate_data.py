
import numpy as np
import pandas as pd
from pathlib import Path

# Ensure reproducible results
np.random.seed(42)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "ml" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Simulation configuration
cities = {
    "Hyderabad": 1.0,
    "Secunderabad": 0.75,
    "Warangal": 0.55
}

food_categories = {
    "vegetarian": 1.0,
    "non-vegetarian": 0.65,
    "vegan": 0.35
}

dates = pd.date_range(
    start="2025-01-01",
    end="2026-12-31",
    freq="D"
)

records = []

# Generate simulated daily demand
for city, city_factor in cities.items():

    for category, category_factor in food_categories.items():

        for date in dates:

            # Weekly demand pattern
            weekday_factor = 1.2 if date.dayofweek in [5, 6] else 1.0

            # Seasonal demand pattern
            seasonal_factor = (
                1 + 0.15 * np.sin(2 * np.pi * date.dayofyear / 365.25)
            )

            # Base demand
            base_demand = 12

            # Calculate expected demand
            expected_demand = (
                base_demand
                * city_factor
                * category_factor
                * weekday_factor
                * seasonal_factor
            )

            # Add random variation
            requests = np.random.poisson(expected_demand)

            records.append({
                "date": date,
                "city": city,
                "food_category": category,
                "total_requests": requests
            })

# Create DataFrame
df = pd.DataFrame(records)

# Sort records chronologically
df = df.sort_values(
    ["city", "food_category", "date"]
).reset_index(drop=True)

# Extract calendar features
df["day_of_week"] = df["date"].dt.dayofweek
df["month"] = df["date"].dt.month

# Historical demand features
grouped = df.groupby(
    ["city", "food_category"]
)["total_requests"]

df["previous_day_requests"] = grouped.shift(1)

df["previous_7day_avg"] = grouped.transform(
    lambda values: values.shift(1).rolling(7).mean()
)

# Remove rows without sufficient historical data
df = df.dropna().reset_index(drop=True)

# Save dataset
output_path = DATA_DIR / "synthetic_demand.csv"

df.to_csv(output_path, index=False)

print("Synthetic dataset generated successfully!")
print(f"Dataset location: {output_path}")
print(f"Total records: {len(df)}")
print("\nFirst five records:")
print(df.head())

print("\nDataset information:")
print(df.info())

print("\nDemand statistics:")
print(df["total_requests"].describe())
