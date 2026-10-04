import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

// WMO weather codes (as used by Open-Meteo) → icon + label key.
function describeCode(code) {
  if (code === 0) return { icon: "☀️", key: "clear" };
  if (code <= 2) return { icon: "⛅", key: "partly" };
  if (code === 3) return { icon: "☁️", key: "cloudy" };
  if (code === 45 || code === 48) return { icon: "🌫", key: "fog" };
  if (code >= 51 && code <= 57) return { icon: "🌦", key: "drizzle" };
  if (code >= 61 && code <= 67) return { icon: "🌧", key: "rain" };
  if (code >= 80 && code <= 82) return { icon: "🌦", key: "showers" };
  if (code >= 95) return { icon: "⛈", key: "thunder" };
  return { icon: "☁️", key: "cloudy" };
}

const ALERT_ICON = {
  heavy_rain: "🌧",
  heat: "🔥",
  strong_wind: "💨",
  pick_before_rain: "☁️",
};

const SAFETY_KEYS = ["gear", "wind", "eat", "mix", "wash", "symptoms"];

// YYYY-MM-DD in the phone's own time zone (toISOString would give UTC,
// which is still "yesterday" in India until 05:30).
function localIsoDate(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

export default function Weather() {
  const { userId } = useApp();
  const { t, date } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api
      .getWeather(userId)
      .then((data) => setState({ status: "ready", data }))
      .catch((err) => setState({ status: "error", error: err.message }));
  }, [userId]);

  const today = localIsoDate(new Date());
  const tomorrow = localIsoDate(new Date(Date.now() + 86400000));
  const dayName = (iso) =>
    iso === today
      ? t("weather.today")
      : iso === tomorrow
        ? t("weather.tomorrow")
        : date(iso, { weekday: "short", day: "numeric", month: "short" });

  const data = state.data;

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">

      <PageHero image="field-irrigation.webp" icon="🌦" title={t("weather.title")} subtitle={t("weather.spray.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">

        {state.status === "loading" && (
          <div className="mt-6 space-y-3">
            <div className="h-44 animate-pulseSoft rounded-xl2 bg-shield-100" />
            <div className="h-40 animate-pulseSoft rounded-xl2 bg-shield-100/60" />
          </div>
        )}

        {state.status === "error" && (
          <div className="mt-6 flex items-start gap-3 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-5">
            <span className="text-2xl">⚠️</span>
            <div>
              <p className="font-bold text-shield-950">{t("weather.loadError")}</p>
              <p className="mt-1 text-sm text-shield-800/75">{state.error}</p>
              <Link to="/profile" className="mt-3 inline-block rounded-full bg-shield-900 px-4 py-2 text-sm font-semibold text-cotton-50">
                {t("common.editProfile")}
              </Link>
            </div>
          </div>
        )}

        {data && (
          <>
            {/* Now */}
            <section className="mt-6 rounded-xl2 bg-sky-600 p-6 text-cotton-50 shadow-soft animate-riseIn">
              <p className="text-sm font-semibold text-cotton-50/80">
                📍 {data.location.name}
                {data.location.state ? `, ${data.location.state}` : ""} · {t("weather.now")}
              </p>
              <div className="mt-3 flex items-center justify-between gap-4">
                <div>
                  <p className="font-body text-5xl font-semibold tracking-tight">
                    {Math.round(data.current.temperature)}°C
                  </p>
                  <p className="mt-1 text-base font-semibold">
                    {t(`weather.code.${describeCode(data.current.weather_code).key}`)}
                  </p>
                </div>
                <span className="text-6xl" aria-hidden="true">
                  {describeCode(data.current.weather_code).icon}
                </span>
              </div>
              <div className="mt-4 flex flex-wrap gap-2 text-sm font-semibold">
                <span className="rounded-full bg-cotton-50/15 px-3 py-1">
                  💧 {t("weather.humidity", { n: Math.round(data.current.humidity) })}
                </span>
                <span className="rounded-full bg-cotton-50/15 px-3 py-1">
                  💨 {t("weather.wind", { n: Math.round(data.current.wind_speed) })}
                </span>
              </div>
            </section>

            {/* Alerts */}
            <section className="mt-4 space-y-2">
              {data.alerts.length === 0 ? (
                <p className="flex items-center gap-2 rounded-xl2 bg-shield-100 px-4 py-3 text-sm font-semibold text-shield-800">
                  ✅ {t("weather.alerts.none")}
                </p>
              ) : (
                data.alerts.map((alert) => (
                  <div
                    key={`${alert.type}-${alert.date}`}
                    className="flex items-start gap-3 rounded-xl2 border-2 border-alert-500/30 bg-alert-500/10 p-4"
                  >
                    <span className="text-2xl">{ALERT_ICON[alert.type]}</span>
                    <p className="text-sm font-semibold leading-relaxed text-shield-950">
                      {t(`alert.${alert.type}`, { day: dayName(alert.date), value: Math.round(alert.value) })}
                    </p>
                  </div>
                ))
              )}
            </section>

            {/* Spray windows */}
            <section className="mt-8">
              <h2 className="font-display text-xl font-semibold text-shield-950">🧴 {t("weather.spray.title")}</h2>
              <p className="mt-0.5 text-sm text-shield-800/70">{t("weather.spray.subtitle")}</p>

              <div className="mt-4 grid gap-3 sm:grid-cols-3">
                {data.spray.map((day) => {
                  const good = day.windows.length > 0;
                  return (
                    <div
                      key={day.date}
                      className={`rounded-xl2 border-2 p-4 ${
                        good ? "border-shield-600/30 bg-shield-100/60" : "border-alert-500/25 bg-alert-500/5"
                      }`}
                    >
                      <p className="text-sm font-bold text-shield-950">{dayName(day.date)}</p>
                      <p className={`mt-1 text-base font-bold ${good ? "text-shield-700" : "text-alert-500"}`}>
                        {good ? `✅ ${t("weather.spray.good")}` : `⛔ ${t("weather.spray.none")}`}
                      </p>
                      {good ? (
                        <ul className="mt-2 space-y-1">
                          {day.windows.map((w) => (
                            <li key={w.start} className="text-lg font-bold tabular-nums text-shield-950">
                              🕒 {w.start} – {w.end}
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <p className="mt-2 text-sm leading-snug text-shield-800/80">
                          {day.main_blocker
                            ? t(`weather.spray.blocker.${day.main_blocker}`)
                            : t("weather.spray.noneLeftToday")}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
              <p className="mt-2 text-xs text-shield-700/70">{t("weather.spray.rules")}</p>
            </section>

            {/* Spray safety */}
            <section className="mt-6 rounded-xl2 border-2 border-turmeric-500/40 bg-turmeric-500/10 p-5">
              <h2 className="font-display text-lg font-semibold text-shield-950">🦺 {t("weather.safety.title")}</h2>
              <p className="mt-1 text-sm font-semibold text-shield-800">{t("weather.safety.intro")}</p>
              <ul className="mt-3 space-y-2">
                {SAFETY_KEYS.map((key) => (
                  <li key={key} className="flex items-start gap-2.5 text-sm leading-relaxed text-shield-800/90">
                    <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-turmeric-600" />
                    {t(`weather.safety.${key}`)}
                  </li>
                ))}
              </ul>
            </section>

            {/* 7-day forecast */}
            <section className="mt-8">
              <h2 className="font-display text-xl font-semibold text-shield-950">{t("weather.week")}</h2>
              <ul className="mt-3 divide-y divide-shield-100 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card">
                {data.daily.map((day) => {
                  const d = describeCode(day.weather_code);
                  return (
                    <li key={day.date} className="flex items-center gap-3 px-4 py-3">
                      <span className="w-24 shrink-0 text-sm font-bold text-shield-950">{dayName(day.date)}</span>
                      <span className="text-2xl" title={t(`weather.code.${d.key}`)}>{d.icon}</span>
                      <span className="flex-1 text-xs text-sky-600">
                        💧 {t("weather.rainChance", { n: day.rain_probability ?? 0 })}
                        {day.rain_mm > 0 && ` · ${t("weather.mm", { n: Math.round(day.rain_mm * 10) / 10 })}`}
                      </span>
                      <span className="text-sm font-bold tabular-nums text-shield-950">
                        {Math.round(day.temp_max)}°
                        <span className="ml-1 font-semibold text-shield-700/60">{Math.round(day.temp_min)}°</span>
                      </span>
                    </li>
                  );
                })}
              </ul>
              <p className="mt-2 text-xs text-shield-700/60">{t("weather.source")}</p>
            </section>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
