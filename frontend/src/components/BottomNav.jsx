import { NavLink } from "react-router-dom";
import { useI18n } from "../i18n/I18nProvider";
import { useVoice } from "../voice/VoiceProvider";

const ICON = {
  home: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <path d="M4 11.5 12 4l8 7.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M6 10v9a1 1 0 0 0 1 1h4v-6h2v6h4a1 1 0 0 0 1-1v-9" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  scan: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2" strokeLinecap="round" />
      <circle cx="12" cy="12" r="3.5" />
    </svg>
  ),
  market: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <path d="M4 19h16" strokeLinecap="round" />
      <path d="m5 15 4.5-5 3.5 3 6-7" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M15 6h4v4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  more: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <circle cx="5" cy="12" r="1.5" fill={active ? "#153A2B" : "#8AA79A"} />
      <circle cx="12" cy="12" r="1.5" fill={active ? "#153A2B" : "#8AA79A"} />
      <circle cx="19" cy="12" r="1.5" fill={active ? "#153A2B" : "#8AA79A"} />
    </svg>
  ),
};

const LEFT = [
  { to: "/dashboard", label: "nav.home", key: "home" },
  { to: "/scan", label: "nav.scan", key: "scan" },
];
const RIGHT = [
  { to: "/market", label: "dashboard.actions.market", key: "market" },
  { to: "/more", label: "nav.more", key: "more" },
];

function Item({ item }) {
  const { t } = useI18n();
  return (
    <NavLink
      to={item.to}
      className={({ isActive }) =>
        `flex flex-1 flex-col items-center gap-1 py-2.5 text-xs font-semibold ${
          isActive ? "text-shield-900" : "text-shield-700/60"
        }`
      }
    >
      {({ isActive }) => (
        <>
          {ICON[item.key](isActive)}
          {t(item.label)}
        </>
      )}
    </NavLink>
  );
}

/** Bottom navigation with the voice button in the middle, on every signed-in page. */
export default function BottomNav() {
  const { t } = useI18n();
  const { openVoice } = useVoice();

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 border-t border-shield-100 bg-cotton-50/95 pb-[env(safe-area-inset-bottom)] backdrop-blur print:hidden">
      <div className="mx-auto flex max-w-lg items-stretch justify-between px-2">
        {LEFT.map((item) => (
          <Item key={item.key} item={item} />
        ))}

        <div className="flex flex-1 justify-center">
          <button
            type="button"
            onClick={openVoice}
            aria-label={t("voice.tapToSpeak")}
            className="group -mt-6 flex flex-col items-center gap-1"
          >
            <span className="relative flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br from-turmeric-400 to-turmeric-600 text-3xl shadow-soft ring-4 ring-cotton-50 transition group-active:scale-95">
              <span className="absolute inset-0 animate-pulseSoft rounded-full bg-turmeric-400/40" />
              <span className="relative">🎤</span>
            </span>
            <span className="text-xs font-bold text-shield-900">{t("voice.button")}</span>
          </button>
        </div>

        {RIGHT.map((item) => (
          <Item key={item.key} item={item} />
        ))}
      </div>
    </nav>
  );
}
