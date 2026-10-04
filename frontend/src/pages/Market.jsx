import { useEffect, useState } from "react";
import BottomNav from "../components/BottomNav";
import MarketNews from "../components/MarketNews";
import PageHero from "../components/PageHero";
import PriceTrendChart from "../components/PriceTrendChart";
import PriceAlerts from "../components/PriceAlerts";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const PERIODS = [
  { key: "market.trend.week", days: 7 },
  { key: "market.trend.month", days: 30 },
  { key: "market.trend.threeMonths", days: 90 },
];

// A mandi price older than this is shown as "last traded" rather than current.
const FRESH_DAYS = 7;

// Look of each price-signal verdict; the wording lives in i18n/messages.js.
const VERDICT = {
  SELL: {
    icon: "📈",
    tone: "border-shield-600/30 bg-shield-100",
    titleColor: "text-shield-800",
  },
  HOLD: {
    icon: "⏳",
    tone: "border-turmeric-500/40 bg-turmeric-500/10",
    titleColor: "text-turmeric-600",
  },
  WATCH: {
    icon: "⚠️",
    tone: "border-alert-500/30 bg-alert-500/10",
    titleColor: "text-alert-500",
  },
  NEUTRAL: {
    icon: "🤔",
    tone: "border-shield-100 bg-cotton-100",
    titleColor: "text-shield-800",
  },
};

const titleCase = (text) =>
  text.trim().toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());

function whenTraded(market, t, date) {
  if (market.days_stale <= 0) return t("market.when.today");
  if (market.days_stale === 1) return t("market.when.yesterday");
  if (market.days_stale <= FRESH_DAYS) return t("market.when.daysAgo", { n: market.days_stale });
  return t("market.when.lastTraded", { date: date(market.arrival_date) });
}

// History rows can contain several varieties per day; average them so the
// chart shows one point per arrival date.
function groupByDate(points) {
  const byDate = new Map();
  for (const point of points) {
    const list = byDate.get(point.arrival_date) || [];
    list.push(point.modal_price);
    byDate.set(point.arrival_date, list);
  }
  return [...byDate.entries()]
    .map(([date, prices]) => ({
      date,
      price: prices.reduce((sum, p) => sum + p, 0) / prices.length,
    }))
    .sort((a, b) => a.date.localeCompare(b.date));
}

