
from pathlib import Path

import joblib
import pandas as pd


# --------------------------------------------------
# 1. Locate the trained ML model
# --------------------------------------------------

MODEL_FILENAME = "demand_prediction_model.pkl"

MODEL_PATH = next(
    (
        parent / "ml" / "models" / MODEL_FILENAME
        for parent in Path(__file__).resolve().parents
        if (parent / "ml" / "models" / MODEL_FILENAME).is_file()
    ),
    None
)

if MODEL_PATH is None:
    raise FileNotFoundError(
        f"ML model file not found: {MODEL_FILENAME}"
    )


# --------------------------------------------------
# 2. Load the model
# --------------------------------------------------

model = joblib.load(MODEL_PATH)


# --------------------------------------------------
# 3. Predict food pickup demand
# --------------------------------------------------

def predict_demand(
    city: str,
    food_category: str,
    day_of_week: int,
    month: int,
    previous_day_requests: float,
    previous_7day_avg: float
) -> int:

    input_data = pd.DataFrame([{
        "city": city,
        "food_category": food_category,
        "day_of_week": day_of_week,
        "month": month,
        "previous_day_requests": previous_day_requests,
        "previous_7day_avg": previous_7day_avg
    }])

    prediction = model.predict(input_data)[0]

    return max(0, round(float(prediction)))
