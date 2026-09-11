import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.db import Base, engine
from models import models  # noqa: F401 -- ensures models are registered before create_all
from routes import auth, farmer, scan
from services import disease_detection
from market.routes import prices

# Register market database models
from market import models as market_models  # noqa: F401

Base.metadata.create_all(bind=engine)

try:
    disease_detection.load_models()
except Exception as exc:
    print(f"WARNING: Model loading failed: {exc}")

app = FastAPI(
    title="KapasKavach API",
    description="Review 1 prototype backend for KapasKavach — AI cotton crop protection.",
    version="0.1.0",
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(farmer.router)
app.include_router(scan.router)
app.include_router(prices.router)


@app.get("/")
def root():
    return {
        "service": "KapasKavach API",
        "status": "ok",
        "note": "KapasKavach two-model inference using ResNet-50 and ResNet-101.",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
