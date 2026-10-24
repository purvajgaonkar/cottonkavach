import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import { useI18n } from "../i18n/I18nProvider";

// Built features, each with a photo from public/images (see the Photo credits page).
const FEATURES = [
  { icon: "🌱", key: "assistant", image: "farmer-picking.webp", wide: true },
  { icon: "📷", key: "scan", image: "cotton-crop.webp" },
  { icon: "🌿", key: "stage", image: "cotton-flower.webp" },
  { icon: "🌦", key: "weather", image: "field-irrigation.webp" },
  { icon: "🐛", key: "pests", image: "cotton-bloom.webp" },
  { icon: "📈", key: "market", image: "cotton-boll.webp" },
  { icon: "📒", key: "diary", image: "farmer-sowing.webp" },
  { icon: "🏛", key: "schemes", image: "farmers-field.webp" },
  { icon: "📸", key: "claim", image: "cotton-open-boll.webp" },
  { icon: "📊", key: "yield", image: "farmer-picking.webp" },
  { icon: "🏪", key: "sell", image: "cotton-boll.webp" },
];

const COMING = [
  { icon: "🌱", key: "advice" },
];

const PROBLEM_STAGES = [
  { key: "healthy", tone: "bg-shield-600", icon: "🌱" },
  { key: "early", tone: "bg-turmeric-600", icon: "🍃" },
  { key: "disease", tone: "bg-alert-500", icon: "🦠" },
  { key: "loss", tone: "bg-shield-950 border border-cotton-50/30", icon: "⚠️" },
];

const STEPS = [
  { n: "01", key: "capture", icon: "📷" },
  { n: "02", key: "analyze", icon: "🔍" },
  { n: "03", key: "understand", icon: "✅" },
];

