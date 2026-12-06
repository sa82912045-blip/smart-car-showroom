from pydantic import BaseModel, Field


class MaintenanceRequest(BaseModel):
    customer_name: str
    phone: str
    make: str
    model: str
    year: int = Field(gt=1980, le=2035)
    city: str
    service_type: str
    preferred_date: str
    notes: str = ""