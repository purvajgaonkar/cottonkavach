import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

// Common Bt cotton spacings in central India (row × plant, cm).
const SPACINGS = [
  [90, 60],
  [90, 45],
  [120, 45],
  [120, 60],
  [150, 30],
  [90, 15],
];

const inputClass =
  "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

function Field({ label, hint, children }) {
  return (
    <label className="block">
      <span className="text-sm font-semibold text-shield-900">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-xs leading-relaxed text-shield-800/70">{hint}</span>}
    </label>
  );
}

function Result({ estimate, prices }) {
  const { t, number, rupees } = useI18n();
  const [low, high] = estimate.quintals_per_acre;
  const total = estimate.quintals_total;
  const price = prices?.best?.modal_price ?? prices?.msp?.price;
  const priceLabel = prices?.best ? t("yield.atBest") : t("yield.atMsp");

  return (
    <section className="mt-6 rounded-xl2 bg-shield-900 p-5 text-cotton-50 shadow-soft">
      <h2 className="text-sm font-bold uppercase tracking-wide text-cotton-50/70">📊 {t("yield.resultTitle")}</h2>
      <p className="mt-2 font-display text-3xl font-semibold">{t("yield.perAcre", { low, high })}</p>
      {total && (
        <p className="mt-1 text-lg font-semibold text-turmeric-400">
          {t("yield.total", { low: total[0], high: total[1], acres: number(estimate.acres) })}
        </p>
      )}
      {total && price && (
        <p className="mt-1 text-sm text-cotton-50/85">
          💰 {t("yield.worth", { low: rupees(total[0] * price), high: rupees(total[1] * price), price: rupees(price) })} ({priceLabel})
        </p>
      )}
      <p className="mt-3 text-xs text-cotton-50/70">
        {t("yield.plants", { plants: number(estimate.plants_per_acre), bolls: number(estimate.bolls_per_acre) })} ·{" "}
        {estimate.boll_weight_measured ? t("yield.measured") : t("yield.typical")}
      </p>
      <p className="mt-3 rounded-lg bg-cotton-50/10 px-3 py-2 text-xs leading-relaxed text-cotton-50/85">ℹ️ {t("yield.note")}</p>
      <Link to="/sell" className="mt-4 inline-block rounded-full bg-turmeric-500 px-4 py-2 text-sm font-bold text-shield-950">
        🏪 {t("yield.sellHelp")} →
      </Link>
    </section>
  );
}

