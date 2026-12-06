from pydantic import BaseModel, Field

class PricePredictionRequest(BaseModel):
    make: str
    model_name: str
    year: int = Field(gt=1980, le=2035)
    mileage_km: int = Field(ge=0)
    fuel: str
    transmission: str