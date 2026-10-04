import { useEffect, useState } from "react";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const SHOWN_AT_FIRST = 5;

/** "3 h ago" for recent times, otherwise the date. */
export function useTimeAgo() {
  const { t, date } = useI18n();
  return (iso) => {
    if (!iso) return "";
    const minutes = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
    if (minutes < 2) return t("time.justNow");
    if (minutes < 60) return t("time.minutesAgo", { n: minutes });
    if (minutes < 24 * 60) return t("time.hoursAgo", { n: Math.round(minutes / 60) });
    if (minutes < 7 * 24 * 60) return t("time.daysAgo", { n: Math.round(minutes / (24 * 60)) });
    const d = new Date(iso);
    return date(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`);
  };
}

/** Cotton market headlines in the app's language (Market page). */
export default function MarketNews() {
  const { t, lang } = useI18n();
  const timeAgo = useTimeAgo();
  const [news, setNews] = useState(null);
  const [error, setError] = useState(false);
  const [expanded, setExpanded] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setNews(null);
    setError(false);
    api
      .getMarketNews(lang)
      .then((data) => !cancelled && setNews(data))
      .catch(() => !cancelled && setError(true));
    return () => {
      cancelled = true;
    };
  }, [lang]);

  const items = news?.items ?? [];
  const shown = expanded ? items : items.slice(0, SHOWN_AT_FIRST);

  return (
    <section className="mt-10">
      <h2 className="font-display text-xl font-semibold text-shield-950">📰 {t("news.title")}</h2>
      <p className="mt-0.5 text-sm text-shield-700/75">{t("news.subtitle")}</p>

      {error && (
        <p className="mt-3 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
          ⚠️ {t("news.loadError")}
        </p>
      )}

      {!news && !error && (
        <div className="mt-3 space-y-2">
          {[0, 1, 2].map((i) => (
            <div key={i} className="h-16 animate-pulse rounded-xl2 bg-shield-100/60" />
          ))}
        </div>
      )}

      {news && items.length === 0 && (
        <p className="mt-3 rounded-xl2 border-2 border-dashed border-shield-100 p-6 text-center text-sm text-shield-700/80">
          {t("news.empty")}
        </p>
      )}

      {news?.stale && <p className="mt-2 text-xs font-semibold text-turmeric-600">{t("news.stale")}</p>}

      {items.length > 0 && (
        <ul className="mt-3 divide-y divide-shield-100 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card">
          {shown.map((item) => (
            <li key={item.link}>
              <a
                href={item.link}
                target="_blank"
                rel="noopener noreferrer"
                className="block p-4 transition hover:bg-shield-100/40"
              >
                <p className="text-sm font-semibold leading-snug text-shield-950">{item.title}</p>
                <p className="mt-1 text-xs text-shield-700/70">
                  {[item.source, timeAgo(item.published_at)].filter(Boolean).join(" · ")} ↗
                </p>
              </a>
            </li>
          ))}
        </ul>
      )}

      {items.length > SHOWN_AT_FIRST && (
        <button
          type="button"
          onClick={() => setExpanded((e) => !e)}
          className="mt-3 w-full rounded-xl2 border-2 border-shield-100 py-3 text-sm font-semibold text-shield-800 hover:border-shield-700"
        >
          {expanded ? t("news.showLess") : t("news.showMore")}
        </button>
      )}

      {items.length > 0 && <p className="mt-2 text-xs leading-relaxed text-shield-800/60">{t("news.disclaimer")}</p>}
    </section>
  );
}
