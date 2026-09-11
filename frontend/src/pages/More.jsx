import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import LanguageSelector from "../components/LanguageSelector";
import { useApp } from "../context/AppContext";
import { useNavigate } from "react-router-dom";

const FUTURE_MODULES = [
  { icon: "🌦", title: "Weather Intelligence" },
  { icon: "🦠", title: "Disease Early Warning" },
  { icon: "🌱", title: "Smart Recommendations" },
  { icon: "📈", title: "Yield Prediction" },
  { icon: "💰", title: "Market Intelligence" },
  { icon: "🏛", title: "Government Schemes" },
  { icon: "🎙", title: "Voice & Regional Languages" },
  { icon: "📒", title: "Farm Activity Log" },
];

export default function More() {
  const { profile, logout } = useApp();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">
      <header className="container-px flex items-center justify-between py-5">
        <div className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">More</span>
        </div>
        <LanguageSelector />
      </header>

      <main className="container-px">
        <section className="rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
          <p className="text-sm font-bold text-shield-900">{profile?.name || "Farmer"}</p>
          <p className="text-xs text-shield-700/70">
            {profile?.village ? `${profile.village}, ${profile.district || ""}` : "Profile not fully set up yet"}
          </p>
        </section>

        <h3 className="mt-8 text-sm font-bold uppercase tracking-wide text-shield-700">Coming to KapasKavach</h3>
        <div className="mt-3 grid grid-cols-2 gap-3">
          {FUTURE_MODULES.map((m) => (
            <div key={m.title} className="relative rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
              <span className="absolute right-3 top-3 rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[9px] font-bold uppercase text-turmeric-600">
                Soon
              </span>
              <div className="text-xl">{m.icon}</div>
              <p className="mt-2 text-xs font-bold text-shield-950">{m.title}</p>
            </div>
          ))}
        </div>

        <button
          onClick={() => {
            logout();
            navigate("/");
          }}
          className="mt-8 w-full rounded-xl2 border-2 border-shield-100 py-3.5 text-sm font-semibold text-alert-500"
        >
          Log out
        </button>
      </main>

      <BottomNav />
    </div>
  );
}
