import { useState, useRef, useEffect } from "react";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES } from "../i18n/messages";

// Pages not yet translated fall back to English text, so switching language
// is always safe.
export default function LanguageSelector({ light = false }) {
  const { lang, setLang, t } = useI18n();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const current = LANGUAGES.find((l) => l.code === lang);

  useEffect(() => {
    function onClick(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className={`flex items-center gap-1.5 rounded-full border px-3 py-2 text-sm font-semibold ${
          light
            ? "border-cotton-50/30 text-cotton-50 hover:bg-cotton-50/10"
            : "border-shield-900/20 text-shield-900 hover:bg-shield-100"
        }`}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={t("common.language")}
      >
        <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="12" cy="12" r="9" />
          <path d="M3 12h18M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18Z" />
        </svg>
        {current.native}
      </button>
      {open && (
        <div
          role="listbox"
          className="absolute right-0 z-50 mt-2 w-44 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-soft"
        >
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              role="option"
              aria-selected={l.code === lang}
              onClick={() => {
                setLang(l.code);
                setOpen(false);
              }}
              className={`flex w-full items-center justify-between px-4 py-3 text-left text-base hover:bg-shield-100 ${
                l.code === lang ? "font-bold text-shield-950" : "text-shield-900"
              }`}
            >
              {l.native}
              {l.code === lang && <span className="text-shield-700">✓</span>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
