import os
import threading
import time

from dotenv import load_dotenv

load_dotenv()

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.db import Base, engine
from database.migrate import add_missing_columns
from models import models  # noqa: F401 -- ensures models are registered before create_all
from routes import auth, bulletin, calendar, cures, claims, community, complaints, diary, expert, farmer, harvest, labels, notifications, outbreaks, pests, symptoms, sahayak, scan, schemes, weather
from services import disease_detection, sessions
from market.routes import alerts, news, prices

# Register market database models
from market import models as market_models  # noqa: F401

Base.metadata.create_all(bind=engine)

for column in add_missing_columns(engine, Base):
    print(f"Database upgraded: added column {column}")

try:
    disease_detection.load_models()
except Exception as exc:
    print(f"WARNING: Model loading failed: {exc}")


def _market_auto_sync():
    """
    Keep cotton mandi prices fresh from Agmarknet without a separate cron
    job: backfill history on first run, then re-fetch recent days on a timer.
    """
    from market.jobs import sync_agmarknet

    interval_hours = float(os.getenv("MARKET_SYNC_INTERVAL_HOURS", "6"))
    backfill_days = int(os.getenv("MARKET_BACKFILL_DAYS", "90"))

    while True:
        try:
            # States added to MARKET_TARGET_STATES since the last run get history first.
            missing = sync_agmarknet.states_without_data()
            if missing:
                print(f"Market sync: backfilling {backfill_days} days for {', '.join(missing)}...")
                sync_agmarknet.sync(days=backfill_days, states=missing)

            stats = sync_agmarknet.sync(days=3)
            print(
                f"Market sync: {stats['fetched']} prices, {stats['inserted']} new, "
                f"{len(stats['errors'])} errors."
            )
        except Exception as exc:
            print(f"WARNING: Market sync failed: {exc}")

        time.sleep(interval_hours * 3600)


if os.getenv("MARKET_AUTO_SYNC", "true").lower() == "true":
    threading.Thread(target=_market_auto_sync, name="market-sync", daemon=True).start()

app = FastAPI(
    title="CottonKavach API",
    description="Review 1 prototype backend for CottonKavach — AI cotton crop protection.",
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

# Requests that name a farmer must carry that farmer's sign-in token.
OWNER_ONLY = [Depends(sessions.require_owner)]

app.include_router(auth.router)
app.include_router(farmer.router, dependencies=OWNER_ONLY)
app.include_router(scan.router, dependencies=OWNER_ONLY)
app.include_router(prices.router, dependencies=OWNER_ONLY)
app.include_router(weather.router, dependencies=OWNER_ONLY)
app.include_router(diary.router, dependencies=OWNER_ONLY)
app.include_router(pests.router, dependencies=OWNER_ONLY)
app.include_router(schemes.router, dependencies=OWNER_ONLY)
app.include_router(claims.router, dependencies=OWNER_ONLY)
app.include_router(expert.router, dependencies=OWNER_ONLY)
app.include_router(alerts.router, dependencies=OWNER_ONLY)
app.include_router(news.router, dependencies=OWNER_ONLY)
app.include_router(calendar.router, dependencies=OWNER_ONLY)
app.include_router(community.router, dependencies=OWNER_ONLY)
app.include_router(complaints.router, dependencies=OWNER_ONLY)
app.include_router(sahayak.router, dependencies=OWNER_ONLY)
app.include_router(harvest.router, dependencies=OWNER_ONLY)
app.include_router(notifications.router, dependencies=OWNER_ONLY)
app.include_router(bulletin.router, dependencies=OWNER_ONLY)
app.include_router(outbreaks.router, dependencies=OWNER_ONLY)
app.include_router(labels.router, dependencies=OWNER_ONLY)
app.include_router(symptoms.router, dependencies=OWNER_ONLY)
app.include_router(cures.router, dependencies=OWNER_ONLY)


@app.get("/")
def root():
    return {
        "service": "CottonKavach API",
        "status": "ok",
        "note": "Cotton leaf disease detection with CottonNet (5 classes, reject option).",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
