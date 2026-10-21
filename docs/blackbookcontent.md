# CottonKavach — Blackbook Content

_Content for the final-year project report (blackbook). Copy each section into the
college template. Items marked **[TO FILL]** need details only you have (names,
roll numbers, guide, college). Every number here comes from the project code, the
CottonNet training run (`new-dataset` branch, `results_v2/`) or the dataset EDA
(`docs/Cotton_Dataset_EDA.md`). Use the screenshots in `screenshots/phone-framed/`
for figures._

---

## Front matter

### Title page

> **CottonKavach: An AI-Assisted, Multilingual Crop-Protection Platform for Indian Cotton Farmers**
>
> A project report submitted in partial fulfilment of the requirements for the degree of
> **Bachelor of Engineering in [TO FILL: branch]**
>
> by **[TO FILL: student names and roll numbers]**
>
> under the guidance of **[TO FILL: guide name, designation]**
>
> **[TO FILL: department, college, university] — Academic year 2026–27**

Place the CottonKavach logo (`screenshots/CottonKavach-logo.png`) on the title page.

### Certificate · Declaration · Acknowledgement

Use the college's standard wording. For the acknowledgement, thank the guide, the head of
department, the KVK experts or agronomists consulted [TO FILL], and the farmers who
tried the app [TO FILL].

### Abstract

Cotton supports about six million farming households in India, and Maharashtra has the
largest cotton area in the country. Most of it is rain-fed in Vidarbha. Losses come from
leaf diseases, from pink bollworm and whitefly, from spraying at the wrong time, and from
selling below the Minimum Support Price (MSP). Advice is spread across many apps and
helplines, and few of them work in Marathi or follow the crop through the season.

CottonKavach ("Cotton Shield") is one mobile-first web application that supports a
cotton farmer from sowing to selling in Marathi, Hindi and English. It offers:

- AI disease screening of leaf photos
- growth-stage tracking from the sowing date
- hour-by-hour spray windows from weather forecasts
- pest early warning against ICAR economic thresholds
- live mandi prices with MSP comparison and price alerts
- a farm diary with per-acre profit
- government schemes
- PMFBY crop-damage claim evidence packs
- a farmer community
- helplines with voice-to-written complaints
- expert (KVK) escalation for uncertain scans

The system has a React front end and a FastAPI back end (67 REST endpoints, 19 database
tables), with voice input in all three languages.

The research part of the project is **CottonNet**, a compact convolutional network
(7.92 M parameters, 3.13 GMACs) trained from scratch on a cleaned, leakage-free 5-class
cotton-leaf dataset of 1,470 images.

- **Held-out test set:** 95.0 % accuracy, macro-F1 0.948, MCC 0.937 (220 images, group-bootstrap 95 % CI for accuracy 92.0–97.8 %).
- **Shortcut audit:** a random forest on 13 global image statistics alone reaches 86.4 %.
- **Background swap:** pasting the same test leaves on unseen backgrounds lowers CottonNet's accuracy from 93.3 % to 81.4 %.
- **Out-of-source photographs:** 47 % accuracy.

These findings show that high benchmark accuracy on cotton-leaf datasets overstates field
performance. They are the reason the app treats AI results as advisory, flags
disagreement as "uncertain", and routes such cases to an expert.

**Keywords:** cotton, plant disease detection, deep learning, shortcut learning,
agricultural advisory, multilingual, Marathi, precision agriculture.

### List of figures (suggested)

| Fig. | Title | File |
|---|---|---|
| 1 | CottonKavach logo | `screenshots/CottonKavach-logo.png` |
| 2 | System architecture | Mermaid diagram in §4.1 |
| 3 | Use-case diagram | §4.2 |
| 4 | Data-flow diagram (level 0 and level 1) | §4.3 |
| 5 | ER diagram | §4.5 |
| 6 | Disease-scan sequence diagram | §4.6 |
| 7 | CottonNet architecture | §5.3 |
| 8 | Landing page | `screenshots/phone-framed/01-landing.png` |
| 9 | Sign-in | `02-get-started.png` |
| 10 | Dashboard | `03-dashboard.png` |
| 11 | Disease scan | `04-scan.png` |
| 12 | Scan history | `05-history.png` |
| 13 | Weather and spray advice | `06-weather.png` |
| 14 | Pest watch | `07-pests.png` |
| 15 | Mandi prices | `08-market.png` |
| 16 | Farm diary and profit | `09-diary.png` |
| 17 | Farm calendar | `10-calendar.png` |
| 18 | Farmer community | `11-community.png` |
| 19 | Government schemes | `12-schemes.png` |
| 20 | Crop-damage claim | `13-claim.png` |
| 21 | Helplines and complaints | `14-help.png` |
| 22 | Dashboard in Marathi / Hindi | `16-dashboard-marathi.png`, `17-dashboard-hindi.png` |
| 23 | CottonNet training curves | `results_v2/training_curves.png` (new-dataset branch) |
| 24 | CottonNet confusion matrix | `results_v2/cottonnet_long_bg/test_confusion_matrix.png` |
| 25 | ROC / PR curves | `results_v2/cottonnet_long_bg/test_roc_pr.png` |
| 26 | Grad-CAM gallery | `results_v2/cottonnet_long_bg/gradcam_gallery.png` |
| 27 | Background-swap examples | `results_v2/bg_swap_examples.png` |

---

## Chapter 1 — Introduction

### 1.1 Background

India is the world's largest producer of cotton by area. Maharashtra grows cotton on
about 4 million hectares, mostly rain-fed kharif cotton in Vidarbha (Yavatmal, Amravati,
Akola, Wardha) and Marathwada. A cotton farmer makes many decisions over a 180-day
season:

- when to sow
- what to apply at each growth stage
- whether a spotted leaf means disease
- whether pink bollworm has crossed the action level
- when it is safe to spray
- whether the mandi is paying above MSP
- how to file a crop-insurance claim in time

Each decision has its own source of advice, such as KVKs, agro-met bulletins, Agmarknet,
PMFBY and input dealers. Many of these sources are not in the farmer's language and are
not timed to the farmer's own field.

### 1.2 Motivation

- **Disease and pest losses.** Leaf curl virus, bacterial blight and the wilts reduce
  yield. Pink bollworm became the main cotton pest after it developed resistance to Bt
  cotton.
- **Unsafe spraying.** In the 2017 Yavatmal spraying season, pesticide poisoning killed
  more than 20 farmers and hospitalised hundreds. Spraying in heat, wind or just before
  rain is both wasteful and dangerous.
- **Selling below MSP.** Many farmers sell to private traders without knowing the day's
  MSP or nearby mandi prices.
