import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import AskExpert from "../components/AskExpert";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import PageHero from "../components/PageHero";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES } from "../i18n/messages";
import { api } from "../services/api";
import { canSpeak, speakText } from "../voice/speech";

const LEVEL_STYLE = {
  strong: "bg-alert-500 text-cotton-50",
  possible: "bg-turmeric-500 text-shield-950",
  unlikely: "bg-shield-100 text-shield-800",
};

function DoseLine({ label, value }) {
  return (
    <div className="flex justify-between gap-3 text-xs">
      <span className="text-shield-700/80">{label}</span>
      <span className="text-right font-semibold text-shield-950">{value}</span>
    </div>
  );
}

/** IPM practices always; registered products only once the problem is confirmed. */
function CureAdvice({ condition, checkId }) {
  const { userId } = useApp();
  const { t, lang } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api
      .cureAdvice(userId, condition, lang, checkId)
      .then((data) => setState({ status: "ready", data }))
      .catch(() => setState({ status: "error" }));
  }, [userId, condition, lang, checkId]);

  if (state.status === "loading") return <p className="mt-3 text-sm text-shield-700/70">{t("cure.loading")}</p>;
  if (state.status === "error") return <p className="mt-3 text-sm font-semibold text-alert-500">{t("cure.error")}</p>;
  const d = state.data;

  return (
    <div className="mt-4 space-y-4 border-t border-shield-100 pt-4">
      <div>
        <p className="text-sm font-bold text-shield-950">🌱 {t("cure.ipmTitle")}</p>
        <ul className="mt-2 space-y-1.5 text-sm leading-relaxed text-shield-900">
          {d.ipm.map((step) => (
            <li key={step}>• {step}</li>
          ))}
        </ul>
        <a href={d.ipm_source.url} target="_blank" rel="noreferrer" className="mt-1 inline-block text-[11px] text-shield-700/70 underline underline-offset-2">
          {t("cure.ipmSource", { pages: d.ipm_source.pages.join(", ") })}
        </a>
      </div>

      {d.note && <p className="rounded-lg bg-shield-100 px-3 py-2 text-xs text-shield-900">ℹ️ {d.note}</p>}

      {d.unlocked ? (
        <div>
          <p className="text-sm font-bold text-shield-950">🧪 {t("cure.optionsTitle")}</p>
          <p className="mt-0.5 text-[11px] text-shield-700/70">{t(`cure.reason.${d.unlock_reason}`)} {t("cure.optionsSource")}</p>
          <div className="mt-2 space-y-2">
            {d.options.map((o) => (
              <div key={`${o.product}-${o.page}`} className="rounded-xl border border-shield-100 bg-white p-3">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${o.type === "bio" ? "bg-shield-600 text-cotton-50" : "bg-shield-100 text-shield-800"}`}>
                    {o.type === "bio" ? `🌿 ${t("cure.bio")}` : t("cure.chemical")}
                  </span>
                  <span className="rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold text-shield-900">{t(`cure.${o.use}`)}</span>
                </div>
                <p className="mt-1.5 text-sm font-bold text-shield-950">{o.product}</p>
                <p className="text-xs text-shield-800/80">{t("cure.for", { target: o.registered_for })}</p>
                <div className="mt-2 space-y-0.5">
                  {o.dose ? (
                    <>
                      {o.dose.ai && <DoseLine label={t("cure.ai")} value={o.dose.ai} />}
                      {o.dose.product && <DoseLine label={t("cure.product")} value={o.dose.product} />}
                      {o.dose.water && <DoseLine label={t("cure.water")} value={o.dose.water} />}
                      {o.dose.seed && <DoseLine label={t("cure.seedDose")} value={o.dose.seed} />}
                    </>
                  ) : (
                    <p className="text-xs font-semibold text-shield-800">{t("cure.seePage")}</p>
                  )}
                </div>
                {o.waiting_days != null && <p className="mt-1.5 text-xs font-semibold text-alert-500">⏱ {t("cure.waiting", { days: o.waiting_days })}</p>}
                <a href={o.url} target="_blank" rel="noreferrer" className="mt-1.5 inline-block text-[11px] text-shield-700/80 underline underline-offset-2">
                  📄 {t("cure.page", { page: o.page })}
                </a>
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs font-bold text-shield-950">{t("cure.rulesTitle")}</p>
          <ul className="mt-1 space-y-1 text-xs leading-relaxed text-shield-900">
            {d.rules.map((rule) => (
              <li key={rule}>⚠️ {rule}</li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="rounded-lg border border-turmeric-500/40 bg-turmeric-500/10 px-3 py-2 text-xs text-shield-900">
          🔒 {d.registered_count ? t("cure.locked", { n: d.registered_count }) : t("cure.lockedNone")}
        </p>
      )}

      <p className="rounded-lg bg-alert-500/10 px-3 py-2 text-[11px] font-semibold leading-relaxed text-alert-500">🧪 {t("cure.demo")}</p>
    </div>
  );
}

function ConditionCard({ item, checkId }) {
  const { t } = useI18n();
  const [showCure, setShowCure] = useState(false);
  return (
    <section className="rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
      <div className="flex flex-wrap items-center gap-2">
        <span className={`rounded-full px-2.5 py-1 text-xs font-bold ${LEVEL_STYLE[item.level]}`}>{t(`sym.level.${item.level}`)}</span>
        <span className="rounded-full bg-shield-100 px-2.5 py-1 text-xs font-semibold text-shield-800">{t(`sym.kind.${item.kind}`)}</span>
      </div>
      <h2 className="mt-3 font-display text-xl font-semibold text-shield-950">{item.name}</h2>

      {item.reasons.length > 0 && (
        <>
          <p className="mt-3 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("sym.why")}</p>
          <ul className="mt-1 space-y-1 text-sm text-shield-900">
            {item.reasons.map((r) => (
              <li key={r}>✓ {r}</li>
            ))}
          </ul>
        </>
      )}
      {item.against.length > 0 && (
        <>
          <p className="mt-3 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("sym.against")}</p>
          <ul className="mt-1 space-y-1 text-sm text-shield-800/70">
            {item.against.map((r) => (
              <li key={r}>✗ {r}</li>
            ))}
          </ul>
        </>
      )}

      <p className="mt-3 text-xs font-bold uppercase tracking-wide text-shield-700/70">{t("sym.whatToDo")}</p>
      <p className="mt-1 text-sm leading-relaxed text-shield-900">{item.next_steps}</p>

      <button
        type="button"
        onClick={() => setShowCure((v) => !v)}
        className="mt-4 w-full rounded-xl bg-shield-900 py-2.5 text-sm font-bold text-cotton-50"
      >
        {showCure ? t("cure.hide") : `💊 ${t("cure.show")}`}
      </button>
      {showCure && <CureAdvice condition={item.condition} checkId={checkId} />}

      <p className="mt-3 text-[11px] text-shield-700/70">
        {item.sources.map((s) => (
          <a key={s.page} href={s.url} target="_blank" rel="noreferrer" className="mr-2 underline underline-offset-2">
            {t("sym.source", { title: s.title, page: s.page })}
          </a>
        ))}
      </p>
    </section>
  );
}

const CONFIDENCE_STYLE = {
  high: "bg-shield-900 text-cotton-50",
  medium: "bg-turmeric-500 text-shield-950",
  low: "bg-alert-500 text-cotton-50",
};

/** The photo result and the description side by side, and what they mean together. */
function CombinedCard({ combined, scanId, imageUrl, checkId }) {
  const { t } = useI18n();
  const photoName = combined.photo.label === "retake" ? t("disease.retake") : t(`disease.${combined.photo.label}`);
  const symName = combined.symptoms.name ?? t("sym.noClear");
  const sentence = t(`sym.verdict.${combined.verdict}`, {
    name: combined.condition ? t(`disease.${combined.condition}`) : symName,
    photo: photoName,
    sym: symName,
  });

  return (
    <>
      <section className="mt-6 rounded-xl2 border-2 border-shield-700/20 bg-cotton-50 p-5 shadow-soft">
        <div className="flex items-center justify-between gap-3">
          <h2 className="font-display text-xl font-semibold text-shield-950">⚖️ {t("sym.combinedTitle")}</h2>
          <span className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-bold ${CONFIDENCE_STYLE[combined.confidence]}`}>
            {t(`sym.confidence.${combined.confidence}`)}
          </span>
        </div>
        <div className="mt-4 grid grid-cols-2 gap-3">
          <div className="rounded-xl bg-shield-100 p-3">
            <p className="text-[11px] font-bold uppercase tracking-wide text-shield-700/70">📷 {t("sym.photoSaid")}</p>
            <p className="mt-1 text-sm font-bold text-shield-950">{photoName}</p>
            {combined.photo.label !== "retake" && (
              <p className="text-xs text-shield-700/80">{Math.round(combined.photo.confidence * 100)}%</p>
            )}
          </div>
          <div className="rounded-xl bg-shield-100 p-3">
            <p className="text-[11px] font-bold uppercase tracking-wide text-shield-700/70">🗣 {t("sym.youSaid")}</p>
            <p className="mt-1 text-sm font-bold text-shield-950">{symName}</p>
            {combined.symptoms.level && <p className="text-xs text-shield-700/80">{t(`sym.level.${combined.symptoms.level}`)}</p>}
          </div>
        </div>
        <p className="mt-4 text-[15px] leading-relaxed text-shield-950">{sentence}</p>
        <p className={`mt-3 rounded-lg px-3 py-2 text-sm font-semibold ${combined.needs_expert ? "bg-turmeric-500/15 text-shield-900" : "bg-shield-100 text-shield-900"}`}>
          {combined.needs_expert ? `👩‍🌾 ${t("sym.expertNeeded")}` : `✅ ${t("sym.expertOptional")}`}
        </p>
      </section>
      {scanId && imageUrl && (
        <AskExpert scanId={scanId} imageUrl={imageUrl} unsure={combined.needs_expert} symptomCheckId={checkId} />
      )}
    </>
  );
}

export default function SymptomCheck() {
  const { userId } = useApp();
  const { t, lang } = useI18n();
  const location = useLocation();
  const scanId = location.state?.scanId ?? null;
  const imageUrl = location.state?.imageUrl ?? null;
  const locale = LANGUAGES.find((l) => l.code === lang)?.locale ?? "en-IN";

  const [groups, setGroups] = useState([]);
  const [description, setDescription] = useState("");
  const [step, setStep] = useState(null); // last API response
  const [asked, setAsked] = useState(0);
  const [group, setGroup] = useState(null); // what the farmer tapped, if they did
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const stopRef = useRef(() => {});

  useEffect(() => {
    api.symptomGroups(lang).then(setGroups).catch(() => {});
  }, [lang]);

  useEffect(() => () => stopRef.current(), []);

  async function send(body) {
    setBusy(true);
    setError(false);
    stopRef.current();
    try {
      const result = await api.symptomCheck(userId, { lang, scan_id: scanId, ...body });
      setStep(result);
      if (result.question && canSpeak) stopRef.current = speakText(result.question.text, locale);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  function start(picked) {
    setAsked(0);
    setGroup(picked);
    send(picked ? { group: picked } : { description: description.trim(), extract: true });
  }

  function answer(value) {
    const next = asked + 1;
    setAsked(next);
    send({
      check_id: step.check_id,
      group,
      answers: { ...step.answers, [step.question.feature]: value },
      questions_asked: next,
    });
  }

  function reset() {
    stopRef.current();
    setStep(null);
    setAsked(0);
    setGroup(null);
    setDescription("");
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="cotton-crop.webp" icon="🗣" title={t("sym.title")} subtitle={t("sym.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        {scanId && !step && <p className="mt-6 rounded-xl2 bg-shield-100 p-4 text-sm text-shield-900">📷 {t("sym.fromScan")}</p>}
        {error && <p className="mt-6 rounded-xl2 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">⚠️ {t("sym.error")}</p>}

        {/* 1. Describe, or pick what you see most */}
        {!step && (
          <>
            <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
              <div className="flex items-center justify-between gap-3">
                <label htmlFor="sym-text" className="text-sm font-bold text-shield-950">
                  {t("sym.describeLabel")}
                </label>
                <VoiceButton onText={(heard) => setDescription((d) => (d ? `${d} ${heard}` : heard))} />
              </div>
              <textarea
                id="sym-text"
                rows={4}
                maxLength={1000}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder={t("sym.placeholder")}
                className="mt-3 w-full rounded-xl border-2 border-shield-100 bg-white px-3 py-2.5 text-[15px] outline-none focus:border-shield-700"
              />
              <Button className="mt-3 w-full" disabled={busy || description.trim().length < 3} onClick={() => start(null)}>
                {busy ? t("sym.checking") : `🔍 ${t("sym.check")}`}
              </Button>
            </section>

            <h2 className="mt-8 text-sm font-bold uppercase tracking-wide text-shield-700">{t("sym.orPick")}</h2>
            <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
              {groups.map((g) => (
                <button
                  key={g.id}
                  type="button"
                  disabled={busy}
                  onClick={() => start(g.id)}
                  className="flex items-center gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 text-left text-sm font-semibold text-shield-900 shadow-card transition active:scale-[0.98] disabled:opacity-50"
                >
                  <span className="text-2xl">{g.icon}</span>
                  {g.text}
                </button>
              ))}
            </div>
          </>
        )}

        {/* 2. What we understood */}
        {step && step.extracted_by !== "none" && asked === 0 && (
          <section className="mt-6 rounded-xl2 bg-shield-100 p-4">
            <p className="text-xs font-bold uppercase tracking-wide text-shield-700">
              {t("sym.heard")} · {t(step.extracted_by === "ai" ? "sym.byAi" : "sym.byKeywords")}
            </p>
            {step.heard.length ? (
              <ul className="mt-2 space-y-1 text-sm text-shield-900">
                {step.heard.map((h) => (
                  <li key={h.feature}>
                    {h.answer === "yes" ? "✓" : "✗"} {h.text}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-1 text-sm text-shield-800">{t("sym.heardNone")}</p>
            )}
          </section>
        )}

        {/* 3. Next question */}
        {step?.question && (
          <section className="mt-6 rounded-xl2 border-2 border-turmeric-500/50 bg-turmeric-500/10 p-5">
            <div className="flex items-center justify-between gap-3">
              <p className="text-xs font-bold uppercase tracking-wide text-shield-700">{t("sym.question", { n: asked + 1 })}</p>
              {canSpeak && (
                <button
                  type="button"
                  onClick={() => {
                    stopRef.current();
                    stopRef.current = speakText(step.question.text, locale);
                  }}
                  className="rounded-full bg-cotton-50 px-3 py-1 text-xs font-bold text-shield-800"
                >
                  🔊 {t("sym.listen")}
                </button>
              )}
            </div>
            <p className="mt-2 text-lg font-semibold leading-snug text-shield-950">{step.question.text}</p>
            <div className="mt-4 grid grid-cols-3 gap-2">
              {[
                ["yes", "bg-shield-900 text-cotton-50"],
                ["no", "bg-cotton-50 text-shield-900 border-2 border-shield-100"],
                ["unsure", "bg-cotton-50 text-shield-700 border-2 border-shield-100"],
              ].map(([value, style]) => (
                <button
                  key={value}
                  type="button"
                  disabled={busy}
                  onClick={() => answer(value)}
                  className={`rounded-xl py-3 text-base font-bold disabled:opacity-50 ${style}`}
                >
                  {t(`sym.${value}`)}
                </button>
              ))}
            </div>
          </section>
        )}

        {/* 4. Result */}
        {step?.done && (
          <>
            {step.combined && <CombinedCard combined={step.combined} scanId={scanId} imageUrl={imageUrl} checkId={step.check_id} />}
            <h2 className="mt-8 font-display text-2xl font-semibold text-shield-950">{t("sym.resultTitle")}</h2>
            {step.no_clear_match ? (
              <div className="mt-3 rounded-xl2 border border-turmeric-500/40 bg-turmeric-500/10 p-5 text-sm text-shield-900">
                <p>❓ {t("sym.noMatch")}</p>
                <a href="tel:18001801551" className="mt-3 inline-block rounded-full bg-shield-900 px-4 py-2 text-sm font-bold text-cotton-50">
                  📞 {t("sym.callKcc")}
                </a>
              </div>
            ) : (
              <div className="mt-3 space-y-4">
                {step.ranking.map((item) => (
                  <ConditionCard key={item.condition} item={item} checkId={step.check_id} />
                ))}
              </div>
            )}
            <p className="mt-4 rounded-xl2 bg-shield-100/60 p-4 text-xs leading-relaxed text-shield-800">🛡 {t("sym.secondOpinion")}</p>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <Button variant="secondary" onClick={reset}>
                ↺ {t("sym.again")}
              </Button>
              <Link to="/scan">
                <Button className="w-full">📷 {t("sym.scan")}</Button>
              </Link>
            </div>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
