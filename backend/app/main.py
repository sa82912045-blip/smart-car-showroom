from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.listings import router as listings_router

from database.db_postgres import create_database
from backend.app.api.cars import router as cars_router
from backend.app.api.price import router as price_router
from backend.app.api.agent import router as agent_router
from backend.app.api.selling import router as selling_router
from backend.app.api.inspection import router as inspection_router
from backend.app.api.maintenance import router as maintenance_router
from backend.app.api.admin import router as admin_router

app = FastAPI(
    title="Smart Car Showroom API",
    description="Backend API for our AI-powered car marketplace",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    create_database()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://smart-car-showroom.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cars_router)
app.include_router(price_router)
app.include_router(agent_router)
app.include_router(selling_router)
app.include_router(inspection_router)
app.include_router(maintenance_router)
app.include_router(admin_router)
app.include_router(listings_router)
@app.get("/")
def home():
    return {
        "message": "Smart Car Showroom API is running!",
        "status": "success"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
