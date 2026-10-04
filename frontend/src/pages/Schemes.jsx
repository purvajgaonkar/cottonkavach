import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { MESSAGES } from "../i18n/messages";
import { api } from "../services/api";

const SCHEME_ICON = {
  pmfby: "🛡",
  pmkisan: "💵",
  cci_msp: "🏛",
  kcc: "💳",
  soil_health: "🧪",
  pmksy_drip: "💧",
  namo_shetkari: "💵",
  mahadbt: "🚜",
  crop_relief: "🌧",
  apghat: "🤝",
};

export default function Schemes() {
  const { userId } = useApp();
  const { t } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api
      .getSchemes(userId)
      .then((data) => setState({ status: "ready", data }))
      .catch(() => setState({ status: "error" }));
  }, [userId]);

  const data = state.data;
  const relevant = data?.schemes.filter((s) => s.reasons.length > 0) ?? [];
  const others = data?.schemes.filter((s) => s.reasons.length === 0) ?? [];

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">

      <PageHero
        image="farmers-field.webp"
        icon="🏛"
        title={t("schemes.title")}
        subtitle={`${t("schemes.subtitle")} ${data?.state_schemes_included ? t("schemes.stateIncluded") : ""}`}
      />

      <main className="container-px mx-auto max-w-3xl">

        {/* Crop damage → claim evidence pack */}
        <section className="mt-6 flex items-start gap-4 rounded-xl2 bg-alert-500 p-5 text-cotton-50 shadow-soft">
          <span className="text-3xl">⏱</span>
          <div className="flex-1">
            <h2 className="font-display text-lg font-semibold">{t("schemes.claimTitle")}</h2>
            <p className="mt-1 text-sm text-cotton-50/90">{t("schemes.claimBody")}</p>
            <Link
              to="/claim"
              className="mt-3 inline-block rounded-full bg-cotton-50 px-4 py-2 text-sm font-bold text-alert-500"
            >
              📸 {t("schemes.claimButton")}
            </Link>
          </div>
        </section>

        {state.status === "loading" && <div className="mt-6 h-64 animate-pulseSoft rounded-xl2 bg-shield-100" />}

        {state.status === "error" && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-5 text-sm font-semibold text-shield-900">
            ⚠️ {t("schemes.loadError")}
          </p>
        )}

        {relevant.length > 0 && (
          <section className="mt-8">
            <h2 className="font-display text-xl font-semibold text-shield-950">⭐ {t("schemes.forYouNow")}</h2>
            <div className="mt-3 space-y-3">
              {relevant.map((scheme) => (
                <SchemeCard key={scheme.id} scheme={scheme} inMaharashtra={data.state_schemes_included} highlighted />
              ))}
            </div>
          </section>
        )}

        {others.length > 0 && (
          <section className="mt-8 space-y-3">
            {others.map((scheme) => (
              <SchemeCard key={scheme.id} scheme={scheme} inMaharashtra={data.state_schemes_included} />
            ))}
          </section>
        )}

        {data && (
          <section className="mt-8">
            <h2 className="font-display text-xl font-semibold text-shield-950">📞 {t("schemes.helplines")}</h2>
            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              {data.helplines.map((h) => (
                <a
                  key={h.id}
                  href={`tel:${h.number.replace(/-/g, "")}`}
                  className="flex items-center justify-between gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card hover:border-shield-700"
                >
                  <span className="min-w-0">
                    <span className="block text-sm text-shield-800/80">{t(`helpline.${h.id}`)}</span>
                    <span className="block text-xl font-bold tabular-nums text-shield-950">{h.number}</span>
                  </span>
                  <span className="shrink-0 rounded-full bg-shield-900 px-3 py-2 text-sm font-bold text-cotton-50">
                    📞 {t("schemes.call")}
                  </span>
                </a>
              ))}
            </div>
          </section>
        )}

        <p className="mt-8 flex items-start gap-2 text-xs leading-relaxed text-shield-800/60">
          <span>🛡</span>
          <span>{t("schemes.disclaimer")}</span>
        </p>
      </main>

      <BottomNav />
    </div>
  );
}


function SchemeCard({ scheme, inMaharashtra, highlighted = false }) {
  const { t } = useI18n();
  const isState = scheme.scope === "maharashtra";
  // Some central schemes are applied for differently in Maharashtra.
  const howKey =
    inMaharashtra && MESSAGES.en[`scheme.${scheme.id}.howMh`]
      ? `scheme.${scheme.id}.howMh`
      : `scheme.${scheme.id}.how`;

  return (
    <article
      className={`rounded-xl2 border-2 p-5 ${
        highlighted ? "border-turmeric-500/50 bg-turmeric-500/5" : "border-shield-100 bg-cotton-50 shadow-card"
      }`}
    >
      <div className="flex items-start gap-3">
        <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xl">
          {SCHEME_ICON[scheme.id]}
        </span>
        <div className="min-w-0 flex-1">
          <h3 className="font-body text-base font-bold leading-snug text-shield-950">{t(`scheme.${scheme.id}.name`)}</h3>
          {isState && (
            <span className="mt-1 inline-block rounded-full bg-shield-100 px-2 py-0.5 text-[11px] font-bold text-shield-800">
              📍 {t("schemes.stateBadge")}
            </span>
          )}
        </div>
      </div>

      {scheme.reasons.map((reason) => (
        <p key={reason} className="mt-3 rounded-xl bg-turmeric-500/15 px-3 py-2 text-sm font-semibold text-shield-950">
          👉 {t(`schemeReason.${reason}`)}
        </p>
      ))}

      <h4 className="mt-4 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("schemes.benefit")}</h4>
      <p className="mt-1 text-sm leading-relaxed text-shield-800/90">{t(`scheme.${scheme.id}.benefit`)}</p>

      <h4 className="mt-3 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("schemes.how")}</h4>
      <p className="mt-1 text-sm leading-relaxed text-shield-800/90">{t(howKey)}</p>

      {scheme.url && (
        <a
          href={scheme.url}
          target="_blank"
          rel="noreferrer"
          className="mt-3 inline-block text-sm font-semibold text-shield-700 underline underline-offset-2"
        >
          🔗 {t("schemes.website")}: {scheme.url.replace("https://", "")}
        </a>
      )}
    </article>
  );
}
