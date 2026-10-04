import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const PEST_ICON = { pink_bollworm: "🐛", whitefly: "🪰", jassid: "🦗" };

// Status styling: colour always paired with an icon and a label.
const LEVEL_STYLE = {
  high: { icon: "⛔", card: "border-alert-500/40 bg-alert-500/5", badge: "bg-alert-500 text-cotton-50" },
  medium: { icon: "⚠️", card: "border-turmeric-500/40 bg-turmeric-500/5", badge: "bg-turmeric-500 text-shield-950" },
  low: { icon: "✅", card: "border-shield-100 bg-cotton-50", badge: "bg-shield-100 text-shield-800" },
};
const LEVEL_ORDER = { high: 0, medium: 1, low: 2 };

const OBS_KINDS = ["pbw_trap", "pbw_damage", "whitefly", "jassid"];

function localIsoDate(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

export default function Pests() {
  const { userId } = useApp();
  const { t, date } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  const reload = useCallback(() => {
    api
      .getPestRisk(userId)
      .then((data) => setState({ status: "ready", data }))
      .catch((err) =>
        setState({ status: "error", forbidden: err.message.includes("Maharashtra") })
      );
  }, [userId]);

  useEffect(reload, [reload]);

  const data = state.data;
  const active = data?.pests
    .filter((p) => p.reasons[0]?.code !== "stage_not_susceptible")
    .sort((a, b) => LEVEL_ORDER[a.level] - LEVEL_ORDER[b.level]);
  const inactive = data?.pests.filter((p) => p.reasons[0]?.code === "stage_not_susceptible");

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">

      <PageHero image="cotton-bloom.webp" icon="🐛" title={t("pests.title")} subtitle={t("pests.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">

        {state.status === "loading" && <div className="mt-6 h-64 animate-pulseSoft rounded-xl2 bg-shield-100" />}

        {state.status === "error" && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-5 text-sm font-semibold text-shield-900">
            🗺 {state.forbidden ? t("pests.unavailable") : t("pests.loadError")}
          </p>
        )}

        {data && !data.stage && (
          <div className="mt-6 rounded-xl2 border-2 border-dashed border-shield-100 bg-cotton-100 p-5">
            <p className="text-sm text-shield-800">🗓 {t("pests.noStage")}</p>
            <Link to="/profile" className="mt-3 inline-block rounded-full bg-shield-900 px-4 py-2 text-sm font-semibold text-cotton-50">
              {t("crop.addSowingButton")}
            </Link>
          </div>
        )}

        {data?.stage && (
          <>
            <p className="mt-4 inline-flex items-center gap-2 rounded-full bg-shield-100 px-3 py-1.5 text-sm font-semibold text-shield-800">
              🌿 {t(`stage.${data.stage}.name`)} · {t("crop.day", { n: data.das })}
            </p>

            {!data.weather_used && (
              <p className="mt-3 text-xs text-shield-700/70">☁️ {t("pests.weatherMissing")}</p>
            )}

            <div className="mt-4 space-y-3">
              {active.map((pest) => (
                <PestCard key={pest.pest} pest={pest} />
              ))}
            </div>

            {inactive.length > 0 && (
              <p className="mt-3 text-sm text-shield-700/70">
                ✅ {t("pests.notNow", { pests: inactive.map((p) => t(`pest.${p.pest}`)).join(", ") })}
              </p>
            )}

            <ObservationForm etl={data.etl} onSaved={reload} />

            {data.observations.length > 0 && (
              <section className="mt-8">
                <h2 className="font-display text-xl font-semibold text-shield-950">{t("pests.history")}</h2>
                <ul className="mt-3 divide-y divide-shield-100 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card">
                  {data.observations.map((obs) => (
                    <li key={obs.id} className="flex items-center justify-between gap-3 px-4 py-3 text-sm">
                      <span className="min-w-0">
                        <span className="block font-semibold text-shield-900">{t(`obs.${obs.kind}`)}</span>
                        <span className="text-xs text-shield-700/70">
                          {date(obs.observed_on, { day: "numeric", month: "short" })}
                        </span>
                      </span>
                      <span
                        className={`shrink-0 font-bold tabular-nums ${
                          obs.count >= data.etl[obs.kind] ? "text-alert-500" : "text-shield-950"
                        }`}
                      >
                        {obs.count} {t(`obsUnit.${obs.kind}`)}
                      </span>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            <p className="mt-6 rounded-xl2 bg-cotton-100 p-4 text-xs leading-relaxed text-shield-800/75">
              ℹ️ {t("pests.method")}
            </p>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}


function PestCard({ pest }) {
  const { t } = useI18n();
  const style = LEVEL_STYLE[pest.level];

  return (
    <section className={`rounded-xl2 border-2 p-5 ${style.card}`}>
      <div className="flex items-center justify-between gap-3">
        <h2 className="flex items-center gap-2 font-display text-xl font-semibold text-shield-950">
          <span className="text-2xl">{PEST_ICON[pest.pest]}</span>
          {t(`pest.${pest.pest}`)}
        </h2>
        <span className={`shrink-0 rounded-full px-3 py-1 text-sm font-bold ${style.badge}`}>
          {style.icon} {t(`level.${pest.level}`)}
        </span>
      </div>

      <h3 className="mt-4 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("pests.why")}</h3>
      <ul className="mt-1.5 space-y-1.5">
        {pest.reasons.map((reason, i) => (
          <li key={`${reason.code}-${i}`} className="flex items-start gap-2 text-sm leading-relaxed text-shield-800/90">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-shield-700" />
            {t(`reason.${reason.code}`, {
              value: reason.value,
              extra: reason.extra,
              etl: reason.etl,
              unit: reason.kind ? t(`obsUnit.${reason.kind}`) : "",
            })}
          </li>
        ))}
      </ul>

      <h3 className="mt-4 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("pests.whatToDo")}</h3>
      <p className="mt-1.5 text-sm font-semibold leading-relaxed text-shield-950">
        👉 {t(`action.${pest.pest}.${pest.level}`)}
      </p>
    </section>
  );
}


function ObservationForm({ etl, onSaved }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [kind, setKind] = useState("pbw_trap");
  const [count, setCount] = useState("");
  const [observedOn, setObservedOn] = useState(localIsoDate());
  const [status, setStatus] = useState("idle");

  async function save(e) {
    e.preventDefault();
    setStatus("saving");
    try {
      await api.addPestObservation(userId, { kind, count: Number(count), observed_on: observedOn });
      setCount("");
      setStatus("saved");
      onSaved();
    } catch {
      setStatus("error");
    }
  }

  const inputClass =
    "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

  return (
    <form onSubmit={save} className="mt-8 rounded-xl2 border border-shield-100 bg-cotton-100 p-5 shadow-card">
      <h2 className="font-display text-xl font-semibold text-shield-950">📝 {t("pests.record")}</h2>

      <p className="mt-3 text-sm font-semibold text-shield-900">{t("pests.what")}</p>
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        {OBS_KINDS.map((k) => (
          <button
            key={k}
            type="button"
            onClick={() => setKind(k)}
            aria-pressed={kind === k}
            className={`rounded-xl border-2 px-3 py-2.5 text-left text-sm font-semibold transition ${
              kind === k ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 bg-cotton-50 text-shield-800 hover:border-shield-700"
            }`}
          >
            {t(`obs.${k}`)}
          </button>
        ))}
      </div>

      <p className="mt-3 text-xs leading-relaxed text-shield-800/75">
        💡 {t(`obsHow.${kind}`)} · <strong>{t("pests.actionLevel", { etl: etl[kind], unit: t(`obsUnit.${kind}`) })}</strong>
      </p>

      <div className="mt-4 grid grid-cols-2 gap-3">
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("pests.count")}</span>
          <input
            type="number"
            inputMode="decimal"
            min="0"
            step="0.1"
            required
            value={count}
            onChange={(e) => setCount(e.target.value)}
            className={`mt-1.5 ${inputClass}`}
          />
        </label>
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("pests.date")}</span>
          <input type="date" required value={observedOn} onChange={(e) => setObservedOn(e.target.value)} className={`mt-1.5 ${inputClass}`} />
        </label>
      </div>

      {status === "saved" && <p className="mt-3 text-sm font-semibold text-shield-700">✅ {t("pests.saved")}</p>}
      {status === "error" && <p className="mt-3 text-sm font-semibold text-alert-500">{t("pests.saveError")}</p>}

      <Button type="submit" className="mt-4 w-full" disabled={status === "saving" || count === ""}>
        {status === "saving" ? t("pests.saving") : t("pests.save")}
      </Button>
    </form>
  );
}