export default function Market() {
  const { profile } = useApp();
  const { t, rupees, stateName } = useI18n();

  const profileState = titleCase(profile?.state || "Maharashtra");
  const profileDistrict = profile?.district ? titleCase(profile.district) : null;

  const [state, setState] = useState(profileState);
  const [statesWithData, setStatesWithData] = useState([]);
  const [prices, setPrices] = useState({ status: "loading" });
  const [msp, setMsp] = useState(null);
  const [district, setDistrict] = useState("All");
  const [selectedMarket, setSelectedMarket] = useState(null);
  const [periodDays, setPeriodDays] = useState(30);
  const [history, setHistory] = useState({ status: "idle" });
  const [signal, setSignal] = useState(null);

  // The farmer's own district only applies while viewing their own state.
  const homeDistrict = state === profileState ? profileDistrict : null;

  useEffect(() => {
    api
      .getMarketStates()
      .then(setStatesWithData)
      .catch(() => {
        // Without the list the picker just offers the farmer's own state.
      });
  }, []);

  useEffect(() => {
    let cancelled = false;
    setPrices({ status: "loading" });
    setMsp(null);
    setDistrict("All");
    setSelectedMarket(null);

    api
      .getMarketPrices(state)
      .then((data) => {
        if (cancelled) return;
        setPrices({ status: "ready", data });

        // Default to the farmer's own district if it has a mandi, else the
        // most recently traded one.
        const home = data.markets.find(
          (m) => homeDistrict && titleCase(m.district) === homeDistrict
        );
        const mostRecent = [...data.markets].sort((a, b) => a.days_stale - b.days_stale)[0];
        setSelectedMarket((home || mostRecent)?.market ?? null);
      })
      .catch((err) => {
        if (!cancelled) setPrices({ status: "error", error: err.message });
      });

    api
      .getMsp(state)
      .then((data) => !cancelled && setMsp(data))
      .catch(() => {
        // MSP is extra context; the page works without it.
      });

    return () => {
      cancelled = true;
    };
  }, [state, homeDistrict]);

  useEffect(() => {
    if (!selectedMarket) return;
    let cancelled = false;
    setHistory({ status: "loading" });

    api
      .getPriceHistory(selectedMarket, periodDays)
      .then((data) => !cancelled && setHistory({ status: "ready", data }))
      .catch((err) => !cancelled && setHistory({ status: "error", error: err.message }));

    return () => {
      cancelled = true;
    };
  }, [selectedMarket, periodDays]);

  useEffect(() => {
    if (!selectedMarket) return;
    let cancelled = false;
    setSignal(null);

    api
      .getMarketSignal(selectedMarket)
      .then((data) => !cancelled && setSignal(data))
      .catch(() => {
        // The signal is an extra insight; the page still works without it.
      });

    return () => {
      cancelled = true;
    };
  }, [selectedMarket]);

  const allMarkets = prices.data?.markets ?? [];

  // Recently traded mandis first, ranked by price; stale ones after, newest first.
  const sorted = [...allMarkets].sort((a, b) => {
    const aFresh = a.days_stale <= FRESH_DAYS;
    const bFresh = b.days_stale <= FRESH_DAYS;
    if (aFresh !== bFresh) return aFresh ? -1 : 1;
    if (aFresh) return b.modal_price - a.modal_price;
    return a.days_stale - b.days_stale;
  });

  const districts = [...new Set(allMarkets.map((m) => titleCase(m.district)))].sort();
  const visible =
    district === "All" ? sorted : sorted.filter((m) => titleCase(m.district) === district);

  const best = sorted[0];
  const bestIsFresh = best && best.days_stale <= FRESH_DAYS;
  const mspValue = msp?.msp ?? null;

  const stateOptions = [...new Set([profileState, ...statesWithData])].sort();

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">



      <PageHero image="cotton-boll.webp" icon="📈" title={t("market.title")}>
          <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2 text-sm text-cotton-50/85">
          <label className="inline-flex items-center gap-1.5 rounded-full border-2 border-cotton-50/30 bg-cotton-50 py-1 pl-3 pr-1 focus-within:border-shield-700">
            <span aria-hidden="true">📍</span>
            <span className="sr-only">{t("market.state")}</span>
            <select
              value={state}
              onChange={(e) => setState(e.target.value)}
              className="min-w-[8.5rem] cursor-pointer bg-transparent py-0.5 pr-1 text-sm font-bold text-shield-900 outline-none"
            >
              {stateOptions.map((s) => (
                <option key={s} value={s}>
                  {stateName(s)}
                </option>
              ))}
            </select>
          </label>

          <span className="whitespace-nowrap">{t("market.perQuintalNote")}</span>

          {prices.status === "ready" && allMarkets.length > 0 && (
            <span className="inline-flex items-center gap-1.5 rounded-full bg-shield-600 px-3 py-1 text-[11px] font-bold text-cotton-50">
              <span className="h-2 w-2 animate-pulseSoft rounded-full bg-turmeric-400" />
              {t("market.live")}
            </span>
          )}
        </div>
      </PageHero>

      <main className="container-px mx-auto max-w-3xl">

        {prices.status === "loading" && <LoadingCards />}

        {prices.status === "error" && (
          <Notice
            icon="⚠️"
            title={t("market.loadErrorTitle")}
            body={t("market.loadErrorBody", { error: prices.error })}
          />
        )}

        {prices.status === "ready" && allMarkets.length === 0 && (
          <Notice
            icon="🌱"
            title={t("market.noPricesTitle")}
            body={t("market.noPricesBody", { state: stateName(state) })}
          />
        )}


        {best && (
          <>
            {/* Best price hero */}
            <section className="mt-6 overflow-hidden rounded-xl2 bg-shield-900 text-cotton-50 shadow-soft animate-riseIn">
              <div className="p-6">
                <p className="flex items-center gap-2 text-sm font-semibold text-turmeric-400">
                  🏆 {bestIsFresh ? t("market.bestThisWeek") : t("market.mostRecent")}
                </p>

                <p className="mt-3 font-body text-5xl font-semibold tracking-tight">
                  {rupees(best.modal_price)}
                </p>
                <p className="mt-1 text-sm text-cotton-50/70">
                  {t("market.perQuintalPerKg", { perKg: rupees(best.modal_price / 100) })}
                </p>

                <div className="mt-5 flex items-start gap-3 rounded-xl bg-cotton-50/10 p-3">
                  <span className="text-2xl">🏪</span>
                  <div className="min-w-0">
                    <p className="font-semibold leading-snug">{best.market}</p>
                    <p className="mt-0.5 text-xs text-cotton-50/70">
                      <MarketWhen market={best} />
                    </p>
                  </div>
                </div>
              </div>

              {mspValue && (
                <MspBar price={best.modal_price} msp={mspValue} season={msp.season} />
              )}
            </section>


            {/* Earnings calculator */}
            <EarningsCalculator price={best.modal_price} msp={mspValue} market={best.market} />


            {/* All mandis */}
            <section className="mt-10">
              <div className="flex items-end justify-between gap-3">
                <div>
                  <h2 className="font-display text-xl font-semibold text-shield-950">
                    {t("market.compare.title")}
                  </h2>
                  <p className="mt-0.5 text-sm text-shield-800/70">
                    {t("market.compare.subtitle")}
                  </p>
                </div>
                <span className="rounded-full bg-shield-100 px-2.5 py-1 text-xs font-bold text-shield-800">
                  {visible.length}
                </span>
              </div>

              {districts.length > 1 && (
                <div className="-mx-1 mt-4 flex gap-2 overflow-x-auto px-1 pb-1">
                  {["All", ...districts].map((d) => (
                    <button
                      key={d}
                      type="button"
                      onClick={() => setDistrict(d)}
                      className={`shrink-0 rounded-full border px-4 py-2 text-sm font-semibold transition ${
                        district === d
                          ? "border-shield-900 bg-shield-900 text-cotton-50"
                          : "border-shield-100 bg-cotton-50 text-shield-800 hover:border-shield-700"
                      }`}
                    >
                      {d === "All" ? t("market.compare.all") : d === homeDistrict ? `📍 ${d}` : d}
                    </button>
                  ))}
                </div>
              )}

              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {visible.map((market) => (
                  <MandiCard
                    key={market.market}
                    market={market}
                    msp={mspValue}
                    isBest={market === best && bestIsFresh}
                    isSelected={market.market === selectedMarket}
                    onSelect={() => setSelectedMarket(market.market)}
                  />
                ))}
              </div>
            </section>


            {/* Price trend */}
            <section className="mt-10">
              <h2 className="font-display text-xl font-semibold text-shield-950">
                {t("market.trend.title")}
              </h2>
              <p className="mt-0.5 text-sm text-shield-800/70">{selectedMarket}</p>

              <div className="mt-4 flex gap-2">
                {PERIODS.map(({ key, days }) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setPeriodDays(days)}
                    className={`flex-1 rounded-xl py-2.5 text-sm font-semibold transition ${
                      periodDays === days
                        ? "bg-shield-900 text-cotton-50"
                        : "bg-shield-100 text-shield-800 hover:bg-shield-100/70"
                    }`}
                  >
                    {t(key)}
                  </button>
                ))}
              </div>

              <div className="mt-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
                <TrendBody history={history} msp={mspValue} />
              </div>
            </section>


            {/* Verdict */}
            {signal && VERDICT[signal.recommendation] && (
              <Verdict signal={signal} />
            )}


            {/* Price alerts */}
            <PriceAlerts state={state} selectedMarket={selectedMarket} />

            {/* Selling tips */}
            <SellingTips msp={mspValue} />
          </>
        )}


        {/* Cotton news — shown even when prices fail to load */}
        <MarketNews />

        {/* Advisory disclaimer */}
        <p className="mt-8 flex items-start gap-2 text-xs leading-relaxed text-shield-800/60">
          <span>🛡</span>
          <span>{t("market.disclaimer")}</span>
        </p>

      </main>

      <BottomNav />

    </div>
  );
}


