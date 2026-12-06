from fastapi import APIRouter, HTTPException
from backend.app.schemas.selling import SellingRequest
from agents.selling_agent import submit_selling_request
from backend.app.services.email_notifications import send_notification_email

router = APIRouter(
    prefix="/api/selling",
    tags=["AI Selling Agent"]
)


@router.post("/submit")
def submit_car_for_sale(request: SellingRequest):
    try:
        result = submit_selling_request(
            customer_name=request.customer_name,
            phone=request.phone,
            make=request.make,
            model_name=request.model_name,
            year=request.year,
            mileage_km=request.mileage_km,
            fuel=request.fuel,
            transmission=request.transmission
        )

        email_result = send_notification_email(
            subject="New Car Selling Request",
            message=f"""
A new car selling request has been submitted.

Customer: {request.customer_name}
Phone: {request.phone}
Car: {request.year} {request.make} {request.model_name}
Mileage: {request.mileage_km} km
Fuel: {request.fuel}
Transmission: {request.transmission}

Result:
{result}
"""
        )

        return {
            "status": "success",
            "result": result,
            "email_notification": email_result
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))