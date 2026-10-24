// Read text aloud with the phone's own text-to-speech (Web Speech API).
//
// Chrome stops long utterances after about 15 seconds, so text is spoken one
// sentence at a time. Phones without a Marathi voice fall back to a Hindi
// one, which reads Devanagari well enough to be understood.

const FALLBACK_LANG = { mr: ["hi"], hi: ["mr"], en: [] };

export const canSpeak = typeof window !== "undefined" && "speechSynthesis" in window;

function pickVoice(locale) {
  const voices = window.speechSynthesis.getVoices();
  const lang = locale.slice(0, 2);
  const byLang = (code) => voices.find((v) => v.lang?.toLowerCase().replace("_", "-").startsWith(code));
  return (
    byLang(locale.toLowerCase()) ||
    byLang(lang) ||
    (FALLBACK_LANG[lang] ?? []).map(byLang).find(Boolean) ||
    null
  );
}

/** Speak `text`; `onEnd` runs when finished or stopped. Returns a stop function. */
export function speakText(text, locale, onEnd) {
  if (!canSpeak) return () => {};
  const synth = window.speechSynthesis;
  synth.cancel();

  const sentences = text
    .replace(/\[[SF]\d+(?:\s*,\s*[SF]\d+)*\]/g, "") // citation markers
    .replace(/[*#_`]/g, "")
    .split(/(?<=[.!?।])\s+|\n+/)
    .map((s) => s.trim())
    .filter(Boolean);

  const voice = pickVoice(locale);
  let stopped = false;
  sentences.forEach((sentence, i) => {
    const utterance = new SpeechSynthesisUtterance(sentence);
    utterance.lang = voice?.lang ?? locale;
    if (voice) utterance.voice = voice;
    utterance.rate = 0.95;
    if (i === sentences.length - 1) utterance.onend = () => !stopped && onEnd?.();
    utterance.onerror = () => {
      if (!stopped) {
        stopped = true;
        onEnd?.();
      }
    };
    synth.speak(utterance);
  });
  if (!sentences.length) onEnd?.();

  return () => {
    stopped = true;
    synth.cancel();
    onEnd?.();
  };
}
