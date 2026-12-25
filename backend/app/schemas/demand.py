


from pydantic import BaseModel
from typing import Literal


class DemandPredictionRequest(BaseModel):

    city: Literal[
        "Hyderabad",
        "Secunderabad",
        "Warangal"
    ]

    food_category: Literal[
        "vegetarian",
        "non-vegetarian",
        "vegan"
    ]


class DemandPredictionResponse(BaseModel):

    city: str
    food_category: str
    prediction_date: str
    predicted_requests: int
    previous_day_requests: int
    previous_7day_avg: float
