import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { HELPLINES } from "../data/helplines";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const CCI = HELPLINES.find((h) => h.id === "cci");
const WDRA_URL = "https://wdra.gov.in";
// A price range from fewer days of trading says little.
const MIN_RANGE_POINTS = 5;

const inputClass =
  "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-2.5 text-base font-medium outline-none focus:border-shield-700";

function NumberField({ label, hint, value, onChange, min = 0, max, step = 1 }) {
  return (
    <label className="block">
      <span className="text-sm font-semibold text-shield-900">{label}</span>
      <input
        type="number"
        inputMode="decimal"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className={`mt-1.5 ${inputClass}`}
      />
      {hint && <span className="mt-1 block text-xs leading-relaxed text-shield-800/70">{hint}</span>}
    </label>
  );
}

function Card({ icon, title, children }) {
  return (
    <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
      <h2 className="font-display text-xl font-semibold text-shield-950">
        {icon} {title}
      </h2>
      {children}
    </section>
  );
}

function StoreOrSell({ price, quantity }) {
  const { t, rupees } = useI18n();
  const [months, setMonths] = useState("2");
  const [rent, setRent] = useState("");
  const [handling, setHandling] = useState("");
  const [interest, setInterest] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!price || !(Number(months) >= 1)) return;
    const timer = setTimeout(() => {
      api
        .storageCheck({
          price_now: price,
          months: Number(months),
          rent_per_quintal_month: Number(rent || 0),
          handling_per_quintal: Number(handling || 0),
          interest_percent_year: Number(interest || 0),
          quintals: quantity > 0 ? quantity : null,
        })
        .then(setResult)
        .catch(() => setResult(null));
    }, 300);
    return () => clearTimeout(timer);
  }, [price, months, rent, handling, interest, quantity]);

  return (
    <Card icon="⚖️" title={t("sell.storeTitle")}>
      <p className="mt-2 text-sm leading-relaxed text-shield-800/80">{t("sell.storeIntro")}</p>

      <div className="mt-4 flex gap-2">
        {["1", "2", "3", "4", "6"].map((m) => (
          <button
            key={m}
            type="button"
            onClick={() => setMonths(m)}
            aria-pressed={months === m}
            className={`flex-1 rounded-xl border-2 py-2 text-sm font-bold ${
              months === m ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 text-shield-800"
            }`}
          >
            {m}
          </button>
        ))}
      </div>
      <p className="mt-1 text-xs font-semibold text-shield-700/70">{t("sell.months")}</p>

      <div className="mt-4 space-y-3">
        <NumberField label={t("sell.rent")} hint={t("sell.rentHint")} value={rent} onChange={setRent} max={1000} />
        <NumberField label={t("sell.handling")} value={handling} onChange={setHandling} max={5000} />
        <NumberField label={t("sell.interest")} hint={t("sell.interestHint")} value={interest} onChange={setInterest} max={40} step={0.5} />
      </div>

      {result?.cost_per_quintal.total > 0 && (
        <div className="mt-5 rounded-xl2 bg-shield-900 p-4 text-cotton-50">
          <p className="font-display text-xl font-semibold">{t("sell.costPerQuintal", { cost: rupees(result.cost_per_quintal.total) })}</p>
          {result.cost_total != null && <p className="text-sm text-cotton-50/80">{t("sell.costTotal", { cost: rupees(result.cost_total) })}</p>}
          <p className="mt-1 text-xs text-cotton-50/70">
            {t("sell.costParts", {
              rent: rupees(result.cost_per_quintal.rent),
              handling: rupees(result.cost_per_quintal.handling),
              interest: rupees(result.cost_per_quintal.interest),
            })}
          </p>
          <p className="mt-3 rounded-lg bg-turmeric-500 px-3 py-2 text-sm font-bold text-shield-950">
            👉 {t("sell.breakEven", { price: rupees(result.break_even_price), percent: result.rise_needed_percent })}
          </p>
        </div>
      )}
      <p className="mt-3 text-xs leading-relaxed text-shield-800/70">⚠️ {t("sell.storeRisk")}</p>
    </Card>
  );
}

