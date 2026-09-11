import { NavLink } from "react-router-dom";

const ICON = {
  home: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <path d="M4 11.5 12 4l8 7.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M6 10v9a1 1 0 0 0 1 1h4v-6h2v6h4a1 1 0 0 0 1-1v-9" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  scan: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <rect x="3" y="3" width="6" height="6" rx="1" />
      <rect x="15" y="3" width="6" height="6" rx="1" />
      <rect x="3" y="15" width="6" height="6" rx="1" />
      <path d="M15 15h6v6h-6z" strokeDasharray="2 2" />
    </svg>
  ),
  history: (active) => (
    <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke={active ? "#153A2B" : "#8AA79A"} strokeWidth="2">
      <path d="M3 12a9 9 0 1 0 3-6.7" strokeLinecap="round" />
      <path d="M3 4v5h5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M12 8v4l3 2" strokeLinecap="round" strokeLinejoin="round" />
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

const ITEMS = [
  { to: "/dashboard", label: "Home", key: "home" },
  { to: "/scan", label: "Scan", key: "scan" },
  { to: "/history", label: "History", key: "history" },
  { to: "/more", label: "More", key: "more" },
];

export default function BottomNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 border-t border-shield-100 bg-cotton-50/95 backdrop-blur pb-[env(safe-area-inset-bottom)]">
      <div className="mx-auto flex max-w-lg items-stretch justify-between px-2">
        {ITEMS.map((item) => (
          <NavLink
            key={item.key}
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
                {item.label}
              </>
            )}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
