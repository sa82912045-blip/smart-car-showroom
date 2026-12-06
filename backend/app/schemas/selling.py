from pydantic import BaseModel, Field


class SellingRequest(BaseModel):
    customer_name: str
    phone: str
    make: str
    model_name: str
    year: int = Field(gt=1980, le=2035)
    mileage_km: int = Field(ge=0)
    fuel: str
    transmission: str