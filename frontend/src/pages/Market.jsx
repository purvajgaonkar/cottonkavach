import { useState } from "react";
import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import { marketMockData } from "../data/marketMock";

export default function Market() {
  const [selectedMarket, setSelectedMarket] = useState("All");
  const [period, setPeriod] = useState("7D");

  const { summary, markets, history } = marketMockData;

  const filteredMarkets =
    selectedMarket === "All"
      ? markets
      : markets.filter(
          (market) => market.name === selectedMarket
        );

  const formatPrice = (value) =>
    `₹${value.toLocaleString("en-IN")}`;

  const trendIcon = (trend) => {
    if (trend === "up") return "↑";
    if (trend === "down") return "↓";
    return "→";
  };

  const trendColor = (trend) => {
    if (trend === "up") return "text-shield-700";
    if (trend === "down") return "text-alert-500";
    return "text-shield-700/70";
  };

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">

      {/* Header */}
      <header className="container-px flex items-center justify-between py-5">
        <Link
          to="/dashboard"
          className="flex items-center gap-2.5"
        >
          <ShieldMark className="h-8 w-8" />

          <span className="font-display text-lg font-semibold text-shield-950">
            KapasKavach
          </span>
        </Link>

        <Link
          to="/dashboard"
          className="rounded-full bg-shield-100 px-3 py-1.5 text-xs font-bold text-shield-800"
        >
          ← Dashboard
        </Link>
      </header>


      <main className="container-px">

        {/* Page heading */}
        <div className="pt-2">
          <p className="text-sm font-semibold text-turmeric-600">
            🌱 Market Intelligence
          </p>

          <h1 className="mt-1 font-display text-2xl font-semibold text-shield-950">
            Cotton Market Prices
          </h1>

          <p className="mt-1 text-sm leading-relaxed text-shield-800/75">
            Compare cotton prices across nearby markets
            before deciding where to sell.
          </p>
        </div>


        {/* Demo notice */}
        <div className="mt-5 flex items-start gap-3 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4">
          <span className="text-lg">ℹ️</span>

          <div>
            <p className="text-xs font-bold uppercase tracking-wide text-turmeric-700">
              Prototype data
            </p>

            <p className="mt-1 text-xs leading-relaxed text-shield-800/75">
              These prices are demo values for the prototype.
              Live mandi prices will be connected later.
            </p>
          </div>
        </div>


        {/* Main price card */}
        <section className="mt-6 overflow-hidden rounded-xl2 bg-shield-900 p-6 text-cotton-50 shadow-soft">

          <div className="flex items-start justify-between gap-4">

            <div>
              <div className="flex items-center gap-2 text-sm font-semibold text-turmeric-400">
                <span className="h-2 w-2 rounded-full bg-turmeric-400" />
                Today's Cotton Price
              </div>

              <h2 className="mt-3 font-display text-3xl font-semibold">
                {formatPrice(summary.modalPrice)}
              </h2>

              <p className="mt-1 text-sm text-cotton-50/70">
                per quintal
              </p>

              <div className="mt-4 inline-flex items-center rounded-full bg-cotton-50/10 px-3 py-1.5 text-xs font-bold text-turmeric-300">
                {trendIcon(summary.trend)}{" "}
                {Math.abs(summary.changePercent)}%
                {" "}from yesterday
              </div>
            </div>

            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-cotton-50/10 text-3xl">
              🌱
            </div>

          </div>


          {/* Min / Modal / Max */}
          <div className="mt-6 grid grid-cols-3 gap-2">

            <PriceBox
              label="Minimum"
              value={formatPrice(summary.minPrice)}
            />

            <PriceBox
              label="Modal"
              value={formatPrice(summary.modalPrice)}
              highlighted
            />

            <PriceBox
              label="Maximum"
              value={formatPrice(summary.maxPrice)}
            />

          </div>


          <p className="mt-5 text-xs text-cotton-50/60">
            Last updated: {summary.updated}
          </p>

        </section>


        {/* Market comparison */}
        <section className="mt-8">

          <div className="flex items-end justify-between gap-3">

            <div>
              <h2 className="text-sm font-bold uppercase tracking-wide text-shield-700">
                Nearby Markets
              </h2>

              <p className="mt-1 text-sm text-shield-800/70">
                Compare prices across mandis
              </p>
            </div>

            <select
              value={selectedMarket}
              onChange={(e) =>
                setSelectedMarket(e.target.value)
              }
              className="max-w-[140px] rounded-lg border border-shield-100 bg-cotton-50 px-2.5 py-2 text-xs font-semibold text-shield-800 outline-none focus:border-shield-700"
            >
              <option value="All">
                All Markets
              </option>

              {markets.map((market) => (
                <option
                  key={market.name}
                  value={market.name}
                >
                  {market.name}
                </option>
              ))}
            </select>

          </div>


          <div className="mt-3 grid gap-3">

            {filteredMarkets.map((market) => (
              <div
                key={market.name}
                className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card transition hover:border-shield-700"
              >

                <div className="flex items-start justify-between gap-3">

                  <div className="flex items-center gap-3">

                    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xl">
                      🏪
                    </div>

                    <div>
                      <h3 className="text-sm font-bold text-shield-950">
                        {market.name}
                      </h3>

                      <p className="mt-0.5 text-xs text-shield-700/70">
                        {market.district}
                      </p>
                    </div>

                  </div>


                  <div className="text-right">
                    <p className="font-mono text-lg font-bold text-shield-950">
                      {formatPrice(market.modalPrice)}
                    </p>

                    <p className="text-[10px] text-shield-700/60">
                      / quintal
                    </p>
                  </div>

                </div>


                <div className="mt-4 flex items-center justify-between">

                  <span
                    className={`text-xs font-bold ${trendColor(
                      market.trend
                    )}`}
                  >
                    {trendIcon(market.trend)}{" "}
                    {Math.abs(market.changePercent)}%
                  </span>

                  <span className="text-xs text-shield-700/70">
                    {market.trend === "up"
                      ? "Rising"
                      : market.trend === "down"
                        ? "Falling"
                        : "Stable"}
                  </span>

                </div>


                <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-shield-100">
                  <div
                    className="h-full rounded-full bg-shield-700"
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(
                          10,
                          ((market.modalPrice -
                            6800) /
                            500) *
                            100
                        )
                      )}%`,
                    }}
                  />
                </div>


                <div className="mt-3 flex justify-between text-[11px] text-shield-700/65">
                  <span>
                    Min {formatPrice(market.minPrice)}
                  </span>

                  <span>
                    Max {formatPrice(market.maxPrice)}
                  </span>
                </div>

              </div>
            ))}

          </div>

        </section>


        {/* Price trend */}
        <section className="mt-8">

          <div className="flex items-end justify-between gap-3">

            <div>
              <h2 className="text-sm font-bold uppercase tracking-wide text-shield-700">
                Price Trend
              </h2>

              <p className="mt-1 text-sm text-shield-800/70">
                Recent cotton modal prices
              </p>
            </div>

            <div className="flex rounded-lg bg-shield-100 p-1">

              {["7D", "30D", "90D"].map((item) => (
                <button
                  key={item}
                  onClick={() => setPeriod(item)}
                  className={`rounded-md px-2.5 py-1.5 text-[10px] font-bold transition ${
                    period === item
                      ? "bg-cotton-50 text-shield-950 shadow-card"
                      : "text-shield-700/60"
                  }`}
                >
                  {item}
                </button>
              ))}

            </div>

          </div>


          {/* Chart */}
          <div className="mt-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">

            <div className="flex h-48 items-end gap-2">

              {history.map((point, index) => {

                const min =
                  Math.min(
                    ...history.map(
                      (item) => item.price
                    )
                  );

                const max =
                  Math.max(
                    ...history.map(
                      (item) => item.price
                    )
                  );

                const range =
                  max - min || 1;

                const height =
                  25 +
                  ((point.price - min) /
                    range) *
                    65;

                return (
                  <div
                    key={point.date}
                    className="flex h-full flex-1 flex-col items-center justify-end gap-2"
                  >

                    <span className="text-[9px] font-semibold text-shield-700/60">
                      ₹
                      {Math.round(
                        point.price / 100
                      ) / 10}
                      k
                    </span>

                    <div
                      className={`w-full max-w-8 rounded-t-md ${
                        index === history.length - 1
                          ? "bg-shield-900"
                          : "bg-shield-700/60"
                      }`}
                      style={{
                        height: `${height}%`,
                      }}
                    />

                    <span className="text-[9px] text-shield-700/60">
                      {point.date}
                    </span>

                  </div>
                );
              })}

            </div>


            <div className="mt-5 border-t border-shield-100 pt-4">

              <div className="flex items-center justify-between">

                <span className="text-xs text-shield-700/70">
                  Recent average
                </span>

                <span className="font-mono text-sm font-bold text-shield-950">
                  {formatPrice(
                    Math.round(
                      history.reduce(
                        (sum, item) =>
                          sum + item.price,
                        0
                      ) / history.length
                    )
                  )}
                </span>

              </div>

            </div>

          </div>

        </section>


        {/* Market insight */}
        <section className="mt-5">

          <div className="flex items-start gap-3 rounded-xl2 bg-shield-100/60 p-5">

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-cotton-50 text-xl shadow-card">
              📊
            </div>

            <div>
              <h3 className="text-sm font-bold text-shield-900">
                Market Insight
              </h3>

              <p className="mt-1.5 text-sm leading-relaxed text-shield-800/75">
                Cotton prices are currently showing
                an upward trend compared with recent
                days. Compare nearby mandi prices
                before deciding where to sell.
              </p>
            </div>

          </div>

        </section>


        {/* Advisory disclaimer */}
        <div className="mt-4 flex items-start gap-2 rounded-xl2 bg-shield-100/40 p-4 text-[11px] leading-relaxed text-shield-800/65">
          <span>🛡</span>

          <p>
            Market prices are provided for informational
            purposes. Prices can vary by mandi, quality,
            variety and arrival conditions. This prototype
            does not guarantee future prices.
          </p>
        </div>


        <div className="h-8" />

      </main>

      <BottomNav />

    </div>
  );
}


function PriceBox({
  label,
  value,
  highlighted = false,
}) {
  return (
    <div
      className={`rounded-xl p-3 ${
        highlighted
          ? "bg-cotton-50 text-shield-950"
          : "bg-cotton-50/10"
      }`}
    >
      <p
        className={`text-[10px] font-semibold uppercase tracking-wide ${
          highlighted
            ? "text-shield-700/70"
            : "text-cotton-50/60"
        }`}
      >
        {label}
      </p>

      <p
        className={`mt-1 font-mono text-sm font-bold ${
          highlighted
            ? "text-shield-950"
            : "text-cotton-50"
        }`}
      >
        {value}
      </p>
    </div>
  );
}