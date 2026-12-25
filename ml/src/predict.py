
from pathlib import Path

import joblib
import pandas as pd


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "ml" / "models" / "demand_prediction_model.pkl"


# --------------------------------------------------
# 2. Load the trained model
# --------------------------------------------------

model = joblib.load(MODEL_PATH)

print("Demand prediction model loaded successfully!")


# --------------------------------------------------
# 3. Define prediction function
# --------------------------------------------------

def predict_demand(
    city,
    food_category,
    day_of_week,
    month,
    previous_day_requests,
    previous_7day_avg
):

    input_data = pd.DataFrame([{
        "city": city,
        "food_category": food_category,
        "day_of_week": day_of_week,
        "month": month,
        "previous_day_requests": previous_day_requests,
        "previous_7day_avg": previous_7day_avg
    }])

    prediction = model.predict(input_data)[0]

    prediction = max(0, round(prediction))

    return prediction


# --------------------------------------------------
# 4. Test the prediction function
# --------------------------------------------------

if __name__ == "__main__":

    test_cases = [
        ("Hyderabad", "vegetarian"),
        ("Hyderabad", "vegan"),
        ("Secunderabad", "vegetarian"),
        ("Warangal", "non-vegetarian")
    ]

    for city, category in test_cases:

        prediction = predict_demand(
            city=city,
            food_category=category,
            day_of_week=1,
            month=12,
            previous_day_requests=8,
            previous_7day_avg=7.5
        )

        print(
            f"{city} | {category} | "
            f"Predicted requests: {prediction}"
        )