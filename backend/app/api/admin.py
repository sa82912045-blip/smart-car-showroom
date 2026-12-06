from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database.db_postgres import (
    get_all_selling_requests,
    get_all_inspection_requests,
    get_all_maintenance_requests,
    update_selling_request_status,
    update_inspection_request_status,
    update_maintenance_request_status
)

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Dashboard"]
)


class StatusUpdate(BaseModel):
    status: str


@router.get("/selling-requests")
def selling_requests():
    return {"requests": get_all_selling_requests()}


@router.get("/inspection-requests")
def inspection_requests():
    return {"requests": get_all_inspection_requests()}


@router.get("/maintenance-requests")
def maintenance_requests():
    return {"requests": get_all_maintenance_requests()}


@router.patch("/selling-requests/{request_id}")
def update_selling_status(request_id: int, data: StatusUpdate):
    try:
        update_selling_request_status(request_id, data.status)
        return {
            "status": "success",
            "message": "Selling request status updated."
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.patch("/inspection-requests/{request_id}")
def update_inspection_status(request_id: int, data: StatusUpdate):
    updated = update_inspection_request_status(request_id, data.status)

    if not updated:
        raise HTTPException(status_code=404, detail="Inspection request not found.")

    return {
        "status": "success",
        "message": "Inspection request status updated."
    }


@router.patch("/maintenance-requests/{request_id}")
def update_maintenance_status(request_id: int, data: StatusUpdate):
    updated = update_maintenance_request_status(request_id, data.status)

    if not updated:
        raise HTTPException(status_code=404, detail="Maintenance request not found.")

    return {
        "status": "success",
        "message": "Maintenance request status updated."
    }
