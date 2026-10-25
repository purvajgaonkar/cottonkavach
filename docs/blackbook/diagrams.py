"""The blackbook's diagrams, drawn with svgkit. Each function returns an SVG string."""
from svgkit import Diagram, bottom, left, right, top


def methodology():
    d = Diagram(800, 524)
    d.box(20, 14, 760, 44, "Problem study: farmer needs, competitor review, ICAR / NIPHM guidance, dataset audit", "grey", 15, False)
    d.box(20, 84, 365, 44, "Track A: Farmer application", "solid", 16)
    d.box(415, 84, 365, 44, "Track B: CottonNet research model", "solidg", 16)
    a = ["Requirements, use cases, data model", "FastAPI services from published rules", "React PWA in English, Marathi, Hindi",
         "Voice: dictation, commands, read-aloud"]
    b = ["Transfer learning: 5 pre-trained models", "Leakage found; 5-class dataset rebuilt",
         "CottonNet designed and trained from scratch", "Shortcut audit and reject option"]
    for i, (s, t) in enumerate(zip(a, b)):
        y = 146 + i * 50
        d.box(40, y, 325, 38, s, "navy", 14, False)
        d.box(435, y, 325, 38, t, "green", 14, False)
        if i:
            d.arrow([(202, y - 12), (202, y)])
            d.arrow([(597, y - 12), (597, y)])
    d.arrow([(202, 128), (202, 146)]); d.arrow([(597, 128), (597, 146)])
    d.arrow([(400, 58), (202, 84)], head=True); d.arrow([(400, 58), (597, 84)])
    d.box(120, 366, 560, 58, "Evidence joins the tracks: the agentic, explainable decision layer\n"
          "photo + spoken description second opinion · gated cure advice · Kapas Sahayak · KVK expert loop",
          "amber", 15)
    d.arrow([(202, 334), (202, 350), (300, 366)]); d.arrow([(597, 334), (597, 350), (500, 366)])
    d.box(20, 448, 760, 62, "Validation and deliverables\n94 automated tests · CottonNet audit · second-opinion benchmark · retrieval evaluation · CPU latency\n"
          "application · CottonNet · this report · IEEE paper", "grey", 13.5)
    d.arrow([(400, 424), (400, 448)])
    return d.svg()


