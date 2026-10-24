import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { scanLabel } from "../i18n/disease";
import PageHero from "../components/PageHero";

const STYLE = {
  disease: { icon: "⚠️", circle: "bg-alert-500/15" },
  uncertain: { icon: "❔", circle: "bg-turmeric-500/15" },
  retake: { icon: "📷", circle: "bg-turmeric-500/15" },
  healthy: { icon: "🌱", circle: "bg-shield-100" },
};

// CottonNet diseases share one style; "unhealthy" is from the earlier model pair.
const styleFor = (prediction) => STYLE[prediction] ?? (prediction === "uncertain" ? STYLE.uncertain : STYLE.disease);

export default function History() {
  const { userId } = useApp();
  const { t, dateTime } = useI18n();
  const [state, setState] = useState({ status: "loading" });
  const [expertByScan, setExpertByScan] = useState({});

  useEffect(() => {
    api
      .getScans(userId)
      .then((res) => setState({ status: "ready", scans: res.scans ?? [] }))
      .catch(() => setState({ status: "error" }));

    api
      .getExpertQueries(userId)
      .then((queries) => setExpertByScan(Object.fromEntries(queries.map((q) => [q.scan_id, q]))))
      .catch(() => {});
  }, [userId]);

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">
      <PageHero image="cotton-open-boll.webp" icon="🕘" title={t("history.title")} subtitle={t("dash.sub.history")} />

      <main className="container-px mx-auto max-w-3xl pt-5">
        {state.status === "loading" && <p className="text-sm text-shield-700/70">{t("history.loading")}</p>}

        {state.status === "error" && (
          <p className="rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            ⚠️ {t("history.error")}
          </p>
        )}

        {state.status === "ready" && state.scans.length === 0 && (
          <div className="mt-10 flex flex-col items-center rounded-xl2 border border-dashed border-shield-100 p-10 text-center">
            <ShieldMark className="h-10 w-10 opacity-40" />
            <p className="mt-3 font-semibold text-shield-900">{t("history.empty")}</p>
            <p className="mt-1 text-sm text-shield-700/70">{t("history.emptyBody")}</p>
            <Link to="/scan" className="mt-4">
              <Button>📷 {t("dashboard.scan.button")}</Button>
            </Link>
          </div>
        )}

        {state.status === "ready" && state.scans.length > 0 && (
          <ul className="mt-2 space-y-3">
            {state.scans.map((s) => {
              const style = styleFor(s.prediction);
              const expert = expertByScan[s.id];
              return (
                <li key={s.id} className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
                  <div className="flex items-center gap-4">
                    <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-lg ${style.circle}`}>
                      {style.icon}
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-bold text-shield-950">
                        {scanLabel(t, s.prediction)}
                        {s.is_demo && (
                          <span className="ml-2 rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold uppercase text-turmeric-600">
                            {t("history.demoBadge")}
                          </span>
                        )}
                      </p>
                      <p className="text-xs text-shield-700/70">{s.created_at ? dateTime(s.created_at) : s.date}</p>
                    </div>
                    <span className="font-mono text-sm font-semibold text-shield-800/70">
                      {s.confidence && s.prediction !== "retake" ? `${Math.round(s.confidence * 100)}%` : "—"}
                    </span>
                  </div>
                  {expert && <ExpertNote query={expert} />}
                </li>
              );
            })}
          </ul>
        )}
      </main>

      <BottomNav />
    </div>
  );
}


function ExpertNote({ query }) {
  const { t } = useI18n();

  if (query.status !== "answered") {
    return (
      <p className="mt-3 rounded-xl bg-turmeric-500/10 px-3 py-2 text-sm font-semibold text-shield-900">
        ⏳ {t("expert.pending")}
      </p>
    );
  }

  return (
    <div className="mt-3 rounded-xl border border-shield-600/30 bg-shield-100 p-3">
      <p className="text-xs font-bold uppercase tracking-wide text-shield-700/70">👩‍🌾 {t("expert.answered")}</p>
      <p className="mt-1 text-sm font-bold text-shield-950">
        {t(`expert.label.${query.expert_label}`)}
        {query.expert_disease && ` — ${query.expert_disease}`}
      </p>
      <p className="mt-1 whitespace-pre-line text-sm text-shield-800/90">{query.expert_reply}</p>
      <p className="mt-1 text-xs text-shield-700/70">— {query.expert_name}</p>
    </div>
  );
}
