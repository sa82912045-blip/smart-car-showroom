
from fastapi import APIRouter, HTTPException
from backend.app.schemas.maintenance import MaintenanceRequest
from database.db_postgres import save_maintenance_request
from backend.app.services.email_notifications import send_notification_email

router = APIRouter(
    prefix="/api/maintenance",
    tags=["Maintenance Agent"]
)


@router.post("/book")
def book_maintenance(request: MaintenanceRequest):
    try:
        save_maintenance_request(
            customer_name=request.customer_name,
            phone=request.phone,
            make=request.make,
            model=request.model,
            year=request.year,
            city=request.city,
            service_type=request.service_type,
            preferred_date=request.preferred_date,
            notes=request.notes
        )

        email_result = send_notification_email(
            subject="New Car Maintenance Booking",
            message=f"""
A new car maintenance booking has been submitted.

Customer: {request.customer_name}
Phone: {request.phone}
Car: {request.year} {request.make} {request.model}
City: {request.city}
Service Type: {request.service_type}
Preferred Date: {request.preferred_date}
Notes: {request.notes}
"""
        )

        return {
            "status": "success",
            "message": "Maintenance request saved successfully.",
            "email_notification": email_result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

