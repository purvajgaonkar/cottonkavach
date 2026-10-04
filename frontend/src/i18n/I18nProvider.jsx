import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { LANGUAGES, MESSAGES, STATE_NAMES } from "./messages";

const I18nContext = createContext(null);
const STORAGE_KEY = "kk_lang";

function readStoredLang() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    return LANGUAGES.some((l) => l.code === stored) ? stored : "en";
  } catch {
    return "en";
  }
}

export function I18nProvider({ children }) {
  const [lang, setLangState] = useState(readStoredLang);

  function setLang(code) {
    setLangState(code);
    try {
      localStorage.setItem(STORAGE_KEY, code);
    } catch {
      // Language still switches for this visit; it just won't be remembered.
    }
  }

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  const value = useMemo(() => {
    const { locale } = LANGUAGES.find((l) => l.code === lang);
    // Latin digits in every language: prices read the same as on mandi boards and receipts.
    const numberLocale = `${locale}-u-nu-latn`;
    const numberFormat = new Intl.NumberFormat(numberLocale, { maximumFractionDigits: 0 });

    function t(key, vars = {}) {
      const template = MESSAGES[lang]?.[key] ?? MESSAGES.en[key] ?? key;
      return template.replace(/\{(\w+)\}/g, (match, name) =>
        name in vars ? String(vars[name]) : match
      );
    }

    return {
      lang,
      setLang,
      t,
      number: (value) => numberFormat.format(value),
      rupees: (value) => (value == null ? "—" : `₹${numberFormat.format(Math.round(value))}`),
      date: (isoDate, options = { day: "numeric", month: "short" }) =>
        new Date(`${isoDate}T00:00:00`).toLocaleDateString(numberLocale, options),
      // A local date-time without zone ("2026-10-03T09:30:00"), read as phone time.
      dateTime: (isoLocal) =>
        new Date(isoLocal).toLocaleString(numberLocale, {
          day: "numeric",
          month: "short",
          hour: "numeric",
          minute: "2-digit",
        }),
      stateName: (name) => STATE_NAMES[lang]?.[name] ?? name,
    };
  }, [lang]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used within I18nProvider");
  return ctx;
}
