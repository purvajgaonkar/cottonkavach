# CottonKavach — Deployment on the Google Play Store

_Prepared 25 Oct 2026. Part A is report text for the black book (§4.12),
Part B is the step-by-step release guide, Part C lists what must be built
before the Play Store will accept the app._

**How it ships:** CottonKavach is published on Google Play as a **Trusted
Web Activity (TWA)**: a real Android app (signed `.aab`, installed from
the Play Store, own icon and splash screen) that opens the CottonKavach PWA
full-screen in Chrome. One code base serves the phone app and the website.
A TWA is chosen over a WebView wrapper (Capacitor, Cordova) because Android
WebView has no Web Speech API — voice input, the app's main way of taking
input, works only in Chrome.

---

## Part A — Report text (§4.12 Deployment)

### 4.12 Deployment

Fig. 4.7 shows the deployment. The farmer installs CottonKavach from the
Google Play Store. The app is a Trusted Web Activity: a signed Android
package that opens the CottonKavach Progressive Web App full-screen in
Chrome, so the same code serves the Android app and the website. Android
checks that the app and the website belong to the same owner through a
Digital Asset Links file published on the server; if the check fails, the
app shows a browser address bar instead of opening full-screen.

The phone talks to one server over HTTPS. A reverse proxy (Caddy) holds the
TLS certificate, serves the built web app and forwards `/api` requests to
Uvicorn. The server needs no GPU: Uvicorn runs FastAPI and the CottonNet
disease model on PyTorch CPU (0.43 s per checked photo on a laptop CPU), and
a background thread syncs mandi prices from Agmarknet every six hours.
SQLite (PostgreSQL in production) holds the records, and a folder holds
uploaded photos and the assistant's knowledge base.

Five outside services are used, all over HTTPS. Open-Meteo gives weather,
Agmarknet gives mandi prices, Google News gives cotton news, Gemini powers
the Kapas Sahayak assistant, and an SMS gateway sends sign-in codes. Gemini
and SMS are optional: without Gemini the assistant answers from its document
search alone, and without SMS farmers sign in with mobile number and PIN.
Voice input uses Chrome's speech recognition, which also needs internet.
The camera, GPS, microphone and notifications are reached through Chrome's
standard web permissions, which Android asks the farmer to allow.

Releases follow Fig. 4.8. The web app is rebuilt and copied to the server;
the Android package changes only when its icon, name or version does, so
most updates reach farmers without a new Play Store release.

### Fig. 4.7 — Deployment diagram

```mermaid
flowchart LR
  subgraph Phone["Farmer's Android phone"]
    direction TB
    APP["CottonKavach app<br/>(Play Store · Trusted Web Activity)"]
    CHROME["Chrome<br/>runs the PWA · service worker"]
    HW["Camera · GPS · Microphone · Notifications"]
    TOK["Session token<br/>(localStorage)"]
    APP --> CHROME
    CHROME --- HW
    CHROME --- TOK
  end

  subgraph Server["Application server (cloud VM, CPU only)"]
    direction TB
    PROXY["Caddy reverse proxy<br/>TLS certificate · static web app<br/>assetlinks.json"]
    API["Uvicorn + FastAPI<br/>Python 3.13"]
    NET["CottonNet on PyTorch CPU<br/>0.43 s per checked photo"]
    SYNC["Market sync thread<br/>every 6 h"]
    DB[("SQLite / PostgreSQL")]
    FILES[("Uploads + knowledge base")]
    PROXY -->|/api| API
    API --- NET
    API --- DB
    API --- FILES
    SYNC --- DB
  end

  subgraph Cloud["Outside services"]
    direction TB
    GEM["Gemini API<br/>(optional)"]
    OM["Open-Meteo<br/>weather"]
    NEWS["Google News RSS<br/>cotton news"]
    SMS["SMS gateway<br/>2Factor / Twilio (optional)"]
    AG["Agmarknet<br/>mandi prices"]
    SPEECH["Google speech recognition<br/>(used by Chrome)"]
  end

  PLAY["Google Play Store"] -. install / update .-> APP
  CHROME <-->|HTTPS / TLS| PROXY
  CHROME -.->|voice audio| SPEECH
  API -->|HTTPS| GEM
  API -->|HTTPS| OM
  API -->|HTTPS| NEWS
  API -->|HTTPS| SMS
  SYNC -->|HTTPS| AG
```