- **Fragmented apps.** Existing tools each cover one task, for example CottonAce
  (bollworm trap counts), Kapas Kisan (MSP slot booking) or Plantix (photo diagnosis).
  The closest broad assistant, MahaVISTAAR-AI, covers all crops rather than going deep
  on cotton.
- **AI accuracy claims.** Published cotton-leaf classifiers report 95–99 % accuracy, but
  these numbers are measured on photos from the same source as the training data. Before
  putting such a model in front of farmers, we wanted to know how much of that accuracy
  survives outside the benchmark.

### 1.3 Problem statement

Build a single, low-literacy-friendly application that supports a cotton farmer through
the whole season in Marathi, Hindi and English. Every piece of AI advice in it must be
honest about its uncertainty. In parallel, develop and audit a disease-classification
model whose reported accuracy reflects what it actually learned.

### 1.4 Objectives

1. Profile each farm (location, area, variety, sowing date) and unlock features by state
   (disease and pest features in Maharashtra only, where the models and thresholds were
   validated).
2. Screen leaf photos for disease, and send uncertain results to a KVK expert instead of
   guessing.
3. Track the crop's growth stage from the sowing date and show this week's tasks.
4. Give hour-by-hour spray windows and weather warnings.
5. Warn about pink bollworm, whitefly and jassid using crop stage, weather and the
   farmer's own trap counts against ICAR economic threshold levels (ETL).
6. Show live mandi prices against MSP, with a sell/hold signal and price alerts.
7. Record costs and sales (also by voice) and compute per-acre profit.
8. Match farmers to central and Maharashtra schemes. Build PMFBY claim evidence packs
   with GPS- and time-stamped photos.
9. Provide a moderated farmer community, helplines, and spoken complaints that become
   written complaints.
10. **Research:** design CottonNet, a compact scratch-trained CNN. Evaluate it under a
    leak-free protocol, and audit it for background shortcuts and out-of-source
    generalisation.

### 1.5 Scope

| In scope | Out of scope (future work) |
|---|---|
| Web app, mobile-first, installable as a PWA | Native Android app, WhatsApp bot |
| Marathi, Hindi, English with voice input | Varhadi dialect speech, voice output |
| Disease, pest and treatment features in Maharashtra | Other states for disease and pest features |
| Binary healthy/unhealthy screening in the app; 5-class CottonNet as research | Treatment recommendation (needs the multi-class model in the app) |
| Advisory only; the farmer and KVK decide | Diagnosis, prescription, input sales |

### 1.6 Organisation of the report

- Chapter 2 reviews existing apps and research.
- Chapter 3 lists requirements.
- Chapter 4 presents the design.
- Chapter 5 describes the implementation, including CottonNet.
- Chapter 6 covers testing.
- Chapter 7 presents results.
- Chapter 8 concludes and lists future work.

---

## Chapter 2 — Literature survey

### 2.1 Existing applications

| App | What it does | Marathi | Cotton focus | Limitation for cotton farmers |
|---|---|---|---|---|
| MahaVISTAAR-AI (Maharashtra govt, 2025) | Voice advisory: weather, pests, schemes, market, with sources | Yes | General | All crops; not timed to the field's growth stage |
| Bharat-VISTAAR (central govt, 2026) | National advisory on AgriStack and ICAR practices | Not yet | General | No Marathi yet; general crops |
| Farmer.CHAT (Digital Green) | GenAI assistant with text, voice and photo, 40+ crops | Unverified | General | Not cotton-specific |
| Kisan e-Mitra | PM-Kisan questions and complaints | Yes | None | One scheme only |
| CottonAce (Wadhwani AI) | Counts bollworm moths in trap photos | Unverified | Pests only | One task |
| NPSS (govt) | Pest ID from photos plus control advice | Unverified | Yes | No season-long support |
| CCI Kapas Kisan (2025) | MSP sale registration and slot booking | Unverified | Selling only | One task |
| ICAR-CICR apps | Cotton practices, bollworm surveys | Unverified | Deep | No AI, no personalisation |
| Plantix | Photo diagnosis, many crops | Unverified | Yes | Sells inputs, so advice is not neutral |
| AgroStar / BharatAgri | Agri-doctor helplines, calendars, input shop | Yes | Yes | Human experts; sells inputs |
| Kisan Suvidha / Meghdoot / MahaVedh | Weather, mandi prices, agro-met advisories | Partly | General | Information only; no field-specific timing |

### 2.2 Research on plant-disease classification

- **Deep CNNs for plant disease.** Mohanty et al. (2016) and Ferentinos (2018) reported
  near-perfect accuracy on PlantVillage. Both noted that accuracy fell sharply on images
  taken in different conditions.
- **Architectures.** ResNet (He et al., 2016) introduced residual connections.
  Squeeze-and-Excitation (Hu et al., 2018) added channel attention. EfficientNet (Tan &
  Le, 2019) scaled networks efficiently. ResNet-D and other "bag of tricks" changes (He
  et al., 2019) improved residual networks at almost no cost.
- **Shortcut learning.** Geirhos et al. (2020) showed that networks often solve
  benchmarks through spurious cues such as background or photo style. Agricultural
  datasets are especially prone to this, because each class is often photographed in
  one setting (Barbedo, 2018).
- **Explainability.** Grad-CAM (Selvaraju et al., 2017) shows where a CNN looks. The
  pointing game (Zhang et al., 2016) measures whether that spot falls on the annotated
  object.
- **Uncertainty and rejection.** Temperature scaling (Guo et al., 2017) calibrates
  confidence. Selective classification (Geifman & El-Yaniv, 2017) lets a model abstain.
  Feature-space Mahalanobis distance (Lee et al., 2018) flags out-of-distribution
  inputs.
- **Regularisation for small datasets.** MixUp (Zhang et al., 2018), CutMix (Yun et al.,
  2019), label smoothing (Szegedy et al., 2016) and stochastic depth (Huang et al., 2016)
  help when there are only about 1,000 training images.

### 2.3 Gaps this project addresses

| Gap | What CottonKavach does |
|---|---|
| No single app for the whole cotton season | One app from sowing to selling, cotton only |
| Advice not timed to growth stage | Days-after-sowing stage tracking drives tasks, pest risk and spray warnings |
| Pest risk diagnosed after damage | Risk from stage, weather and trap counts vs ETL, with reasons shown |
| Spraying without weather check | Hour-by-hour spray windows (rain, wind, heat) plus a safety checklist |
| No per-acre profit tracking in Marathi | Voice diary with per-acre profit |
| No help with PMFBY claims | 72-hour countdown and a GPS/time-stamped photo evidence pack |
| AI that guesses | Two-model agreement check; disagreement goes to a KVK expert |
| Benchmark accuracy taken at face value | CottonNet shortcut audit: statistics baseline, background swap, external photos |

---

