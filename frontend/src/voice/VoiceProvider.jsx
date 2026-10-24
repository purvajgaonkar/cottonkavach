import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES, MESSAGES } from "../i18n/messages";
import { FEATURES, matchCommand } from "./commands";

const SpeechRecognition =
  typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

// Brave exposes the speech API but blocks the Google service behind it, so
// recognition always fails there with a "network" error.
const IS_BRAVE = typeof navigator !== "undefined" && Boolean(navigator.brave);

const VOICE_LANG_KEY = "kk_voice_lang";

const VoiceContext = createContext(null);

// Label for a feature in the current language (reuses existing page titles).
export function featureLabel(t, id) {
  const keys = {
    home: "voice.feature.home",
    scan: "dashboard.actions.scan",
    market: "dashboard.actions.market",
    weather: "dashboard.actions.weather",
    pests: "dashboard.actions.pests",
    diary: "dashboard.actions.log",
    schemes: "dashboard.actions.schemes",
    claim: "dashboard.actions.claim",
    calendar: "dashboard.actions.calendar",
    community: "dashboard.actions.community",
    help: "dashboard.actions.help",
    assistant: "voice.feature.assistant",
    yield: "dashboard.actions.yield",
    notifications: "notif.title",
    bulletin: "bulletin.title",
    outbreaks: "dashboard.actions.outbreaks",
    labels: "dashboard.actions.labels",
    symptoms: "dashboard.actions.symptoms",
    sell: "dashboard.actions.sell",
    history: "history.title",
    profile: "common.editProfile",
    more: "more.title",
  };
  return t(keys[id]);
}

/** Say a short phrase aloud in the app's language, if the phone has a voice for it. */
function speak(text, locale) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = locale;
  const voice = window.speechSynthesis.getVoices().find((v) => v.lang?.toLowerCase().startsWith(locale.slice(0, 2)));
  if (voice) utterance.voice = voice;
  utterance.rate = 0.95;
  window.speechSynthesis.speak(utterance);
}

/**
 * Voice navigation for the whole app: `openVoice()` shows a listening panel;
 * a recognised phrase ("बाजारभाव उघडा", "मौसम बताओ") opens that page.
 */
export function VoiceProvider({ children }) {
  const [open, setOpen] = useState(false);
  const openVoice = useCallback(() => setOpen(true), []);

  return (
    <VoiceContext.Provider value={{ openVoice }}>
      {children}
      {open && <VoicePanel onClose={() => setOpen(false)} />}
    </VoiceContext.Provider>
  );
}

export function useVoice() {
  const ctx = useContext(VoiceContext);
  if (!ctx) throw new Error("useVoice must be used within VoiceProvider");
  return ctx;
}


