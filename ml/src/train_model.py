
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.ensemble import GradientBoostingRegressor

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error, r2_score

# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "ml" / "data" / "synthetic_demand.csv"
MODEL_DIR = PROJECT_ROOT / "ml" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Load dataset
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# --------------------------------------------------
# 3. Define features and target
# --------------------------------------------------

features = [
    "city",
    "food_category",
    "day_of_week",
    "month",
    "previous_day_requests",
    "previous_7day_avg"
]

target = "total_requests"

X = df[features]
y = df[target]

# --------------------------------------------------
# 4. Chronological train-test split
# --------------------------------------------------

split_date = pd.Timestamp("2026-07-01")

train_mask = df["date"] < split_date
test_mask = df["date"] >= split_date

X_train = X[train_mask]
X_test = X[test_mask]

y_train = y[train_mask]
y_test = y[test_mask]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# --------------------------------------------------
# 5. Preprocessing
# --------------------------------------------------

categorical_features = ["city", "food_category"]

numerical_features = [
    "day_of_week",
    "month",
    "previous_day_requests",
    "previous_7day_avg"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)

# --------------------------------------------------
# 6. Define models
# --------------------------------------------------

models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=100,
        max_depth=12,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}

results = {}
trained_models = {}

# --------------------------------------------------
# 7. Train and evaluate models
# --------------------------------------------------

for model_name, model in models.items():

    print(f"\nTraining {model_name}...")

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ]
    )

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(mean_squared_error(y_test, predictions))

    r2 = r2_score(y_test, predictions)

    results[model_name] = {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }

    trained_models[model_name] = pipeline

    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2 Score: {r2:.4f}")

# --------------------------------------------------
# 7.5 Baseline evaluation
# --------------------------------------------------

baseline_predictions = X_test["previous_7day_avg"]

baseline_mae = mean_absolute_error(
    y_test,
    baseline_predictions
)

baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

print("\nBaseline Model (Previous 7-Day Average)")
print(f"MAE: {baseline_mae:.4f}")
print(f"RMSE: {baseline_rmse:.4f}")

# --------------------------------------------------
# 8. Compare models
# --------------------------------------------------

results_df = pd.DataFrame(results).T

print("\nModel Comparison:")
print(results_df)

# --------------------------------------------------
# 9. Select best model based on MAE
# --------------------------------------------------

best_model_name = results_df["MAE"].idxmin()

best_model = trained_models[best_model_name]

print("\nBest Model:", best_model_name)

# --------------------------------------------------
# 10. Save best model
# --------------------------------------------------

model_path = MODEL_DIR / "demand_prediction_model.pkl"

joblib.dump(best_model, model_path)

print("\nBest model saved successfully!")
print("Model path:", model_path)
