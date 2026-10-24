import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import CropStageCard from "../components/CropStageCard";
import LanguageSelector from "../components/LanguageSelector";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { OPTION_KEYS } from "../i18n/farm";
import { api } from "../services/api";
import { useVoice } from "../voice/VoiceProvider";

// Feature tiles. `regional` features are Maharashtra-only (services/regions.py).
const TILES = [
  { key: "scan", to: "/scan", icon: "📷", label: "dashboard.actions.scan", image: "cotton-crop.webp", tone: "from-shield-950/90 to-shield-700/60", text: "text-cotton-50", wide: true, regional: true },
  { key: "symptoms", to: "/symptoms", icon: "🗣", label: "dashboard.actions.symptoms", image: "cotton-bloom.webp", tone: "from-shield-900/95 to-turmeric-600/70", text: "text-cotton-50", regional: true },
  { key: "market", to: "/market", icon: "📈", label: "dashboard.actions.market", image: "cotton-boll.webp", tone: "from-turmeric-600/95 to-turmeric-400/70", text: "text-shield-950" },
  { key: "weather", to: "/weather", icon: "🌦", label: "dashboard.actions.weather", image: "field-irrigation.webp", tone: "from-sky-600/95 to-sky-400/70", text: "text-cotton-50" },
  { key: "pests", to: "/pests", icon: "🐛", label: "dashboard.actions.pests", image: "cotton-bloom.webp", tone: "from-soil-700/95 to-soil-500/70", text: "text-cotton-50", regional: true },
  { key: "diary", to: "/diary", icon: "📒", label: "dashboard.actions.log", image: "farmer-sowing.webp", tone: "from-shield-800/95 to-shield-600/70", text: "text-cotton-50" },
  { key: "schemes", to: "/schemes", icon: "🏛", label: "dashboard.actions.schemes", image: "farmers-field.webp", tone: "from-cotton-200/95 to-cotton-100/80", text: "text-shield-950" },
  { key: "calendar", to: "/calendar", icon: "📅", label: "dashboard.actions.calendar", image: "farmer-picking.webp", tone: "from-shield-700/95 to-turmeric-600/60", text: "text-cotton-50" },
  { key: "community", to: "/community", icon: "👥", label: "dashboard.actions.community", image: "farmers-melghat.webp", tone: "from-soil-500/95 to-shield-800/70", text: "text-cotton-50" },
  { key: "outbreaks", to: "/outbreaks", icon: "🗺", label: "dashboard.actions.outbreaks", image: "cotton-bloom.webp", tone: "from-alert-500/85 to-soil-700/80", text: "text-cotton-50", regional: true },
  { key: "labels", to: "/label-check", icon: "🔍", label: "dashboard.actions.labels", image: "cotton-crop.webp", tone: "from-shield-800/95 to-soil-500/70", text: "text-cotton-50" },
  { key: "yield", to: "/yield", icon: "📊", label: "dashboard.actions.yield", image: "cotton-open-boll.webp", tone: "from-turmeric-600/95 to-shield-800/70", text: "text-cotton-50" },
  { key: "sell", to: "/sell", icon: "🏪", label: "dashboard.actions.sell", image: "cotton-boll.webp", tone: "from-shield-950/90 to-turmeric-600/60", text: "text-cotton-50" },
  { key: "help", to: "/help", icon: "🆘", label: "dashboard.actions.help", tone: "from-alert-500/90 to-soil-700/90", text: "text-cotton-50" },
  { key: "claim", to: "/claim", icon: "📸", label: "dashboard.actions.claim", image: "cotton-open-boll.webp", tone: "from-alert-500/95 to-alert-500/60", text: "text-cotton-50", wide: true },
  { key: "history", to: "/history", icon: "🕘", label: "history.title", tone: "from-shield-100 to-cotton-100", text: "text-shield-950", wide: true, compact: true },
];

const LEVEL_ORDER = { high: 0, medium: 1, low: 2 };

