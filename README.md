# 🛡🌱 CottonKavach — AI Cotton Crop Protection

**Cotton Kavach ≈ "Cotton Shield."**

CottonKavach is a final-year research project: one app that helps Indian
cotton farmers through the whole season, from sowing to selling, in
**Marathi, Hindi and English**. It starts in Maharashtra (Vidarbha), and most
features are open to cotton farmers anywhere in India.

The full plan, competitor review and research design are in
[`docs/KapasKavach – Updated Project Plan.md`](docs/KapasKavach%20–%20Updated%20Project%20Plan.md). What is left to build is tracked in [`docs/WORK_LEFT.md`](docs/WORK_LEFT.md).

> **Advisory tool, not a diagnosis.** Every AI result, price signal and pest
> warning in the app says why it was given and that the farmer's own
> judgement — and their KVK or agriculture assistant — comes first.

---

## What works today

Module numbers refer to the project plan.

| | Feature | Where | Plan |
|---|---|---|---|
| 📷 | **Disease scan** — **CottonNet**, the project's own model (7.92 M parameters, trained from scratch; 95.0 % test accuracy), names *bacterial blight*, *leaf curl virus*, *Fusarium wilt*, *Verticillium wilt* or *healthy*, with its confidence and the next most likely classes; unclear photos or unsure answers get *please retake* with the reason (quality gate + calibrated-confidence reject option). Symptoms and safe next steps, no chemicals | Maharashtra | 2 |
| 🗣 | **Symptom check (second opinion)** — the farmer describes the problem by voice or text (or taps what they see most: spots, curling, powder, wilting, insects, red leaves); symptoms are read from the description (Gemini, or a Marathi/Hindi/English keyword list without a key), a few yes/no questions follow, chosen to tell the likely causes apart, and the result lists *strong match / possible* causes with the matching symptoms, safe next steps and the source page. Covers 11 conditions from the Govt. IPM Package for Cotton — the 4 CottonNet diseases plus grey mildew, Alternaria, root rot, jassid / thrips / whitefly damage and leaf reddening. No medicines. Linked from every scan result. **Photo + description together:** after a scan, the two opinions are compared — *agree* (more confident), *partial*, *disagree*, or *the description points to something the photo model cannot recognise* (e.g. grey/powdery mildew or insect damage that CottonNet calls curl virus) — and everything except a confident agreement is sent to the KVK expert, who sees the photo, the farmer's own words and the symptom answers. **Cure advice:** every likely cause shows the non-chemical IPM practices from the Govt. IPM Package for Cotton; registered products (bio first) with dose, water and waiting period as printed in the CIB&RC *Major Uses of Pesticides* list (page linked) are shown only once the problem is confirmed — photo and description agree, a KVK expert confirms, or a strong description match for an insect pest the photo cannot see (`CURE_ADVICE=gated`; `always` for demos, `off`). Every product is cross-checked against the banned list; treatments in the 2014 book no longer allowed on cotton (Triazophos, streptocycline) and pyrethroids for sucking pests are left out. Labelled as a demo until an agronomist reviews it | Maharashtra | 2, 4, 15 |
| 👩‍🌾 | **Ask a KVK expert** — unsure scans go to an expert review page; answers show in the farmer's history and export as a labelled test set | Maharashtra | USP 3 |
| 🌿 | **Crop stage guide** — growth stage from the sowing date, with this week's tasks | India | 3 |
| 🌦 | **Weather & spray advice** — 7-day forecast, hour-by-hour spray windows, spray-safety checklist, stage-aware warnings | India | 5, USP 1 |
| 🐛 | **Pest early warning** — pink bollworm, whitefly, jassid risk from crop stage + weather + the farmer's trap counts vs. the economic threshold | Maharashtra | 6, 15 |
| 📈 | **Mandi prices & MSP** — live Agmarknet prices for 11 cotton states, trend chart, sell/hold signal, earnings calculator | India | 9 |
| 🔔 | **Price alerts** — when any mandi (or a chosen one) reaches MSP or the farmer's target price | India | USP 9 |
| 📒 | **Farm diary & profit** — costs and sales (with voice notes), season profit per acre | India | 13, 14 |
| 🏛 | **Government schemes** — central schemes everywhere, Maharashtra schemes for Maharashtra farms, ranked by what matters now | India | 11 |
| 📸 | **Crop-damage claim pack** — 72-hour PMFBY reporting countdown, GPS- and time-stamped photos, printable evidence pack | India | USP 5 |
| 📰 | **Cotton news** — latest cotton market headlines in Marathi, Hindi or English on the Market page, filtered to cotton | India | 9 |
| 📅 | **Farm calendar** — day-to-day tasks with time and repeats, crop-stage dates from the sowing date, diary entries, suggested tasks for the current stage; today's count on the dashboard | India | 3, 13 |
| 👥 | **Farmer community** — questions, updates and photos, *near me* (district) / state / all India, answers, "useful" marks; reported posts hide after 3 reports; live updates (a "new posts" banner, replies refresh on their own); a moderator page (`/moderate`, `MODERATOR_ACCESS_CODE`) to keep, hide or delete reported posts | India | new |
| 🆘 | **Helplines & complaints** — 17 helplines, each linked to its official source (emergency, pesticide poisoning, Tele MANAS, KCC, PMFBY, PM-Kisan, consumer, cyber fraud, Maharashtra agri-complaint WhatsApp …) with tap-to-call/WhatsApp; complaints spoken by voice become a written complaint (EN/MR/HI) with GPS- and time-stamped photo proof, shared to the right office in one tap, then tracked with the token number | India; MH channels for MH | new |
| 🌱 | **Kapas Sahayak** — cotton assistant: ask by voice or text in Marathi, Hindi or English; it searches official guidance (Govt. of India IPM package for cotton + the app's own guidance) and calls the app's modules as tools (farm profile and crop stage, weather and spray times, pest risk, mandi prices, schemes, farm accounts), answers in simple words with numbered sources, reads answers aloud, never names a pesticide, and sends unsure answers to the KVK / Kisan Call Centre. Questions the voice button doesn't recognise as a page go to it. | India (pest risk: Maharashtra) | New, 12, 15 |
| 📊 | **Yield estimate** — count bolls on 20 plants; plants per acre from the spacing and gaps × bolls per plant × boll weight (usual 4–5 g, or the farmer's own weighed bolls) gives a quintals-per-acre range, the total for the farm and its value at today's best price; earlier estimates are kept | India | 7 |
| 🏪 | **Selling help** — today's best nearby mandis vs. MSP for the farmer's own quantity; *store or sell now?* (what waiting costs in rent, transport and loan interest, and the price needed before storing pays — no price prediction); selling to CCI at MSP (moisture rules, Kapas Kisan steps); WDRA warehouses and loans against warehouse receipts | India; MSWC note for MH | 10, 16 |
| 🔔 | **Notifications** — one list (bell on the dashboard) of what needs attention: price alerts hit, tasks due or overdue, weather alerts for the next 3 days, pest counts above the action level, crop-damage reports with under 24 h left, KVK expert answers, replies to your community posts, and the weekly bulletin. With *Phone notifications* on, new ones pop up on the phone while the app is open; an installed app also checks in the background (Chrome Periodic Background Sync) | India | USP 9 |
| 🔍 | **Label check** — type or say the chemical name on a pesticide label: each active ingredient is checked against the official CIB&RC lists (*banned*, *restricted*, *registered for cotton*, *registered but not for cotton*, *not found*; spelling-tolerant, no doses). Seed packets: flags herbicide-tolerant HTBt / BG-III cotton (not approved, illegal) and shows what a genuine Bt seed packet must carry; complaint link | India | USP 6 |
| 🗺 | **Pest outbreak map** — district totals of the trap and field counts farmers record (farms counting, and how many are above or near the action level per pest, last 14 days) on an OpenStreetMap map; only district totals, never a farm or village. Farms get a notification when other farms in their district are above the action level | Maharashtra | USP 2 |
| 📻 | **Weekly voice bulletin** — this week for the farmer's own field: crop stage and its tasks, 7-day rain and heat, spray days, weather warnings, pest risk (MH), the local cotton price and its change since last week, and calendar tasks; read aloud in Marathi/Hindi/English and shared on WhatsApp as text. Built from the app's data, so it needs no AI key | India | USP 8, 12 |
| 🌐 | **Three languages** — every screen in English, मराठी, हिंदी; voice dictation in all three (Chrome on Android) | India | 12 |

**Region rule** (project decision): disease detection, pest warnings and
treatment advice are offered only in Maharashtra, where the models and
thresholds were trained and validated. It lives in one place:
[`backend/services/regions.py`](backend/services/regions.py).

### Not built yet

- **Kapas Sahayak evaluation** — the assistant and the evaluation script are built
  (see below); the 200–300 real farmer questions with agronomist-checked answers,
  and the expert scoring, are still to do.
- **Treatment recommendations** (module 4) — CottonNet now names the disease; treatment advice is left out on purpose until a KVK reviews it.
- Boll health and quality from photos (8). Warehouses are guidance and a link to
  WDRA's search, not a list of nearby warehouses (no public data feed).
- USPs: village outbreak map, offline detection, label check, shopping list, WhatsApp bulletin.
- Notifications when the app is fully closed on phones without background sync
  (needs Web Push with a push server), and SMS/WhatsApp alerts.
- Explaining scan results visually (e.g. a heatmap of the leaf).

---

## Architecture

```text
frontend/  React + Vite + Tailwind — talks to the backend over REST only
   │
   ▼
backend/   FastAPI
   ├── routes/          auth, farmer, scan, weather, diary, pests, schemes, claims, expert,
   │                    calendar, community, complaints, sahayak, harvest
   ├── market/          mandi prices: Agmarknet client, sync job, prices + alerts + news routes
   ├── services/        disease_detection (models), crop_stage, regions, weather,
   │                    pest_risk, schemes, yield_estimate, selling, sahayak/ (assistant: agent, tools, search, Gemini)
   ├── knowledge/       Kapas Sahayak's sources, search index and evaluation questions
   ├── tests/           automated tests (python -m unittest discover tests)
   ├── models/          SQLAlchemy tables + Pydantic schemas
   └── database/        SQLite (set DATABASE_URL for Postgres); migrate.py adds new columns
```

- **Translations** live in `frontend/src/i18n/` — one file per area (`farm.js`,
  `weather.js`, `pests.js`, …), each with `en`, `mr` and `hi`. Pages use
  `const { t } = useI18n()`. Keys missing in a language fall back to English.
- **Signed-in pages load on demand** (`React.lazy`) to keep the first download
  small on slow networks.

### Data sources:

| Data | Source | Notes |
|---|---|---|
| Mandi prices, MSP | [Agmarknet 2.0](https://agmarknet.gov.in) public API | No key needed. Undocumented — may change. Synced every 6 h; 90-day backfill on first run. |
| Weather | [Open-Meteo](https://open-meteo.com) | Free, no key. Stand-in for IMD/Meghdoot and MahaVedh, whose APIs need whitelisting. |
| Disease model | CottonNet, `backend/ml/final_cottonnet.pt` (33 MB, in the repository), from the `new-dataset` branch (`CottonNet_FINAL.ipynb`) | 5 classes; inference matches `CottonNet_Test_v2.ipynb` exactly (same answer and decision on all 22 outside photos). On photos from other sources it was right 8 of 17 times, so results are advisory and every scan can go to a KVK expert. |
| Pest thresholds | ICAR-CICR / NIPHM cotton IPM package | Pink bollworm 8 moths/trap/night, whitefly 8/leaf, jassid 2/leaf. |
| Pesticide registrations | CIB&RC [Major Uses of Pesticides](https://ppqs.gov.in/divisions/cib-rc/major-uses-of-pesticides) (as on 30.09.2026) and the banned/refused/restricted list (31.07.2026) → `backend/knowledge/pesticides.json` | Rebuild each season: `python -m services.labels_build <folder of PDFs>`. |
| Assistant guidance | [IPM Package for Cotton](https://niphm.gov.in/IPMPackages/Cotton.pdf) (NCIPM / DPPQ&S / NIPHM, 2014) and the app's own guidance text in EN/MR/HI | Pesticide product and dose tables are left out of the index on purpose. |
| Assistant answers | [Google Gemini API](https://aistudio.google.com) (`GEMINI_MODEL`, default `gemini-2.5-flash`) | Free tier is enough for a demo. Without a key the assistant shows the best matching guidance instead. |
| Cotton news | [Google News](https://news.google.com) search RSS | No key. Terms allow personal, non-commercial use only — fine for the research prototype; use a licensed feed or publishers' own RSS before launch. Cached 1 h. |
| data.gov.in | Optional alternative price source | Blocked on some networks; `python -m market.jobs.sync_mandi`. |

---

## Running it

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
python -m uvicorn main:app --reload --port 8000
```

The disease model, CottonNet, is in the repository (`backend/ml/final_cottonnet.pt`)
and loads on the CPU in about a second. `USE_MOCK_MODEL=true` returns a fixed result
instead, clearly labelled *Demo*.

API docs: <http://localhost:8000/docs>. On first start the server backfills 90
days of mandi prices in the background (a few minutes).

> If the project folder moves, recreate the venv (`venv\Scripts\*.exe`
> launchers hard-code the old path); `python -m uvicorn …` works meanwhile.

### Frontend

```bash
cd frontend
npm install
copy .env.example .env           # macOS/Linux: cp .env.example .env
npm run dev
```

Open <http://localhost:5173>.

### Testing on a phone

Run `npm run dev -- --host`, set `VITE_API_BASE_URL=http://<your-PC-IP>:8000`
in `frontend/.env`, and add `http://<your-PC-IP>:5173` to `ALLOWED_ORIGINS`.
Browsers allow GPS (claim photos) and voice input only on `localhost` or
HTTPS, so deploy behind HTTPS for full phone testing.

### Sign-in

Switch each method on or off in `backend/.env`; the sign-in page shows only
what is on (`GET /api/auth/config`).

- **Mobile + 4-digit PIN** (`PIN_LOGIN_ENABLED=true`) — no SMS, no cost. The
  PIN is stored as a salted hash; 5 wrong tries lock it for 15 minutes. It does
  not prove the farmer owns the number.
- **SMS code (OTP)** — the app makes and checks the code itself (5-minute
  expiry, 30-second resend wait, attempt limits). `OTP_PROVIDER` picks who
  sends it:
  - `console` — free, for development: the code is printed in the backend
    terminal instead of being texted.
  - `2factor` — [2Factor.in](https://2factor.in), an Indian SMS provider with
    pre-approved OTP templates (no DLT registration of your own). Set
    `TWOFACTOR_API_KEY`.
  - `twilio` — Twilio Verify (`TWILIO_*`).
  - `none` — off.
- **Forgot PIN?** — when OTP is on, an SMS code lets the farmer set a new PIN.
- **Demo login** — a "Continue without sign-in" button that signs in as a shared
  demo farmer. Off by default; set `DEMO_LOGIN_ENABLED=true` only for local
  testing.
- **Session tokens** — each sign-in gets a token the app sends with every request
  (`AUTH_REQUIRED=true`, the default). Farmers signed in before tokens existed
  are asked to sign in once more.

### Kapas Sahayak (cotton assistant)

1. Get a free key at <https://aistudio.google.com/apikey> and set
   `GEMINI_API_KEY=` in `backend/.env`, then restart the backend. Without a key
   the assistant still works in *search mode* (it shows the matching guidance).
2. Open **Ask Kapas Sahayak** on the dashboard, or say a question to the 🎤 button.

**Adding guidance documents** (e.g. PDKV Akola / VNMKV Parbhani cotton advisories in Marathi):
put the PDF or text file in `backend/knowledge/sources/`, describe it in
`sources.json`, then rebuild the index:

```bash
cd frontend && node scripts/export-guidance.mjs   # only if the app's guidance text changed
cd backend  && python -m services.sahayak.build   # needs: pip install pypdf
```

**Evaluation** (project plan: plain LLM vs. RAG vs. Kapas Sahayak). Questions are
in `backend/knowledge/eval/questions.csv` (30 starter questions in MR/HI/EN —
replace or extend them with real farmer questions and agronomist-checked answers):

```bash
cd backend
python -m scripts.eval_sahayak --user <farmer id>      # all systems; search only without a key
```

It writes `knowledge/eval/results_<date>.csv` with each answer, its sources and
automatic scores (expected source used, cited, right language, pesticide named),
plus empty columns for the agronomist's correctness / faithfulness / fluency scores.

### KVK expert review

Open <http://localhost:5173/expert> and enter `EXPERT_ACCESS_CODE` from
`backend/.env`. Experts see pending questions with the photo, farm, crop stage
and both models' outputs, and answer with a label, disease name and advice.
**Export labelled cases (CSV)** downloads every answered case — the verified
test set for the research evaluation.

---

## API overview

Full, interactive reference at `/docs`.

| Area | Endpoints |
|---|---|
| Auth | `GET /api/auth/config`; `POST /api/auth/pin/status`, `/pin/register`, `/pin/login`, `/pin/reset`, `/send-otp`, `/verify-otp`, `/demo-login` |
| Farmer | `GET/POST /api/farmer/{id}/profile`, `GET …/crop-status`, `GET …/scans` |
| Scan | `POST /api/predict` (Maharashtra only) |
| Expert | `POST/GET /api/expert/farmer/{id}/queries`; `GET /api/expert/review/queries`, `POST …/{qid}/answer`, `GET /api/expert/review/export.csv` (access code) |
| Weather | `GET /api/weather/{id}` |
| Diary | `GET/POST /api/farmer/{id}/activities`, `DELETE …/{aid}`, `GET /api/farmer/{id}/finance` |
| Pests | `GET /api/pests/{id}`, `POST …/observations` (Maharashtra only) |
| Market | `GET /api/market/prices/current`, `/history`, `/signal`, `/msp`, `/states` |
| Alerts | `GET/POST /api/alerts/{id}`, `DELETE …/{aid}` |
| News | `GET /api/market/news?lang=en\|mr\|hi` |
| Calendar | `GET /api/calendar/{id}?start=&end=`, `GET …/upcoming`, `POST /api/calendar/{id}`, `PATCH/DELETE …/{tid}` |
| Complaints | `GET/POST /api/complaints/{id}`, `GET/PATCH/DELETE …/{cid}`, `POST …/{cid}/photos`, `GET/DELETE …/photos/{pid}` |
| Community | `GET /api/community/posts/new-count`; moderation: `GET /api/community/moderation/posts`, `POST …/{pid}` (moderator code); `GET/POST /api/community/posts`, `GET/DELETE …/{pid}`, `POST …/{pid}/replies`, `…/like`, `…/report`, `GET …/{pid}/image` |
| Schemes | `GET /api/schemes/{id}` |
| Claims | `GET/POST /api/claims/{id}`, `GET/PATCH …/{cid}`, `POST …/{cid}/photos` |
| Cure advice | `GET /api/cures/{id}/{condition}?lang=&check_id=` |
| Symptom check | `GET /api/symptoms/groups`, `POST /api/symptoms/{id}/check` |
| Label check | `POST /api/labels/pesticide`, `POST /api/labels/seed` |
| Outbreak map | `GET /api/outbreaks/{id}?days=` |
| Bulletin | `GET /api/bulletin/{id}` |
| Notifications | `GET /api/notifications/{id}`, `POST …/seen` |
| Yield & selling | `GET/POST /api/harvest/{id}/yield`, `DELETE …/yield/{eid}`, `GET /api/harvest/{id}/selling`, `POST /api/harvest/storage-check` |
| Kapas Sahayak | `GET /api/sahayak/status`; `GET/DELETE /api/sahayak/{id}/messages`; `POST /api/sahayak/{id}/ask` |

---

## Before real farmers use it

- **Authentication — done (24 Oct 2026).** Every sign-in returns a session
  token (only its hash is stored); every request that names a farmer must carry
  that farmer's token (`backend/services/sessions.py`), so nobody can read
  another farmer's data or post as them. Sign-out ends the session. Still to do:
  rate-limit sign-in attempts per IP, and HTTPS hosting (the token must not travel
  over plain HTTP).
- **Expert review** — check every agronomy text (stage tasks, pest thresholds,
  spray rules, selling tips) and the Marathi/Hindi farming terms with an
  agronomist or KVK.
- **Helpline numbers** — in `frontend/src/data/helplines.js`, each with its
  official source; checked 4 Oct 2026. Re-check every season (the Maharashtra
  agri-complaint WhatsApp number dates from 2024).
- **Schemes** — amounts, premiums and deadlines change each season; re-check
  them against the official sites linked in the app.
- **Migrations** — `database/migrate.py` only adds missing columns. Move to
  Alembic before production.
- **Automated tests** — none yet; features were tested by hand and in a
  headless browser.

---

## Trust & safety

CottonKavach's AI analysis is an **advisory tool**. Field conditions vary, and a
result does not guarantee a crop outcome. The app never invents results: when
data is missing it says so, and demo-mode results are labelled. Pest warnings
reach "Act now" only from the farmer's own counts above the official economic
threshold, and the app never names a pesticide — it sends the farmer to their
KVK for an approved spray.
