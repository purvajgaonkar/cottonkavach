import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES } from "../i18n/messages";
import { api } from "../services/api";
import { canSpeak, speakText } from "../voice/speech";

const AUTO_READ_KEY = "kk_sahayak_autoread";
const SUGGESTIONS = ["sahayak.suggest1", "sahayak.suggest2", "sahayak.suggest3", "sahayak.suggest4"];
const CITATION = /\[((?:[SF]\d+)(?:\s*,\s*[SF]\d+)*)\]/g;

function readAutoRead() {
  try {
    return localStorage.getItem(AUTO_READ_KEY) === "1";
  } catch {
    return false;
  }
}

/** Answer text with [S1]-style markers shown as small numbered source chips. */
function AnswerText({ text, sources }) {
  const number = Object.fromEntries(sources.map((s, i) => [s.id, i + 1]));
  const parts = text.split(CITATION);
  return (
    <p className="whitespace-pre-line text-[15px] leading-relaxed text-shield-950">
      {parts.map((part, i) =>
        i % 2 === 0 ? (
          <Fragment key={i}>{part}</Fragment>
        ) : (
          part
            .split(/\s*,\s*/)
            .filter((id) => number[id])
            .map((id) => (
              <sup key={`${i}-${id}`} className="ml-0.5 rounded bg-shield-100 px-1 text-[10px] font-bold text-shield-800">
                {number[id]}
              </sup>
            ))
        )
      )}
    </p>
  );
}