function localIsoDate(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function greetingKey() {
  const h = new Date().getHours();
  if (h < 12) return "dashboard.greeting.morning";
  if (h < 17) return "dashboard.greeting.afternoon";
  return "dashboard.greeting.evening";
}

// Same WMO-code grouping as the Weather page.
function weatherIcon(code) {
  if (code === 0) return "☀️";
  if (code <= 2) return "⛅";
  if (code === 3) return "☁️";
  if (code >= 95) return "⛈";
  if (code >= 51) return "🌧";
  return "☁️";
}

export default function Dashboard() {
  const { userId, profile, setProfile } = useApp();
  const { t, date, rupees, stateName } = useI18n();
  const { openVoice } = useVoice();
  const [cropStatus, setCropStatus] = useState(null);
  const [alertHit, setAlertHit] = useState(null);
  const [weather, setWeather] = useState(null);
  const [bestPrice, setBestPrice] = useState(null);
  const [topPest, setTopPest] = useState(null);
  const [finance, setFinance] = useState(null);
  const [tasks, setTasks] = useState(null);
  const [unseen, setUnseen] = useState(0);

  useEffect(() => {
    if (!userId) return;

    api.getProfile(userId).then(setProfile).catch(() => {});
    api.getWeather(userId).then(setWeather).catch(() => {});
    api.getFinance(userId).then(setFinance).catch(() => {});
    api.getUpcomingTasks(userId, 1).then(setTasks).catch(() => {});
    api.notifications(userId).then((body) => setUnseen(body.unseen)).catch(() => {});

    api
      .getCropStatus(userId)
      .then((status) => {
        setCropStatus(status);
        if (status.features.pest_warning && status.stage) {
          api
            .getPestRisk(userId)
            .then((risk) => {
              const active = risk.pests.filter((p) => p.reasons[0]?.code !== "stage_not_susceptible");
              setTopPest(active.sort((a, b) => LEVEL_ORDER[a.level] - LEVEL_ORDER[b.level])[0] ?? null);
            })
            .catch(() => {});
        }
      })
      .catch(() => {});

    // Best price among triggered price alerts.
    api
      .getAlerts(userId)
      .then((alerts) => {
        const hits = alerts.flatMap((a) => a.matches);
        setAlertHit(hits.sort((x, y) => y.price - x.price)[0] ?? null);
      })
      .catch(() => {});
  }, [userId, setProfile]);

  // Best fresh mandi price in the farmer's state, for the Market tile.
  useEffect(() => {
    api
      .getMarketPrices(profile?.state || "Maharashtra")
      .then((data) => {
        const fresh = data.markets.filter((m) => m.days_stale <= 7);
        setBestPrice(fresh.sort((a, b) => b.modal_price - a.modal_price)[0] ?? null);
      })
      .catch(() => {});
  }, [profile?.state]);

  const firstName = profile?.name ? profile.name.split(" ")[0] : t("dashboard.farmer");
  const regionalAllowed = cropStatus ? cropStatus.features.disease_detection : true;
  const option = (value) => (value && OPTION_KEYS[value] ? t(OPTION_KEYS[value]) : value);
  const notSet = t("dashboard.snapshot.notSet");
  const today = weather?.spray?.[0];
  const sprayWindow = today?.windows?.[0];
  const place =
    [profile?.village, profile?.district].filter(Boolean).join(", ") || (profile?.state ? stateName(profile.state) : "");

  // A live line for each tile, falling back to a short description.
  function tileStatus(key) {
    if (key === "market" && bestPrice) return t("dash.bestPrice", { price: rupees(bestPrice.modal_price) });
    if (key === "weather" && today) {
      return sprayWindow ? t("dash.sprayOk", { start: sprayWindow.start, end: sprayWindow.end }) : t("dash.sprayNo");
    }
    if (key === "pests" && topPest) return `${t(`pest.${topPest.pest}`)}: ${t(`level.${topPest.level}`)}`;
    if (key === "calendar" && tasks) {
      const todayIso = localIsoDate();
      const overdue = tasks.filter((task) => task.task_date < todayIso).length;
      const dueToday = tasks.filter((task) => task.task_date === todayIso).length;
      if (overdue) return t("dash.calendarOverdue", { n: overdue });
      if (dueToday) return t("dash.calendarToday", { n: dueToday });
    }
    if (key === "diary" && finance?.entry_count > 0) {
      return `${finance.profit < 0 ? t("diary.loss") : t("diary.profit")} ${rupees(Math.abs(finance.profit))}`;
    }
    return t(`dash.sub.${key}`);
  }

  const hasStage = cropStatus?.stage && cropStatus.stage !== "not_sown";

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      {/* Hero */}
      <section className="relative isolate overflow-hidden rounded-b-[2rem] bg-shield-950 pb-6 text-cotton-50 shadow-soft">
        <img
          src="/images/hero-cotton-field.webp"
          alt=""
          aria-hidden="true"
          className="absolute inset-0 -z-20 h-full w-full animate-kenburns object-cover"
        />
        <div aria-hidden className="absolute inset-0 -z-10 bg-gradient-to-br from-shield-950/95 via-shield-900/85 to-shield-700/70" />
        <div aria-hidden className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-turmeric-400/15" />
        <div aria-hidden className="pointer-events-none absolute -bottom-20 -left-10 h-48 w-48 rounded-full bg-shield-600/40" />

        <header className="container-px relative flex items-center justify-between py-5">
          <div className="flex items-center gap-2.5">
            <ShieldMark className="h-8 w-8" tone="light" />
            <span className="font-display text-lg font-semibold">CottonKavach</span>
          </div>
          <div className="flex items-center gap-2">
            <Link
              to="/notifications"
              aria-label={t("notif.open")}
              className="relative flex h-10 w-10 items-center justify-center rounded-full bg-cotton-50/15 text-lg backdrop-blur"
            >
              🔔
              {unseen > 0 && (
                <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-alert-500 px-1 text-[11px] font-bold text-cotton-50">
                  {unseen > 9 ? "9+" : unseen}
                </span>
              )}
            </Link>
            <LanguageSelector light />
          </div>
        </header>

        <div className="container-px relative mx-auto max-w-3xl">
          <h1 className="font-display text-3xl font-semibold leading-tight">{t(greetingKey(), { name: firstName })}</h1>
          {place && <p className="mt-1 text-sm text-cotton-50/75">📍 {place}</p>}

          {/* Today at a glance */}
          <div className="stagger mt-5 grid grid-cols-3 gap-2">
            <Glance
              icon={weather ? weatherIcon(weather.current.weather_code) : "🌡"}
              value={weather ? `${Math.round(weather.current.temperature)}°` : "—"}
              label={t("dash.today")}
              to="/weather"
            />
            <Glance
              icon={today ? (sprayWindow ? "✅" : "⛔") : "🧴"}
              value={today ? (sprayWindow ? sprayWindow.start : "✕") : "—"}
              label={today && !sprayWindow ? t("dash.sprayNo") : t("weather.spray.good")}
              to="/weather"
            />
            <Glance
              icon="🌿"
              value={hasStage ? String(cropStatus.das) : "—"}
              label={hasStage ? t(`stage.${cropStatus.stage}.name`) : t("dashboard.snapshot.sowing")}
              to={hasStage ? "/dashboard" : "/profile"}
            />
          </div>
        </div>
      </section>

      <main className="container-px mx-auto max-w-3xl">
        {alertHit && (
          <Link
            to="/market"
            className="mt-5 flex items-center gap-3 rounded-xl2 border-2 border-shield-600/40 bg-shield-100 p-4 hover:border-shield-700"
          >
            <span className="text-2xl">🔔</span>
            <span className="flex-1 text-sm font-bold text-shield-950">
              {t("alerts.dashboard", { market: alertHit.market, price: rupees(alertHit.price) })}
            </span>
            <span className="shrink-0 text-sm font-semibold text-shield-700">{t("alerts.view")} →</span>
          </Link>
        )}

        {/* Voice */}
        <button
          type="button"
          onClick={openVoice}
          className="mt-5 flex w-full items-center gap-4 rounded-xl2 bg-gradient-to-r from-turmeric-500 to-turmeric-400 p-4 text-left text-shield-950 shadow-soft transition active:scale-[0.99]"
        >
          <span className="relative flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-shield-950 text-2xl">
            <span className="absolute inset-0 animate-pulseSoft rounded-full bg-shield-950/40" />
            <span className="relative">🎤</span>
          </span>
          <span className="min-w-0">
            <span className="block font-display text-lg font-semibold">{t("dash.voiceTitle")}</span>
            <span className="block text-sm text-shield-950/80">{t("dash.voiceBody", { example: t("voice.example1") })}</span>
          </span>
        </button>

        {/* Kapas Sahayak */}
        <Link
          to="/assistant"
          className="mt-3 flex items-center gap-4 rounded-xl2 bg-shield-900 p-4 text-cotton-50 shadow-soft transition active:scale-[0.99]"
        >
          <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-cotton-50/15 text-2xl">🌱</span>
          <span className="min-w-0 flex-1">
            <span className="block font-display text-lg font-semibold">{t("sahayak.dashTitle")}</span>
            <span className="block text-sm text-cotton-50/80">{t("sahayak.dashBody")}</span>
          </span>
          <span className="shrink-0 text-xl">→</span>
        </Link>

        {/* Weekly bulletin */}
        <Link
          to="/bulletin"
          className="mt-3 flex items-center gap-4 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card transition active:scale-[0.99]"
        >
          <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-turmeric-500/20 text-2xl">📻</span>
          <span className="min-w-0 flex-1">
            <span className="block font-display text-lg font-semibold text-shield-950">{t("bulletin.title")}</span>
            <span className="block text-sm text-shield-800/80">{t("bulletin.dashBody")}</span>
          </span>
          <span className="shrink-0 text-xl text-shield-800">▶</span>
        </Link>

        {/* Feature tiles */}
        <h2 className="mt-8 font-display text-xl font-semibold text-shield-950">{t("dash.features")}</h2>
        <div className="stagger mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {TILES.map((tile) => {
            const locked = tile.regional && !regionalAllowed;
            return (
              <Link
                key={tile.key}
                to={tile.to}
                className={`group relative isolate flex overflow-hidden rounded-xl2 p-4 shadow-card transition hover:-translate-y-0.5 hover:shadow-soft active:scale-[0.98] ${
                  tile.compact ? "items-center gap-4" : "min-h-[9rem] flex-col justify-between"
                } ${tile.text} ${tile.wide ? "col-span-2" : ""} ${locked ? "opacity-60 saturate-50" : ""}`}
              >
                {tile.image && (
                  <img
                    src={`/images/${tile.image}`}
                    alt=""
                    loading="lazy"
                    className="absolute inset-0 -z-20 h-full w-full object-cover transition duration-700 group-hover:scale-110"
                  />
                )}
                <span aria-hidden className={`absolute inset-0 -z-10 bg-gradient-to-br ${tile.tone}`} />
                <span className={`relative drop-shadow ${tile.wide && !tile.compact ? "text-5xl" : "text-4xl"}`}>{tile.icon}</span>
                <span className={`relative block ${tile.compact ? "" : "mt-3"}`}>
                  <span className={`block font-display font-semibold leading-tight drop-shadow-sm ${tile.wide && !tile.compact ? "text-2xl" : "text-lg"}`}>
                    {t(tile.label)}
                  </span>
                  <span className="mt-0.5 block text-xs font-bold opacity-95">
                    {locked ? `🗺 ${t("dash.maharashtraOnly")}` : tileStatus(tile.key)}
                  </span>
                </span>
              </Link>
            );
          })}
        </div>

        {/* Growth stage */}
        {cropStatus && <CropStageCard status={cropStatus} />}

        {/* Farm snapshot */}
        <section className="mt-8">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold uppercase tracking-wide text-shield-700">{t("dashboard.snapshot.title")}</h3>
            <Link to="/profile" className="text-sm font-semibold text-shield-700 underline-offset-2 hover:underline">
              ✏️ {t("common.editProfile")}
            </Link>
          </div>
          <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <SnapshotCard
              label={t("dashboard.snapshot.size")}
              value={profile?.farm_size_acres ? t("dashboard.snapshot.acres", { n: profile.farm_size_acres }) : notSet}
              icon="📐"
            />
            <SnapshotCard label={t("dashboard.snapshot.variety")} value={option(profile?.cotton_variety) || notSet} icon="🌿" />
            <SnapshotCard
              label={t("dashboard.snapshot.sowing")}
              value={profile?.sowing_date ? date(profile.sowing_date, { day: "numeric", month: "short", year: "numeric" }) : notSet}
              icon="📅"
            />
            <SnapshotCard label={t("dashboard.snapshot.location")} value={place || notSet} icon="📍" />
          </div>
        </section>
      </main>

      <BottomNav />
    </div>
  );
}

function Glance({ icon, value, label, to }) {
  return (
    <Link to={to} className="rounded-xl2 bg-cotton-50/10 px-3 py-3 backdrop-blur transition hover:bg-cotton-50/15">
      <span className="flex items-center gap-1.5">
        <span className="text-xl">{icon}</span>
        <span className="text-lg font-bold tabular-nums">{value}</span>
      </span>
      <span className="mt-0.5 block truncate text-[11px] font-semibold text-cotton-50/75">{label}</span>
    </Link>
  );
}

function SnapshotCard({ label, value, icon }) {
  return (
    <div className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
      <div className="flex items-center gap-2 text-xs font-semibold text-shield-700/70">
        <span>{icon}</span> {label}
      </div>
      <p className="mt-1.5 truncate text-sm font-bold text-shield-950">{value}</p>
    </div>
  );
}