def architecture():
    d = Diagram(800, 1010)
    # presentation
    d.band(10, 10, 780, 170, "PRESENTATION", "navy")
    d.box(56, 22, 180, 30, "Farmer's Android phone", "white", 14, False)
    d.box(56, 60, 720, 110, "", "white")
    d.text(70, 82, "React 19 single-page app · installable PWA · Tailwind · React Router 7", 14.5, "start", "bold", "#1B2F4E")
    for i, (t, k) in enumerate([("35 pages\nlazy-loaded", "navy"), ("i18n\nen · mr · hi", "navy"), ("Voice\nspeak + listen", "violet"),
                                 ("Photo stamping\nGPS + time", "navy"), ("Session token\nBearer header", "navy"), ("Notifications\npoll + OS alert", "navy")]):
        d.box(70 + i * 117, 96, 108, 62, t, k, 13)
    d.box(262, 22, 514, 30, "Also: KVK expert review page · community moderation page", "white", 13.5, False)
    d.arrow([(400, 180), (400, 212)], "HTTPS · JSON REST · 90 operations", ldx=118, ldy=12, both=True)
    # API
    d.band(10, 214, 780, 92, "API", "violet")
    d.box(56, 226, 720, 70, "FastAPI application (Uvicorn)\n23 routers · Pydantic validation · require_owner session check on every farmer route · OpenAPI docs at /docs",
          "violet", 14)
    d.arrow([(400, 306), (400, 330)])
    # services
    d.band(10, 332, 780, 420, "DOMAIN SERVICES", "green")
    d.group(56, 342, 720, 150, "Agentic, explainable AI decision layer", "amber")
    ai = [("CottonNet\n5-class leaf model\nreject option", "green"), ("Symptom check\n27 symptoms ×\n11 conditions", "amber"),
          ("Second opinion\nphoto + words\n6 verdicts", "amber"), ("Cure advice\nIPM + CIB&RC\ngated", "red"),
          ("Kapas Sahayak\nGemini tools +\nBM25 search", "violet"), ("KVK expert\nqueue + CSV\nexport", "navy")]
    for i, (t, k) in enumerate(ai):
        d.box(68 + i * 117, 372, 108, 108, t, k, 13)
    d.group(56, 502, 352, 240, "Season services", "green")
    season = ["Crop stage (DAS)", "Weather + spray windows", "Pest risk vs ETL", "Mandi prices + MSP signal", "Selling help + storage",
              "Yield estimate", "Farm diary + profit", "Calendar, schemes, claims"]
    for i, s in enumerate(season):
        d.box(68 + (i % 2) * 168, 530 + (i // 2) * 51, 160, 42, s, "green", 13, False)
    d.group(424, 502, 352, 240, "Engagement and safety services", "teal")
    eng = ["Notifications (10 kinds)", "Weekly voice bulletin", "Pest outbreak map", "Label check (CIB&RC)", "Community + moderation",
           "Complaints with photo", "Sessions (SHA-256)", "PIN / OTP (PBKDF2)"]
    for i, s in enumerate(eng):
        d.box(436 + (i % 2) * 168, 530 + (i // 2) * 51, 160, 42, s, "teal", 13, False)
    d.arrow([(300, 752), (300, 786)]); d.arrow([(560, 752), (560, 786)])
    # data
    d.band(10, 788, 780, 108, "DATA", "amber")
    d.cylinder(60, 800, 210, 84, "SQLite / PostgreSQL\n24 tables (SQLAlchemy)", "amber", 13.5)
    d.cylinder(290, 800, 230, 84, "Knowledge base (JSON)\n297 passages · symptoms\ncures · pesticide lists", "amber", 13)
    d.cylinder(540, 800, 236, 84, "Model + uploads\nfinal_cottonnet.pt (33 MB)\nscan, claim, post photos", "amber", 13)
    # external
    d.band(10, 910, 780, 90, "EXTERNAL", "grey")
    ext = ["Agmarknet\nprices · MSP", "Open-Meteo\nforecast", "Google Gemini\n2.5 Flash", "Google News\nRSS", "2Factor / Twilio\nSMS OTP", "Web Speech\nin browser"]
    for i, s in enumerate(ext):
        d.box(56 + i * 121, 922, 112, 66, s, "grey", 13)
    return d.svg()


def use_cases():
    d = Diagram(800, 860)
    d.raw('<rect x="140" y="10" width="520" height="840" rx="14" fill="#FAFBFC" stroke="#6B7280" stroke-width="1.3"/>')
    d.text(400, 34, "CottonKavach", 16, weight="bold")
    d.actor(60, 300, "Farmer")
    d.actor(730, 90, "KVK expert")
    d.actor(730, 330, "Gemini API\n(external)")
    d.actor(730, 690, "Moderator")
    farmer = ["Sign in (PIN / OTP)", "Manage farm profile", "Scan a leaf photo", "Describe symptoms by voice", "See second opinion",
              "View gated cure advice", "Ask Kapas Sahayak", "Check weather, spray time", "Record pest counts", "Check prices, sell help",
              "Estimate yield", "Keep diary and calendar", "File claim / complaint", "Check a pesticide label", "Post in community",
              "Hear weekly bulletin"]
    ys = []
    for i, s in enumerate(farmer):
        y = 70 + i * 48
        ys.append(y)
        d.ellipse(290, y, 125, 20, s, "navy", 13.5)
        d.arrow([(82, 348), (165, y)], head=False, color="#9AA1AC", sw=1)
    d.ellipse(560, 70, 88, 20, "Review queue", "green", 13.5)
    d.ellipse(560, 120, 88, 20, "Answer a case", "green", 13.5)
    d.ellipse(560, 170, 88, 20, "Export labels (CSV)", "green", 13.5)
    for y in (70, 120, 170):
        d.arrow([(708, 124), (648, y)], head=False, color="#9AA1AC", sw=1)
    d.ellipse(560, 262, 88, 20, "Ask a KVK expert", "navy", 13.5)
    d.arrow([(472, 262), (415, ys[4])], "«extend»", dashed=True, lpos=0.5, ldx=6, ldy=-8, size=12)
    d.arrow([(560, 242), (560, 190)], "«include»", dashed=True, ldx=36, ldy=6, size=12)
    d.arrow([(415, ys[6]), (708, 366)], "«uses»", dashed=True, lpos=0.55, ldy=-8, size=12)
    d.ellipse(560, 742, 88, 20, "Moderate posts", "teal", 13.5)
    d.arrow([(708, 724), (648, 742)], head=False, color="#9AA1AC", sw=1)
    d.arrow([(472, 742), (415, ys[14])], "flagged", dashed=True, lpos=0.5, ldy=-8, size=12)
    d.arrow([(290, ys[2] + 20), (290, ys[3] - 20)], dashed=True)
    d.arrow([(290, ys[3] + 20), (290, ys[4] - 20)], dashed=True)
    d.arrow([(290, ys[4] + 20), (290, ys[5] - 20)], "«include» gate", dashed=True, ldx=52, ldy=5, size=12)
    return d.svg()


def dfd0():
    d = Diagram(800, 430)
    d.ellipse(400, 215, 130, 70, "0\nCottonKavach\nsystem", "solid", 16)
    ents = [(20, 40, "Farmer"), (20, 330, "KVK expert / moderator"), (590, 20, "Agmarknet"), (590, 120, "Open-Meteo"),
            (590, 235, "Google Gemini API"), (590, 340, "News RSS · SMS gateway")]
    for x, y, s in ents:
        d.box(x, y, 190, 52, s, "grey", 14.5)
    d.arrow([(210, 56), (318, 168)], "profile, leaf photo, spoken\ndescription, counts, diary", lpos=0.35, ldx=60, ldy=-16, size=12, lanchor="start")
    d.arrow([(296, 196), (190, 92)], "advice, verdict, alerts,\nbulletin, prices", lpos=0.5, ldx=-8, ldy=20, size=12, lanchor="end")
    d.arrow([(190, 330), (300, 252)], "expert label,\nmoderation", lpos=0.5, ldx=-14, ldy=-16, size=12, lanchor="end")
    d.arrow([(318, 266), (210, 356)], "queue, flagged\nposts", lpos=0.4, ldx=20, ldy=26, size=12, lanchor="start")
    d.arrow([(590, 46), (490, 156)], "daily prices, MSP", lpos=0.3, ldx=-10, ldy=-2, size=12, lanchor="end")
    d.arrow([(590, 146), (526, 186)], "forecast", lpos=0.3, ldx=-8, ldy=-8, size=12, lanchor="end")
    d.arrow([(530, 222), (590, 246)], "question + tools", lpos=0.5, ldx=40, ldy=-14, size=12, lanchor="end")
    d.arrow([(590, 276), (526, 252)], "answer, tool calls", lpos=0.5, ldx=-10, ldy=20, size=12, lanchor="end")
    d.arrow([(496, 266), (590, 356)], "OTP text / headlines", lpos=0.5, ldx=-12, ldy=14, size=12, lanchor="end", both=True)
    return d.svg()


def dfd1():
    d = Diagram(800, 760)
    d.box(10, 340, 110, 52, "Farmer", "grey", 15)
    procs = [(270, 40, "1.0\nAuthenticate"), (270, 130, "2.0\nManage farm\nprofile"), (270, 230, "3.0\nScreen leaf\n(CottonNet)"),
             (270, 330, "4.0\nSymptom check\n+ second opinion"), (270, 440, "5.0\nGate cure\nadvice"), (270, 540, "6.0\nAnswer with\nKapas Sahayak"),
             (270, 640, "7.0\nSeason advisory\n(weather, pests,\nmarket, yield)")]
    for x, y, s in procs:
        d.box(x, y, 170, 80 if "advisory" not in s else 96, s, "navy", 13.5)
    stores = [(560, 48, "D1 users · sessions"), (560, 140, "D2 farmer_profiles"), (560, 238, "D3 scans · images"),
              (560, 338, "D4 symptom_checks"), (560, 448, "D5 cures.json · MUP"), (560, 548, "D6 passages.json"),
              (560, 640, "D7 diary · counts · prices")]
    for x, y, s in stores:
        d.raw(f'<path d="M{x},{y} h220 M{x},{y+56} h220 M{x},{y} v56" stroke="#6B7280" stroke-width="1.4" fill="#F2F3F5"/>')
        d.raw(f'<rect x="{x}" y="{y}" width="220" height="56" fill="#F2F3F5" stroke="none"/>')
        d.raw(f'<path d="M{x},{y} h220 M{x},{y+56} h220 M{x},{y} v56 M{x+42},{y} v56" stroke="#6B7280" stroke-width="1.4" fill="none"/>')
        d.text(x + 21, y + 33, s.split(" ")[0], 13.5, weight="bold")
        d.text(x + 50, y + 33, " ".join(s.split(" ")[1:]), 13.5, "start")
    for x, y, s in procs:
        h = 80 if "advisory" not in s else 96
        d.arrow([(120, 366), (190, 366), (190, y + h / 2), (270, y + h / 2)], head=True, color="#9AA1AC", sw=1.1)
        d.arrow([(440, y + h / 2), (560, y + h / 2 if "advisory" not in s else y + 28)], both=True, color="#4A5160", sw=1.2)
    d.arrow([(355, 310), (355, 330)], "photo result", ldx=50, ldy=14, size=12)
    d.arrow([(355, 410), (355, 440)], "verdict", ldx=34, ldy=18, size=12)
    d.text(160, 330, "requests", 12, color="#4A5160")
    return d.svg()


def er():
    d = Diagram(800, 900)
    t = {}

    def table(name, x, y, cols, kind="navy", w=176):
        h = 30 + 19 * len(cols)
        fill, stroke, ink = {"navy": ("#EAF0F8", "#2B4C7E", "#1B2F4E"), "green": ("#E7F3EC", "#2A7F55", "#174A31"),
                             "amber": ("#FCF1DF", "#B7791F", "#5E3D0A"), "teal": ("#E4F4F5", "#1F7A80", "#0F3E41"),
                             "grey": ("#F2F3F5", "#6B7280", "#2D3138")}[kind]
        d.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#fff" stroke="{stroke}" stroke-width="1.3"/>'
              f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="5" fill="{stroke}"/><rect x="{x}" y="{y+18}" width="{w}" height="6" fill="{stroke}"/>')
        d.text(x + w / 2, y + 17, name, 13.5, weight="bold", color="#fff")
        for i, c in enumerate(cols):
            pk = c.startswith("*")
            d.text(x + 8, y + 42 + i * 19, ("PK " if pk else ("FK " if c.startswith("+") else "   ")) + c.lstrip("*+"), 12,
                   "start", "bold" if pk else "normal", ink)
        t[name] = (x, y, w, h)
        return t[name]

    table("users", 312, 330, ["*id", "mobile", "pin_hash", "pin_locked_until"], "navy")
    table("user_sessions", 312, 470, ["*token_hash", "+user_id", "expires_at"], "navy")
    table("otp_codes", 312, 580, ["*id", "mobile, code_hash", "expires_at"], "navy")
    table("farmer_profiles", 312, 170, ["*id", "+user_id (1:1)", "state, district", "sowing_date, acres"], "navy")
    table("scans", 20, 20, ["*id", "+user_id", "prediction, confidence", "top_json, reject_reason"], "green")
    table("symptom_checks", 20, 150, ["*id", "+user_id, +scan_id", "answers, top_condition", "verdict, combined_json"], "green")
    table("expert_queries", 20, 290, ["*id", "+scan_id", "+symptom_check_id", "status, expert_label"], "green")
    table("sahayak_messages", 20, 430, ["*id", "+user_id", "question, answer", "sources, tools_used"], "green")
    table("farm_activities", 20, 560, ["*id", "+user_id", "type, amount, date"], "amber")
    table("yield_estimates", 20, 670, ["*id", "+user_id", "bolls, spacing, q/acre"], "amber")
    table("calendar_tasks", 20, 780, ["*id", "+user_id", "title, date, done"], "amber")
    table("pest_observations", 312, 690, ["*id", "+user_id", "pest, count, date"], "amber")
    table("price_alerts", 312, 800, ["*id", "+user_id", "market, kind, target"], "amber")
    table("community_posts", 604, 20, ["*id", "+user_id", "topic, body, district", "moderation, hidden"], "teal", 180)
    table("community_replies", 604, 150, ["*id", "+post_id, +user_id"], "teal", 180)
    table("community_likes", 604, 230, ["+post_id, +user_id"], "teal", 180)
    table("community_reports", 604, 292, ["+post_id, +user_id"], "teal", 180)
    table("crop_claims", 604, 370, ["*id", "+user_id", "cause, noticed_at"], "teal", 180)
    table("claim_photos", 604, 470, ["*id", "+claim_id", "lat, lon, taken_at"], "teal", 180)
    table("complaints", 604, 570, ["*id", "+user_id", "category, status, ref"], "teal", 180)
    table("complaint_photos", 604, 670, ["*id", "+complaint_id"], "teal", 180)
    table("notifications_seen", 604, 750, ["+user_id", "key, seen_at"], "teal", 180)
    table("mandi_prices", 312, 20, ["*id", "state, market, date", "min / max / modal"], "grey")
    table("market_sync_runs", 520, 860 - 50, ["*id", "state, rows, status"], "grey", 1) if False else None
    d.box(312, 112, 176, 34, "market_sync_runs (sync log)", "grey", 12.5, False)

    u = t["users"]
    ux, uy, uw, uh = u
    def link(name, side):
        x, y, w, h = t[name]
        if side == "l":
            d.arrow([(x + w, y + 30), (ux - 8, uy + uh / 2)], head=False, color="#8A93A0", sw=1)
        else:
            d.arrow([(x, y + 30), (ux + uw + 8, uy + uh / 2)], head=False, color="#8A93A0", sw=1)
    for n in ("scans", "symptom_checks", "sahayak_messages", "farm_activities", "yield_estimates", "calendar_tasks"):
        link(n, "l")
    for n in ("community_posts", "crop_claims", "complaints", "notifications_seen"):
        link(n, "r")
    bus = ux + uw + 12
    d.arrow([(ux + uw, uy + uh - 14), (bus, uy + uh - 14), (bus, t["price_alerts"][1] + 30)], head=False, color="#8A93A0", sw=1)
    for n in ("user_sessions", "pest_observations", "price_alerts"):
        x, y, w, h = t[n]
        d.arrow([(bus, y + 30), (x + w, y + 30)], head=False, color="#8A93A0", sw=1)
    ox, oy, ow, oh = t["otp_codes"]
    d.text(ox + ow + 18, oy + 34, "by mobile", 11, "start", color="#6B7280", italic=True)
    fx, fy, fw, fh = t["farmer_profiles"]
    d.arrow([(fx + fw / 2, fy + fh), (ux + uw / 2, uy)], head=False, color="#2B4C7E", sw=1.6)
    d.text(ux + uw / 2 + 22, uy - 8, "1 : 1", 12, weight="bold", color="#2B4C7E")
    d.text(ux - 20, uy + uh / 2 - 6, "1 : N", 12, weight="bold", color="#2B4C7E")
    # scan relations
    sx, sy, sw_, sh = t["scans"]
    d.arrow([(sx + 88, sy + sh), (sx + 88, t["symptom_checks"][1])], head=False, color="#2A7F55", sw=1.6)
    ex, ey, ew, eh = t["expert_queries"]
    d.arrow([(sx, sy + 60), (sx - 10, sy + 60), (sx - 10, ey + 50), (ex, ey + 50)], head=False, color="#2A7F55", sw=1.6)
    cx, cy, cw, ch = t["symptom_checks"]
    d.arrow([(cx + 88, cy + ch), (cx + 88, ey)], head=False, color="#2A7F55", sw=1.6)
    px, py, pw, ph = t["community_posts"]
    for n in ("community_replies", "community_likes", "community_reports"):
        x, y, w, h = t[n]
        d.arrow([(px + pw, py + 60), (px + pw + 10, py + 60), (px + pw + 10, y + 12), (x + w, y + 12)], head=False, color="#1F7A80", sw=1.2)
    for a, b in (("crop_claims", "claim_photos"), ("complaints", "complaint_photos")):
        x, y, w, h = t[a]
        x2, y2, w2, h2 = t[b]
        d.arrow([(x + w / 2, y + h), (x2 + w2 / 2, y2)], head=False, color="#1F7A80", sw=1.6)
    return d.svg()


def sequence():
    d = Diagram(800, 1090)
    cols = [("Farmer\n(phone)", 52), ("React app", 162), ("FastAPI\nroutes", 272), ("CottonNet\nservice", 382),
            ("Symptom check\n+ extractor", 500), ("Second opinion\n+ cure gate", 622), ("KVK expert", 742)]
    for name, x in cols:
        d.box(x - 50, 10, 100, 46, name, "navy" if x not in (382, 500, 622) else "amber", 12.5)
        d.raw(f'<line x1="{x}" y1="56" x2="{x}" y2="1080" stroke="#9AA1AC" stroke-dasharray="4 4"/>')
    y = [80]

    def msg(a, b, text, dashed=False, note=None):
        xa, xb = cols[a][1], cols[b][1]
        yy = y[0]
        if a == b:
            d.arrow([(xa, yy), (xa + 34, yy), (xa + 34, yy + 18), (xa + 4, yy + 18)], None, dashed)
            d.text(xa + 40, yy + 12, text, 12, "start", color="#2D3138")
            y[0] += 40
            return
        d.arrow([(xa, yy), (xb + (-4 if xb > xa else 4), yy)], None, dashed)
        d.text((xa + xb) / 2, yy - 6, text, 12, color="#2D3138")
        y[0] += 34

    def section(label):
        d.raw(f'<rect x="8" y="{y[0]-14}" width="784" height="22" fill="#F2F3F5"/>')
        d.text(16, y[0] + 1, label, 12.5, "start", "bold", "#2D3138")
        y[0] += 30

    section("1  Photo")
    msg(0, 1, "takes leaf photo")
    msg(1, 2, "POST /api/predict (Bearer token)")
    msg(2, 2, "owner + Maharashtra rule")
    msg(2, 3, "predict(image)")
    msg(3, 3, "gate → 4 views → T-scaling")
    msg(3, 2, "disease or 'retake', top-3", True)
    msg(2, 1, "scan saved, result card", True)
    section("2  Spoken description")
    msg(0, 1, "speaks in Marathi / Hindi")
    msg(1, 1, "Web Speech → text")
    msg(1, 2, "POST /api/symptoms/{id}/check")
    msg(2, 4, "extract symptoms (Gemini / keywords)")
    msg(4, 4, "score 11 conditions")
    msg(4, 1, "next yes/no question", True)
    msg(0, 1, "answers (up to 8)")
    msg(1, 4, "POST …/check with answers")
    section("3  Second opinion and cure gate")
    msg(4, 5, "combine(photo, symptoms)")
    msg(5, 5, "one of 6 verdicts")
    msg(5, 1, "verdict, reasons, needs_expert", True)
    msg(1, 2, "GET /api/cures/{id}/{condition}")
    msg(2, 5, "unlock_reason(check)")
    msg(5, 1, "IPM always; registered products if unlocked", True)
    section("4  Expert loop (when unsure)")
    msg(1, 2, "POST /api/expert/…/queries")
    msg(2, 6, "case: photo + symptoms + verdict")
    msg(6, 2, "label + advice", True)
    msg(2, 1, "answer → notification", True)
    return d.svg()


def deployment():
    d = Diagram(800, 330)
    d.group(10, 10, 220, 300, "Farmer device", "navy")
    d.box(26, 44, 188, 66, "Android phone\nChrome browser (PWA)", "navy", 14)
    d.box(26, 124, 188, 56, "Camera · GPS ·\nmicrophone · speaker", "white", 13)
    d.box(26, 194, 188, 56, "Session token\n(localStorage)", "white", 13)
    d.group(270, 10, 290, 300, "Application server (CPU only)", "green")
    d.box(286, 44, 258, 52, "Uvicorn + FastAPI\nPython 3.13", "green", 14)
    d.box(286, 108, 258, 52, "PyTorch CPU: CottonNet\n0.43 s per checked photo", "green", 13.5)
    d.box(286, 172, 258, 44, "Market sync thread (6 h)", "green", 13.5, False)
    d.cylinder(286, 228, 124, 70, "SQLite DB", "amber", 13)
    d.cylinder(420, 228, 124, 70, "Uploads +\nknowledge", "amber", 13)
    d.group(600, 10, 190, 300, "Cloud services", "grey")
    for i, s in enumerate(["Gemini API", "Agmarknet", "Open-Meteo", "SMS gateway"]):
        d.box(616, 44 + i * 64, 158, 48, s, "grey", 14)
    d.arrow([(214, 77), (286, 70)], "HTTPS / TLS", ldy=-8, both=True)
    d.arrow([(544, 70), (616, 68)], None, both=True)
    d.arrow([(544, 134), (616, 132)], None, both=True)
    d.arrow([(544, 194), (616, 196)], None, both=True)
    d.arrow([(544, 240), (616, 260)], None, both=True)
    return d.svg()


def dataset_pipeline():
    d = Diagram(800, 300)
    steps = [("Annotated source\ncollection", "grey"), ("Integrity checks\n+ EDA", "navy"), ("Near-duplicate\nremoval (SIFT,\npHash, embeddings)", "navy"),
             ("Drop powdery\nmildew (unverified\nlabels, other source)", "red"), ("Group-aware\n70/15/15 split", "navy"), ("Final 5-class set\n1,470 images", "solidg")]
    for i, (s, k) in enumerate(steps):
        x = 10 + i * 132
        d.box(x, 40, 118, 92, s, k, 13)
        if i:
            d.arrow([(x - 14, 86), (x, 86)])
    notes = ["2,204 images,\n6 classes", "0 undecodable,\nsize/style per class", "940 removed", "−734 images", "0 groups across\nsplits", "1,028 / 222 / 220"]
    for i, s in enumerate(notes):
        d.lines(69 + i * 132, 166, s, 12.5, "#52514E")
    d.box(10, 220, 780, 64, "Per image, cached once: EXIF-rotate → RGB → short side ≤ 448 px · GrabCut leaf mask (accepted if leaf covers 12–92 %)\n"
          "Evaluation transform: resize 320 → centre-crop 320 × 320 → ImageNet normalisation", "amber", 13.5)
    return d.svg()


def training_pipeline():
    d = Diagram(800, 400)
    d.box(10, 20, 130, 70, "Training image\n+ leaf mask", "grey", 13.5)
    d.box(170, 20, 180, 70, "Background replacement\np = 0.6\nnature · paper · solid ·\ngradient · noise", "amber", 12.5)
    d.box(380, 20, 140, 70, "Leaf-centred crop\np = 0.5", "amber", 13)
    d.box(550, 20, 240, 70, "Standard augmentation\nresized crop · flips · ±30° · colour\njitter · grayscale · erasing · JPEG", "navy", 12.5)
    for a, b in ((140, 170), (350, 380), (520, 550)):
        d.arrow([(a, 55), (b, 55)])
    d.box(550, 130, 240, 56, "MixUp / CutMix on the batch\np = 0.25", "navy", 13.5)
    d.arrow([(670, 90), (670, 130)])
    d.box(300, 130, 210, 56, "CottonNet forward\nbf16 autocast", "solidg", 14)
    d.arrow([(550, 158), (510, 158)])
    d.box(30, 130, 230, 56, "Label-smoothed CE (ε = 0.1)\nλ-weighted for mixed pairs", "navy", 13)
    d.arrow([(300, 158), (260, 158)])
    d.box(30, 230, 230, 56, "AdamW lr 2e-3, wd 0.05\none-cycle · clip 2.0", "navy", 13)
    d.arrow([(145, 186), (145, 230)])
    d.box(300, 230, 210, 56, "EMA of weights\nβ = 0.995", "green", 13.5)
    d.arrow([(260, 258), (300, 258)])
    d.box(550, 230, 240, 56, "Validation macro-F1 each epoch\nbest kept · patience 40", "green", 13)
    d.arrow([(510, 258), (550, 258)])
    d.box(300, 320, 490, 56, "Selected model (epoch 76 of 116) → temperature fit, threshold fit\n→ test set evaluated once", "solid", 13.5)
    d.arrow([(670, 286), (670, 320)])
    d.text(145, 352, "class-balanced sampler", 12.5, color="#52514E")
    d.text(145, 370, "batch 32 · seed 42 · RTX 4090", 12.5, color="#52514E")
    return d.svg()


def inference_flow():
    d = Diagram(800, 640)
    d.box(290, 10, 220, 46, "Leaf photo (JPEG / PNG / WebP)", "grey", 14, False)
    d.box(250, 80, 300, 54, "Prepare: EXIF-rotate · RGB · short side ≤ 448\nresize 320 · centre-crop · normalise", "navy", 13)
    d.arrow([(400, 56), (400, 80)])
    d.diamond(400, 196, 300, 92, "Quality gate passed?\nmean 25–242 · std ≥ 8 · low-freq ≥ 0.06\nleaf-coloured area ≥ 8 %", "amber", 12.5)
    d.arrow([(400, 134), (400, 150)])
    d.box(600, 172, 190, 48, "Retake + reason\n(dark, bright, flat, no leaf)", "red", 12.5)
    d.arrow([(550, 196), (600, 196)], "no", ldy=-6)
    d.box(230, 280, 340, 70, "CottonNet × 4 views (original, h-flip, v-flip, both)\np = mean over views of softmax(z / T), T = 0.375", "solidg", 13)
    d.arrow([(400, 242), (400, 280)], "yes", ldx=16, ldy=4)
    d.diamond(400, 412, 330, 80, "max p ≥ 0.434 ?\n(fitted on validation for 95 %\naccuracy on answered photos)", "amber", 12.5)
    d.arrow([(400, 350), (400, 374)])
    d.box(600, 388, 190, 48, "Retake\n(low confidence)", "red", 13)
    d.arrow([(540, 412), (600, 412)], "no", ldy=-6)
    d.box(210, 486, 380, 62, "Result: disease (or healthy), calibrated confidence,\ntop-3 classes, health flag · stored as a scan", "green", 13)
    d.arrow([(400, 450), (400, 486)], "yes", ldx=16, ldy=4)
    d.box(10, 580, 780, 50, "Next: farmer may describe symptoms → second opinion · every scan can go to a KVK expert\n"
          "Optional, off by default: Mahalanobis feature distance > 418.2 → retake", "grey", 12.5)
    d.arrow([(400, 548), (400, 580)])
    return d.svg()


def decision_layer():
    d = Diagram(800, 900)
    d.box(20, 10, 760, 52, "Farmer: one leaf photo  +  a spoken description in Marathi, Hindi or English", "solid", 15)
    # photo path
    d.group(20, 82, 360, 300, "Perception: what the photo shows", "green")
    d.box(40, 116, 320, 56, "Quality gate + CottonNet (4-view TTA)\ntemperature-calibrated", "green", 13.5)
    d.box(40, 196, 320, 56, "Reject option: 'retake' if the photo\nis unusable or confidence < 0.434", "red", 13.5)
    d.box(40, 276, 320, 92, "Photo opinion\n5 classes: blight · curl virus · Fusarium ·\nVerticillium · healthy, with top-3", "white", 13.5)
    d.arrow([(200, 172), (200, 196)]); d.arrow([(200, 252), (200, 276)])
    # words path
    d.group(420, 82, 360, 300, "Reasoning: what the farmer has seen", "amber")
    d.box(440, 116, 320, 56, "Speech → text in the browser\nextract symptoms: Gemini JSON or keywords", "amber", 13)
    d.box(440, 196, 320, 56, "Adaptive yes/no questions (≤ 8)\nchosen to separate the leading causes", "amber", 13)
    d.box(440, 276, 320, 92, "Symptom opinion\n11 conditions incl. grey mildew, root rot,\njassid, thrips, whitefly, reddening", "white", 13.5)
    d.arrow([(600, 172), (600, 196)]); d.arrow([(600, 252), (600, 276)])
    d.arrow([(200, 368), (200, 410), (330, 410)])
    d.arrow([(600, 368), (600, 410), (470, 410)])
    d.box(250, 392, 300, 96, "Second-opinion fusion\nagree · partial · disagree ·\nphoto_blind · photo_only · symptoms_only", "solid", 13.5)
    d.diamond(400, 560, 340, 96, "Confirmed?\nphoto and words agree · KVK expert label ·\nstrong match for a pest / disorder", "amber", 13)
    d.arrow([(400, 488), (400, 512)])
    d.box(20, 640, 360, 110, "Unlocked: registered options\nproducts the CIB&RC list registers for this\nproblem on cotton, dose + waiting period +\npage of the official PDF; banned list checked", "green", 12.8)
    d.box(420, 640, 360, 110, "Locked: IPM steps only + 'Ask a KVK expert'\nphoto, symptoms and verdict sent together;\nthe answer returns as a notification and\nbecomes a labelled field case", "red", 12.8)
    d.arrow([(230, 560), (200, 560), (200, 640)], "yes", ldx=16, ldy=4, lanchor="start")
    d.arrow([(570, 560), (600, 560), (600, 640)], "no", ldx=16, ldy=4, lanchor="start")
    d.box(20, 776, 760, 110, "Kapas Sahayak (assistant), alongside every step\nGemini 2.5 Flash plans tool calls: guidance search (BM25 over 297 official passages) and 7 farm tools\n"
          "(profile, weather and spray times, pest risk, prices, schemes, yield, accounts); every fact cited as [S1] / [F1];\n"
          "never names a pesticide or dose; low confidence → KVK / Kisan Call Centre 1800-180-1551", "violet", 13)
    return d.svg()


def symptom_flow():
    d = Diagram(800, 560)
    d.box(250, 10, 300, 52, "Farmer's words (voice or text)\nor 'what do you see most?' (6 groups)", "grey", 13.5)
    d.diamond(400, 118, 240, 70, "Gemini key set?", "amber", 14)
    d.arrow([(400, 62), (400, 83)])
    d.box(20, 92, 230, 52, "Gemini JSON extraction\nmarks present / absent", "violet", 13)
    d.box(550, 92, 230, 52, "Keyword lists en · mr · hi\nwhole-word negations", "navy", 13)
    d.arrow([(280, 118), (250, 118)], "yes", ldy=-6); d.arrow([(520, 118), (550, 118)], "no", ldy=-6)
    d.box(220, 190, 360, 74, "Score each of 11 conditions\nsᶜ = Σ w(yes) − 0.5 Σ w(no on key symptom, w ≥ 2.5)", "solid", 13.5)
    d.arrow([(135, 144), (135, 208), (220, 208)]); d.arrow([(665, 144), (665, 227), (580, 227)])
    d.diamond(400, 330, 340, 84, "Strong: s ≥ 6, lead ≥ 2.5 and a tell-tale\nsymptom (w ≥ 3)?  or 8 questions asked?", "amber", 12.5)
    d.arrow([(400, 264), (400, 288)])
    d.box(20, 400, 300, 74, "Ask next question: the unanswered\nsymptom that best splits the top-3\n(softmax-weighted spread)", "navy", 12.8)
    d.arrow([(230, 330), (170, 330), (170, 400)], "no", lpos=0.5)
    d.arrow([(20, 437), (8, 437), (8, 250), (220, 250)], "answer: yes / no / unsure", lpos=0.55, ldy=-6)
    d.box(480, 400, 300, 74, "Ranking: strong / possible (≥ 2.5) /\nunlikely, with matching symptoms\nand IPM page references", "green", 12.8)
    d.arrow([(570, 330), (630, 330), (630, 400)], "yes", lpos=0.5)
    d.box(480, 494, 300, 52, "→ second-opinion fusion", "solid", 14)
    d.arrow([(630, 474), (630, 494)])
    return d.svg()


def verdict_tree():
    d = Diagram(800, 600)
    d.box(250, 10, 300, 48, "photo result P (or retake)\nsymptom top condition S", "grey", 13.5)
    d.diamond(400, 112, 220, 66, "P = retake?", "amber", 14)
    d.arrow([(400, 58), (400, 79)])
    d.box(600, 90, 190, 44, "symptoms_only", "amber", 14)
    d.arrow([(510, 112), (600, 112)], "yes", ldy=-6)
    d.diamond(400, 212, 260, 66, "S strong or possible?", "amber", 14)
    d.arrow([(400, 145), (400, 179)], "no", ldx=14, ldy=4)
    d.box(600, 190, 190, 44, "photo_only", "amber", 14)
    d.arrow([(530, 212), (600, 212)], "no", ldy=-6)
    d.diamond(400, 312, 240, 66, "S = P ?", "amber", 14)
    d.arrow([(400, 245), (400, 279)], "yes", ldx=16, ldy=4)
    d.box(600, 290, 190, 44, "agree", "green", 14)
    d.arrow([(520, 312), (600, 312)], "yes", ldy=-6)
    d.diamond(400, 412, 280, 66, "S outside CottonNet's\ndisease classes?", "amber", 13.5)
    d.arrow([(400, 345), (400, 379)], "no", ldx=14, ldy=4)
    d.box(600, 390, 190, 44, "photo_blind", "red", 14)
    d.arrow([(540, 412), (600, 412)], "yes", ldy=-6)
    d.diamond(400, 512, 280, 66, "S = photo's\nsecond choice?", "amber", 13.5)
    d.arrow([(400, 445), (400, 479)], "no", ldx=14, ldy=4)
    d.box(600, 490, 190, 44, "partial", "amber", 14)
    d.arrow([(540, 512), (600, 512)], "yes", ldy=-6)
    d.box(30, 490, 190, 44, "disagree", "red", 14)
    d.arrow([(260, 512), (220, 512)], "no", ldy=-6)
    d.box(10, 84, 236, 196, "needs_expert =\nnot (agree and photo\nconfidence ≥ 0.7)\n\nconfidence:\nhigh: agree + photo ≥ 0.7\n+ strong symptom match\nmedium: agree or partial\nlow: otherwise", "white", 12.5)
    return d.svg()


def cure_gate():
    d = Diagram(800, 524)
    d.box(250, 10, 300, 48, "GET /api/cures/{farmer}/{condition}\n?check_id=…", "grey", 13)
    d.diamond(400, 110, 260, 62, "CURE_ADVICE mode", "amber", 14)
    d.arrow([(400, 58), (400, 79)])
    d.box(600, 60, 190, 40, "always → demo unlock", "amber", 13, False)
    d.box(600, 120, 190, 40, "off → never unlock", "red", 13, False)
    d.arrow([(530, 104), (600, 80)]); d.arrow([(530, 116), (600, 140)])
    d.box(250, 172, 300, 44, "gated (default): load the farmer's own check", "navy", 13, False)
    d.arrow([(400, 141), (400, 172)], "gated", ldx=24, ldy=4)
    conds = [("Photo and description agree\non this condition", "photo_and_description_agree"),
             ("A KVK expert answered the\nlinked scan with it", "expert_confirmed"),
             ("Strong symptom match for a\npest or disorder (photo-blind)", "strong_match_photo_cannot_see")]
    for i, (c, code) in enumerate(conds):
        x = 10 + i * 266
        d.box(x, 250, 250, 60, c, "green", 13, False)
        d.text(x + 125, 330, code, 12, color="#2A7F55")
        d.arrow([(400, 216), (x + 125, 250)])
    d.box(10, 360, 380, 140, "Response always contains\n• IPM practices (NIPHM package, pages)\n• note, e.g. leaf curl has no cure:\n  control its vector, the whitefly\n• registered_count (how many exist)", "navy", 13)
    d.box(410, 360, 380, 140, "Only when unlocked\n• registered product, dose, waiting period\n• CIB&RC MUP 30.09.2026 PDF + page link\n• never banned / restricted; no pyrethroids\n  for sucking pests (resistance)", "green", 13)
    return d.svg()


def sahayak_loop():
    d = Diagram(800, 600)
    d.box(10, 20, 170, 66, "Question\n(voice or text,\nmr / hi / en)", "grey", 13.5)
    d.box(230, 10, 340, 86, "Gemini 2.5 Flash with system rules\nreply in the farmer's language · short ·\ncite [S#]/[F#] · never a pesticide or dose ·\nend with CONFIDENCE: high | low", "violet", 12.8)
    d.arrow([(180, 53), (230, 53)])
    d.diamond(400, 160, 240, 64, "functionCall?\n(≤ 5 rounds)", "amber", 13.5)
    d.arrow([(400, 96), (400, 128)])
    d.group(20, 220, 760, 220, "Tools (each result gets a citation id)", "violet")
    d.box(36, 252, 230, 172, "search_cotton_guidance\nBM25 (k₁ 1.5, b 0.75)\nover 297 passages:\nNIPHM IPM package +\napp guidance (en/mr/hi)\n→ S1, S2, S3", "navy", 12.5)
    farm = ["get_my_farm", "get_weather_and_spray_times", "get_pest_risk", "get_cotton_prices", "get_my_schemes",
            "get_my_yield_estimate", "get_my_farm_accounts"]
    for i, f in enumerate(farm):
        d.box(290 + (i % 2) * 240, 252 + (i // 2) * 44, 228, 36, f, "green", 12.5, False)
    d.text(650, 428, "farm tools → F1, F2 …", 12.5, color="#2A7F55")
    d.arrow([(520, 160), (700, 160), (700, 220)], "yes: run tool(s)", lpos=0.4)
    d.arrow([(100, 220), (100, 160), (280, 160)], "results back", lpos=0.5)
    d.box(230, 470, 340, 66, "Answer with citations\nsources shown as tappable cards;\nread aloud with speechSynthesis", "solid", 13)
    d.arrow([(400, 192), (400, 216)])
    d.arrow([(400, 440), (400, 470)], "no more calls", ldx=50, ldy=6)
    d.box(600, 470, 190, 66, "CONFIDENCE: low →\nadd KVK / Kisan Call\nCentre advice", "red", 12.5)
    d.arrow([(570, 503), (600, 503)])
    d.box(10, 470, 190, 66, "No key or error →\n'search' mode: best\npassages, no model", "grey", 12.5)
    d.arrow([(200, 503), (230, 503)], dashed=True)
    d.text(400, 580, "Modes for evaluation: full (tools + search) · rag (search only) · plain (model only) · search (no model)", 12.5, color="#52514E")
    return d.svg()


def spray_flow():
    d = Diagram(800, 420)
    d.box(10, 20, 200, 60, "Open-Meteo hourly\nforecast (3 days)", "grey", 13.5)
    d.box(250, 20, 300, 60, "For each hour 06:00–17:00", "navy", 14, False)
    d.arrow([(210, 50), (250, 50)])
    rules = [("No rain > 0.2 mm, rain\nprobability ≤ 40 % now\nand next 3 h (drying)", "amber"), ("Wind 3–15 km/h,\ngusts ≤ 25 km/h\n(drift vs still air)", "amber"),
             ("Temperature\n≤ 32 °C\n(evaporation)", "amber")]
    for i, (r, k) in enumerate(rules):
        d.box(40 + i * 250, 120, 220, 76, r, k, 12.8, False)
        d.arrow([(400, 80), (150 + i * 250, 120)])
    d.box(200, 236, 400, 52, "Good hour = all rules pass; merge consecutive good hours", "solid", 13.5)
    for i in range(3):
        d.arrow([(150 + i * 250, 196), (400, 236)])
    d.box(20, 326, 360, 72, "Windows ≥ 2 h reported per day\n(e.g. 06:00–09:00, 14:00–18:00)", "green", 13.5)
    d.box(420, 326, 360, 72, "No window → the most frequent blocker\n(rain, wind_high, wind_low, heat)", "red", 13.5)
    d.arrow([(330, 288), (200, 326)]); d.arrow([(470, 288), (600, 326)])
    return d.svg()


def pest_flow():
    d = Diagram(800, 470)
    d.box(10, 16, 240, 56, "Crop stage (DAS)\nsusceptible stages per pest", "navy", 13)
    d.box(280, 16, 240, 56, "7-day weather\nTmax, RH, rain", "navy", 13)
    d.box(550, 16, 240, 56, "Farmer's counts\nlast 7 days only", "navy", 13)
    d.diamond(130, 140, 220, 64, "Stage susceptible?", "amber", 13.5)
    d.arrow([(130, 72), (130, 108)])
    d.box(10, 206, 240, 44, "low (not at risk now)", "green", 13.5, False)
    d.arrow([(130, 172), (130, 206)], "no", ldx=14, ldy=6)
    d.box(280, 120, 240, 74, "Weather favours pest?\nwhitefly: Tmax ≥ 32 °C, rain < 10 mm\njassid: RH ≥ 70 %, Tmax 28–34 °C", "amber", 12.2)
    d.arrow([(240, 140), (280, 150)], "yes", ldy=-6)
    d.arrow([(400, 72), (400, 120)])
    d.box(280, 230, 240, 44, "risk ≤ medium (weather alone)", "amber", 13, False)
    d.arrow([(400, 194), (400, 230)])
    d.diamond(670, 160, 230, 74, "Count ≥ ETL?\nPBW 8 moths/trap/night,\nwhitefly 8, jassid 2 / leaf", "amber", 12)
    d.arrow([(670, 72), (670, 123)])
    d.box(560, 250, 220, 44, "HIGH: act now", "red", 14)
    d.arrow([(670, 197), (670, 250)], "yes", ldx=16, ldy=4)
    d.box(280, 320, 240, 52, "near ETL (≥ 50 %) → medium\n≥ 50 mm rain lowers sucking pests", "amber", 12.5)
    d.arrow([(555, 160), (540, 160), (540, 346), (520, 346)], "no", lpos=0.3, ldx=14)
    d.box(10, 400, 780, 56, "Output: level + reason codes → sentences such as “your count of 5 moths/trap/night is close to the action level of 8”;\n"
          "high counts also feed the district outbreak map and nearby-farm notifications", "grey", 12.5)
    d.arrow([(400, 372), (400, 400)]); d.arrow([(670, 294), (670, 400)])
    return d.svg()


def engagement():
    d = Diagram(800, 380)
    d.box(10, 20, 220, 340, "", "white")
    d.text(120, 44, "App modules", 14, weight="bold")
    mods = ["Price alerts", "Calendar tasks", "Weather alerts", "Pest risk", "Crop claims (72 h)", "Expert answers",
            "Community replies", "Outbreaks nearby", "Weekly bulletin"]
    for i, m in enumerate(mods):
        d.box(26, 58 + i * 33, 188, 27, m, "navy", 12.5, False)
    return engagement_rest(d)


def research_journey():
    d = Diagram(800, 860)
    stages = [
        ("Feb–Apr", "Literature survey", "8 core papers: custom CNN, MobileNet,\nYOLOv10, Xception, InceptionV3", "grey",
         "Transfer learning is the norm; few papers\nguard against leakage or test on new photos"),
        ("Apr", "Exp 1 · InceptionV3, binary", "Curated set, 2,609 images · test 95.15 %\nrecall 98.60 %", "navy",
         "Healthy vs. unhealthy screening is easy;\nit does not name the disease"),
        ("May", "Exp 5 · InceptionV3, 4-class", "Full Mendeley set, 3,568 images\ntest 95.71 %, macro-F1 0.958", "navy",
         "Too good: augmented copies of the same\nleaf sat in train and test"),
        ("May", "Exp 2 · EfficientNetB0, 4-class", "Only the 980 original images\ntest 66.67 %, macro-F1 0.417", "red",
         "Without leakage the score collapses;\n80 % healthy images, minority classes lost"),
        ("Jun", "Exp 3 · DenseNet121, binary\nExp 4 · Inception, 7-class", "DenseNet: 3,834 images, test 99.48 %\nInception: 18,251 images, val 98.37 %", "navy",
         "Best binary screen; the 7-class run\nhad no independent test set"),
        ("Aug–Sep", "First app prototype", "ResNet-50 + ResNet-101 binary pair;\nuncertain when the two disagree", "teal",
         "Agreement between two opinions is a\nuseful safety signal; keep the idea"),
        ("Sep–Oct", "CottonNet from scratch", "De-duplicated, group-split 5-class set\n1,470 images · test 95.0 % · audited", "solidg",
         "Honest numbers: 86.4 % from statistics,\n47 % on outside photos"),
        ("Oct", "CottonNet + second opinion in app", "Photo + spoken description, gated cures,\nexpert loop · 0/115 wrong answers passed", "amber",
         "The photo model never acts alone"),
    ]
    d.text(60, 22, "When", 13, weight="bold", color="#52514E")
    d.text(255, 22, "What we built and measured", 13, weight="bold", color="#52514E")
    d.text(640, 22, "What it taught us", 13, weight="bold", color="#52514E")
    d.raw('<line x1="60" y1="40" x2="60" y2="850" stroke="#9AA1AC" stroke-width="2"/>')
    for i, (when, title, detail, kind, lesson) in enumerate(stages):
        y = 40 + i * 102
        d.raw(f'<circle cx="60" cy="{y + 44}" r="7" fill="#2B4C7E"/>')
        d.raw(f'<text x="60" y="{y + 72}" font-size="12" text-anchor="middle" font-weight="bold" fill="#2B4C7E" '
              f'paint-order="stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round">{when}</text>')
        d.box(100, y + 6, 330, 80, title + "\n" + detail, kind, 12.8)
        d.arrow([(430, y + 46), (470, y + 46)])
        d.box(470, y + 14, 320, 64, lesson, "white", 12.5, False)
    return d.svg()


def engagement_rest(d):
    d.box(290, 110, 220, 150, "notifications.for_farmer()\nstable key per item\nmost urgent first\nseen keys stored\n(notifications_seen)", "solid", 13)
    for i in range(9):
        d.arrow([(214, 71 + i * 33), (290, 185)], head=(i == 4), color="#9AA1AC", sw=1)
    d.box(570, 40, 220, 80, "Bell + list in the app\n(10 kinds, en / mr / hi)", "green", 13)
    d.box(570, 150, 220, 80, "Phone notification\n(service worker, once\nper key)", "green", 13)
    d.box(570, 260, 220, 80, "Bulletin read aloud\n(speechSynthesis) and\nshared on WhatsApp", "violet", 13)
    d.arrow([(510, 160), (570, 80)]); d.arrow([(510, 185), (570, 190)]); d.arrow([(510, 210), (570, 300)])
    return d.svg()


ALL = {name: fn for name, fn in globals().items()
       if callable(fn) and fn.__module__ == __name__ and name not in ("Diagram", "bottom", "left", "right", "top", "engagement_rest")}

if __name__ == "__main__":
    import sys
    from pathlib import Path
    out = Path(__file__).resolve().parent / "build" / "preview.html"
    names = sys.argv[1:] or list(ALL)
    html = "".join(f'<h3>{n}</h3><div class="d" style="width:156mm;border:1px solid #ddd">{ALL[n]()}</div>' for n in names)
    out.write_text(f"<html><body style='font-family:Arial'>{html}</body></html>", encoding="utf-8")
    print(out)
