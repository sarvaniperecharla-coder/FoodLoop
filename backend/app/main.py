from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.donations import router as donations_router
from app.api.ngos import router as ngos_router
from app.api.admin import router as admin_router
from app.api.matching import router as matching_router
from app.api.volunteers import router as volunteers_router
from app.api.pickups import router as pickups_router
from app.api.notifications import router as notifications_router
from app.api.demand import router as demand_router
from app.api.analytics import router as analytics_router
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

from app.core.database import Base, engine
import app.models

from app.services.heartbeat_scheduler import (
    start_heartbeat_scheduler,
    scheduler
)

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create all database tables if they do not exist.
    Base.metadata.create_all(bind=engine)

    # Start the heartbeat scheduler.
    start_heartbeat_scheduler()

    yield

    # Stop the scheduler when the application shuts down.
    if scheduler.running:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title="FoodLoop API",
    description="An Intelligent Food Waste Redistribution Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        settings.FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(donations_router)
app.include_router(ngos_router)
app.include_router(admin_router)
app.include_router(matching_router)
app.include_router(volunteers_router)
app.include_router(pickups_router)
app.include_router(notifications_router)
app.include_router(demand_router)
app.include_router(analytics_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to FoodLoop API",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FoodLoop"
    }