## Chapter 3 — Requirement analysis

### 3.1 Stakeholders

- **Cotton farmer** (primary): low to medium literacy, budget Android phone, slow network.
- **KVK expert / agronomist:** reviews uncertain scans.
- **Researcher / admin:** exports labelled data and manages configuration.

### 3.2 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Sign in with mobile number and 4-digit PIN, or SMS OTP. Reset the PIN by OTP. |
| FR2 | Create and edit a farm profile (state, district, taluka, village, acres, soil, irrigation, variety, sowing date). |
| FR3 | Upload or capture a leaf photo and get healthy / unhealthy / uncertain, with both models' outputs (Maharashtra only). |
| FR4 | Send an uncertain scan to the expert queue. The expert answers with a label, disease and advice. |
| FR5 | Show the current growth stage, days after sowing and this week's tasks. |
| FR6 | Show a 7-day forecast, hourly spray windows and weather warnings for the farm's location. |
| FR7 | Record pest counts. Show pink bollworm, whitefly and jassid risk with reasons (Maharashtra only). |
| FR8 | Show mandi prices for 11 cotton states, trend, MSP, sell/hold signal and earnings calculator. |
| FR9 | Create price alerts (above MSP or above a target price). |
| FR10 | Record costs and sales (typed or spoken). Show season profit and per-acre profit. |
| FR11 | Calendar with tasks, times and repeats, plus crop-stage dates. |
| FR12 | List relevant central and Maharashtra schemes. |
| FR13 | Create a crop-damage claim with a 72-hour countdown and stamped photos. Print the evidence pack. |
| FR14 | Community posts and answers with photos; "useful" marks; posts auto-hide after 3 reports. |
| FR15 | Helplines with tap-to-call or WhatsApp. Spoken complaint turned into a written complaint with photos, shared and tracked. |
| FR16 | Every screen in English, Marathi and Hindi; voice dictation and voice navigation. |
| FR17 | Expert page protected by an access code. Export answered cases as CSV. |

### 3.3 Non-functional requirements

| Category | Requirement |
|---|---|
| Usability | Large buttons, icons and simple words. Works one-handed on a 360 px wide screen. |
| Performance | First load small (signed-in pages are lazy-loaded). Scan result in a few seconds on CPU. |
| Availability | Installable PWA (manifest + service worker), so phones offer "Install app". The service worker deliberately caches nothing, so farmers never see stale prices or weather; offline use is future work. |
| Security | PIN stored as a salted PBKDF2 hash (200,000 iterations). 5 wrong tries lock the PIN for 15 minutes. OTP expires after 5 minutes, with a 30-second resend wait. |
| Privacy | Community posts show village and district only. Claim photos are stored on the server. |
| Honesty | Every AI result, price signal and pest warning says why it was given, and that the farmer's judgement and the KVK come first. |
| Maintainability | All translations in `frontend/src/i18n/`. The region rule is in one file (`backend/services/regions.py`). |
| Portability | SQLite by default; Postgres through `DATABASE_URL`. |

### 3.4 Hardware and software requirements

| | Development / server | Farmer |
|---|---|---|
| Hardware | Any PC with 8 GB RAM (CPU inference). Model training used an NVIDIA RTX 4090 (24 GB). | Android phone with a camera |
| OS | Windows 10/11, Linux or macOS | Android 8+ (Chrome) |
| Software | Python 3.13, Node.js 22, PyTorch 2.x (CPU), FastAPI, SQLAlchemy, React 19, Vite 8, Tailwind CSS 3 | Chrome browser |

### 3.5 Feasibility

- **Technical:** every data source is free and needs no key: Agmarknet, Open-Meteo and
  Google News RSS. Models run on CPU.
- **Economic:** the only optional paid service is SMS OTP (2Factor or Twilio). PIN
  sign-in costs nothing.
- **Operational:** the app runs in a browser, so nothing needs to be installed from a
  store.

---

## Chapter 4 — System design

### 4.1 Architecture

```mermaid
flowchart TB
  subgraph Phone["Farmer's phone (Chrome / PWA)"]
    UI["React 19 + Tailwind UI<br/>EN · MR · HI, voice input"]
    SW["Service worker<br/>(install prompt, no cache)"]
  end
  subgraph Server["FastAPI back end"]
    R["REST routes (67 endpoints)<br/>auth, farmer, scan, expert, weather, pests,<br/>diary, calendar, market, alerts, news,<br/>schemes, claims, community, complaints"]
    S["Services<br/>disease_detection · crop_stage · regions<br/>weather · pest_risk · schemes"]
    M["ResNet-50 + ResNet-101<br/>(binary, CPU)"]
    J["Mandi sync job<br/>(every 6 h, 90-day backfill)"]
    DB[("SQLite / Postgres<br/>19 tables")]
  end
  subgraph Ext["External data"]
    AG["Agmarknet 2.0<br/>mandi prices"]
    OM["Open-Meteo<br/>forecast"]
    GN["Google News RSS<br/>cotton news"]
    SMS["2Factor / Twilio<br/>SMS OTP"]
  end
  UI -- "HTTPS / JSON" --> R
  R --> S --> M
  R --> DB
  J --> AG
  J --> DB
  S --> OM
  R --> GN
  R --> SMS
```

**Layered design:**

- **Presentation layer:** React pages and components.
- **API layer:** FastAPI routers with Pydantic validation.
- **Domain services:** stage, weather, pest risk, regions and schemes.
- **Data layer:** SQLAlchemy models.

The front end talks to the back end over REST only.

### 4.2 Use-case diagram

```mermaid
flowchart LR
  F((Farmer))
  E((KVK expert))
  F --- U1[Sign in / set PIN]
  F --- U2[Set up farm profile]
  F --- U3[Scan leaf photo]
  F --- U4[View crop stage & tasks]
  F --- U5[Check weather & spray window]
  F --- U6[Record trap count / view pest risk]
  F --- U7[View mandi prices & set alert]
  F --- U8[Record diary entry by voice]
  F --- U9[Plan calendar tasks]
  F --- U10[Browse schemes]
  F --- U11[File crop-damage claim]
  F --- U12[Post / answer in community]
  F --- U13[Call helpline / file complaint]
  U3 -. uncertain .-> U14[Ask a KVK expert]
  E --- U15[Review & answer queries]
  E --- U16[Export labelled CSV]
```

### 4.3 Data-flow diagrams

**Level 0 (context):** Farmer → *CottonKavach* → Farmer (advice, prices, warnings).
CottonKavach ↔ Agmarknet, Open-Meteo, Google News and the SMS gateway.
KVK expert ↔ CottonKavach (queries and answers).

**Level 1:**