function MarketWhen({ market }) {
  const { t, date } = useI18n();
  return t("market.districtWhen", {
    district: titleCase(market.district),
    when: whenTraded(market, t, date),
  });
}


function MspBar({ price, msp, season }) {
  const { t, rupees } = useI18n();
  const diff = price - msp;
  const above = diff >= 0;
  const amount = rupees(Math.abs(diff));

  return (
    <div
      className={`flex items-center gap-3 px-6 py-4 ${
        above ? "bg-shield-600" : "bg-turmeric-500 text-shield-950"
      }`}
    >
      <span className="text-2xl">{above ? "✅" : "⚠️"}</span>
      <div>
        <p className="font-bold">
          {above ? t("market.msp.above", { amount }) : t("market.msp.below", { amount })}
        </p>
        <p className={`text-xs ${above ? "text-cotton-50/80" : "text-shield-950/75"}`}>
          {t("market.msp.line", { season: season || "", msp: rupees(msp) })}
          {!above && ` · ${t("market.msp.cciBuys")}`}
        </p>
      </div>
    </div>
  );
}


function EarningsCalculator({ price, msp, market }) {
  const { t, rupees } = useI18n();
  const [quintals, setQuintals] = useState(10);
  const qty = Number.isFinite(quintals) ? quintals : 0;

  const change = (delta) => setQuintals((q) => Math.max(0, Math.round(((q || 0) + delta) * 10) / 10));

  return (
    <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-100 p-5 shadow-card">
      <h2 className="flex items-center gap-2 font-display text-lg font-semibold text-shield-950">
        🧮 {t("market.calc.title")}
      </h2>
      <p className="mt-1 text-sm text-shield-800/70">{t("market.calc.subtitle")}</p>

      <div className="mt-4 flex items-center gap-3">
        <button
          type="button"
          onClick={() => change(-1)}
          aria-label={t("market.calc.decrease")}
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-shield-900 text-2xl font-bold text-shield-900 hover:bg-shield-100"
        >
          −
        </button>

        <label className="flex flex-1 items-baseline justify-center gap-2 rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-2 focus-within:border-shield-700">
          <input
            type="number"
            inputMode="decimal"
            min="0"
            value={quintals}
            onChange={(e) => setQuintals(e.target.value === "" ? "" : Number(e.target.value))}
            aria-label={t("market.calc.quintalsLabel")}
            className="w-20 bg-transparent text-center text-2xl font-bold text-shield-950 outline-none"
          />
          <span className="text-sm font-semibold text-shield-700">{t("market.calc.quintal")}</span>
        </label>

        <button
          type="button"
          onClick={() => change(1)}
          aria-label={t("market.calc.increase")}
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-shield-900 text-2xl font-bold text-cotton-50 hover:bg-shield-800"
        >
          +
        </button>
      </div>

      <div className="mt-4 grid gap-2 sm:grid-cols-2">
        <div className="rounded-xl bg-shield-900 p-4 text-cotton-50">
          <p className="text-xs text-cotton-50/70">{t("market.calc.atBest")}</p>
          <p className="mt-1 text-2xl font-bold">{rupees(price * qty)}</p>
          <p className="mt-0.5 truncate text-[11px] text-cotton-50/60">{market}</p>
        </div>

        {msp && (
          <div className="rounded-xl border border-shield-100 bg-cotton-50 p-4">
            <p className="text-xs text-shield-700/70">{t("market.calc.atMsp")}</p>
            <p className="mt-1 text-2xl font-bold text-shield-950">{rupees(msp * qty)}</p>
            <p className="mt-0.5 text-[11px] text-shield-700/60">
              {msp > price
                ? t("market.calc.moreThanMandi", { amount: rupees((msp - price) * qty) })
                : t("market.calc.lessThanMandi", { amount: rupees((price - msp) * qty) })}
            </p>
          </div>
        )}
      </div>
    </section>
  );
}


