import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import CottonField from "../components/CottonField";

const FUTURE_MODULES = [
  { icon: "🌦", title: "Weather Intelligence", desc: "Local forecasts timed to spraying and harvest windows." },
  { icon: "🦠", title: "Disease Early Warning", desc: "Alerts before an outbreak reaches your field." },
  { icon: "🌱", title: "Smart Recommendations", desc: "What to do next, based on your farm's own data." },
  { icon: "📈", title: "Yield Prediction", desc: "An early estimate of what your field will produce." },
  { icon: "💰", title: "Market Intelligence", desc: "Nearby mandi prices before you decide to sell." },
  { icon: "🏛", title: "Government Schemes", desc: "Subsidies and schemes you actually qualify for." },
  { icon: "🎙", title: "Voice & Regional Languages", desc: "Speak to KapasKavach in your own language." },
  { icon: "📒", title: "Farm Activity Log", desc: "One place for every spray, sowing, and harvest date." },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-cotton-50">
      {/* Nav */}
      <header className="container-px relative z-30 flex items-center justify-between py-5">
        <div className="flex items-center gap-2.5">
          <ShieldMark className="h-9 w-9" />
          <span className="font-display text-xl font-semibold text-shield-950">KapasKavach</span>
        </div>
        <div className="flex items-center gap-3">
          <LanguageSelector />
          <Link to="/get-started" className="hidden sm:inline-flex">
            <Button variant="ghost" className="px-4 py-2.5 text-sm">Log in</Button>
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="container-px grid grid-cols-1 items-center gap-10 py-10 md:py-16 lg:grid-cols-2">
          <div className="animate-riseIn">
            <span className="inline-flex items-center gap-2 rounded-full bg-shield-100 px-3 py-1.5 text-xs font-bold uppercase tracking-wide text-shield-800">
              <ShieldMark className="h-4 w-4" /> AI crop protection, built for Indian cotton
            </span>
            <h1 className="mt-5 font-display text-4xl font-semibold leading-[1.08] text-shield-950 sm:text-5xl lg:text-[3.4rem]">
              Protect every cotton crop with AI.
            </h1>
            <p className="mt-5 max-w-md text-lg leading-relaxed text-shield-800/90">
              KapasKavach helps cotton farmers spot crop disease early —
              from a photo taken on any phone — and make smarter decisions
              before a problem spreads.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link to="/get-started">
                <Button variant="primary" className="w-full sm:w-auto text-lg">
                  <span aria-hidden>📷</span> Start Protecting Your Crop
                </Button>
              </Link>
              <a href="#how-it-works">
                <Button variant="secondary" className="w-full sm:w-auto">
                  Explore KapasKavach
                </Button>
              </a>
            </div>
            <p className="mt-5 text-sm text-shield-700/80">
              Free to start · Works on budget Android phones · No prior tech knowledge needed
            </p>
          </div>
          <div className="relative animate-riseIn [animation-delay:150ms]">
            <div className="overflow-hidden rounded-xl2 shadow-soft">
              <CottonField className="h-full w-full" />
            </div>
            <div className="absolute -bottom-5 -left-5 flex items-center gap-3 rounded-xl2 bg-cotton-50 px-4 py-3 shadow-soft sm:-left-8">
              <div className="flex h-11 w-11 items-center justify-center rounded-full bg-shield-100">
                <ShieldMark className="h-6 w-6" animate />
              </div>
              <div>
                <p className="text-sm font-bold text-shield-950">Leaf scanned</p>
                <p className="text-xs text-shield-700/80">Result in seconds</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Problem */}
      <section className="bg-shield-950 py-16 text-cotton-50 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-turmeric-400">The problem</p>
          <h2 className="mt-3 max-w-2xl font-display text-3xl font-semibold sm:text-4xl">
            Farmers often discover crop disease too late.
          </h2>
          <p className="mt-4 max-w-xl text-cotton-50/75">
            By the time symptoms are visible to the eye, the damage has
            often already begun to spread — and every day lost is a day of
            yield at risk.
          </p>
          <div className="mt-10 grid grid-cols-2 gap-3 sm:grid-cols-4 sm:gap-4">
            {[
              { label: "Healthy Crop", tone: "bg-shield-600", icon: "🌱" },
              { label: "Early Symptoms", tone: "bg-turmeric-600", icon: "🍃" },
              { label: "Disease", tone: "bg-alert-500", icon: "🦠" },
              { label: "Crop Loss", tone: "bg-shield-950 border border-cotton-50/30", icon: "⚠️" },
            ].map((s, i) => (
              <div key={s.label} className="flex flex-col items-center gap-3 text-center">
                <div className={`flex h-16 w-16 items-center justify-center rounded-full text-2xl ${s.tone}`}>
                  {s.icon}
                </div>
                <p className="text-sm font-semibold">{s.label}</p>
                {i < 3 && <div className="hidden text-cotton-50/40 sm:block">→</div>}
              </div>
            ))}
          </div>
          <p className="mt-8 max-w-xl text-sm text-cotton-50/70">
            Identifying signs early gives a farmer more time to respond —
            KapasKavach is built to shorten that gap.
          </p>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="py-16 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-shield-700">How it works</p>
          <h2 className="mt-3 max-w-xl font-display text-3xl font-semibold text-shield-950 sm:text-4xl">
            Three steps, from your field to an answer.
          </h2>
          <div className="mt-10 grid grid-cols-1 gap-5 md:grid-cols-3">
            {[
              { n: "01", title: "Capture", desc: "Take a photo of the cotton leaf you're concerned about, right from your phone.", icon: "📷" },
              { n: "02", title: "Analyze", desc: "KapasKavach's AI examines the image for visible signs of disease.", icon: "🔍" },
              { n: "03", title: "Understand", desc: "You get a simple, clear result — and a next step, not just a number.", icon: "✅" },
            ].map((step) => (
              <div key={step.n} className="rounded-xl2 border border-shield-100 bg-cotton-50 p-6 shadow-card">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm text-shield-700/60">{step.n}</span>
                  <span className="text-2xl">{step.icon}</span>
                </div>
                <h3 className="mt-4 text-xl font-semibold text-shield-950">{step.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-shield-800/80">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Current model honesty section */}
      <section className="bg-shield-100 py-14">
        <div className="container-px flex flex-col items-start gap-5 rounded-xl2 bg-cotton-50 p-6 shadow-card sm:flex-row sm:items-center sm:p-8">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-turmeric-500/20 text-2xl">
            🛡
          </div>
          <div>
            <h3 className="text-lg font-bold text-shield-950">Where KapasKavach stands today</h3>
            <p className="mt-1.5 max-w-2xl text-sm leading-relaxed text-shield-800/85">
              Our current AI model checks a leaf photo and reports{" "}
              <strong>Disease Detected</strong> or <strong>No Disease Detected</strong>.
              It's an advisory tool, not a diagnosis — field conditions can
              vary, and results should support your own judgement, not
              replace it. Identifying specific diseases and severity is on
              our roadmap.
            </p>
          </div>
        </div>
      </section>

      {/* Future modules */}
      <section className="py-16 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-shield-700">Coming to KapasKavach</p>
          <h2 className="mt-3 max-w-xl font-display text-3xl font-semibold text-shield-950 sm:text-4xl">
            Disease detection is where we start — not where we stop.
          </h2>
          <div className="mt-10 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
            {FUTURE_MODULES.map((m) => (
              <div key={m.title} className="relative rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
                <span className="absolute right-3 top-3 rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold uppercase text-turmeric-600">
                  Soon
                </span>
                <div className="text-2xl">{m.icon}</div>
                <h3 className="mt-3 text-sm font-bold text-shield-950">{m.title}</h3>
                <p className="mt-1 text-xs leading-relaxed text-shield-800/70">{m.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-shield-950 py-16 text-center text-cotton-50 sm:py-20">
        <div className="container-px mx-auto max-w-xl">
          <ShieldMark className="mx-auto h-12 w-12" tone="light" />
          <h2 className="mt-5 font-display text-3xl font-semibold sm:text-4xl">
            Your first scan takes less than a minute.
          </h2>
          <p className="mt-3 text-cotton-50/75">
            No paperwork, no visit to an office — just your phone and a
            cotton leaf.
          </p>
          <Link to="/get-started" className="mt-7 inline-block">
            <Button variant="turmeric" className="text-lg">Start Protecting Your Crop</Button>
          </Link>
        </div>
      </section>

      <footer className="container-px flex flex-col items-center gap-3 py-8 text-center text-xs text-shield-700/70 sm:flex-row sm:justify-between">
        <div className="flex items-center gap-2">
          <ShieldMark className="h-5 w-5" />
          <span className="font-semibold text-shield-900">KapasKavach</span>
        </div>
        <p>© 2026 KapasKavach — Review 1 prototype. AI analysis is advisory only.</p>
      </footer>
    </div>
  );
}