```mermaid
flowchart LR
  F[Farmer] -->|mobile, PIN/OTP| P1((1. Authenticate))
  P1 --> D1[(users, otp_codes)]
  F -->|farm details| P2((2. Manage profile))
  P2 --> D2[(farmer_profiles)]
  F -->|leaf photo| P3((3. Disease scan))
  D2 -->|state| P3
  P3 --> D3[(scans)]
  P3 -->|uncertain| P4((4. Expert review))
  P4 --> D4[(expert_queries)]
  D2 -->|sowing date, location| P5((5. Stage, weather, pest risk))
  OM[Open-Meteo] --> P5
  F -->|trap counts| P5
  P5 --> D5[(pest_observations)]
  AG[Agmarknet] --> P6((6. Market & alerts))
  P6 --> D6[(mandi_prices, price_alerts)]
  F -->|costs, sales| P7((7. Diary & finance))
  P7 --> D7[(farm_activities)]
  F -->|photos, text| P8((8. Claims, community, complaints))
  P8 --> D8[(crop_claims, community_posts, complaints …)]
```

### 4.4 Region rule

Disease detection, pest warnings and treatment advice are offered **only in
Maharashtra**, where the models and thresholds were trained and validated. Every other
feature is open to cotton farmers anywhere in India. The rule lives in one function in
`backend/services/regions.py`. The API enforces it, and the UI hides the locked features.

### 4.5 Database design (ER summary)

| Table | Key fields | Relations |
|---|---|---|
| users | id, mobile, pin_hash, pin_failed_attempts, pin_locked_until | 1–1 farmer_profiles, 1–N everything else |
| otp_codes | mobile, code hash, expiry, attempts | — |
| farmer_profiles | user_id, name, state, district, taluka, village, farm_size_acres, soil_type, irrigation_method, cotton_variety, sowing_date | N–1 users |
| scans | user_id, image path, model1/model2 prediction and confidence, final_prediction | N–1 users; 1–1 expert_queries |
| expert_queries | scan_id, status, expert label, disease, advice | N–1 scans |
| farm_activities | user_id, activity_type, date, amount, quantity, unit, notes | N–1 users |
| pest_observations | user_id, kind, count, observed_on | N–1 users |
| calendar_tasks | user_id, title, category, date, time, repeat, done | N–1 users |
| mandi_prices / market_sync_runs | state, district, market, date, min/max/modal price | — |
| price_alerts | user_id, state, market, kind, target_price | N–1 users |
| crop_claims / claim_photos | user_id, cause, loss date, deadline; photo, lat/long, time | N–1 users; 1–N photos |
| community_posts / replies / likes / reports | user_id, topic, body, image, district, state | N–1 users; 1–N replies, likes, reports |
| complaints / complaint_photos | user_id, category, text, language, token number, status | N–1 users; 1–N photos |

### 4.6 Disease-scan sequence

```mermaid
sequenceDiagram
  actor F as Farmer
  participant UI as React app
  participant API as FastAPI /api/predict
  participant R as regions.py
  participant M as ResNet-50 + ResNet-101
  participant DB as Database
  F->>UI: Take / pick leaf photo
  UI->>API: POST image + user_id
  API->>R: Is the farm in Maharashtra?
  R-->>API: yes
  API->>M: 224×224, ImageNet-normalised tensor
  M-->>API: label + confidence from each model
  API->>API: agree → that label; disagree → "uncertain"
  API->>DB: save scan
  API-->>UI: result + both models' outputs
  UI-->>F: Result page (advisory note)
  opt Uncertain
    F->>UI: Ask a KVK expert
    UI->>API: POST /api/expert/farmer/{id}/queries
  end
```

---

## Chapter 5 — Implementation

### 5.1 Technology stack

| Layer | Technology |
|---|---|
| Front end | React 19, React Router 7, Vite 8, Tailwind CSS 3; Web Speech API for voice; Canvas for photo stamping; PWA manifest and service worker |
| Back end | Python 3.13, FastAPI, Uvicorn, SQLAlchemy 2, Pydantic 2, httpx/aiohttp |
| ML (app) | PyTorch / torchvision (CPU): ResNet-50 and ResNet-101, binary |
| ML (research) | PyTorch 2.7 + CUDA 11.8 on RTX 4090; OpenCV (GrabCut); scikit-learn; NumPy/Pandas |
| Database | SQLite (development), Postgres-ready |
| External | Agmarknet 2.0, Open-Meteo, Google News RSS, 2Factor / Twilio |

Size: 26 pages, 13 shared components, about 12,400 lines of JS/JSX, about 6,200 lines of
Python, about 950 text keys each in English, Marathi and Hindi.

### 5.2 Module descriptions

**1. Authentication** (`routes/auth.py`)
- Mobile number with a 4-digit PIN, stored as a salted PBKDF2-SHA256 hash.
- Lockout: 5 wrong tries lock the PIN for 15 minutes.
- SMS OTP: the app generates and checks the code itself (5-minute expiry, 30-second
  resend wait, attempt limits). It is sent by the `console`, `2factor` or `twilio`
  provider.
- The sign-in page shows only the methods that are switched on
  (`GET /api/auth/config`).

**2. Farm profile and onboarding** (`Onboarding.jsx`, `routes/farmer.py`)
- A three-step form. The state decides which features unlock.

**3. Disease scan** (`services/disease_detection.py`)
- ResNet-50 and ResNet-101, each fine-tuned for healthy vs unhealthy at 224×224 with
  ImageNet normalisation.
- Both models run on every photo. If they agree, that is the answer; if not, the result
  is **uncertain**.
- The farmer sees both models' outputs, and can send an uncertain result to a KVK expert.

**4. Expert review** (`routes/expert.py`, `ExpertReview.jsx`)
- Experts enter an access code. Each query shows the photo, farm, crop stage and both
  model outputs.
- The expert answers with a label, disease and advice. The answer shows in the farmer's
  history.
- **Export labelled cases (CSV)** produces a verified test set for later evaluation.

**5. Crop-stage engine** (`services/crop_stage.py`)

Days after sowing (DAS) map to stages:

| Stage | DAS |
|---|---|
| Emergence | 0–15 |
| Vegetative | 16–45 |
| Squaring | 46–65 |
| Flowering | 66–95 |
| Boll development | 96–130 |
| Boll opening | 131–180 |
| Season end | 181+ |

Each stage has its own weekly tasks in all three languages.

**6. Weather and spray advice** (`services/weather.py`)
- Uses the Open-Meteo hourly forecast for the farm's location.
- An hour is good for spraying when all of these hold:
  - no rain in the next 4 hours (≤ 0.2 mm and ≤ 40 % probability)
  - wind 3–15 km/h, gusts ≤ 25 km/h
  - temperature ≤ 32 °C