export default function Yield() {
  const { userId } = useApp();
  const { t, date } = useI18n();
  const [data, setData] = useState(null);
  const [prices, setPrices] = useState(null);
  const [spacing, setSpacing] = useState("90x60");
  const [rowSpacing, setRowSpacing] = useState("90");
  const [plantSpacing, setPlantSpacing] = useState("60");
  const [gap, setGap] = useState("5");
  const [bolls, setBolls] = useState("");
  const [bollWeight, setBollWeight] = useState("");
  const [acres, setAcres] = useState("");
  const [status, setStatus] = useState("idle");
  const [latest, setLatest] = useState(null);

  function load() {
    api
      .yieldEstimates(userId)
      .then((body) => {
        setData(body);
        setLatest((current) => current ?? body.estimates[0] ?? null);
        setAcres((current) => current || (body.acres ? String(body.acres) : ""));
      })
      .catch(() => setData({ estimates: [] }));
  }

  useEffect(() => {
    load();
    api.sellingOverview(userId).then(setPrices).catch(() => {});
  }, [userId]);

  function chooseSpacing(value) {
    setSpacing(value);
    if (value !== "other") {
      const [row, plant] = value.split("x");
      setRowSpacing(row);
      setPlantSpacing(plant);
    }
  }

  async function submit(e) {
    e.preventDefault();
    setStatus("saving");
    try {
      const saved = await api.addYieldEstimate(userId, {
        row_spacing_cm: Number(rowSpacing),
        plant_spacing_cm: Number(plantSpacing),
        gap_percent: Number(gap || 0),
        bolls_per_plant: Number(bolls),
        boll_weight_g: bollWeight ? Number(bollWeight) : null,
        acres: acres ? Number(acres) : null,
      });
      setLatest(saved);
      setStatus("idle");
      load();
    } catch {
      setStatus("error");
    }
  }

  async function remove(id) {
    await api.deleteYieldEstimate(userId, id).catch(() => {});
    if (latest?.id === id) setLatest(null);
    load();
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="cotton-open-boll.webp" icon="📊" title={t("yield.title")} subtitle={t("yield.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        {data && !data.good_time_to_count && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            🌼 {t("yield.notYet")}
          </p>
        )}

        {latest && <Result estimate={latest} prices={prices} />}

        <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
          <h2 className="font-display text-xl font-semibold text-shield-950">🔢 {t("yield.howTitle")}</h2>
          <ol className="mt-3 space-y-2 text-sm leading-relaxed text-shield-900">
            {["yield.how1", "yield.how2", "yield.how3"].map((key, i) => (
              <li key={key} className="flex gap-3">
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xs font-bold text-shield-800">
                  {i + 1}
                </span>
                {t(key)}
              </li>
            ))}
          </ol>
        </section>

        <form onSubmit={submit} className="mt-6 space-y-4 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
          <div>
            <p className="text-sm font-semibold text-shield-900">{t("yield.spacing")}</p>
            <div className="mt-2 grid grid-cols-3 gap-2 sm:grid-cols-7">
              {[...SPACINGS.map(([r, p]) => `${r}x${p}`), "other"].map((value) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => chooseSpacing(value)}
                  aria-pressed={spacing === value}
                  className={`rounded-xl border-2 px-2 py-2.5 text-sm font-semibold transition ${
                    spacing === value ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 text-shield-800 hover:border-shield-700"
                  }`}
                >
                  {value === "other" ? t("yield.spacingOther") : value.replace("x", " × ")}
                </button>
              ))}
            </div>
          </div>

          {spacing === "other" && (
            <div className="grid grid-cols-2 gap-3">
              <Field label={t("yield.rowSpacing")}>
                <input type="number" inputMode="numeric" min="30" max="300" required value={rowSpacing} onChange={(e) => setRowSpacing(e.target.value)} className={`mt-1.5 ${inputClass}`} />
              </Field>
              <Field label={t("yield.plantSpacing")}>
                <input type="number" inputMode="numeric" min="10" max="200" required value={plantSpacing} onChange={(e) => setPlantSpacing(e.target.value)} className={`mt-1.5 ${inputClass}`} />
              </Field>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <Field label={t("yield.bolls")}>
              <input type="number" inputMode="decimal" min="0.1" max="300" step="0.1" required value={bolls} onChange={(e) => setBolls(e.target.value)} className={`mt-1.5 ${inputClass}`} />
            </Field>
            <Field label={t("yield.acres")}>
              <input type="number" inputMode="decimal" min="0.1" max="1000" step="0.1" value={acres} onChange={(e) => setAcres(e.target.value)} className={`mt-1.5 ${inputClass}`} />
            </Field>
          </div>

          <Field label={t("yield.gap")} hint={t("yield.gapHint")}>
            <input type="number" inputMode="numeric" min="0" max="80" value={gap} onChange={(e) => setGap(e.target.value)} className={`mt-1.5 ${inputClass}`} />
          </Field>

          <Field label={t("yield.bollWeight")} hint={t("yield.bollWeightHint")}>
            <input type="number" inputMode="decimal" min="1" max="10" step="0.1" value={bollWeight} onChange={(e) => setBollWeight(e.target.value)} className={`mt-1.5 ${inputClass}`} />
          </Field>

          {status === "error" && <p className="text-sm font-semibold text-alert-500">{t("yield.error")}</p>}

          <Button type="submit" className="w-full" disabled={status === "saving" || !bolls}>
            {status === "saving" ? t("yield.saving") : t("yield.calculate")}
          </Button>
        </form>

        {data?.estimates.length > 0 && (
          <section className="mt-8">
            <h2 className="font-display text-xl font-semibold text-shield-950">🕘 {t("yield.history")}</h2>
            <ul className="mt-3 space-y-2">
              {data.estimates.map((e) => (
                <li key={e.id} className="flex items-center justify-between gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 px-4 py-3 shadow-card">
                  <button type="button" onClick={() => setLatest(e)} className="min-w-0 text-left">
                    <span className="block text-sm font-bold text-shield-950">
                      {t("yield.perAcre", { low: e.quintals_per_acre[0], high: e.quintals_per_acre[1] })}
                    </span>
                    <span className="block text-xs text-shield-700/70">
                      {date(e.created_at.slice(0, 10))} · {e.inputs.bolls_per_plant} 🌰 · {e.inputs.row_spacing_cm} × {e.inputs.plant_spacing_cm}
                      {e.crop_stage ? ` · ${t(`stage.${e.crop_stage}.name`)}` : ""}
                    </span>
                  </button>
                  <button type="button" onClick={() => remove(e.id)} className="shrink-0 text-xs font-semibold text-alert-500">
                    {t("yield.delete")}
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
