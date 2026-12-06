
from fastapi import APIRouter, HTTPException
from backend.app.schemas.inspection import InspectionRequest
from database.db_postgres import save_inspection_request
from backend.app.services.email_notifications import send_notification_email

router = APIRouter(
    prefix="/api/inspection",
    tags=["Inspection Agent"]
)


@router.post("/book")
def book_inspection(request: InspectionRequest):
    try:
        save_inspection_request(
            customer_name=request.customer_name,
            phone=request.phone,
            make=request.make,
            model=request.model,
            year=request.year,
            city=request.city,
            preferred_date=request.preferred_date,
            notes=request.notes
        )

        email_result = send_notification_email(
            subject="New Car Inspection Booking",
            message=f"""
A new car inspection booking has been submitted.

Customer: {request.customer_name}
Phone: {request.phone}
Car: {request.year} {request.make} {request.model}
City: {request.city}
Preferred Date: {request.preferred_date}
Notes: {request.notes}
"""
        )

        return {
            "status": "success",
            "message": "Inspection request saved successfully.",
            "email_notification": email_result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