- Daily warnings: heavy rain ≥ 64.5 mm (IMD heavy-rain threshold), hot day ≥ 40 °C,
  strong wind ≥ 40 km/h.
- Stage-aware warnings, for example rain during boll opening.

**7. Pest early warning** (`services/pest_risk.py`)
- Pest risk for pink bollworm, whitefly and jassid.
- Stage and weather alone can raise risk only to **medium**. **High** needs a field
  count at or above the ETL from the ICAR-CICR / NIPHM IPM package:

| Pest | Observation | ETL |
|---|---|---|
| Pink bollworm | Moths per trap per night | 8 |
| Pink bollworm | % rosette flowers or damaged bolls | 10 % |
| Whitefly | Adults per leaf | 8 |
| Jassid | Nymphs per leaf | 2 |

- Every warning lists its reasons, for example "Your count of 5 moths/trap/night is
  close to the action level of 8".

**8. Market** (`market/`)
- An Agmarknet client syncs mandi prices for 11 cotton states every 6 hours, with a
  90-day backfill on first start.
- Endpoints serve current prices, history, MSP and a sell/hold signal.
- The UI shows:
  - best price this week
  - difference from MSP
  - an earnings calculator
  - a trend chart
  - selling tips (CCI at MSP through the Kapas Kisan app)

**9. Price alerts**
- Alert when any mandi (or a chosen one) reaches MSP or the farmer's target price.
- Alerts appear on the dashboard.

**10. Cotton news**
- Google News RSS search filtered to cotton, in the farmer's language, cached for 1 hour.

**11. Farm diary and finance** (`routes/diary.py`)

| Item | Detail |
|---|---|
| Activity types | seed, sowing, fertilizer, spraying, irrigation, weeding, labour, picking, sale, other |
| Profit | earned − spent for the season, also per acre |
| Input | typed or spoken |

**12. Farm calendar** (`routes/calendar.py`)
- Tasks with category, time, and daily or weekly repeats.
- Crop-stage dates and diary entries are merged in.
- Suggested tasks come from the current stage.

**13. Government schemes** (`services/schemes.py`)
- Central schemes everywhere, Maharashtra schemes for Maharashtra farms.
- Ranked by what matters at the current stage, for example PMFBY before the
  enrolment deadline.

**14. Crop-damage claim pack** (`Claims.jsx`, `utils/stampPhoto.js`)
- A 72-hour PMFBY reporting countdown.
- Photos are stamped on the phone with GPS coordinates, date and time, and the
  CottonKavach mark.
- A printable evidence pack.

**15. Farmer community** (`routes/community.py`)
- Feeds: near me (district), state, all India, my posts.
- Topics: crop, pests, market, weather, schemes, general.
- Posts can carry photos and answers, and can be marked "useful".
- A post hides automatically after 3 reports, and a daily post limit applies.

**16. Helplines and complaints** (`data/helplines.js`, `routes/complaints.py`)
- 17 helplines, each linked to its official source.
- The farmer speaks a complaint. The app turns it into a written letter in English,
  Marathi or Hindi, adds stamped photo proof, shares it to the right office by WhatsApp
  or email in one tap, and tracks it by token number.

**17. Multilingual and voice** (`i18n/`, `voice/`)
- All text is stored per language, and missing keys fall back to English.
- The Web Speech API provides dictation in en-IN, mr-IN and hi-IN, plus voice commands
  that open any page ("Open market").

### 5.3 Research model: CottonNet

**Dataset.**
- The source collection had 2,204 images in 6 classes, including Powdery Mildew.
- During the build, 940 near-duplicates and same-photo copies were removed (SIFT,
  pHash and embedding similarity).
- Copies, crops and mirrors of one leaf share a `split_group`. A whole group always goes
  to one split, so no leaf appears in both training and test.
- Powdery Mildew was dropped because 93.7 % of its annotations were unverified machine
  pre-annotations.

The final 5-class set has **1,470 images**:

| Class | Train | Val | Test | Total |
|---|---|---|---|---|
| Bacterial blight | 171 | 37 | 37 | 245 |
| Curl virus | 284 | 61 | 61 | 406 |
| Fusarium wilt | 214 | 46 | 46 | 306 |
| Healthy leaf | 169 | 37 | 36 | 242 |
| Verticillium wilt | 190 | 41 | 40 | 271 |
| **Total** | **1,028** | **222** | **220** | **1,470** |

Class imbalance (largest class / smallest) is 1.68×. A balanced sampler gives every
class equal weight in each epoch.

**Architecture.** CottonNet is a residual CNN with squeeze-and-excitation (SE)
attention, trained from scratch with no ImageNet weights.

```mermaid
flowchart LR
  I["Input 3×320×320"] --> S["Stem<br/>Conv3×3/2 (32) → Conv3×3 (48)<br/>BN + SiLU"]
  S --> S1["Stage 1: 2 blocks<br/>48 ch, 80×80"]
  S1 --> S2["Stage 2: 3 blocks<br/>96 ch, 40×40"]
  S2 --> S3["Stage 3: 4 blocks<br/>192 ch, 20×20"]
  S3 --> S4["Stage 4: 2 blocks<br/>384 ch, 10×10"]
  S4 --> H["Global avg pool → Dropout 0.3 → Linear(5)"]
```

Each block contains:

- Conv3×3 → BN → SiLU → Conv3×3 → BN, with the last BN's weight initialised to zero
- SE attention (reduction 8)
- stochastic depth, rising linearly from 0 to 0.136 across the 11 blocks
- a residual shortcut; when the block down-samples, the shortcut is AvgPool + 1×1 conv
  + BN (ResNet-D style)

The first block of every stage down-samples by 2. Weights use Kaiming initialisation.

Size: **7.92 M parameters, 3.13 GMACs at 320×320** (EfficientNet-B0: 4.01 M).

**Training recipe.**

| Setting | Value |
|---|---|
| Input | 320×320; images cached with short side ≤ 448 px |
| Optimiser | AdamW, lr 0.002, weight decay 0.05, one-cycle schedule |
| Epochs | up to 150, early stopping (patience 40); stopped at 116 |
| Batch | 32, class-balanced sampler |
| Loss | cross-entropy with label smoothing 0.1 |
| Regularisation | MixUp/CutMix (p = 0.25), EMA of weights (0.995), stochastic depth, dropout 0.3, gradient clipping |
| Augmentation | random-resized crop (0.4–1.0), flips, ±30° rotation, colour jitter, 10 % grayscale, random erasing, random down-scaling + JPEG (q 35–95) |
| Leaf-aware augmentation | the leaf is segmented with GrabCut and pasted on random backgrounds (p = 0.6); leaf-centred crops (p = 0.5) |
| Precision | bfloat16 autocast |
| Model selection | best validation macro-F1; the test set is used once |
| Test-time | horizontal-flip TTA |
| Seed / hardware | 42; NVIDIA RTX 4090, PyTorch 2.7.1 + CUDA 11.8 |

