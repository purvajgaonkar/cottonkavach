# CottonKavach — Work Left

_Last updated: 24 Oct 2026_

This is the to-do list for the final-year project. It starts with what is
already built, then lists what is left in priority order. Module numbers
refer to the [project plan](KapasKavach%20–%20Updated%20Project%20Plan.md).

---

## Where the project stands

**Built and working** (web app: React + FastAPI, in English, मराठी and हिंदी):

| Area | Feature | Plan module |
|---|---|---|
| Sign-in | Mobile + PIN, SMS OTP (console / 2Factor / Twilio), forgot PIN | — |
| Farm profile | State, district, village, farm size, sowing date; the state unlocks Maharashtra-only features | 1 |
| Disease scan | CottonNet (5 classes, reject option) — Maharashtra only; replaced the ResNet-50 + ResNet-101 pair on 24 Oct 2026 | 2 |
| Ask a KVK expert | Unsure scans go to an expert page; answers export as a labelled test set (CSV) | USP 3 |
| Crop stage | Growth stage from the sowing date, with this week's tasks | 3 |
| Weather & spraying | 7-day forecast, hourly spray windows, spray-safety checklist | 5, USP 1 |
| Pest warning | Pink bollworm, whitefly, jassid risk from stage + weather + trap counts — Maharashtra only | 6, 15 |
| Market | Live Agmarknet mandi prices, trend, sell/hold signal, MSP, earnings calculator | 9 |
| Price alerts | In-app alert when a mandi reaches MSP or the farmer's target | USP 9 |
| Cotton news | Cotton market headlines in the farmer's language | 9 |
| Farm diary & profit | Costs and sales by voice, season profit per acre | 13, 14 |
| Farm calendar | Daily tasks with time and repeats, crop-stage dates, diary entries, suggested tasks | 3, 13 |
| Farmer community | Posts with photos, answers, "useful", district / state / India feeds, report & auto-hide | new |
| Government schemes | Central + Maharashtra schemes, ranked by what matters now | 11 |
| Crop-damage claim | 72-hour PMFBY countdown, GPS + time-stamped photos, printable pack | USP 5 |
| Helplines & complaints | 17 helplines; spoken complaint → written complaint with photo proof, shared in one tap, tracked | new |
| Voice | Dictation in all three languages; voice navigation to every page | 12 |

---

## 1. Research core — needed to complete the project

These are what the project is graded on. Kapas Sahayak and its evaluation script were built on 24 Oct 2026; the evaluation itself still needs real questions and an agronomist.

- [x] **Kapas Sahayak — the Marathi RAG assistant** (research contribution) — `/assistant` page, `backend/services/sahayak/`
  - [~] Collect the knowledge base. **Done:** Govt. of India IPM Package for Cotton (NIPHM/DPPQ&S, 2014) + the app's own guidance in EN/MR/HI. **Still to add** (drop in `backend/knowledge/sources/`): ICAR-CICR cotton package of practices,
        PDKV Akola / VNMKV Parbhani / MPKV Rahuri advisories, weekly
        Maharashtra agro-met advisories, PMFBY and MahaDBT guidelines,
        CIB&RC-approved pesticide labels. Check which exist in Marathi.
  - [x] Split documents into passages and index them (BM25 keyword search; pesticide dose tables left out).
  - [x] Answer questions with citations to the source document (module 15).
  - [x] Make it stage-aware: pass the farm's growth stage, location and weather.
  - [x] Let it call the existing modules as tools (farm and crop stage, weather, pest
        risk, mandi price, schemes, farm accounts). Scan results not yet.
  - [x] Voice in and voice out in Marathi, Hindi and English. [ ] Varhadi not tested.
  - [x] Low-confidence answers point to the KVK / Kisan Call Centre (not yet into the expert queue, which is scan-based).
- [ ] **Evaluation**
  - [ ] Test set of 200–300 real cotton questions in Marathi, with reference
        answers checked by an agronomist. (30 starter questions in `backend/knowledge/eval/questions.csv`.)
  - [~] Compare three systems: plain LLM, RAG, Kapas Sahayak — script built (`python -m scripts.eval_sahayak`); needs `GEMINI_API_KEY` to run.
  - [~] Score correctness, faithfulness to sources, citation accuracy and
        Marathi fluency — automatic scores done; expert columns left for the agronomist.
  - [ ] Report the photo model's precision, recall and F1 on Maharashtra field
        images (use the expert-labelled CSV export).
  - [ ] User study with 10–20 cotton farmers on usefulness and ease of voice use.
- [ ] **Report / paper**: related work must cover MahaVISTAAR, Farmer.CHAT,
      CottonAce and Plantix.
- [ ] _Optional second contribution_: forecast pink bollworm and whitefly risk
      from weather + trap-count history, if historical pest data can be found.

## 2. Open decisions (from the project plan)

- [ ] Confirm the role of the RAG system (recommended: voice/chat front door that calls the other modules).
- [ ] Confirm pilot region (recommended: Vidarbha, rainfed kharif cotton).
- [ ] Confirm channel (recommended: Android app + WhatsApp bot; web app is fine for the prototype).
- [ ] Team size, submission date, paper target (Q8).
- [ ] Find an agronomist / KVK contact for the test set and content review (Q9).
- [ ] Decide what a farmer outside Maharashtra sees after uploading a diseased-crop photo.