function VoicePanel({ onClose }) {
  const navigate = useNavigate();
  const { t, lang, setLang } = useI18n();
  // Language to listen in. Separate from the app language, so a farmer can
  // speak Marathi while reading the app in English (remembered on this phone).
  const [voiceLang, setVoiceLang] = useState(() => {
    try {
      return localStorage.getItem(VOICE_LANG_KEY) || lang;
    } catch {
      return lang;
    }
  });
  const locale = LANGUAGES.find((l) => l.code === voiceLang)?.locale ?? "en-IN";
  const recognitionRef = useRef(null);
  const [phase, setPhase] = useState(SpeechRecognition ? "listening" : "unsupported");
  const [typed, setTyped] = useState("");
  const [transcript, setTranscript] = useState("");
  const [message, setMessage] = useState("");

  const act = useCallback(
    (heard) => {
      const command = matchCommand(heard);
      // Not a page name but a real question: Kapas Sahayak answers it.
      const question = (Array.isArray(heard) ? heard[0] : heard)?.trim() ?? "";
      if (!command && question.split(/\s+/).length >= 3) {
        setPhase("done");
        setMessage(`🌱 ${t("voice.askingAssistant")}`);
        setTimeout(() => {
          navigate("/assistant", { state: { ask: question } });
          onClose();
        }, 700);
        return;
      }
      if (!command) {
        setPhase("notUnderstood");
        setMessage(t("voice.notUnderstood"));
        speak(t("voice.notUnderstood"), locale);
        return;
      }

      setPhase("done");
      if (command.type === "navigate") {
        const reply = t("voice.opening", { feature: featureLabel(t, command.feature.id) });
        setMessage(`${command.feature.icon} ${reply}`);
        speak(reply, locale);
        setTimeout(() => {
          navigate(command.feature.path);
          onClose();
        }, 900);
      } else if (command.type === "back") {
        setMessage(`↩ ${t("voice.goingBack")}`);
        speak(t("voice.goingBack"), locale);
        setTimeout(() => {
          navigate(-1);
          onClose();
        }, 700);
      } else if (command.type === "language") {
        setLang(command.code);
        // Listen in the new language next time too.
        try {
          localStorage.setItem(VOICE_LANG_KEY, command.code);
        } catch {
          // Not remembered.
        }
        setMessage(`🌐 ${t("voice.languageChanged")}`);
        setTimeout(onClose, 900);
      }
    },
    [locale, navigate, onClose, setLang, t]
  );

  const listen = useCallback(() => {
    if (!SpeechRecognition) return;
    recognitionRef.current?.abort();

    const recognition = new SpeechRecognition();
    recognition.lang = locale;
    recognition.interimResults = true;
    recognition.continuous = false;
    // The engine's first guess is often wrong for short Marathi/Hindi phrases;
    // matchCommand checks all of them.
    recognition.maxAlternatives = 5;
    let finished = false;

    // Each handler ignores events from an older recognizer (StrictMode,
    // "Speak again", or a language switch can replace it mid-flight).
    const current = () => recognitionRef.current === recognition;

    recognition.onresult = (event) => {
      if (!current()) return;
      const result = event.results[event.results.length - 1];
      setTranscript(result[0].transcript);
      if (result.isFinal && !finished) {
        finished = true;
        act(Array.from(result, (alt) => alt.transcript));
      }
    };
    recognition.onerror = (event) => {
      if (!current() || event.error === "aborted") return;
      finished = true;
      const key =
        {
          "not-allowed": "voice.micDenied",
          "service-not-allowed": "voice.networkError",
          network: "voice.networkError",
          "audio-capture": "voice.noMic",
          "no-speech": "voice.noSpeech",
          "language-not-supported": "voice.networkError",
        }[event.error] ?? "voice.notUnderstood";
      setPhase("error");
      setMessage(t(key));
    };
    // Ended with neither a final result nor an error: nothing was heard.
    recognition.onend = () => {
      if (!current() || finished) return;
      setPhase("error");
      setMessage(t("voice.noSpeech"));
    };

    recognitionRef.current = recognition;
    setTranscript("");
    setMessage("");
    setPhase("listening");

    // Chrome can fail if a new recognizer starts the instant the old one stops.
    setTimeout(() => {
      if (!current()) return;
      try {
        recognition.start();
      } catch {
        setPhase("error");
        setMessage(t("voice.networkError"));
      }
    }, 200);
  }, [act, locale, t]);

  // Switching the listening language restarts listening in the new language.
  function changeVoiceLang(code) {
    setVoiceLang(code);
    try {
      localStorage.setItem(VOICE_LANG_KEY, code);
    } catch {
      // Not remembered, but still used for this session.
    }
  }

  const firstRender = useRef(true);
  useEffect(() => {
    if (firstRender.current) {
      firstRender.current = false;
      return;
    }
    if (!IS_BRAVE) listen();
  }, [voiceLang]); // eslint-disable-line react-hooks/exhaustive-deps -- restart only on language change

  // Start listening once, when the panel opens (not again when the language
  // changes by voice, which would restart the mic while the panel closes).
  const listenRef = useRef(listen);
  listenRef.current = listen;
  useEffect(() => {
    if (IS_BRAVE) {
      setPhase("error");
      setMessage(t("voice.networkError"));
    } else {
      listenRef.current();
    }
    return () => {
      const recognition = recognitionRef.current;
      recognitionRef.current = null;
      recognition?.abort();
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps -- run once on open

  // Close on Escape.
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  // Example phrases in the language being listened for, not the app language.
  const examples = ["voice.example1", "voice.example2", "voice.example3", "voice.example4"].map(
    (k) => MESSAGES[voiceLang]?.[k] ?? t(k)
  );
  const listening = phase === "listening";

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={t("voice.tapToSpeak")}
      className="fixed inset-0 z-[60] flex flex-col overflow-y-auto bg-gradient-to-b from-shield-950 via-shield-900 to-shield-800 text-cotton-50 animate-riseIn"
    >
      <div className="container-px flex items-center justify-end py-4">
        <button
          type="button"
          onClick={onClose}
          className="rounded-full bg-cotton-50/10 px-4 py-2 text-sm font-semibold hover:bg-cotton-50/20"
        >
          ✕ {t("voice.close")}
        </button>
      </div>

      <div className="container-px mx-auto flex w-full max-w-md flex-1 flex-col items-center text-center">
        {/* Mic */}
        <button
          type="button"
          onClick={listen}
          disabled={!SpeechRecognition}
          aria-label={t("voice.again")}
          className="relative mt-4 flex h-36 w-36 items-center justify-center rounded-full"
        >
          {listening && (
            <>
              <span className="absolute inset-0 animate-ping rounded-full bg-turmeric-400/30" />
              <span className="absolute inset-3 animate-pulseSoft rounded-full bg-turmeric-400/30" />
            </>
          )}
          <span
            className={`relative flex h-28 w-28 items-center justify-center rounded-full text-5xl shadow-soft transition ${
              listening ? "bg-turmeric-500" : "bg-cotton-50/15"
            }`}
          >
            🎤
          </span>
        </button>

        <p
          className={`mt-6 font-semibold ${phase === "error" ? "max-w-sm text-lg leading-snug" : "font-display text-2xl"}`}
          aria-live="polite"
        >
          {listening ? t("voice.listening") : message || t("voice.tapToSpeak")}
        </p>

        {/* Listening language */}
        <div className="mt-4 flex gap-1 rounded-full bg-cotton-50/10 p-1" role="radiogroup" aria-label={t("common.language")}>
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              role="radio"
              aria-checked={voiceLang === l.code}
              onClick={() => changeVoiceLang(l.code)}
              className={`rounded-full px-4 py-1.5 text-sm font-semibold transition ${
                voiceLang === l.code ? "bg-turmeric-500 text-shield-950" : "text-cotton-50/80 hover:bg-cotton-50/10"
              }`}
            >
              {l.native}
            </button>
          ))}
        </div>

        {transcript && (
          <p className="mt-3 rounded-full bg-cotton-50/10 px-4 py-2 text-base">
            {t("voice.heard", { text: transcript })}
          </p>
        )}

        {phase === "unsupported" && <p className="mt-3 text-sm text-cotton-50/80">{t("voice.unsupported")}</p>}

        {(phase === "notUnderstood" || phase === "error") && SpeechRecognition && !IS_BRAVE && (
          <button
            type="button"
            onClick={listen}
            className="mt-4 rounded-full bg-turmeric-500 px-6 py-3 text-base font-bold text-shield-950"
          >
            🎤 {t("voice.again")}
          </button>
        )}

        {/* Example phrases — tap one to run it */}
        <p className="mt-8 text-xs font-bold uppercase tracking-wide text-turmeric-400">{t("voice.trySaying")}</p>
        <div className="mt-2 flex flex-wrap justify-center gap-2">
          {examples.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => {
                setTranscript(example);
                act(example);
              }}
              className="rounded-full border border-cotton-50/25 px-4 py-2 text-sm font-semibold hover:bg-cotton-50/10"
            >
              “{example}”
            </button>
          ))}
        </div>

        {/* Typed fallback: works in every browser, same understanding as speech */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!typed.trim()) return;
            setTranscript(typed);
            act(typed);
          }}
          className="mt-6 flex w-full gap-2"
        >
          <input
            value={typed}
            onChange={(e) => setTyped(e.target.value)}
            placeholder={t("voice.typePlaceholder")}
            aria-label={t("voice.typeInstead")}
            className="min-w-0 flex-1 rounded-full border border-cotton-50/30 bg-cotton-50/10 px-4 py-3 text-base text-cotton-50 outline-none placeholder:text-cotton-50/50 focus:border-turmeric-400"
          />
          <button type="submit" className="shrink-0 rounded-full bg-turmeric-500 px-5 py-3 font-bold text-shield-950">
            {t("voice.go")}
          </button>
        </form>

        {/* Big tap targets — always there, so nobody is stuck without voice */}
        <p className="mt-8 text-xs font-bold uppercase tracking-wide text-turmeric-400">{t("voice.orTap")}</p>
        <div className="mb-10 mt-3 grid w-full grid-cols-3 gap-2">
          {FEATURES.filter((f) => !["profile", "more"].includes(f.id)).map((feature) => (
            <button
              key={feature.id}
              type="button"
              onClick={() => {
                navigate(feature.path);
                onClose();
              }}
              className="flex flex-col items-center gap-1 rounded-xl2 bg-cotton-50/10 px-1 py-3 text-xs font-semibold hover:bg-cotton-50/20"
            >
              <span className="text-2xl">{feature.icon}</span>
              {featureLabel(t, feature.id)}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