**Leaf-aware background augmentation.**

- The dataset's own masks mark lesions, not whole leaves. So a GrabCut leaf mask is
  computed for each image.
- A mask is accepted only when the leaf covers 12–92 % of the frame. Acceptance was
  78–100 % per class.
- During training, the leaf is pasted onto random backgrounds from five families:
  blurred natural crops, paper, solid colours, gradients and smooth noise.
- For testing, three **held-out** families that are never used in training are reserved:
  stripes, colour mosaics and sharp photo textures.

**Reject option.** An image gets an answer only if it passes:

1. a quality gate with fixed rules: mean brightness 25–242, standard deviation ≥ 8, leaf
   area ≥ 8 %, enough low-frequency structure;
2. a temperature-scaled confidence check (T = 0.375; threshold 43.4 %, fitted on
   validation for 95 % accuracy on answered photos).

A feature-space Mahalanobis test was also built. It is off by default because it
rejected good close-ups.

### 5.4 Key algorithms (pseudo-code)

**Spray window**

```text
for each forecast hour h in the next 3 days:
    ok = rain(h..h+4) ≤ 0.2 mm and rain_probability(h..h+4) ≤ 40 %
    ok = ok and 3 ≤ wind(h) ≤ 15 km/h and gust(h) ≤ 25 km/h
    ok = ok and temperature(h) ≤ 32 °C
merge consecutive ok hours into windows → "Good to spray 06:00–18:00"
```

**Pest risk**

```text
risk = low
if crop stage is one this pest attacks:            risk = medium; add reason
if recent weather favours the pest:                risk = medium; add reason
if heavy rain in last days:                        note suppression
for the latest field count c in the last 7 days:
    if c ≥ ETL:     risk = high;  reason "count above action level"
    elif c ≥ ETL/2: reason "count close to action level"
return risk, reasons, what-to-do
```

**Two-model scan decision**

```text
p50  = ResNet50(image);  p101 = ResNet101(image)
final = p50.label if p50.label == p101.label else "uncertain"
```

---

## Chapter 6 — Testing

### 6.1 Test strategy

- **Unit level:** service functions (stage from DAS, spray-window rules, pest-risk rules,
  region rule).
- **API level:** each router through the interactive docs at `/docs` and with curl. This
  checks Pydantic validation (for example, a wrong `topic` returns HTTP 422).
- **UI level:** every page in a 390×844 mobile viewport, in all three languages.
- **Model level:** a held-out test set used once, group-bootstrap confidence intervals,
  robustness probes, a background-swap test, external photos and synthetic junk images
  for the reject option.

### 6.2 Functional test cases

"Pass" marks cases that were run while preparing this report (21 Oct 2026). Run the
rest and fill in the result.

| ID | Module | Input / action | Expected result | Result |
|---|---|---|---|---|
| TC01 | Auth config | `GET /api/auth/config` | Shows which sign-in methods are on | Pass (`pin_login: true, otp_login: true`) |
| TC02 | PIN login | Correct mobile and PIN | Signed in, dashboard shown | [TO FILL] |
| TC03 | PIN lockout | 5 wrong PINs | Locked for 15 minutes | [TO FILL] |
| TC04 | OTP expiry | Use the code after 5 minutes | "Code expired" | [TO FILL] |
| TC05 | Profile | Save a Maharashtra profile | Scan and pest pages unlocked | Pass |
| TC06 | Region rule | Profile outside Maharashtra, open Scan | Scan locked, with explanation | [TO FILL] |
| TC07 | Scan | Clear leaf photo | Healthy/unhealthy with both models' confidence | [TO FILL] |
| TC08 | Scan | Non-image file | "Not a valid image" error | [TO FILL] |
| TC09 | Scan | Models disagree | Result "uncertain"; "Ask a KVK expert" offered | [TO FILL] |
| TC10 | Expert | Wrong access code | Access denied | [TO FILL] |
| TC11 | Expert | Answer a query | Answer shows in farmer's history; included in CSV export | [TO FILL] |
| TC12 | Crop stage | Sowing date 20 Jun 2026, today 21 Oct 2026 | Day 123, boll development | Pass |
| TC13 | Weather | Farm in Yavatmal | Current weather, 7-day forecast, spray windows | Pass |
| TC14 | Pest | Trap count 5 (ETL 8) | Pink bollworm "Watch closely", reason "close to action level" | Pass |
| TC15 | Market | State Maharashtra | Best price, MSP difference, calculator | Pass (₹10,008, ₹1,741 above MSP ₹8,267) |
| TC16 | Price alert | Alert above MSP | Alert banner on dashboard when a mandi reaches MSP | Pass |
| TC17 | Diary | 6 cost entries and 1 sale | Spent ₹20,650, earned ₹46,200, profit ₹25,550 (₹5,110/acre) | Pass |
| TC18 | Calendar | Weekly task × 6 from 21 Oct | One occurrence per week | Pass (shown on 21 Oct, 28 Oct, 4 Nov in the month view) |
| TC19 | Community | Post with invalid topic | HTTP 422 validation error | Pass |
| TC20 | Community | Post from a farmer in the district | Shown in "Near me" feed | Pass |
| TC21 | Community | 3 reports on a post | Post hidden | [TO FILL] |
| TC22 | Claim | Create claim, add photo | 72-hour countdown; photo stamped with GPS and time | [TO FILL] |
| TC23 | Complaint | Speak a complaint in Marathi | Written complaint in Marathi with token | [TO FILL] |
| TC24 | Language | Switch to मराठी / हिंदी | Every label translated; brand shows कॉटनकवच | Pass |
| TC25 | Voice | Say "Open market" | Market page opens | [TO FILL] |
| TC26 | PWA | "Add to Home Screen" | CottonKavach icon; app opens standalone | [TO FILL] |

### 6.3 Model test results (CottonNet)

**Held-out test set (220 images, evaluated once, flip TTA):**

| Metric | Value | 95 % CI (group bootstrap, 1,000 resamples) |
|---|---|---|
| Accuracy | 95.0 % | 92.0 – 97.8 % |
| Balanced accuracy | 94.4 % | 91.2 – 97.6 % |
| Macro precision / recall / F1 | 0.955 / 0.944 / 0.948 | F1: 0.918 – 0.977 |
| Matthews correlation (MCC) | 0.937 | 0.899 – 0.973 |
| Cohen's kappa | 0.937 | 0.898 – 0.972 |
| Top-2 accuracy | 99.5 % | — |
| Macro ROC-AUC (one-vs-rest) | 0.995 | — |
| Macro average precision | 0.980 | — |
| Log loss / Brier score / ECE (15 bins) | 0.229 / 0.091 / 0.113 | — |

