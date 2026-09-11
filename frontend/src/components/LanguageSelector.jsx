import { useState, useRef, useEffect } from "react";

// Only English is implemented for Review 1. Selecting another language
// shows a friendly "coming soon" note rather than silently doing nothing —
// this keeps the multilingual promise honest while the copy isn't ready yet.
const LANGUAGES = [
  { code: "en", label: "English", native: "English", ready: true },
  { code: "hi", label: "Hindi", native: "हिंदी", ready: false },
  { code: "mr", label: "Marathi", native: "मराठी", ready: false },
  { code: "gu", label: "Gujarati", native: "ગુજરાતી", ready: false },
  { code: "kn", label: "Kannada", native: "ಕನ್ನಡ", ready: false },
];

export default function LanguageSelector({ light = false }) {
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState(false);
  const ref = useRef(null);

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
        onClick={() => setOpen((o) => !o)}
        className={`flex items-center gap-1.5 rounded-full border px-3 py-2 text-sm font-semibold ${
          light
            ? "border-cotton-50/30 text-cotton-50 hover:bg-cotton-50/10"
            : "border-shield-900/20 text-shield-900 hover:bg-shield-100"
        }`}
        aria-haspopup="listbox"
        aria-expanded={open}
      >
        <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="12" cy="12" r="9" />
          <path d="M3 12h18M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18Z" />
        </svg>
        English
      </button>
      {open && (
        <div className="absolute right-0 z-50 mt-2 w-48 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-soft">
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              onClick={() => {
                setOpen(false);
                if (!l.ready) {
                  setNote(true);
                  setTimeout(() => setNote(false), 2500);
                }
              }}
              className="flex w-full items-center justify-between px-4 py-3 text-left text-sm hover:bg-shield-100"
            >
              <span className="text-shield-900">{l.native}</span>
              {!l.ready && (
                <span className="rounded-full bg-turmeric-500/20 px-2 py-0.5 text-[10px] font-bold uppercase text-turmeric-600">
                  Soon
                </span>
              )}
            </button>
          ))}
        </div>
      )}
      {note && (
        <div className="absolute right-0 top-full z-50 mt-2 w-56 rounded-xl bg-shield-950 px-4 py-3 text-xs font-medium text-cotton-50 shadow-soft animate-riseIn">
          This language is being added. KapasKavach will keep working in
          English for now.
        </div>
      )}
    </div>
  );
}
