import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import BottomNav from "../components/BottomNav";
import LanguageSelector from "../components/LanguageSelector";
import { useApp } from "../context/AppContext";

const QUICK_ACTIONS = [
  { icon: "📷", label: "Scan Crop", to: "/scan", ready: true },
  { icon: "📈", label: "Market", to: "/market", ready: true },
  { icon: "🌦", label: "Weather", to: "/more", ready: false },
  { icon: "📒", label: "Farm Log", to: "/more", ready: false },
  { icon: "💰", label: "Farm Finance", to: "/more", ready: false },
  { icon: "🏛", label: "Govt. Schemes", to: "/more", ready: false },
];

function greeting() {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
}

export default function Dashboard() {
  const { profile } = useApp();
  const firstName = profile?.name ? profile.name.split(" ")[0] : "Farmer";

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">
      <header className="container-px flex items-center justify-between py-5">
        <div className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">KapasKavach</span>
        </div>
        <LanguageSelector />
      </header>

      <main className="container-px">
        <h1 className="font-display text-2xl font-semibold text-shield-950">
          {greeting()}, {firstName} 🌱
        </h1>
        <p className="mt-1 text-shield-800/75">Your farm is ready to be monitored.</p>

        {/* Crop health / scan CTA */}
        <div className="mt-6 overflow-hidden rounded-xl2 bg-shield-900 p-6 text-cotton-50 shadow-soft">
          <div className="flex items-center gap-2 text-sm font-semibold text-turmeric-400">
            <span className="h-2 w-2 rounded-full bg-turmeric-400" /> Ready for scan
          </div>
          <h2 className="mt-2 text-xl font-semibold">
            Take a photo of your cotton leaf to check crop health.
          </h2>
          <Link to="/scan">
            <Button variant="turmeric" className="mt-5 w-full text-lg">
              📷 Scan Crop
            </Button>
          </Link>
        </div>

        {/* Farm snapshot */}
        <section className="mt-8">
          <h3 className="text-sm font-bold uppercase tracking-wide text-shield-700">Farm snapshot</h3>
          <div className="mt-3 grid grid-cols-2 gap-3">
            <SnapshotCard label="Farm size" value={profile?.farm_size_acres ? `${profile.farm_size_acres} acres` : "Not set"} icon="📐" />
            <SnapshotCard label="Cotton variety" value={profile?.cotton_variety || "Not set"} icon="🌿" />
            <SnapshotCard label="Sowing date" value={profile?.sowing_date || "Not set"} icon="📅" />
            <SnapshotCard label="Location" value={profile?.village ? `${profile.village}, ${profile.district || ""}` : "Not set"} icon="📍" />
          </div>
        </section>

        {/* Quick actions */}
        <section className="mt-8">
          <h3 className="text-sm font-bold uppercase tracking-wide text-shield-700">Quick actions</h3>
          <div className="mt-3 grid grid-cols-3 gap-3 sm:grid-cols-5">
            {QUICK_ACTIONS.map((a) => (
              <Link
                key={a.label}
                to={a.to}
                className="relative flex flex-col items-center gap-2 rounded-xl2 border border-shield-100 bg-cotton-50 px-2 py-4 text-center shadow-card hover:border-shield-700"
              >
                {!a.ready && (
                  <span className="absolute right-1.5 top-1.5 rounded-full bg-turmeric-500/20 px-1.5 py-0.5 text-[9px] font-bold uppercase text-turmeric-600">
                    Soon
                  </span>
                )}
                <span className="text-2xl">{a.icon}</span>
                <span className="text-xs font-semibold text-shield-900">{a.label}</span>
              </Link>
            ))}
          </div>
        </section>
      </main>

      <BottomNav />
    </div>
  );
}

function SnapshotCard({ label, value, icon }) {
  return (
    <div className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
      <div className="flex items-center gap-2 text-xs font-semibold text-shield-700/70">
        <span>{icon}</span> {label}
      </div>
      <p className="mt-1.5 truncate text-sm font-bold text-shield-950">{value}</p>
    </div>
  );
}
