import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const COLORS = { high: "#C2412D", medium: "#D9A441", low: "#3E8E63" };
const PESTS = ["pink_bollworm", "whitefly", "jassid"];
// Centre of Maharashtra's cotton belt, for an empty map.
const DEFAULT_CENTER = [20.4, 77.2];

// District names are typed by farmers; escape them before they go into popup HTML.
const escapeHtml = (text) => String(text).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function pestLines(district) {
  return PESTS.map((pest) => ({ pest, ...district.pests[pest] })).filter((p) => p.above || p.near);
}

function DistrictMap({ districts, myDistrict }) {
  const { t } = useI18n();
  const ref = useRef(null);

  useEffect(() => {
    const map = L.map(ref.current, { scrollWheelZoom: false }).setView(DEFAULT_CENTER, 6);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 12,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);

    const points = [];
    for (const d of districts) {
      if (!d.location) continue;
      const at = [d.location.latitude, d.location.longitude];
      points.push(at);
      const lines = pestLines(d)
        .map((p) => `${t(`pest.${p.pest}`)}: ${[p.above && t("outbreak.above", { n: p.above }), p.near && t("outbreak.near", { n: p.near })].filter(Boolean).join(", ")}`)
        .join("<br>");
      L.circleMarker(at, {
        radius: 10 + Math.min(d.farms, 10) * 1.5,
        color: d.district === myDistrict ? "#153A2B" : "#ffffff",
        weight: d.district === myDistrict ? 3 : 2,
        fillColor: COLORS[d.level],
        fillOpacity: 0.85,
      })
        .addTo(map)
        .bindPopup(`<strong>${escapeHtml(d.district)}</strong><br>${t("outbreak.farms", { n: d.farms })}${lines ? `<br>${lines}` : ""}`);
    }
    if (points.length > 1) map.fitBounds(points, { padding: [30, 30], maxZoom: 8 });
    else if (points.length === 1) map.setView(points[0], 8);

    return () => map.remove();
  }, [districts, myDistrict, t]);

  return <div ref={ref} className="h-80 w-full overflow-hidden rounded-xl2 border border-shield-100 shadow-card" />;
}

export default function Outbreaks() {
  const { userId } = useApp();
  const { t } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api
      .getOutbreaks(userId)
      .then((data) => setState({ status: "ready", data }))
      .catch(() => setState({ status: "error" }));
  }, [userId]);

  const data = state.data;
  const days = data?.days ?? 14;

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="cotton-bloom.webp" icon="🗺" title={t("outbreak.title")} subtitle={t("outbreak.subtitle", { days })} />

      <main className="container-px mx-auto max-w-3xl">
        <p className="mt-6 rounded-xl2 bg-shield-100 px-4 py-3 text-xs font-semibold text-shield-800">🔒 {t("outbreak.privacy")}</p>

        {state.status === "loading" && <div className="mt-6 h-80 animate-pulseSoft rounded-xl2 bg-shield-100" />}
        {state.status === "error" && <p className="mt-6 rounded-xl2 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">⚠️ {t("outbreak.loadError")}</p>}
        {data && !data.available_here && (
          <p className="mt-4 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">🗺 {t("outbreak.unavailable")}</p>
        )}

        {data && (
          <>
            <div className="mt-4">
              <DistrictMap districts={data.districts} myDistrict={data.my_district} />
            </div>
            <div className="mt-3 flex flex-wrap gap-4 text-xs font-semibold text-shield-800">
              {["high", "medium", "low"].map((level) => (
                <span key={level} className="flex items-center gap-1.5">
                  <span className="h-3 w-3 rounded-full" style={{ background: COLORS[level] }} />
                  {t(`outbreak.legend${level[0].toUpperCase()}${level.slice(1)}`)}
                </span>
              ))}
            </div>

            {data.districts.length === 0 ? (
              <p className="mt-6 rounded-xl2 bg-shield-100 p-5 text-sm text-shield-800">{t("outbreak.empty", { days })}</p>
            ) : (
              <ul className="mt-6 space-y-3">
                {data.districts.map((d) => (
                  <li key={`${d.state}-${d.district}`} className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
                    <div className="flex items-center justify-between gap-3">
                      <span className="flex items-center gap-2 font-bold text-shield-950">
                        <span className="h-3 w-3 rounded-full" style={{ background: COLORS[d.level] }} />
                        {d.district}
                        {d.district === data.my_district && (
                          <span className="rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold text-turmeric-600">{t("outbreak.yourDistrict")}</span>
                        )}
                      </span>
                      <span className="text-xs text-shield-700/70">{t("outbreak.farms", { n: d.farms })}</span>
                    </div>
                    {pestLines(d).length > 0 ? (
                      <ul className="mt-2 space-y-1 text-sm text-shield-900">
                        {pestLines(d).map((p) => (
                          <li key={p.pest}>
                            🐛 {t(`pest.${p.pest}`)}: {[p.above ? t("outbreak.above", { n: p.above }) : null, p.near ? t("outbreak.near", { n: p.near }) : null].filter(Boolean).join(", ")}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="mt-1 text-sm text-shield-800/70">{t("level.low")}</p>
                    )}
                  </li>
                ))}
              </ul>
            )}

            {data.available_here && (
              <Link to="/pests" className="mt-6 inline-block rounded-full bg-shield-900 px-5 py-3 text-sm font-bold text-cotton-50">
                📝 {t("outbreak.addCount")}
              </Link>
            )}
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
