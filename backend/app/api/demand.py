


from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.demand import (
    DemandPredictionRequest,
    DemandPredictionResponse
)

from app.services.demand_prediction import predict_demand
from app.services.historical_demand import get_historical_demand


router = APIRouter(
    prefix="/demand",
    tags=["Demand Prediction"]
)


@router.post(
    "/predict",
    response_model=DemandPredictionResponse
)
def predict_food_demand(
    request: DemandPredictionRequest,
    db: Session = Depends(get_db)
):

    # Step 1: Determine tomorrow's date.
    prediction_date = date.today() + timedelta(days=1)

    # Step 2: Calculate day of week and month.
    day_of_week = prediction_date.weekday()
    month = prediction_date.month

    # Step 3: Retrieve historical demand from MySQL.
    try:
        historical_data = get_historical_demand(
            db=db,
            city=request.city,
            food_category=request.food_category,
            target_date=prediction_date
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    previous_day_requests = historical_data[
        "previous_day_requests"
    ]

    previous_7day_avg = historical_data[
        "previous_7day_avg"
    ]

    # Step 4: Generate the ML prediction.
    predicted_requests = predict_demand(
        city=request.city,
        food_category=request.food_category,
        day_of_week=day_of_week,
        month=month,
        previous_day_requests=previous_day_requests,
        previous_7day_avg=previous_7day_avg
    )

    # Step 5: Return the prediction and historical information.
    return DemandPredictionResponse(
        city=request.city,
        food_category=request.food_category,
        prediction_date=prediction_date.isoformat(),
        predicted_requests=predicted_requests,
        previous_day_requests=previous_day_requests,
        previous_7day_avg=previous_7day_avg
    )
