import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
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

function ConditionCard({ item }) {
  const { t } = useI18n();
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

export default function SymptomCheck() {
  const { userId } = useApp();
  const { t, lang } = useI18n();
  const location = useLocation();
  const scanId = location.state?.scanId ?? null;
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
                  <ConditionCard key={item.condition} item={item} />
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
