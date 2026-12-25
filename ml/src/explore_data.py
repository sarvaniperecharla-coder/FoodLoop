
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "ml" / "data" / "synthetic_demand.csv"
OUTPUT_DIR = PROJECT_ROOT / "ml" / "notebooks"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully!")
print("Shape:", df.shape)

# 1. Average demand by city
city_demand = df.groupby("city")["total_requests"].mean()

plt.figure(figsize=(8, 5))
city_demand.plot(kind="bar")
plt.title("Average Pickup Demand by City")
plt.xlabel("City")
plt.ylabel("Average Daily Requests")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "demand_by_city.png")
plt.close()

# 2. Average demand by food category
category_demand = df.groupby("food_category")["total_requests"].mean()

plt.figure(figsize=(8, 5))
category_demand.plot(kind="bar")
plt.title("Average Pickup Demand by Food Category")
plt.xlabel("Food Category")
plt.ylabel("Average Daily Requests")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "demand_by_category.png")
plt.close()

# 3. Average demand by day of the week
weekday_demand = df.groupby("day_of_week")["total_requests"].mean()

weekday_names = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_demand.index = [
    weekday_names[int(day)] for day in weekday_demand.index
]

plt.figure(figsize=(9, 5))
weekday_demand.plot(kind="line", marker="o")
plt.title("Average Pickup Demand by Day of Week")
plt.xlabel("Day of Week")
plt.ylabel("Average Daily Requests")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "demand_by_weekday.png")
plt.close()

# Display numerical analysis
print("\nAverage demand by city:")
print(city_demand)

print("\nAverage demand by category:")
print(category_demand)

print("\nAverage demand by weekday:")
print(weekday_demand)

print("\nEDA completed successfully!")
print("Visualizations saved in:", OUTPUT_DIR)