export default function Sell() {
  const { userId } = useApp();
  const { t, rupees, number } = useI18n();
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);
  const [quantity, setQuantity] = useState("");

  useEffect(() => {
    api
      .sellingOverview(userId)
      .then((body) => {
        setData(body);
        const total = body.estimate?.quintals_total;
        if (total) setQuantity(String(Math.round((total[0] + total[1]) / 2)));
      })
      .catch(() => setError(true));
  }, [userId]);

  const qty = Number(quantity) || 0;
  const best = data?.best;
  const mspPrice = data?.msp?.price;
  const cci = data?.cci ?? { full_msp_max_moisture: 8, max_moisture: 12 };

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="cotton-boll.webp" icon="🏪" title={t("sell.title")} subtitle={t("sell.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        {error && <p className="mt-6 rounded-xl2 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">⚠️ {t("sell.loadError")}</p>}
        {!data && !error && <div className="mt-6 h-48 animate-pulseSoft rounded-xl2 bg-shield-100" />}

        {data && (
          <>
            {/* How much cotton */}
            <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
              <NumberField label={t("sell.quantity")} value={quantity} onChange={setQuantity} max={100000} step={0.5} />
              <p className="mt-2 text-xs text-shield-800/70">
                {data.estimate?.quintals_total ? (
                  t("sell.fromEstimate", { low: data.estimate.quintals_total[0], high: data.estimate.quintals_total[1] })
                ) : (
                  <>
                    {t("sell.noEstimate")}{" "}
                    <Link to="/yield" className="font-bold text-shield-800 underline underline-offset-2">
                      📊 {t("sell.makeEstimate")}
                    </Link>
                  </>
                )}
              </p>
            </section>

            {/* Selling today */}
            <Card icon="💰" title={t("sell.todayTitle")}>
              {best ? (
                <div className="mt-3 grid grid-cols-2 gap-3">
                  <div className="rounded-xl2 bg-shield-900 p-4 text-cotton-50">
                    <p className="text-xs text-cotton-50/70">{t("sell.bestMandi", { market: best.market })}</p>
                    <p className="mt-1 text-xl font-bold">{rupees(best.modal_price)}</p>
                    {qty > 0 && <p className="text-sm text-turmeric-400">{rupees(best.modal_price * qty)}</p>}
                  </div>
                  <div className="rounded-xl2 bg-shield-100 p-4 text-shield-950">
                    <p className="text-xs text-shield-700/70">{t("sell.atMsp")}</p>
                    <p className="mt-1 text-xl font-bold">{rupees(mspPrice)}</p>
                    {qty > 0 && mspPrice && <p className="text-sm text-shield-800">{rupees(mspPrice * qty)}</p>}
                  </div>
                </div>
              ) : (
                <p className="mt-3 text-sm text-shield-800">{t("sell.noPrices")}</p>
              )}

              {data.markets.length > 1 && (
                <ul className="mt-4 divide-y divide-shield-100 text-sm">
                  {data.markets.map((m) => (
                    <li key={m.market} className="flex items-center justify-between gap-3 py-2">
                      <span className="min-w-0 truncate text-shield-900">
                        {m.market}
                        {m.in_my_district && (
                          <span className="ml-2 rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold text-turmeric-600">{t("sell.nearYou")}</span>
                        )}
                      </span>
                      <span className="shrink-0 font-bold text-shield-950">{rupees(m.modal_price)}</span>
                    </li>
                  ))}
                </ul>
              )}

              {data.price_range?.points >= MIN_RANGE_POINTS && (
                <p className="mt-3 text-xs leading-relaxed text-shield-800/80">
                  📉 {t("sell.range", {
                    market: best.market,
                    days: data.price_range.days,
                    low: rupees(data.price_range.low),
                    high: rupees(data.price_range.high),
                  })}
                </p>
              )}
              <Link to="/market" className="mt-3 inline-block text-sm font-bold text-shield-800 underline underline-offset-2">
                📈 {t("sell.allPrices")} →
              </Link>
            </Card>

            <StoreOrSell price={best?.modal_price ?? mspPrice} quantity={qty} />

            {/* CCI at MSP */}
            <Card icon="🏛" title={t("sell.cciTitle")}>
              <p className="mt-2 text-sm leading-relaxed text-shield-800/80">{t("sell.cciWhen")}</p>
              <h3 className="mt-4 text-sm font-bold text-shield-900">💧 {t("sell.moistureTitle")}</h3>
              <ul className="mt-2 space-y-1.5 text-sm">
                <li className="rounded-lg bg-shield-100 px-3 py-2 font-semibold text-shield-900">✅ {t("sell.moistureFull", { full: number(cci.full_msp_max_moisture) })}</li>
                <li className="rounded-lg bg-turmeric-500/15 px-3 py-2 font-semibold text-shield-900">
                  ⚠️ {t("sell.moistureCut", { full: number(cci.full_msp_max_moisture), max: number(cci.max_moisture) })}
                </li>
                <li className="rounded-lg bg-alert-500/10 px-3 py-2 font-semibold text-alert-500">⛔ {t("sell.moistureReject", { max: number(cci.max_moisture) })}</li>
              </ul>
              <ol className="mt-4 space-y-2 text-sm leading-relaxed text-shield-900">
                {["sell.cciStep1", "sell.cciStep2", "sell.cciStep3"].map((key, i) => (
                  <li key={key} className="flex gap-3">
                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xs font-bold text-shield-800">{i + 1}</span>
                    {t(key)}
                  </li>
                ))}
              </ol>
              <div className="mt-4 flex flex-wrap gap-2">
                <a href={CCI.app} target="_blank" rel="noreferrer" className="rounded-full bg-shield-900 px-4 py-2 text-sm font-bold text-cotton-50">
                  📱 {t("sell.cciApp")}
                </a>
                <a href={CCI.web} target="_blank" rel="noreferrer" className="rounded-full bg-shield-100 px-4 py-2 text-sm font-bold text-shield-900">
                  🌐 {t("sell.cciSite")}
                </a>
              </div>
              <p className="mt-3 text-xs text-shield-800/70">{t("sell.cciCheck")}</p>
            </Card>

            {/* Warehouses and loans */}
            <Card icon="🏬" title={t("sell.storageTitle")}>
              <ul className="mt-3 space-y-2 text-sm leading-relaxed text-shield-900">
                <li>📦 {t("sell.storage1")}</li>
                <li>🏦 {t("sell.storage2")}</li>
                {data.state === "Maharashtra" && <li>🏛 {t("sell.storage3")}</li>}
              </ul>
              <a href={WDRA_URL} target="_blank" rel="noreferrer" className="mt-4 inline-block rounded-full bg-shield-100 px-4 py-2 text-sm font-bold text-shield-900">
                🔎 {t("sell.wdra")}
              </a>
              <p className="mt-3 text-xs text-shield-800/70">{t("sell.storageCheck")}</p>
            </Card>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