**Per class:**

| Class | Support | Precision | Recall | Specificity | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| Bacterial blight | 37 | 1.000 | 0.946 | 1.000 | 0.972 | 0.994 |
| Curl virus | 61 | 0.894 | 0.967 | 0.956 | 0.929 | 0.996 |
| Fusarium wilt | 46 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Healthy leaf | 36 | 0.879 | 0.806 | 0.978 | 0.841 | 0.987 |
| Verticillium wilt | 40 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

**Confusion matrix (rows = true, columns = predicted):**

| | BB | CV | FW | HL | VW |
|---|---|---|---|---|---|
| Bacterial blight | **35** | 0 | 0 | 2 | 0 |
| Curl virus | 0 | **59** | 0 | 2 | 0 |
| Fusarium wilt | 0 | 0 | **46** | 0 | 0 |
| Healthy leaf | 0 | 7 | 0 | **29** | 0 |
| Verticillium wilt | 0 | 0 | 0 | 0 | **40** |

There were 11 errors in total. The main confusion is healthy leaves predicted as curl
virus (7 of 36).

**Robustness probes (test set, no TTA):**

| Probe | Accuracy |
|---|---|
| Original | 93.6 % |
| Centre zoom 50 % | 95.0 % |
| Darker (×0.6) | 91.8 % |
| Low resolution (×0.25) | 90.5 % |
| JPEG quality 15 | 90.5 % |
| Gaussian blur σ = 3 | 86.4 % |
| Grayscale | 70.9 % |
| Border masked | 62.3 % |

**Reject option (synthetic junk images).**

- 8 of 10 synthetic junk images were refused: black, white, solid green, solid grey,
  grey noise, colour noise, blobs and checkerboard.
- Without the gate, the model would have answered each of them with 63–100 %
  confidence.
- A colour gradient and random colour blocks were accepted. This shows the gate's limit.
- False-reject rate on real dataset photos: **0 %** (train, val and test).

**Efficiency (RTX 4090):** 7.3 ms per image at batch 1; 0.26 ms per image (about 3,880
images/s) at batch 32.

---

## Chapter 7 — Results and discussion

### 7.1 Application results

Insert the phone screenshots from `screenshots/phone-framed/` with one-line captions:

1. **Landing (01):** the value proposition in the farmer's language; start and explore buttons.
2. **Sign-in (02):** mobile number with PIN; SMS code as an alternative.
3. **Dashboard (03):** greeting, location, today's temperature, the next spray window,
   crop stage (day 123, boll development), the voice assistant and feature tiles.
4. **Scan (04) and History (05):** photo capture tips; past scans with results.
5. **Weather (06):** 26 °C, partly cloudy; "No weather warnings for 7 days"; tomorrow
   good to spray 06:00–18:00.
6. **Pest watch (07):** pink bollworm "Watch closely" with three reasons and what to do;
   whitefly low risk.
7. **Market (08):** best price this week ₹10,008/quintal at APMC Kille Dharur, ₹1,741
   above MSP 2026-27 (₹8,267); earnings calculator.
8. **Farm diary (09):** season profit ₹25,550 (₹5,110/acre); spent ₹20,650, earned
   ₹46,200; spending by category.
9. **Calendar (10), Community (11), Schemes (12), Claim (13), Help (14), More (15).**
10. **Languages (16, 17):** the same dashboard in Marathi and Hindi, including the
    translated price-alert banner.

### 7.2 Research results: what the 95 % means

**1. Single-source shortcut.**
- A random forest on 13 global image statistics (file size, colour standard deviations,
  width, height …), with **no image content at all**, reaches **86.4 %** accuracy
  (macro-F1 0.847).
- It reaches 100 % recall on both wilts, because those photos sit on white paper in the
  dataset.
- So most of the "easy" accuracy is available from photo style alone. CottonNet's 95.0 %
  is only 8.6 points above this baseline.

**2. Background reliance.**
- 210 test leaves were pasted on new backgrounds.
- Accuracy went from 93.3 % on the originals, to 88.6 % on backgrounds from the
  training families, to **81.4 % on held-out families** (95 % CI 75.6–86.1 %).
- The ablation showed that leaf-aware augmentation raised held-out-background accuracy
  from about 55 % to 88 %. The model still leans on context, but much less.
- The *border masked* probe (62.3 %) points the same way.

**3. Grad-CAM pointing game (Table 7.x).**

| Class | Pointing-game accuracy | Lift over chance |
|---|---|---|
| Fusarium wilt | 84.8 % | 5.3× |
| Verticillium wilt | 12.5 % | 4.3× |
| Curl virus | 43.3 % | 2.9× |
| Bacterial blight | 0 % | 0 |

- The model looks at lesions for the wilts and curl virus.
- For bacterial blight, whose lesions are tiny (median mask area 0.01 % of the image),
  it never points at an annotated lesion.

**4. External photographs.**
- 22 photos from other sources were tested.
- Of the 17 in classes the model knows, **8 were correct (47 %)**:

| Class | Correct |
|---|---|
| Bacterial blight | 4 / 6 |
| Curl virus | 4 / 4 |
| Fusarium wilt | 0 / 3 |
| Healthy | 0 / 3 |
| Verticillium wilt | 0 / 1 |

- Most errors were "curl virus".
- All 5 powdery-mildew photos (a class the model was never trained on) were also called
  curl virus, with high confidence, and the reject option did not catch them.
- The training set has no healthy *field* photos, so healthy plants in the field look
  "abnormal" to the model.

**5. Comparison with a pretrained network.**
- An ImageNet-pretrained EfficientNet-B0 reached 99.1 % on the same internal test set.
- The difference from CottonNet was **not statistically significant** (McNemar
  p = 0.25).
- CottonNet's contribution is therefore not higher accuracy. It is a compact
  scratch-trained model together with an honest audit of what the accuracy means.

### 7.3 How the results shaped the app

- AI output is labelled *advisory*, and both models' outputs are shown.
- Disagreement between the two models becomes **uncertain** instead of a guess.
  Uncertain cases go to a KVK expert, and the expert answers become a field-verified
  test set (CSV export) for the next model.
- Disease features are limited to Maharashtra, where validation is planned.
- Treatment recommendations wait until a multi-class model is validated on field photos.

---

## Chapter 8 — Conclusion and future scope

### 8.1 Conclusion

CottonKavach brings 16 cotton-season features into one mobile-first app in Marathi,
Hindi and English: disease screening with expert escalation, stage-timed tasks, spray
windows, threshold-based pest warnings, mandi prices with MSP and alerts, a voice diary
with per-acre profit, schemes, PMFBY claim packs, a community, and voice complaints.

