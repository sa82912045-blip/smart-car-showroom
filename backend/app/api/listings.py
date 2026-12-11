
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from database.db_postgres import (
    add_car_listing,
    get_approved_car_listings
)

router = APIRouter(
    prefix="/api/listings",
    tags=["Car Marketplace"]
)


class CarListingCreate(BaseModel):
    seller_name: str = Field(min_length=2, max_length=100)
    seller_phone: str = Field(min_length=7, max_length=20)

    make: str
    model: str
    year: int = Field(ge=1900, le=2100)
    price_lakh: float = Field(gt=0)
    mileage_km: int = Field(ge=0)

    city: str
    condition: str
    fuel: str
    transmission: str
    description: str = Field(default="", max_length=2000)


@router.post("/")
def create_listing(data: CarListingCreate):
    try:
        listing_id = add_car_listing(
            seller_name=data.seller_name,
            seller_phone=data.seller_phone,
            make=data.make,
            model=data.model,
            year=data.year,
            price_lakh=data.price_lakh,
            mileage_km=data.mileage_km,
            city=data.city,
            condition=data.condition,
            fuel=data.fuel,
            transmission=data.transmission,
            description=data.description
        )

        return {
            "status": "success",
            "message": "Car listing submitted for admin approval.",
            "listing_id": listing_id,
            "listing_status": "pending"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to submit car listing."
        )


@router.get("/")
def get_public_listings():
    try:
        listings = get_approved_car_listings()

        return {
            "status": "success",
            "total": len(listings),
            "listings": listings
        }

    except Exception as e:
        print("PUBLIC LISTINGS ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch car listings."
        )
