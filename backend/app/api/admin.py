
import os
import json
import time
import hmac
import hashlib
import secrets
import base64

from fastapi import APIRouter, HTTPException, Header, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from database.db_postgres import (
    get_all_selling_requests,
    get_all_inspection_requests,
    get_all_maintenance_requests,
    update_selling_request_status,
    update_inspection_request_status,
    update_maintenance_request_status,
    delete_selling_request,
    delete_inspection_request,
    delete_maintenance_request,
    get_pending_car_listings,
    update_car_listing_status
)

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Dashboard"]
)

bearer_scheme = HTTPBearer()


class AdminLogin(BaseModel):
    username: str
    password: str


class StatusUpdate(BaseModel):
    status: str


def create_token(username: str):
    secret = os.getenv("ADMIN_TOKEN_SECRET")

    if not secret:
        raise HTTPException(
            status_code=503,
            detail="Admin token secret is not configured."
        )

    payload = {
        "username": username,
        "expires": int(time.time()) + 3600
    }

    encoded = base64.urlsafe_b64encode(
        json.dumps(payload).encode()
    ).decode().rstrip("=")

    signature = hmac.new(
        secret.encode(),
        encoded.encode(),
        hashlib.sha256
    ).hexdigest()

    return f"{encoded}.{signature}"


def verify_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    secret = os.getenv("ADMIN_TOKEN_SECRET")

    if not secret:
        raise HTTPException(
            status_code=503,
            detail="Admin authentication is not configured."
        )

    token = credentials.credentials

    try:
        encoded, supplied_signature = token.rsplit(".", 1)

        expected_signature = hmac.new(
            secret.encode(),
            encoded.encode(),
            hashlib.sha256
        ).hexdigest()

        if not secrets.compare_digest(
            supplied_signature,
            expected_signature
        ):
            raise ValueError("Invalid signature")

        padding = "=" * (-len(encoded) % 4)

        payload = json.loads(
            base64.urlsafe_b64decode(encoded + padding)
        )

        if payload["expires"] < int(time.time()):
            raise ValueError("Token expired")

        return payload["username"]

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired admin token."
        )


@router.post("/login")
def admin_login(data: AdminLogin):
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")

    if not username or not password:
        raise HTTPException(
            status_code=503,
            detail="Admin login is not configured."
        )

    username_valid = secrets.compare_digest(
        data.username,
        username
    )

    password_valid = secrets.compare_digest(
        data.password,
        password
    )

    if not username_valid or not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Incorrect admin username or password."
        )

    return {
        "access_token": create_token(data.username),
        "token_type": "bearer",
        "expires_in": 3600
    }


protected_router = APIRouter(
    dependencies=[Depends(verify_admin)]
)


# Existing selling, inspection and maintenance endpoints

@protected_router.get("/selling-requests")
def selling_requests():
    return {"requests": get_all_selling_requests()}


@protected_router.get("/inspection-requests")
def inspection_requests():
    return {"requests": get_all_inspection_requests()}


@protected_router.get("/maintenance-requests")
def maintenance_requests():
    return {"requests": get_all_maintenance_requests()}


@protected_router.patch("/selling-requests/{request_id}")
def update_selling_status(request_id: int, data: StatusUpdate):
    updated = update_selling_request_status(request_id, data.status)

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Selling request not found."
        )

    return {
        "status": "success",
        "message": "Selling request status updated."
    }


@protected_router.patch("/inspection-requests/{request_id}")
def update_inspection_status(request_id: int, data: StatusUpdate):
    updated = update_inspection_request_status(request_id, data.status)

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Inspection request not found."
        )

    return {
        "status": "success",
        "message": "Inspection request status updated."
    }


@protected_router.patch("/maintenance-requests/{request_id}")
def update_maintenance_status(request_id: int, data: StatusUpdate):
    updated = update_maintenance_request_status(request_id, data.status)

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found."
        )

    return {
        "status": "success",
        "message": "Maintenance request status updated."
    }


@protected_router.delete("/selling-requests/{request_id}")
def remove_selling_request(request_id: int):
    deleted = delete_selling_request(request_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Selling request not found."
        )

    return {
        "status": "success",
        "message": "Selling request deleted."
    }


@protected_router.delete("/inspection-requests/{request_id}")
def remove_inspection_request(request_id: int):
    deleted = delete_inspection_request(request_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Inspection request not found."
        )

    return {
        "status": "success",
        "message": "Inspection request deleted."
    }


@protected_router.delete("/maintenance-requests/{request_id}")
def remove_maintenance_request(request_id: int):
    deleted = delete_maintenance_request(request_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found."
        )

    return {
        "status": "success",
        "message": "Maintenance request deleted."
    }


# Marketplace admin endpoints

@protected_router.get("/car-listings/pending")
def pending_car_listings():
    return {
        "status": "success",
        "listings": get_pending_car_listings()
    }


@protected_router.patch("/car-listings/{listing_id}")
def review_car_listing(listing_id: int, data: StatusUpdate):
    if data.status not in ("approved", "rejected"):
        raise HTTPException(
            status_code=400,
            detail="Status must be approved or rejected."
        )

    updated = update_car_listing_status(
        listing_id,
        data.status
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Pending car listing not found."
        )

    return {
        "status": "success",
        "message": f"Car listing {data.status} successfully.",
        "listing_id": listing_id,
        "listing_status": data.status
    }


router.include_router(protected_router)
