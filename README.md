# 🛡🌱 KapasKavach — AI Cotton Crop Protection

**Kapas Kavach ≈ "Cotton Shield."**

KapasKavach is an AI-powered farming assistant for Indian cotton farmers.
This repository is the **Review 1 prototype**: a working, full-stack
demonstration of the core product journey — mobile onboarding, a farmer
profile, and AI-assisted crop disease scanning — built so the real trained
disease-detection model can be dropped in later with minimal changes.

> **This is a prototype, not a finished product.** The AI disease-detection
> model is being trained separately. Nothing in this repo trains a model,
> fabricates predictions, or claims real AI accuracy — see
> [AI Integration](#-ai-integration-point) below.

---

## The problem

Cotton farmers often discover crop disease only after visible symptoms
appear — by then, the damage has usually already started to spread. Early,
easy identification gives a farmer more time to respond.

## What this prototype does

1. A farmer signs up with a mobile number (OTP is mocked for the demo).
2. They complete a short, four-step farm profile.
3. From their dashboard, they scan a cotton leaf photo.
4. The app calls a backend `/api/predict` endpoint and shows one of two
   results: **Disease Detected** or **No Disease Detected** — the current
   model's real capability, with confidence clearly marked as demo data
   until the trained model is connected.
5. Past scans are saved and viewable in a history screen.
6. A "Coming to KapasKavach" section previews the rest of the roadmap —
   weather intelligence, market prices, government schemes, and more —
   clearly labelled **Soon**, not built.

---

## Architecture

```text
frontend/  (React + Vite + Tailwind CSS)
      │  REST calls only — never touches model internals
      ▼
backend/   (FastAPI)
      │
      ├── routes/            → HTTP layer (auth, farmer, scan)
      ├── models/             → SQLAlchemy ORM models + Pydantic schemas
      ├── services/
      │     └── disease_detection.py   ← the ONLY file that will change
      │                                   when the real model is ready
      └── database/           → SQLite (swap DATABASE_URL for Postgres later)
```

The frontend never imports, calls, or knows about any ML library. It only
ever talks to `POST /api/predict`. This is what makes the model swap a
one-file change.

### Tech stack, and why

| Layer     | Choice                          | Why |
|-----------|----------------------------------|-----|
| Frontend  | React + Vite + Tailwind CSS      | Fast dev loop, small bundle for low-bandwidth mobile users, and Tailwind keeps the farmer-first design system (large touch targets, consistent spacing) enforced in one place. |
| Backend   | FastAPI                          | Async-friendly, automatic OpenAPI docs at `/docs`, and its typed request/response models (Pydantic) keep the API contract explicit — useful when a second team member later wires in the real model. |
| Database  | SQLite (dev) → PostgreSQL (prod) | SQLAlchemy models are database-agnostic; moving to Postgres later is a one-line `DATABASE_URL` change. |
| AI        | Isolated `services/disease_detection.py` module | Keeps every ML concern (preprocessing, inference, model loading) in exactly one file, so the frontend/API never need to change when the model changes. |

---

## Project structure

```text
kapaskavach/
├── frontend/
│   ├── src/
│   │   ├── components/     Shared UI (ShieldMark, Button, BottomNav, ...)
│   │   ├── pages/           Landing, GetStarted, VerifyOtp, Onboarding,
│   │   │                    Dashboard, Scan, Analyzing, Result, History, More
│   │   ├── services/api.js  All backend calls live here
│   │   └── context/         Lightweight session state (user id, profile)
│   └── .env.example
│
├── backend/
│   ├── main.py               FastAPI app entrypoint
│   ├── routes/                auth.py, farmer.py, scan.py
│   ├── models/                models.py (DB), schemas.py (API)
│   ├── services/
│   │   └── disease_detection.py   ← model integration point
│   ├── database/db.py
│   └── .env.example
│
└── README.md   (this file)
```

---

## Running the prototype

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

The API is now at `http://localhost:8000`. Interactive docs (Swagger UI)
are auto-generated at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

Make sure `VITE_API_BASE_URL` in `frontend/.env` matches where the backend
is running (defaults to `http://localhost:8000`).

---

## Demo flow / demo credentials

This prototype uses **mock OTP** and a **mock disease-detection model** —
both are clearly labelled in the UI so nobody mistakes them for the real
thing during a review.

1. Open the app → **Start Protecting Your Crop**.
2. Enter any valid-looking 10-digit mobile number (e.g. `9876543210`).
3. On the OTP screen, enter **`1234`** (shown directly in a demo-mode badge).
4. Fill in the four-step profile (or skip fields — nothing is required to
   continue exploring).
5. From the dashboard, tap **Scan Crop** → upload any photo.
6. On the scan screen, use the **Demo mode** toggle to choose whether the
   mock model should return "Disease Detected" or "No Disease Detected."
7. View the result, then check **Scan history** to see it saved.

---

## API documentation

Full interactive docs: `GET /docs` (Swagger) or `GET /redoc` once the
backend is running. Summary of the core contract:

### `POST /api/auth/send-otp`
```json
// request
{ "mobile": "9876543210" }
// response
{ "status": "sent", "mock": true, "note": "Demo OTP is 1234" }
```

### `POST /api/auth/verify-otp`
```json
// request
{ "mobile": "9876543210", "otp": "1234" }
// response
{ "user_id": "uuid", "mobile": "9876543210", "is_new_user": true }
```

### `POST /api/farmer/{user_id}/profile`
Body: any subset of `name, state, district, taluka, village,
farming_experience_years, farm_size_acres, soil_type, irrigation_method,
cotton_variety, previous_crop, sowing_date`.

### `POST /api/predict`  — the core disease-detection contract
```
multipart/form-data
  image: <file>
  user_id: <string>
  demo_outcome: "disease" | "no_disease"   (optional, demo mode only)
```
```json
// response — this exact shape is what the real model will also return
{
  "prediction": "disease",
  "confidence": 0.94,
  "model_version": "mock-demo-v0",
  "status": "success",
  "is_demo": true
}
```

### `GET /api/farmer/{user_id}/scans`
Returns saved scan history for the farmer.

---

## 🤖 AI integration point

**Where the trained model goes, and exactly what to change:**

All model logic is isolated in **`backend/services/disease_detection.py`**.
Nothing else in the codebase needs to change. Steps:

1. Put the trained model file in a new `backend/services/model_artifacts/`
   folder.
2. In `backend/.env`, set:
   ```
   DISEASE_MODEL_PATH=services/model_artifacts/<your_model_file>
   USE_MOCK_MODEL=false
   ```
3. Implement `_load_model()` in `disease_detection.py` to load that file
   (a couple of lines — the exact call depends on whether it's a PyTorch,
   TensorFlow, or ONNX model; both are sketched in the file's docstring).
4. Implement `_real_predict(image_bytes)` to preprocess the image the same
   way your training pipeline did, run inference, and return:
   ```python
   {"prediction": "disease" | "no_disease", "confidence": 0.0-1.0, "model_version": "..."}
   ```
5. Done. `POST /api/predict` already routes to this function once
   `USE_MOCK_MODEL=false` — the frontend, database schema, and result
   screen require no changes.

The database (`Scan` table) and API response already store `model_version`
and `is_demo`, so once the real model is connected, every new scan will
automatically stop being labelled as a demo result.

If a future model version reports disease type, severity, or affected
region (beyond today's binary output), extend the dict returned by
`_real_predict` and the `PredictResponse` schema together — the result
screen was deliberately structured so those fields can be added without a
redesign.

---

## Trust & safety

KapasKavach's AI analysis is an **advisory tool**. Field conditions vary,
and a result does not guarantee a crop outcome — this is stated directly
on the result screen and in the landing page's honesty section.

---

## Roadmap (previewed, not built, in Review 1)

- 🌦 Weather Intelligence
- 🦠 Disease Early Warning
- 🌱 Smart Recommendations
- 📈 Yield Prediction
- 💰 Market Intelligence
- 🏛 Government Scheme Advisor
- 🎙 Voice & Regional Language support (UI selector is built; only
  English copy is implemented)
- 📒 Farm Activity Log (database table stubbed, no UI yet)
- Boll Health & Cotton Quality, Post-Harvest & Selling Support, Explainable AI

---

## What was deliberately left out of Review 1

Per the brief, only the primary journey was fully built. Everything else
in the long-term vision is represented as an honest "Coming Soon" card,
not a fake working feature — including on the landing page itself, so a
reviewer sees the same scope story a farmer would.