## 3. Modules from the plan not built yet

- [~] **Treatment recommendations** (module 4) — built as gated, demo-labelled cure advice from official lists (24 Oct 2026); needs agronomist review before real use. Was: — blocked until the disease
      model is multi-class (names the disease, not just healthy / unhealthy).
      Only CIB&RC-approved products, from the state university package of practices.
- [x] **Multi-class disease model** — CottonNet integrated (24 Oct 2026). Still to do: retrain/test on Maharashtra field photos (expert answers now use CottonNet's 5 classes, so the expert CSV export is that test set).
- [x] **Symptom check, step 1 of the "second opinion" plan** (24 Oct 2026) — describe by voice/text, guided questions, likely causes with sources, 11 conditions incl. look-alikes; checks saved with the scan for evaluation. Step 2 done the same day: photo and description combined (agree / partial / disagree / photo can't see it), disagreements to the KVK expert with the description attached. Step 3 done the same day: cure advice from official sources (IPM package practices; CIB&RC-registered products with dose and page, cross-checked against the banned list), gated until the problem is confirmed; labelled demo until an agronomist reviews it. Next: step 4 (evaluation on expert-labelled cases).
- [ ] **Scan explanation** — heatmap (Grad-CAM) showing which part of the leaf the model looked at (module 15).
- [x] **Yield prediction** (module 7) — boll-count estimate (`/yield`), 24 Oct 2026.
- [ ] **Boll health and quality** from boll photos, linked to CCI grading (module 8).
- [~] **Warehouses and storage** (module 10) — store-or-sell cost check, WDRA / e-NWR loan guidance and link (`/sell`). No list of nearby warehouses yet (no public data feed).
- [x] **Post-harvest hand-off** to CCI Kapas Kisan (module 16) — moisture rules, registration and slot steps, app link (`/sell`).

## 4. USPs not built yet

- [x] Pest outbreak map from farmers' trap/field counts, district totals only (24 Oct 2026). Disease-scan results are not mapped yet.
- [ ] Offline disease detection on the phone (compressed model; compare accuracy with the full model).
- [x] Seed and pesticide label check — CIB&RC lists, HTBt seed warning (24 Oct 2026). Reading the label from a photo (OCR) not yet.
- [ ] Brand-neutral shopping list (active ingredient and quantity, no brands).
- [x] Weekly personalised voice bulletin — read aloud in the app, shared on WhatsApp as text (24 Oct 2026). Sending it automatically to WhatsApp needs a WhatsApp Business account.

## 5. Gaps in features that are built

- [x] Price alerts, calendar reminders, weather, pest, claim-deadline, expert and
      community notifications — in-app list + phone notifications (24 Oct 2026).
      SMS / WhatsApp and Web Push (when the app is fully closed) still to do.
- [x] Community live updates and a moderator screen (`/moderate`) — 24 Oct 2026.
- [ ] Complaints: the app cannot file into government portals (no public API);
      the farmer sends them by WhatsApp / portal / print. Optional: clean up the
      spoken text into a formal complaint with the RAG assistant's LLM.
- [ ] Cotton news uses Google News RSS — personal, non-commercial use only.
      Switch to a licensed feed or publishers' own RSS before any public launch.
- [ ] Weather uses Open-Meteo as a stand-in — switch to IMD / Meghdoot and
      MahaVedh village stations once API access is granted.
- [ ] Android app (wrap the web app, e.g. as a PWA or with Capacitor) and the WhatsApp bot.

## 6. Before real farmers use it

- [x] **Login tokens** — done 24 Oct 2026 (`services/sessions.py`, 7 tests). Was: Every API call is keyed only by the
      farmer's id, so anyone who knows an id can read that farmer's data,
      post in the community as them, or see their complaints (name, mobile,
      location). Issue a session token at sign-in and check it on every request.
- [~] **Automated tests** — `backend/tests/` started (Kapas Sahayak: 12 tests). Other modules still tested by hand.
- [ ] **Database migrations** — move from `database/migrate.py` to Alembic; move to PostgreSQL.
- [ ] **Expert review of all advice text** — stage tasks, pest thresholds, spray
      rules, selling tips, scheme amounts.
- [ ] **Language review** — a native speaker (ideally a farmer or KVK contact)
      should check the Marathi and Hindi farming terms.
- [ ] **Re-check helpline numbers and scheme details every season**
      (`frontend/src/data/helplines.js`, `backend/services/schemes.py`). The
      Maharashtra agri-complaint WhatsApp number dates from 2024 — confirm it is still active.
- [ ] Deploy behind HTTPS (needed for GPS and voice on phones).

---

## Notes for setting up from GitHub

- The disease model, CottonNet (`backend/ml/final_cottonnet.pt`, 33 MB), **is in
  the repository**. The earlier ResNet/DenseNet `.pth` files are no longer used
  (kept locally in `old_models/`, not in git).
- `.env` files are not in the repository. Copy `backend/.env.example` and
  `frontend/.env.example` to `.env`.
- Start the backend with the project's virtual environment
  (`backend\venv_new\Scripts\python.exe -m uvicorn main:app --reload --port 8000`);
  the system Python does not have `torchvision`.