export default function Landing() {
  const { t } = useI18n();

  return (
    <div className="min-h-screen overflow-x-hidden bg-cotton-50">
      {/* Hero: full-bleed cotton field photo */}
      <section className="relative isolate min-h-[92vh] overflow-hidden bg-shield-950 text-cotton-50">
        <img
          src="/images/hero-cotton-field.webp"
          alt={t("landing.title")}
          className="absolute inset-0 -z-10 h-full w-full animate-kenburns object-cover"
          fetchpriority="high"
        />
        <div aria-hidden className="absolute inset-0 -z-10 bg-gradient-to-t from-shield-950 via-shield-950/70 to-shield-950/30 lg:bg-gradient-to-r lg:from-shield-950/95 lg:via-shield-950/70 lg:to-transparent" />

        <header className="container-px relative z-30 flex items-center justify-between py-5">
          <div className="flex items-center gap-2.5">
            <ShieldMark className="h-9 w-9" tone="light" />
            <span className="font-display text-xl font-semibold">CottonKavach</span>
          </div>
          <div className="flex items-center gap-3">
            <LanguageSelector light />
            <Link to="/get-started" className="hidden sm:inline-flex">
              <Button variant="ghost" className="px-4 py-2.5 text-sm text-cotton-50 hover:bg-cotton-50/10">
                {t("landing.login")}
              </Button>
            </Link>
          </div>
        </header>

        <div className="container-px grid grid-cols-1 items-end gap-10 pb-16 pt-[18vh] lg:grid-cols-2 lg:items-center lg:pt-16">
          <div className="animate-riseIn">
            <span className="inline-flex items-center gap-2 rounded-full bg-cotton-50/15 px-3 py-1.5 text-xs font-bold uppercase tracking-wide backdrop-blur">
              <ShieldMark className="h-4 w-4" tone="light" /> {t("landing.badge")}
            </span>
            <h1 className="mt-5 font-display text-4xl font-semibold leading-[1.08] drop-shadow-lg sm:text-5xl lg:text-6xl">
              {t("landing.title")}
            </h1>
            <p className="mt-5 max-w-lg text-lg leading-relaxed text-cotton-50/90">{t("landing.lead")}</p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link to="/get-started">
                <Button variant="turmeric" className="shine w-full text-lg sm:w-auto">
                  <span aria-hidden>📷</span> {t("landing.cta")}
                </Button>
              </Link>
              <a
                href="#features"
                className="inline-flex min-h-[52px] items-center justify-center rounded-xl2 border-2 border-cotton-50/70 px-6 py-4 text-base font-semibold text-cotton-50 backdrop-blur transition hover:bg-cotton-50/10 active:scale-[0.98]"
              >
                {t("landing.explore")}
              </a>
            </div>
            <p className="mt-5 text-sm text-cotton-50/75">{t("landing.trust")}</p>
          </div>

          {/* Floating previews of what the app tells a farmer (no made-up numbers) */}
          <div aria-hidden className="relative hidden h-80 lg:block">
            <PreviewCard className="left-6 top-0 animate-float" icon="🌱" tone="bg-shield-600" text={t("landing.preview.healthy")} />
            <PreviewCard className="right-0 top-28 animate-float [animation-delay:1.2s]" icon="🧴" tone="bg-sky-600" text={t("landing.preview.spray")} />
            <PreviewCard className="bottom-0 left-16 animate-float [animation-delay:2.4s]" icon="📈" tone="bg-turmeric-500" text={t("landing.preview.price")} />
          </div>
        </div>

        {/* Scroll cue */}
        <a href="#made-for" aria-hidden className="absolute bottom-5 left-1/2 hidden -translate-x-1/2 animate-float text-2xl text-cotton-50/70 sm:block">
          ⌄
        </a>
      </section>

      {/* Made for farmers: real photos */}
      <section id="made-for" className="py-16 sm:py-20">
        <div className="container-px grid items-center gap-10 lg:grid-cols-2">
          <div className="grid grid-cols-5 grid-rows-2 gap-3">
            <Photo src="farmers-melghat.webp" className="col-span-3 row-span-2 h-72 sm:h-96" alt="Farmers ploughing with bullocks near Melghat, Amravati, Maharashtra" />
            <Photo src="farmer-picking.webp" className="col-span-2 h-[8.6rem] sm:h-[11.6rem]" alt="Woman farmer picking cotton, Raichur" />
            <Photo src="farmer-portrait.webp" className="col-span-2 h-[8.6rem] sm:h-[11.6rem]" alt="Smiling Indian farmer" />
          </div>
          <div>
            <p className="text-sm font-bold uppercase tracking-wide text-turmeric-600">{t("landing.madeForLabel")}</p>
            <h2 className="mt-3 font-display text-3xl font-semibold text-shield-950 sm:text-4xl">{t("landing.madeForTitle")}</h2>
            <p className="mt-4 text-lg leading-relaxed text-shield-800/85">{t("landing.madeForBody")}</p>
            <dl className="stagger mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4">
              <Stat value="11" label={t("landing.stat.states")} />
              <Stat value="3" label={t("landing.stat.languages")} />
              <Stat value="8" label={t("landing.stat.tools")} />
              <Stat value={t("landing.stat.free")} label={t("landing.stat.freeLabel")} />
            </dl>
          </div>
        </div>
      </section>

      {/* Problem */}
      <section className="bg-shield-950 py-16 text-cotton-50 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-turmeric-400">{t("landing.problemLabel")}</p>
          <h2 className="mt-3 max-w-2xl font-display text-3xl font-semibold sm:text-4xl">{t("landing.problemTitle")}</h2>
          <p className="mt-4 max-w-xl text-cotton-50/75">{t("landing.problemBody")}</p>
          <div className="stagger mt-10 grid grid-cols-2 gap-3 sm:grid-cols-4 sm:gap-4">
            {PROBLEM_STAGES.map((s) => (
              <div key={s.key} className="flex flex-col items-center gap-3 text-center">
                <div className={`flex h-16 w-16 items-center justify-center rounded-full text-2xl ${s.tone}`}>{s.icon}</div>
                <p className="text-sm font-semibold">{t(`landing.stage.${s.key}`)}</p>
              </div>
            ))}
          </div>
          <p className="mt-8 max-w-xl text-sm text-cotton-50/70">{t("landing.problemNote")}</p>
        </div>
      </section>

      {/* Features with photos */}
      <section id="features" className="py-16 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-shield-700">{t("landing.featuresLabel")}</p>
          <h2 className="mt-3 max-w-xl font-display text-3xl font-semibold text-shield-950 sm:text-4xl">{t("landing.featuresTitle")}</h2>
          <div className="stagger mt-10 grid grid-cols-2 gap-4 lg:grid-cols-4">
            {FEATURES.map((f) => (
              <div key={f.key} className={`group overflow-hidden rounded-xl2 ${f.wide ? "col-span-2 lg:col-span-1" : ""} bg-cotton-50 shadow-card transition hover:-translate-y-1 hover:shadow-soft`}>
                <div className="relative h-28 overflow-hidden sm:h-36">
                  <img
                    src={`/images/${f.image}`}
                    alt=""
                    loading="lazy"
                    className="h-full w-full object-cover transition duration-700 group-hover:scale-110"
                  />
                  <span className="absolute bottom-2 left-2 flex h-10 w-10 items-center justify-center rounded-full bg-cotton-50 text-xl shadow-card">
                    {f.icon}
                  </span>
                </div>
                <div className="p-4">
                  <h3 className="font-body text-sm font-bold text-shield-950">{t(`landing.feature.${f.key}`)}</h3>
                  <p className="mt-1 text-xs leading-relaxed text-shield-800/70">{t(`landing.feature.${f.key}Body`)}</p>
                </div>
              </div>
            ))}
          </div>

          <h3 className="mt-12 text-sm font-bold uppercase tracking-wide text-shield-700">{t("landing.comingTitle")}</h3>
          <div className="mt-3 flex flex-wrap gap-2">
            {COMING.map((c) => (
              <span key={c.key} className="inline-flex items-center gap-2 rounded-full border border-shield-100 bg-cotton-50 px-4 py-2 text-sm font-semibold text-shield-800">
                {c.icon} {t(`landing.coming.${c.key}`)}
                <span className="rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[10px] font-bold uppercase text-turmeric-600">
                  {t("common.soon")}
                </span>
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* Voice */}
      <section className="relative overflow-hidden bg-gradient-to-br from-turmeric-400 to-turmeric-600 py-16 text-shield-950 sm:py-20">
        <div aria-hidden className="absolute -right-24 -top-24 h-72 w-72 rounded-full bg-cotton-50/20" />
        <div className="container-px relative grid items-center gap-10 md:grid-cols-[auto_1fr]">
          <div className="relative mx-auto flex h-40 w-40 items-center justify-center">
            <span className="absolute inset-0 animate-ping rounded-full bg-shield-950/15" />
            <span className="absolute inset-4 animate-pulseSoft rounded-full bg-shield-950/20" />
            <span className="relative flex h-28 w-28 items-center justify-center rounded-full bg-shield-950 text-5xl shadow-soft">🎤</span>
          </div>
          <div>
            <p className="text-sm font-bold uppercase tracking-wide text-shield-900/80">{t("landing.voiceLabel")}</p>
            <h2 className="mt-2 font-display text-3xl font-semibold sm:text-4xl">{t("landing.voiceTitle")}</h2>
            <p className="mt-3 text-lg text-shield-950/80">{t("landing.voiceBody")}</p>
            <div className="stagger mt-5 flex flex-wrap gap-2">
              {["“बाजारभाव उघडा”", "“मौसम बताओ”", "“Open market”", "“कीड इशारे”", "“फ़सल जाँचो”"].map((phrase) => (
                <span key={phrase} className="rounded-full bg-shield-950 px-4 py-2 text-sm font-semibold text-cotton-50">
                  {phrase}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="py-16 sm:py-20">
        <div className="container-px">
          <p className="text-sm font-bold uppercase tracking-wide text-shield-700">{t("landing.howLabel")}</p>
          <h2 className="mt-3 max-w-xl font-display text-3xl font-semibold text-shield-950 sm:text-4xl">{t("landing.howTitle")}</h2>
          <div className="stagger mt-10 grid grid-cols-1 gap-5 md:grid-cols-3">
            {STEPS.map((step) => (
              <div key={step.n} className="rounded-xl2 border border-shield-100 bg-cotton-50 p-6 shadow-card">
                <div className="flex items-center justify-between">
                  <span className="font-display text-3xl font-semibold text-turmeric-500">{step.n}</span>
                  <span className="text-3xl">{step.icon}</span>
                </div>
                <h3 className="mt-4 text-xl font-semibold text-shield-950">{t(`landing.step.${step.key}`)}</h3>
                <p className="mt-2 text-sm leading-relaxed text-shield-800/80">{t(`landing.step.${step.key}Body`)}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Honesty: what the disease model does today */}
      <section className="bg-shield-100 py-14">
        <div className="container-px flex flex-col items-start gap-5 rounded-xl2 bg-cotton-50 p-6 shadow-card sm:flex-row sm:items-center sm:p-8">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-turmeric-500/20 text-2xl">🛡</div>
          <div>
            <h3 className="text-lg font-bold text-shield-950">{t("landing.todayTitle")}</h3>
            <p className="mt-1.5 max-w-2xl text-sm leading-relaxed text-shield-800/85">{t("landing.todayBody")}</p>
          </div>
        </div>
      </section>

      {/* CTA over a field photo */}
      <section className="relative isolate overflow-hidden py-20 text-center text-cotton-50 sm:py-24">
        <img src="/images/farmers-field.webp" alt="" loading="lazy" className="absolute inset-0 -z-10 h-full w-full object-cover" />
        <div aria-hidden className="absolute inset-0 -z-10 bg-shield-950/80" />
        <div className="container-px mx-auto max-w-xl">
          <ShieldMark className="mx-auto h-12 w-12 animate-boll" tone="light" />
          <h2 className="mt-5 font-display text-3xl font-semibold sm:text-4xl">{t("landing.ctaTitle")}</h2>
          <p className="mt-3 text-cotton-50/80">{t("landing.ctaBody")}</p>
          <Link to="/get-started" className="mt-7 inline-block">
            <Button variant="turmeric" className="shine text-lg">{t("landing.cta")}</Button>
          </Link>
        </div>
      </section>

      <footer className="container-px flex flex-col items-center gap-3 py-8 text-center text-xs text-shield-700/70 sm:flex-row sm:justify-between">
        <div className="flex items-center gap-2">
          <ShieldMark className="h-5 w-5" />
          <span className="font-semibold text-shield-900">CottonKavach</span>
        </div>
        <p>{t("landing.footer")}</p>
        <Link to="/credits" className="font-semibold underline underline-offset-2">
          📷 {t("landing.credits")}
        </Link>
      </footer>
    </div>
  );
}


function PreviewCard({ className, icon, tone, text }) {
  return (
    <div className={`absolute flex items-center gap-3 rounded-xl2 bg-cotton-50/95 px-4 py-3 text-shield-950 shadow-soft backdrop-blur ${className}`}>
      <span className={`flex h-11 w-11 items-center justify-center rounded-full text-xl ${tone}`}>{icon}</span>
      <span className="text-sm font-bold">{text}</span>
    </div>
  );
}

function Photo({ src, alt, className }) {
  return (
    <div className={`overflow-hidden rounded-xl2 shadow-soft ${className}`}>
      <img src={`/images/${src}`} alt={alt} loading="lazy" className="h-full w-full object-cover transition duration-700 hover:scale-105" />
    </div>
  );
}

function Stat({ value, label }) {
  return (
    <div className="rounded-xl2 bg-shield-100 p-4 text-center">
      <dt className="font-display text-3xl font-semibold text-shield-900">{value}</dt>
      <dd className="mt-1 text-xs font-semibold text-shield-700">{label}</dd>
    </div>
  );
}
