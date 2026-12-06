from fastapi import APIRouter, HTTPException
from backend.app.schemas.price import PricePredictionRequest
from agents.selling_agent import estimate_car_price

router = APIRouter(
    prefix="/api/price",
    tags=["ML Price Prediction"]
)


@router.post("/predict")
def predict_price(car: PricePredictionRequest):
    try:
        result = estimate_car_price(
            make=car.make,
            model_name=car.model_name,
            year=car.year,
            mileage_km=car.mileage_km,
            fuel=car.fuel,
            transmission=car.transmission
        )

        return {
            "status": "success",
            "prediction": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )