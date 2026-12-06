
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database.db_postgres import (
    get_public_cars,
    add_car,
    update_car,
    delete_car
)

router = APIRouter(
    prefix="/api/cars",
    tags=["Cars"]
)


# Car data model
class CarCreate(BaseModel):
    make: str
    model: str
    year: int
    price: float
    mileage: int
    city: str
    condition: str
    fuel: str
    transmission: str


# Get latest 12 cars for public website
@router.get("/")
def get_cars():
    try:
        return get_public_cars(limit=12)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# Add new car
@router.post("/")
def create_car(data: CarCreate):
    try:
        add_car(
            data.make,
            data.model,
            data.year,
            data.price,
            data.mileage,
            data.city,
            data.condition,
            data.fuel,
            data.transmission
        )

        return {
            "status": "success",
            "message": "Car added successfully."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# Update existing car
@router.put("/{car_id}")
def edit_car(car_id: int, data: CarCreate):
    try:
        update_car(
            car_id,
            data.make,
            data.model,
            data.year,
            data.price,
            data.mileage,
            data.city,
            data.condition,
            data.fuel,
            data.transmission
        )

        return {
            "status": "success",
            "message": "Car updated successfully."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# Delete existing car
@router.delete("/{car_id}")
def remove_car(car_id: int):
    try:
        deleted = delete_car(car_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Car not found."
            )

        return {
            "status": "success",
            "message": "Car deleted successfully."
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

