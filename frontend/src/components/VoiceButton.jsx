import { useEffect, useRef, useState } from "react";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES } from "../i18n/messages";

const SpeechRecognition =
  typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

/**
 * Mic button that dictates speech in the app's current language and hands
 * the text to `onText`. Renders nothing on browsers without speech
 * recognition (Chrome on Android supports Marathi, Hindi and English).
 */
export default function VoiceButton({ onText, large = false }) {
  const { lang, t } = useI18n();
  const [listening, setListening] = useState(false);
  const recognitionRef = useRef(null);

  useEffect(() => () => recognitionRef.current?.abort(), []);

  if (!SpeechRecognition) return null;

  function start() {
    const recognition = new SpeechRecognition();
    recognition.lang = LANGUAGES.find((l) => l.code === lang).locale;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    // Chrome on Android fires onresult again as the sentence grows ("I want",
    // "I want to know", ...), so keep the latest text and hand it over once.
    let heard = "";
    recognition.onresult = (event) => {
      heard = event.results[event.results.length - 1][0].transcript;
    };
    recognition.onend = () => {
      setListening(false);
      if (heard.trim()) onText(heard.trim());
    };
    recognition.onerror = () => setListening(false);
    recognitionRef.current = recognition;
    setListening(true);
    recognition.start();
  }

  if (large) {
    return (
      <button
        type="button"
        onClick={listening ? () => recognitionRef.current?.stop() : start}
        aria-pressed={listening}
        className="group flex flex-col items-center gap-2"
      >
        <span
          className={`relative flex h-24 w-24 items-center justify-center rounded-full text-4xl shadow-soft transition group-active:scale-95 ${
            listening ? "bg-alert-500" : "bg-gradient-to-br from-turmeric-400 to-turmeric-600"
          }`}
        >
          <span className={`absolute inset-0 rounded-full ${listening ? "animate-pulseSoft bg-alert-500/50" : ""}`} />
          <span className="relative">🎤</span>
        </span>
        <span className="text-sm font-bold text-shield-900">{listening ? t("diary.listening") : t("diary.speak")}</span>
      </button>
    );
  }

  return (
    <button
      type="button"
      onClick={listening ? () => recognitionRef.current?.stop() : start}
      aria-pressed={listening}
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-semibold transition ${
        listening ? "animate-pulseSoft bg-alert-500 text-cotton-50" : "bg-shield-100 text-shield-800 hover:bg-shield-100/70"
      }`}
    >
      🎤 {listening ? t("diary.listening") : t("diary.speak")}
    </button>
  );
}
