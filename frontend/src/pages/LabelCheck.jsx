import { useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import VoiceButton from "../components/VoiceButton";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

const TONE = {
  banned: "border-alert-500/40 bg-alert-500/10 text-alert-500",
  banned_except_export: "border-alert-500/40 bg-alert-500/10 text-alert-500",
  withdrawn: "border-alert-500/40 bg-alert-500/10 text-alert-500",
  refused: "border-alert-500/40 bg-alert-500/10 text-alert-500",
  registered_other_crops: "border-turmeric-500/50 bg-turmeric-500/10 text-shield-900",
  restricted: "border-turmeric-500/50 bg-turmeric-500/10 text-shield-900",
  not_found: "border-turmeric-500/50 bg-turmeric-500/10 text-shield-900",
  registered_cotton: "border-shield-600/30 bg-shield-100 text-shield-900",
};
const ICON = { registered_cotton: "✅", registered_other_crops: "⚠️", restricted: "⚠️", not_found: "❓" };
const SEED_CHECKS = ["label.check1", "label.check2", "label.check3", "label.check4", "label.check5", "label.check6", "label.check7"];

function CheckForm({ placeholder, onCheck, busy }) {
  const { t } = useI18n();
  const [text, setText] = useState("");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onCheck(text);
      }}
      className="mt-3 flex items-center gap-2"
    >
      <VoiceButton onText={(heard) => setText(heard)} />
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder={placeholder}
        maxLength={300}
        className="min-w-0 flex-1 rounded-full border-2 border-shield-100 bg-white px-4 py-2.5 text-[15px] outline-none focus:border-shield-700"
      />
      <button type="submit" disabled={busy || text.trim().length < 2} className="shrink-0 rounded-full bg-shield-900 px-4 py-2.5 text-sm font-bold text-cotton-50 disabled:opacity-40">
        {busy ? t("label.checking") : t("label.check")}
      </button>
    </form>
  );
}

function PesticideCheck() {
  const { t } = useI18n();
  const [state, setState] = useState({ status: "idle" });

  async function check(text) {
    setState({ status: "busy" });
    try {
      setState({ status: "done", result: await api.checkPesticideLabel(text) });
    } catch {
      setState({ status: "error" });
    }
  }

  const result = state.result;
  const anyBad = result?.ingredients.some((i) => ["banned", "banned_except_export", "withdrawn", "refused"].includes(i.status));

  return (
    <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
      <p className="text-sm leading-relaxed text-shield-800">{t("label.pesticideHow")}</p>
      <CheckForm placeholder={t("label.pesticidePlaceholder")} onCheck={check} busy={state.status === "busy"} />
      {state.status === "error" && <p className="mt-3 text-sm font-semibold text-alert-500">{t("label.error")}</p>}

      {result && (
        <div className="mt-4 space-y-3">
          {result.ingredients.map((i) => {
            // A restriction that applies to cotton outweighs "registered for cotton".
            const shown = i.restricted?.affects_cotton && i.status === "registered_cotton" ? "restricted" : i.status;
            return (
            <div key={i.query} className={`rounded-xl2 border p-4 ${TONE[shown]}`}>
              <p className="font-bold">
                {ICON[shown] ?? "⛔"} {i.name}
              </p>
              <p className="mt-1 text-sm font-semibold">{t(`label.status.${i.status}`)}</p>
              {i.restricted && <p className="mt-1 text-sm text-shield-900">⚠️ {t("label.restrictedNote", { note: i.restricted.note })}</p>}
              {i.cotton_products?.length > 0 && (
                <details className="mt-2 text-xs text-shield-800">
                  <summary className="cursor-pointer font-semibold">{t("label.products")}</summary>
                  <ul className="mt-1 list-disc pl-5">
                    {i.cotton_products.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </details>
              )}
            </div>
            );
          })}
          <p className="text-xs leading-relaxed text-shield-800/80">ℹ️ {t("label.notAdvice")}</p>
          <p className="text-[11px] text-shield-700/70">
            <a href={result.source.url} target="_blank" rel="noreferrer" className="underline underline-offset-2">
              {t("label.source", { date: result.source.updated })}
            </a>
          </p>
          {anyBad && (
            <Link to="/help" className="inline-block rounded-full bg-alert-500 px-4 py-2 text-sm font-bold text-cotton-50">
              🆘 {t("label.report")}
            </Link>
          )}
        </div>
      )}
    </section>
  );
}

function SeedCheck() {
  const { t } = useI18n();
  const [state, setState] = useState({ status: "idle" });

  async function check(text) {
    setState({ status: "busy" });
    try {
      setState({ status: "done", result: await api.checkSeedLabel(text) });
    } catch {
      setState({ status: "error" });
    }
  }

  return (
    <>
      <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
        <p className="text-sm leading-relaxed text-shield-800">{t("label.seedHow")}</p>
        <CheckForm placeholder={t("label.seedPlaceholder")} onCheck={check} busy={state.status === "busy"} />
        {state.status === "error" && <p className="mt-3 text-sm font-semibold text-alert-500">{t("label.error")}</p>}
        {state.result &&
          (state.result.illegal_ht ? (
            <div className="mt-4 rounded-xl2 border border-alert-500/40 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">
              ⛔ {t("label.seedIllegal", { word: state.result.matched })}
              <Link to="/help" className="mt-3 block w-fit rounded-full bg-alert-500 px-4 py-2 text-cotton-50">
                🆘 {t("label.report")}
              </Link>
            </div>
          ) : (
            <p className="mt-4 rounded-xl2 bg-shield-100 p-4 text-sm font-semibold text-shield-900">✅ {t("label.seedOk")}</p>
          ))}
      </section>

      <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
        <h2 className="font-display text-lg font-semibold text-shield-950">📋 {t("label.checklistTitle")}</h2>
        <ul className="mt-3 space-y-2 text-sm text-shield-900">
          {SEED_CHECKS.map((key) => (
            <li key={key} className="flex gap-2">
              <span>☑️</span>
              {t(key)}
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}

export default function LabelCheck() {
  const { t } = useI18n();
  const [tab, setTab] = useState("pesticide");

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="cotton-crop.webp" icon="🔍" title={t("label.title")} subtitle={t("label.subtitle")} />
      <main className="container-px mx-auto max-w-3xl">
        <div className="mt-6 grid grid-cols-2 gap-2 rounded-full bg-shield-100 p-1">
          {["pesticide", "seed"].map((key) => (
            <button
              key={key}
              type="button"
              onClick={() => setTab(key)}
              aria-pressed={tab === key}
              className={`rounded-full py-2.5 text-sm font-bold ${tab === key ? "bg-shield-900 text-cotton-50" : "text-shield-800"}`}
            >
              {key === "pesticide" ? `🧪 ${t("label.tabPesticide")}` : `🌱 ${t("label.tabSeed")}`}
            </button>
          ))}
        </div>
        {tab === "pesticide" ? <PesticideCheck /> : <SeedCheck />}
      </main>
      <BottomNav />
    </div>
  );
}
