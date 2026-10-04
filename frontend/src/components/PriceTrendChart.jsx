import { useEffect, useRef, useState } from "react";
import { useI18n } from "../i18n/I18nProvider";

const HEIGHT = 230;
// The top padding leaves room for the price readout above the plot.
const PAD = { top: 52, right: 12, bottom: 26, left: 44 };

// Theme colours (tailwind.config.js) — SVG attributes can't use classes.
const LINE = "#256048"; // shield-700
const GRID = "#E3EEE7"; // shield-100
const MSP_COLOR = "#B9832A"; // turmeric-600
const SURFACE = "#FFFEFB"; // cotton-50

const shortRupees = (v) => `₹${(v / 1000).toFixed(1)}k`;

function useWidth() {
  const ref = useRef(null);
  const [width, setWidth] = useState(0);

  useEffect(() => {
    if (!ref.current) return;
    const observer = new ResizeObserver(([entry]) => setWidth(entry.contentRect.width));
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return [ref, width];
}

/**
 * Modal price over time for one mandi, with the MSP as a reference line.
 * `points` is [{ date: "YYYY-MM-DD", price }] sorted by date.
 */
export default function PriceTrendChart({ points, msp }) {
  const [ref, width] = useWidth();
  const [active, setActive] = useState(null);
  const { t, rupees, date: dayLabel } = useI18n();

  const times = points.map((p) => new Date(`${p.date}T00:00:00`).getTime());
  const values = points.map((p) => p.price);
  if (msp) values.push(msp);

  const rawMin = Math.min(...values);
  const rawMax = Math.max(...values);
  const pad = Math.max((rawMax - rawMin) * 0.15, 100);
  const yMin = rawMin - pad;
  const yMax = rawMax + pad;

  const innerW = Math.max(width - PAD.left - PAD.right, 1);
  const innerH = HEIGHT - PAD.top - PAD.bottom;
  const tMin = times[0];
  const tSpan = times[times.length - 1] - tMin || 1;

  const x = (time) => PAD.left + ((time - tMin) / tSpan) * innerW;
  const y = (v) => PAD.top + (1 - (v - yMin) / (yMax - yMin)) * innerH;

  const coords = points.map((p, i) => [x(times[i]), y(p.price)]);
  const linePath = coords.map(([cx, cy], i) => `${i ? "L" : "M"}${cx},${cy}`).join(" ");
  const areaPath = `${linePath} L${coords[coords.length - 1][0]},${PAD.top + innerH} L${coords[0][0]},${PAD.top + innerH} Z`;

  const ticks = [0, 0.5, 1].map((f) => yMin + f * (yMax - yMin));
  const last = points.length - 1;
  const shown = active ?? last;

  function nearestIndex(clientX) {
    const box = ref.current.getBoundingClientRect();
    const px = clientX - box.left;
    let best = 0;
    coords.forEach(([cx], i) => {
      if (Math.abs(cx - px) < Math.abs(coords[best][0] - px)) best = i;
    });
    return best;
  }

  function onKeyDown(e) {
    if (e.key === "ArrowLeft") setActive(Math.max(0, shown - 1));
    else if (e.key === "ArrowRight") setActive(Math.min(last, shown + 1));
    else return;
    e.preventDefault();
  }

  const [ax, ay] = coords[shown] || [0, 0];
  const tooltipLeft = Math.min(Math.max(ax, 70), Math.max(width - 70, 70));

  return (
    <div
      ref={ref}
      className="relative touch-pan-y select-none outline-none"
      tabIndex={0}
      role="img"
      aria-label={`Price trend from ${dayLabel(points[0].date)} to ${dayLabel(points[last].date)}. Use arrow keys to read each day.`}
      onPointerMove={(e) => setActive(nearestIndex(e.clientX))}
      onPointerDown={(e) => setActive(nearestIndex(e.clientX))}
      onPointerLeave={() => setActive(null)}
      onKeyDown={onKeyDown}
      onBlur={() => setActive(null)}
    >
      {width > 0 && (
        <svg width={width} height={HEIGHT} className="block">
          {/* Gridlines + y labels */}
          {ticks.map((tick) => (
            <g key={tick}>
              <line x1={PAD.left} x2={width - PAD.right} y1={y(tick)} y2={y(tick)} stroke={GRID} strokeWidth="1" />
              {/* Skip a tick label that would sit on top of the MSP label */}
              {!(msp && Math.abs(y(tick) - y(msp)) < 14) && (
                <text x={PAD.left - 8} y={y(tick) + 4} textAnchor="end" className="fill-shield-700/60 text-[10px]">
                  {shortRupees(tick)}
                </text>
              )}
            </g>
          ))}

          {/* X labels: first and last day */}
          <text x={PAD.left} y={HEIGHT - 6} className="fill-shield-700/60 text-[10px]">
            {dayLabel(points[0].date)}
          </text>
          <text x={width - PAD.right} y={HEIGHT - 6} textAnchor="end" className="fill-shield-700/60 text-[10px]">
            {dayLabel(points[last].date)}
          </text>

          {/* MSP reference line */}
          {msp && (
            <g>
              <line
                x1={PAD.left}
                x2={width - PAD.right}
                y1={y(msp)}
                y2={y(msp)}
                stroke={MSP_COLOR}
                strokeWidth="1.5"
              />
              {/* In the axis gutter, so neither the price line nor the readout can cover it */}
              <text
                x={PAD.left - 8}
                y={y(msp) + 4}
                textAnchor="end"
                fill={MSP_COLOR}
                className="text-[10px] font-bold"
              >
                {t("market.msp.short")}
              </text>
            </g>
          )}

          {/* Price area + line */}
          <path d={areaPath} fill={LINE} opacity="0.1" />
          <path d={linePath} fill="none" stroke={LINE} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />

          {/* Crosshair */}
          {active != null && (
            <line x1={ax} x2={ax} y1={PAD.top} y2={PAD.top + innerH} stroke={LINE} strokeOpacity="0.35" strokeWidth="1" />
          )}

          {/* Active / latest point, with a surface ring so it reads over the line */}
          <circle cx={ax} cy={ay} r="5" fill={LINE} stroke={SURFACE} strokeWidth="2" />
        </svg>
      )}

      {msp && (
        <p className="mt-1 flex items-center gap-2 text-[11px] text-shield-800/75">
          <span className="inline-block h-0.5 w-5 rounded" style={{ background: MSP_COLOR }} />
          {t("market.msp.line", { season: "", msp: rupees(msp) })}
        </p>
      )}

      {width > 0 && (
        <div
          className="pointer-events-none absolute top-0 -translate-x-1/2 whitespace-nowrap rounded-lg bg-shield-950 px-2.5 py-1.5 text-center shadow-soft"
          style={{ left: tooltipLeft }}
        >
          <p className="text-sm font-bold text-cotton-50">{rupees(points[shown].price)}</p>
          <p className="text-[10px] text-cotton-50/70">
            {active == null ? `${t("market.trend.latest")} · ` : ""}
            {dayLabel(points[shown].date)}
          </p>
        </div>
      )}
    </div>
  );
}