_Fig. 4.7: Deployment diagram._

If the diagram is redrawn for the printed report, use these boxes and links:

| From | To | Label |
|---|---|---|
| Google Play Store | CottonKavach app (TWA) | install / update (dashed) |
| CottonKavach app | Chrome (PWA, service worker) | opens full-screen |
| Chrome | Caddy reverse proxy | HTTPS / TLS (two-way) |
| Chrome | Google speech recognition | voice audio (dashed) |
| Caddy | Uvicorn + FastAPI | `/api` |
| FastAPI | CottonNet, database, uploads + knowledge | inside the server, no arrows leave |
| FastAPI | Gemini, Open-Meteo, Google News, SMS gateway | HTTPS |
| Market sync thread | Agmarknet | HTTPS |

### Fig. 4.8 — Release flow

```mermaid
flowchart LR
  DEV["Code on GitHub<br/>(main branch)"] --> BUILD["npm run build<br/>web app → dist/"]
  BUILD --> SERVER["Copy dist/ + backend to server<br/>restart Uvicorn"]
  SERVER --> LIVE["Farmers get the update<br/>next time the app opens"]
  DEV --> BW["Bubblewrap build<br/>signed .aab"]
  BW --> CONSOLE["Play Console<br/>closed test → production"]
  CONSOLE --> STORE["Google Play Store"]
  STORE --> PHONE["Farmer's phone"]
  LIVE --> PHONE
```

_Fig. 4.8: Release flow. Most changes go through the top path only; a new
Play Store release is needed only for app name, icon, splash or version changes._

### Table 4.x — Deployment summary

| Part | Choice | Why |
|---|---|---|
| Android app | Trusted Web Activity built with Bubblewrap, published as `.aab` | Real Play Store app; voice input works because it runs in Chrome |
| Package name | `in.cottonkavach.app` (example — final once chosen, cannot change later) | Unique app id on Play |
| Hosting | One cloud VM (2 vCPU, 4 GB RAM, Ubuntu 24.04) | CottonNet runs on CPU; no GPU cost |
| HTTPS | Caddy with automatic Let's Encrypt certificate | Needed for TWA, camera, GPS, microphone |
| Database | SQLite for the pilot, PostgreSQL for production | Same code, set `DATABASE_URL` |
| Model | CottonNet on PyTorch CPU, 0.43 s per photo | Runs on a cheap server |
| Updates | Web app updated on the server; Play release only for app shell changes | Fast fixes without store review |

---

## Part B — Release guide

### B1. Server (do this first — the Android app needs a live HTTPS site)

1. **Get a domain**, e.g. `cottonkavach.in`, and point its DNS `A` record at the VM.
2. **Install** Python 3.13, Node 20+, Caddy. Copy the backend, create the
   venv, `pip install -r requirements.txt`, and put the CottonNet model file on the server.
3. **Production `backend/.env`** (copy from `.env.example`), key settings:

   | Setting | Value |
   |---|---|
   | `AUTH_REQUIRED` | `true` |
   | `DEMO_LOGIN_ENABLED` | `false` |
   | `ALLOWED_ORIGINS` | `https://cottonkavach.in` |
   | `DATABASE_URL` | PostgreSQL URL (or keep SQLite for the pilot) |
   | `USE_MOCK_MODEL` | `false` |
   | `EXPERT_ACCESS_CODE`, `MODERATOR_ACCESS_CODE` | long random strings |
   | `OTP_PROVIDER` | `2factor` (or `none` to use PIN only) |
   | `GEMINI_API_KEY` | key, or empty to turn AI answers off |

4. **Build the web app** with the server address:
   ```bash
   cd frontend
   VITE_API_BASE_URL=https://cottonkavach.in npm run build
   ```
5. **Caddy** (`/etc/caddy/Caddyfile`) — TLS, web app, API:
   ```caddy
   cottonkavach.in {
       encode gzip
       handle /api/* {
           reverse_proxy 127.0.0.1:8000
       }
       handle {
           root * /srv/cottonkavach/frontend/dist
           try_files {path} /index.html
           file_server
       }
   }
   ```
6. **Run Uvicorn as a service** (systemd), bound to `127.0.0.1:8000`, with
   `--workers 1` (the market sync thread must run once).
7. **Check**: `https://cottonkavach.in` opens on a phone, sign-in works, Chrome
   offers "Install app" (manifest + service worker are valid). Run Lighthouse's
   PWA check.