The research component, CottonNet, reaches 95.0 % accuracy (macro-F1 0.948) on a
leak-free test split with only 7.92 M parameters, trained from scratch. Its audit shows
why that number must not be read as field accuracy:

- photo statistics alone give 86.4 %
- unseen backgrounds cost about 12 points
- out-of-source photographs drop to 47 %

Building the app around uncertainty — two-model agreement, an expert queue and advisory
wording — is the responsible way to deploy such a model today.

### 8.2 Limitations

- The disease dataset comes from a single source. Fusarium and Verticillium leaves are
  photographed on white paper. There are no healthy field photos, and no class for
  powdery mildew or other crops.
- The deployed app still uses the binary ResNet-50/101 pair; CottonNet is not yet
  integrated.
- GrabCut leaf masks are approximate.
- Agronomy text (stage tasks, thresholds, spray rules) and Marathi/Hindi farming terms
  still need review by a KVK or agronomist.
- Authentication is keyed by farmer id; session tokens are needed before public launch.
- Agmarknet's public API is undocumented and may change. The Google News RSS terms allow
  only non-commercial use.

### 8.3 Future scope

1. **Kapas Sahayak:** a Marathi RAG assistant over ICAR-CICR, state-university, agro-met
   and scheme documents. It would answer with citations, know the growth stage, call the
   app's modules as tools, and use voice in and out. It would be evaluated on 200–300
   real Marathi questions against a plain LLM and a general-crop RAG system.
2. **Field data:** collect labelled field photos through the expert queue. Add healthy
   field, powdery mildew and "not a cotton leaf" classes. Run grouped 5-fold
   cross-validation.
3. **Deploy CottonNet** in the app with the reject option. Add an on-phone (offline)
   compressed model and treatment recommendations limited to CIB&RC-approved products.
4. **Village outbreak map** from anonymised detections. Pest forecasting from historical
   trap counts and weather.
5. **Phone-notification reminders,** a weekly WhatsApp voice bulletin, label checking for
   seeds and pesticides, a brand-neutral shopping list, yield and boll-quality estimates,
   and warehouse (WDRA) hand-off.
6. **User study** with 10–20 cotton farmers in Vidarbha on usefulness and ease of voice
   use.

---

## References

_Check every entry against the original before printing (author names, year, pages)._

1. K. He, X. Zhang, S. Ren and J. Sun, "Deep residual learning for image recognition," *Proc. IEEE CVPR*, 2016.
2. J. Hu, L. Shen and G. Sun, "Squeeze-and-excitation networks," *Proc. IEEE CVPR*, 2018.
3. M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," *Proc. ICML*, 2019.
4. T. He, Z. Zhang, H. Zhang, Z. Zhang, J. Xie and M. Li, "Bag of tricks for image classification with convolutional neural networks," *Proc. IEEE CVPR*, 2019.
5. G. Huang, Y. Sun, Z. Liu, D. Sedra and K. Q. Weinberger, "Deep networks with stochastic depth," *Proc. ECCV*, 2016.
6. C. Szegedy, V. Vanhoucke, S. Ioffe, J. Shlens and Z. Wojna, "Rethinking the Inception architecture for computer vision," *Proc. IEEE CVPR*, 2016.
7. H. Zhang, M. Cisse, Y. N. Dauphin and D. Lopez-Paz, "mixup: Beyond empirical risk minimization," *Proc. ICLR*, 2018.
8. S. Yun, D. Han, S. J. Oh, S. Chun, J. Choe and Y. Yoo, "CutMix: Regularization strategy to train strong classifiers with localizable features," *Proc. IEEE ICCV*, 2019.
9. I. Loshchilov and F. Hutter, "Decoupled weight decay regularization," *Proc. ICLR*, 2019.
10. L. N. Smith and N. Topin, "Super-convergence: Very fast training of neural networks using large learning rates," *Proc. SPIE*, 2019.
11. C. Rother, V. Kolmogorov and A. Blake, "GrabCut: Interactive foreground extraction using iterated graph cuts," *ACM Trans. Graphics (SIGGRAPH)*, 2004.
12. R. R. Selvaraju et al., "Grad-CAM: Visual explanations from deep networks via gradient-based localization," *Proc. IEEE ICCV*, 2017.
13. J. Zhang, Z. Lin, J. Brandt, X. Shen and S. Sclaroff, "Top-down neural attention by excitation backprop," *Proc. ECCV*, 2016.
14. R. Geirhos et al., "Shortcut learning in deep neural networks," *Nature Machine Intelligence*, vol. 2, 2020.
15. C. Guo, G. Pleiss, Y. Sun and K. Q. Weinberger, "On calibration of modern neural networks," *Proc. ICML*, 2017.
16. Y. Geifman and R. El-Yaniv, "Selective classification for deep neural networks," *Proc. NeurIPS*, 2017.
17. K. Lee, K. Lee, H. Lee and J. Shin, "A simple unified framework for detecting out-of-distribution samples and adversarial attacks," *Proc. NeurIPS*, 2018.
18. S. P. Mohanty, D. P. Hughes and M. Salathé, "Using deep learning for image-based plant disease detection," *Frontiers in Plant Science*, vol. 7, 2016.
19. K. P. Ferentinos, "Deep learning models for plant disease detection and diagnosis," *Computers and Electronics in Agriculture*, vol. 145, 2018.
20. J. G. A. Barbedo, "Impact of dataset size and variety on the effectiveness of deep learning and transfer learning for plant disease classification," *Computers and Electronics in Agriculture*, vol. 153, 2018.
21. Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages," *Psychometrika*, vol. 12, 1947.
22. E. B. Wilson, "Probable inference, the law of succession, and statistical inference," *J. American Statistical Association*, vol. 22, 1927.
23. ICAR-Central Institute for Cotton Research, Nagpur — cotton package of practices and IPM recommendations (economic threshold levels).
24. Pradhan Mantri Fasal Bima Yojana (PMFBY) operational guidelines, Ministry of Agriculture & Farmers Welfare.
25. Agmarknet 2.0, Directorate of Marketing & Inspection, Government of India — https://agmarknet.gov.in
26. Open-Meteo weather API — https://open-meteo.com

---

## Appendices

- **A. Research paper:** `docs/research_paper.md` (CottonNet).
- **B. Dataset EDA:** `docs/Cotton_Dataset_EDA.md`.
- **C. Journal selection:** `docs/CottonNet_Journal_Selection.md`.
- **D. API list:** README "API overview" table; live docs at `http://localhost:8000/docs`.
- **E. Installation and running:** README "Running it" section.
- **F. Plagiarism report:** [TO FILL]
- **G. Paper publication / conference certificate:** [TO FILL]