function Sources({ sources }) {
  const { t } = useI18n();
  if (!sources.length) return null;
  return (
    <div className="mt-3 border-t border-shield-100 pt-2">
      <p className="text-[11px] font-bold uppercase tracking-wide text-shield-700/70">{t("sahayak.sources")}</p>
      <ol className="mt-1 space-y-1">
        {sources.map((s, i) => {
          const label = [s.title, s.kind === "farm" ? s.publisher : null, s.page ? t("sahayak.page", { page: s.page }) : null]
            .filter(Boolean)
            .join(" · ");
          return (
            <li key={s.id} className="flex gap-1.5 text-xs text-shield-800">
              <span className="font-bold">{i + 1}.</span>
              <span className="min-w-0">
                {s.url ? (
                  <a href={s.url} target="_blank" rel="noreferrer" className="underline underline-offset-2">
                    {label}
                  </a>
                ) : (
                  label
                )}
                {s.kind !== "farm" && s.publisher && <span className="block text-[11px] text-shield-700/70">{s.publisher}</span>}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function AssistantMessage({ message, speaking, onSpeak }) {
  const { t } = useI18n();
  const notice = message.notice ?? (message.mode === "search" ? "no_api_key" : null);
  return (
    <div className="mr-6 rounded-2xl rounded-tl-sm border border-shield-100 bg-cotton-50 p-4 shadow-card">
      {notice && (
        <p className="mb-2 rounded-lg bg-turmeric-500/10 px-3 py-2 text-xs font-semibold text-shield-800">
          ℹ️ {t(notice === "ai_unavailable" ? "sahayak.aiUnavailable" : "sahayak.searchMode")}
        </p>
      )}
      {message.text ? <AnswerText text={message.text} sources={message.sources} /> : <p className="text-sm text-shield-800">{t("sahayak.noMatch")}</p>}

      {message.needs_expert && (
        <div className="mt-3 rounded-xl bg-turmeric-500/15 p-3 text-sm text-shield-900">
          <p className="font-bold">⚠️ {t("sahayak.unsureTitle")}</p>
          <p className="mt-0.5">{t("sahayak.unsureBody")}</p>
          <div className="mt-2 flex flex-wrap gap-2">
            <a href="tel:18001801551" className="rounded-full bg-shield-900 px-3 py-1.5 text-xs font-bold text-cotton-50">
              📞 {t("sahayak.callKcc")}
            </a>
            <Link to="/help" className="rounded-full bg-cotton-50 px-3 py-1.5 text-xs font-bold text-shield-900">
              🆘 {t("dashboard.actions.help")}
            </Link>
          </div>
        </div>
      )}

      <Sources sources={message.sources} />

      {canSpeak && message.text && (
        <button
          type="button"
          onClick={onSpeak}
          className={`mt-3 inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-bold ${
            speaking ? "bg-alert-500 text-cotton-50" : "bg-shield-100 text-shield-800"
          }`}
        >
          {speaking ? `⏹ ${t("sahayak.stop")}` : `🔊 ${t("sahayak.listen")}`}
        </button>
      )}
    </div>
  );
}

export default function Sahayak() {
  const { userId } = useApp();
  const { t, lang } = useI18n();
  const location = useLocation();
  const navigate = useNavigate();
  const locale = LANGUAGES.find((l) => l.code === lang)?.locale ?? "en-IN";

  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [autoRead, setAutoRead] = useState(readAutoRead);
  const [speakingId, setSpeakingId] = useState(null);
  const stopRef = useRef(() => {});
  const endRef = useRef(null);
  const askedFromVoice = useRef(false);
  // `busy` in a closure can be stale (the voice button keeps the ask it was
  // started with), so the one-question-at-a-time check uses a ref.
  const busyRef = useRef(false);

  useEffect(() => {
    api.sahayakMessages(userId).then(setMessages).catch(() => {});
  }, [userId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, busy]);

  // Stop talking when leaving the page.
  useEffect(() => () => stopRef.current(), []);

  const speak = useCallback(
    (message) => {
      stopRef.current();
      if (speakingId === message.id) {
        setSpeakingId(null);
        return;
      }
      setSpeakingId(message.id);
      stopRef.current = speakText(message.text, locale, () => setSpeakingId((id) => (id === message.id ? null : id)));
    },
    [locale, speakingId]
  );

  const ask = useCallback(
    async (question) => {
      const text = question.trim();
      if (text.length < 2 || busyRef.current) return;
      busyRef.current = true;
      stopRef.current();
      setError("");
      setDraft("");
      setBusy(true);
      setMessages((list) => [...list, { id: `local-${Date.now()}`, role: "user", text }]);
      try {
        const answer = await api.sahayakAsk(userId, text, lang);
        setMessages((list) => [...list, answer]);
        if (autoRead && answer.text) {
          setSpeakingId(answer.id);
          stopRef.current = speakText(answer.text, locale, () => setSpeakingId(null));
        }
      } catch {
        setError(t("sahayak.error"));
      } finally {
        busyRef.current = false;
        setBusy(false);
      }
    },
    [autoRead, lang, locale, t, userId]
  );

  // A question spoken to the voice button that wasn't a page name lands here.
  useEffect(() => {
    const question = location.state?.ask;
    if (question && !askedFromVoice.current) {
      askedFromVoice.current = true;
      navigate(location.pathname, { replace: true, state: null });
      ask(question);
    }
  }, [ask, location.pathname, location.state, navigate]);

  function toggleAutoRead() {
    setAutoRead((on) => {
      try {
        localStorage.setItem(AUTO_READ_KEY, on ? "0" : "1");
      } catch {
        // Not remembered on this phone.
      }
      if (on) stopRef.current();
      return !on;
    });
  }

  async function clearChat() {
    stopRef.current();
    await api.sahayakClear(userId).catch(() => {});
    setMessages([]);
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-52">
      <PageHero image="farmer-picking.webp" icon="🌱" title={t("sahayak.title")} subtitle={t("sahayak.subtitle")}>
        <div className="mt-4 flex flex-wrap gap-2">
          {canSpeak && (
            <button
              type="button"
              onClick={toggleAutoRead}
              aria-pressed={autoRead}
              className={`rounded-full px-3 py-1.5 text-xs font-bold backdrop-blur ${
                autoRead ? "bg-turmeric-500 text-shield-950" : "bg-cotton-50/15 text-cotton-50"
              }`}
            >
              🔊 {t("sahayak.autoRead")} {autoRead ? "✓" : ""}
            </button>
          )}
          {messages.length > 0 && (
            <button type="button" onClick={clearChat} className="rounded-full bg-cotton-50/15 px-3 py-1.5 text-xs font-bold text-cotton-50 backdrop-blur">
              🗑 {t("sahayak.clear")}
            </button>
          )}
        </div>
      </PageHero>

      <main className="container-px mx-auto max-w-3xl pt-6">
        {messages.length === 0 && !busy && (
          <section>
            <div className="mr-6 rounded-2xl rounded-tl-sm border border-shield-100 bg-cotton-50 p-4 text-[15px] leading-relaxed text-shield-950 shadow-card">
              🙏 {t("sahayak.greeting")}
            </div>
            <h2 className="mt-6 text-sm font-bold uppercase tracking-wide text-shield-700">{t("sahayak.tryAsking")}</h2>
            <div className="mt-3 flex flex-col gap-2">
              {SUGGESTIONS.map((key) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => ask(t(key))}
                  className="rounded-xl2 border border-shield-100 bg-cotton-50 px-4 py-3 text-left text-sm font-semibold text-shield-900 shadow-card transition active:scale-[0.99]"
                >
                  💬 {t(key)}
                </button>
              ))}
            </div>
          </section>
        )}

        <div className="space-y-4">
          {messages.map((message) =>
            message.role === "user" ? (
              <div key={message.id} className="ml-10 rounded-2xl rounded-tr-sm bg-shield-900 px-4 py-3 text-[15px] text-cotton-50 shadow-card">
                {message.text}
              </div>
            ) : (
              <AssistantMessage key={message.id} message={message} speaking={speakingId === message.id} onSpeak={() => speak(message)} />
            )
          )}
          {busy && (
            <div className="mr-6 flex items-center gap-3 rounded-2xl rounded-tl-sm border border-shield-100 bg-cotton-50 p-4 text-sm text-shield-800 shadow-card">
              <span className="h-3 w-3 animate-pulseSoft rounded-full bg-turmeric-500" />
              {t("sahayak.thinking")}
            </div>
          )}
          {error && <p className="rounded-xl2 bg-alert-500/10 p-3 text-sm font-semibold text-alert-500">⚠️ {error}</p>}
        </div>

        <p className="mt-6 text-center text-[11px] leading-relaxed text-shield-700/70">{t("sahayak.disclaimer")}</p>
        <div ref={endRef} />
      </main>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          ask(draft);
        }}
        className="fixed bottom-[4.6rem] left-0 right-0 z-30 border-t border-shield-100 bg-cotton-50/95 py-3 backdrop-blur"
      >
        <div className="container-px mx-auto flex max-w-3xl items-center gap-2">
          <VoiceButton onText={(heard) => ask(heard)} />
          <input
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder={t("sahayak.placeholder")}
            maxLength={500}
            className="min-w-0 flex-1 rounded-full border border-shield-100 bg-white px-4 py-2.5 text-[15px] text-shield-950 outline-none focus:border-shield-600"
          />
          <button
            type="submit"
            disabled={busy || draft.trim().length < 2}
            className="shrink-0 rounded-full bg-shield-900 px-4 py-2.5 text-sm font-bold text-cotton-50 disabled:opacity-40"
          >
            {t("sahayak.send")}
          </button>
        </div>
      </form>

      <BottomNav />
    </div>
  );
}