function MandiCard({ market, msp, isBest, isSelected, onSelect }) {
  const { t, rupees, date } = useI18n();
  const fresh = market.days_stale <= FRESH_DAYS;
  const aboveMsp = msp != null && market.modal_price >= msp;

  return (
    <button
      type="button"
      onClick={onSelect}
      aria-pressed={isSelected}
      className={`flex flex-col rounded-xl2 border-2 bg-cotton-50 p-4 text-left shadow-card transition ${
        isSelected ? "border-shield-700" : "border-transparent hover:border-shield-100"
      } ${fresh ? "" : "opacity-75"}`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          {isBest && (
            <span className="mb-1.5 inline-block rounded-full bg-turmeric-500 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-shield-950">
              🏆 {t("market.card.best")}
            </span>
          )}
          <h3 className="line-clamp-2 font-body text-base font-bold leading-snug text-shield-950">
            {market.market}
          </h3>
          <p className="mt-0.5 text-xs text-shield-700/70">📍 {titleCase(market.district)}</p>
        </div>

        <div className="shrink-0 text-right">
          <p className="text-xl font-bold text-shield-950">{rupees(market.modal_price)}</p>
          <p className="text-[10px] text-shield-700/60">{t("market.card.perQuintal")}</p>
        </div>
      </div>

      <div className="mt-3 flex items-center justify-between gap-2 border-t border-shield-100 pt-3 text-xs">
        <span className={fresh ? "font-semibold text-shield-700" : "font-semibold text-turmeric-600"}>
          🕒 {whenTraded(market, t, date)}
        </span>

        {msp != null && (
          <span
            className={`rounded-full px-2 py-0.5 text-right font-bold ${
              aboveMsp ? "bg-shield-100 text-shield-800" : "bg-turmeric-500/15 text-turmeric-600"
            }`}
          >
            {aboveMsp ? `✓ ${t("market.card.aboveMsp")}` : `↓ ${t("market.card.belowMsp")}`}
          </span>
        )}
      </div>
    </button>
  );
}


function TrendBody({ history, msp }) {
  const { t, rupees, date } = useI18n();

  if (history.status === "loading" || history.status === "idle") {
    return <div className="h-[230px] animate-pulseSoft rounded-xl bg-shield-100/60" />;
  }

  if (history.status === "error") {
    return (
      <p className="py-16 text-center text-sm text-alert-500">
        {t("market.trend.error")}
      </p>
    );
  }

  const points = groupByDate(history.data.points);

  if (points.length < 2) {
    return (
      <p className="py-16 text-center text-sm leading-relaxed text-shield-700/70">
        📊 {t("market.trend.notEnough")}
        <br />
        {t("market.trend.tryLonger")}
      </p>
    );
  }

  const first = points[0].price;
  const latest = points[points.length - 1].price;
  const change = latest - first;
  const { stats } = history.data;

  return (
    <>
      <p className="mb-2 text-sm font-semibold text-shield-900">
        {Math.abs(change) < 1
          ? `➖ ${t("market.trend.unchanged")}`
          : change > 0
            ? `📈 ${t("market.trend.up", { amount: rupees(change) })}`
            : `📉 ${t("market.trend.down", { amount: rupees(-change) })}`}
      </p>

      <PriceTrendChart points={points} msp={msp} />

      {stats && (
        <div className="mt-4 grid grid-cols-3 gap-2 border-t border-shield-100 pt-4 text-center">
          <Stat label={t("market.trend.lowest")} value={rupees(stats.min)} />
          <Stat label={t("market.trend.average")} value={rupees(stats.mean)} />
          <Stat label={t("market.trend.highest")} value={rupees(stats.max)} />
        </div>
      )}

      <details className="mt-3 text-sm">
        <summary className="cursor-pointer font-semibold text-shield-700">
          {t("market.trend.seeAll", { n: points.length })}
        </summary>
        <table className="mt-2 w-full text-left">
          <tbody>
            {[...points].reverse().map((p) => (
              <tr key={p.date} className="border-t border-shield-100">
                <td className="py-1.5 text-shield-800/80">
                  {date(p.date, { day: "numeric", month: "short", year: "numeric" })}
                </td>
                <td className="py-1.5 text-right font-semibold tabular-nums text-shield-950">
                  {rupees(p.price)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}


function Verdict({ signal }) {
  const { t, rupees } = useI18n();
  const v = VERDICT[signal.recommendation];

  // Built from the signal's numbers so it reads in the chosen language.
  const reasons = [];
  if (signal.percentile != null && signal.current_price != null) {
    reasons.push(
      t("market.verdict.percentile", {
        price: rupees(signal.current_price),
        pct: Math.round(signal.percentile),
      })
    );
  }
  if (signal.change_14d_pct != null) {
    const pct = Math.abs(signal.change_14d_pct).toFixed(1);
    reasons.push(
      signal.change_14d_pct >= 0
        ? t("market.verdict.rose", { pct })
        : t("market.verdict.fell", { pct })
    );
  }
  if (signal.trend) {
    reasons.push(t(`market.verdict.trend.${signal.trend}`));
  }

  return (
    <section className={`mt-6 rounded-xl2 border-2 p-5 ${v.tone}`}>
      <div className="flex items-start gap-3">
        <span className="text-3xl">{v.icon}</span>
        <div>
          <p className="text-xs font-bold uppercase tracking-wide text-shield-700/70">
            {t("market.verdict.question")}
          </p>
          <p className="mt-0.5 text-xs text-shield-700/70">{signal.market}</p>
          <h3 className={`mt-0.5 font-display text-xl font-semibold ${v.titleColor}`}>
            {t(`market.verdict.${signal.recommendation}`)}
          </h3>
          <p className="mt-2 text-sm leading-relaxed text-shield-800/80">
            {reasons.join(" ")}
          </p>
          <p className="mt-2 text-[11px] text-shield-700/60">
            {t("market.verdict.basedOn", {
              n: signal.data_points,
              confidence: t(`market.confidence.${signal.confidence}`),
            })}
          </p>
        </div>
      </div>
    </section>
  );
}


function SellingTips({ msp }) {
  const { t, rupees } = useI18n();

  const tips = [
    { icon: "☀️", key: "dry" },
    { icon: "🧺", key: "clean" },
    { icon: "🏛", key: "msp" },
    { icon: "🧾", key: "receipt" },
  ];

  function body(key) {
    if (key !== "msp") return t(`market.tips.${key}.body`);
    return msp
      ? t("market.tips.msp.body", { msp: rupees(msp) })
      : t("market.tips.msp.bodyGeneric");
  }

  return (
    <section className="mt-10">
      <h2 className="font-display text-xl font-semibold text-shield-950">
        {t("market.tips.title")}
      </h2>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {tips.map((tip) => (
          <div key={tip.key} className="flex gap-3 rounded-xl2 bg-cotton-100 p-4">
            <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-cotton-50 text-xl shadow-card">
              {tip.icon}
            </span>
            <div>
              <h3 className="font-body text-sm font-bold text-shield-950">
                {t(`market.tips.${tip.key}.title`)}
              </h3>
              <p className="mt-1 text-sm leading-relaxed text-shield-800/75">{body(tip.key)}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}


function Stat({ label, value }) {
  return (
    <div>
      <p className="text-[11px] font-semibold uppercase tracking-wide text-shield-700/60">
        {label}
      </p>
      <p className="mt-1 text-base font-bold text-shield-950">{value}</p>
    </div>
  );
}


function LoadingCards() {
  return (
    <div className="mt-6 space-y-3">
      <div className="h-56 animate-pulseSoft rounded-xl2 bg-shield-100" />
      <div className="h-32 animate-pulseSoft rounded-xl2 bg-shield-100/70" />
      <div className="h-24 animate-pulseSoft rounded-xl2 bg-shield-100/50" />
    </div>
  );
}


function Notice({ icon, title, body }) {
  return (
    <div className="mt-6 flex items-start gap-3 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-5">
      <span className="text-2xl">{icon}</span>
      <div>
        <p className="font-bold text-shield-950">{title}</p>
        <p className="mt-1 text-sm leading-relaxed text-shield-800/75">{body}</p>
      </div>
    </div>
  );
}