### B2. Android app with Bubblewrap

```bash
npm install -g @bubblewrap/cli
bubblewrap init --manifest https://cottonkavach.in/manifest.webmanifest
#   app name: CottonKavach   package: in.cottonkavach.app
#   create a new signing key — back it up; losing it means you cannot update the app
bubblewrap build          # produces app-release-bundle.aab and a test APK
```

Then publish the ownership file so the app opens full-screen:

1. In Play Console → _App integrity_, copy the **SHA-256 fingerprint of the
   app signing key** (Play re-signs the app, so use Play's key, not only yours).
2. Run `bubblewrap fingerprint add <sha256>` and `bubblewrap fingerprint generateAssetLinks`.
3. Copy the generated `assetlinks.json` to
   `frontend/public/.well-known/assetlinks.json`, rebuild, deploy. It must load at
   `https://cottonkavach.in/.well-known/assetlinks.json`.
4. Install the test APK — no address bar at the top means the link check passed.

### B3. Google Play Console

1. **Developer account**: one-time US$25 fee and identity verification.
   Personal accounts created after Nov 2023 must run a **closed test with at
   least 12 testers for 14 days** before they can publish to production — plan
   for this (classmates, KVK contacts, pilot farmers). Check the current rule in Play Console.
2. **Create the app**, upload the `.aab` to the **closed testing** track first.
3. **Store listing** (English, Marathi, Hindi):
   - Short description (80 chars): _"Cotton crop help in Marathi, Hindi & English — scan, weather, prices."_
   - Full description: features, Maharashtra-only scan/pest features, advisory disclaimer.
   - 512×512 icon (from `frontend/public/icons/icon-512.png`), 1024×500 feature graphic, 4–8 phone screenshots.
   - Category: _Productivity_ or _Education_ (agriculture apps usually list under these); contact email.
4. **App content** forms:
   - **Privacy policy URL** (required — see Part C).
   - **Data safety** — declare what the app collects:

     | Data | Collected | Purpose | Shared |
     |---|---|---|---|
     | Phone number, name | Yes | Account, sign-in | SMS gateway (sign-in code only) |
     | Precise location (claim/complaint photos) | Yes, optional | Evidence on photos | No |
     | Approximate location (district) | Yes | Weather, region features | No |
     | Photos | Yes | Disease scan, claims, complaints, community | No |
     | User content (posts, complaints, diary) | Yes | App features | No |
     | Voice | Processed by Chrome/Google, not stored by the app | Voice input | Google (speech) |
     | Questions to the assistant | Yes | Answers | Gemini API |

     Data is encrypted in transit (HTTPS). Users can request deletion (Part C).
   - **Content rating** questionnaire, **target audience** (18+), **ads**: none.
   - **Account deletion** link (required — Part C).
   - **Government apps**: not applicable — say clearly in the listing that
     CottonKavach is a student research project, not a government app.
5. **Test → production**: after the 14-day closed test, apply for production access, then roll out.

### B4. Updating

| Change | What to do |
|---|---|
| Any page, text, feature, bug fix | Rebuild web app, copy to server. No Play release. |
| App name, icon, splash colour, permissions | Edit `twa-manifest.json`, raise `appVersionCode`, `bubblewrap build`, upload new `.aab` |
| Signing key | Never lose it — keep two backups outside the laptop |

---

## Part C — Must be done before Play submission

- [ ] **Privacy policy page** — none exists yet. Add `/privacy` (EN/MR/HI): what
      is collected, why, who receives it (SMS gateway, Gemini, Google speech),
      how long it is kept, how to delete it, contact email.
- [ ] **Delete my account** — Play requires an in-app option _and_ a web link
      for apps with sign-up. Add `DELETE /api/farmer/{id}` (removes profile,
      scans, posts, complaints, photos) and a button on the More page.
- [ ] **`assetlinks.json`** at `/.well-known/` (step B2).
- [ ] **HTTPS domain and server** (step B1).
- [ ] **Signing key** created and backed up.
- [ ] **12+ closed testers** recruited for 14 days.
- [ ] **Store graphics**: feature graphic and screenshots in all three languages.
- [ ] **Advisory wording** in the listing: results are advisory; scan and pest
      features cover Maharashtra only.
- [ ] Re-check helpline numbers and scheme amounts before release.
