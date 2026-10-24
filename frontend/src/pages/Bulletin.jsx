import { useEffect, useRef, useState } from "react";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES, MESSAGES } from "../i18n/messages";
import { api } from "../services/api";
import { canSpeak, speakText } from "../voice/speech";

/** The bulletin as sections of sentences in the app's language. */
function buildSections(b, { t, lang, rupees, date }) {
  const sections = [];
  const name = b.name?.split(" ")[0];
  sections.push({ key: "hello", lines: [name ? t("bulletin.hello", { name }) : t("bulletin.helloNoName")] });

  const crop = [];
  if (!b.stage) crop.push(t("bulletin.noStage"));
  else if (b.stage.stage === "not_sown") crop.push(t("bulletin.notSown", { days: b.stage.days_to_next_stage }));
  else {
    crop.push(t("bulletin.stage", { das: b.stage.das, stage: t(`stage.${b.stage.stage}.name`) }));
    if (b.stage.next_stage) crop.push(t("bulletin.nextStage", { next: t(`stage.${b.stage.next_stage}.name`), days: b.stage.days_to_next_stage }));
    const tasks = Object.keys(MESSAGES.en)
      .filter((k) => k.startsWith(`stage.${b.stage.stage}.task`))
      .map((k) => t(k));
    if (tasks.length) crop.push(t("bulletin.thisWeek"), ...tasks.map((task) => `• ${task}`));
  }
  sections.push({ key: "crop", icon: "🌱", lines: crop });

  const weather = [];
  if (!b.weather) weather.push(t("bulletin.noWeather"));
  else {
    const w = b.weather;
    weather.push(w.rainy_days ? t("bulletin.rain", { rain: w.rain_mm, days: w.rainy_days, temp: w.max_temp }) : t("bulletin.dry", { temp: w.max_temp }));
    weather.push(w.spray_days.length ? t("bulletin.sprayDays", { n: w.spray_days.length }) : t("bulletin.noSprayDays"));
    w.alerts.forEach((a) =>
      weather.push(`⚠️ ${t(`alert.${a.type}`, { day: date(a.date, { weekday: "long" }), value: Math.round(a.value ?? 0) })}`)
    );
  }
  sections.push({ key: "weather", icon: "🌦", lines: weather });

  if (b.pests) {
    const pests = b.pests.length
      ? [...b.pests.map((p) => t("bulletin.pestLine", { pest: t(`pest.${p.pest}`), level: t(`level.${p.level}`) })), t("bulletin.pestAdvice")]
      : [t("bulletin.noPests")];
    sections.push({ key: "pests", icon: "🐛", lines: pests });
  }

  let price = t("bulletin.noPrice");
  if (b.price) {
    const vars = { market: b.price.market, price: rupees(b.price.price), change: rupees(Math.abs(b.price.change ?? 0)) };
    price = !b.price.change ? t("bulletin.priceSame", vars) : t(b.price.change > 0 ? "bulletin.priceUp" : "bulletin.priceDown", vars);
  }
  sections.push({ key: "price", icon: "📈", lines: [price] });

  const list = new Intl.ListFormat(LANGUAGES.find((l) => l.code === lang)?.locale ?? "en-IN", { type: "conjunction" });
  sections.push({
    key: "calendar",
    icon: "📅",
    lines: [b.tasks.length ? t("bulletin.tasks", { tasks: list.format(b.tasks.map((task) => task.title)) }) : t("bulletin.noTasks")],
  });
  sections.push({ key: "bye", lines: [t("bulletin.bye")] });
  return sections;
}

export default function Bulletin() {
  const { userId } = useApp();
  const { t, lang, rupees, date } = useI18n();
  const [state, setState] = useState({ status: "loading" });
  const [playing, setPlaying] = useState(false);
  const stopRef = useRef(() => {});
  const locale = LANGUAGES.find((l) => l.code === lang)?.locale ?? "en-IN";

  useEffect(() => {
    api
      .getBulletin(userId)
      .then((data) => {
        setState({ status: "ready", data });
        api.markNotificationsSeen(userId, [data.key]).catch(() => {});
      })
      .catch(() => setState({ status: "error" }));
  }, [userId]);

  useEffect(() => () => stopRef.current(), []);

  const data = state.data;
  const sections = data?.profile ? buildSections(data, { t, lang, rupees, date }) : [];
  const script = sections.flatMap((s) => [s.key !== "hello" && s.key !== "bye" ? `${t(`bulletin.section.${s.key}`)}.` : null, ...s.lines]).filter(Boolean);
  const shareText = [`📻 ${t("bulletin.title")} — CottonKavach`, ...sections.flatMap((s) => s.lines)].join("\n");

  function togglePlay() {
    if (playing) {
      stopRef.current();
      setPlaying(false);
      return;
    }
    setPlaying(true);
    stopRef.current = speakText(script.map((line) => line.replace(/^[•⚠️\s]+/u, "")).join("\n"), locale, () => setPlaying(false));
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmers-melghat.webp" icon="📻" title={t("bulletin.title")} subtitle={t("bulletin.subtitle")}>
        {data?.date && <p className="mt-3 text-sm font-semibold text-turmeric-400">{t("bulletin.week", { date: date(data.date, { day: "numeric", month: "long" }) })}</p>}
      </PageHero>

      <main className="container-px mx-auto max-w-3xl">
        {state.status === "loading" && <div className="mt-6 h-64 animate-pulseSoft rounded-xl2 bg-shield-100" />}
        {state.status === "error" && <p className="mt-6 rounded-xl2 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">⚠️ {t("bulletin.loadError")}</p>}
        {data && !data.profile && <p className="mt-6 rounded-xl2 bg-shield-100 p-4 text-sm font-semibold text-shield-800">{t("bulletin.noProfile")}</p>}

        {data?.profile && (
          <>
            <div className="mt-6 flex flex-wrap gap-3">
              {canSpeak && (
                <button
                  type="button"
                  onClick={togglePlay}
                  className={`flex flex-1 items-center justify-center gap-2 rounded-full px-5 py-3.5 text-base font-bold shadow-soft ${
                    playing ? "bg-alert-500 text-cotton-50" : "bg-shield-900 text-cotton-50"
                  }`}
                >
                  {playing ? `⏹ ${t("bulletin.stop")}` : `▶️ ${t("bulletin.play")}`}
                </button>
              )}
              <a
                href={`https://wa.me/?text=${encodeURIComponent(shareText)}`}
                target="_blank"
                rel="noreferrer"
                className="flex flex-1 items-center justify-center gap-2 rounded-full bg-[#25D366] px-5 py-3.5 text-base font-bold text-white shadow-soft"
              >
                💬 {t("bulletin.share")}
              </a>
            </div>
            {!canSpeak && <p className="mt-3 text-xs text-shield-800/70">{t("bulletin.noVoice")}</p>}

            <div className="mt-6 space-y-4">
              {sections.map((s) =>
                s.icon ? (
                  <section key={s.key} className="rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
                    <h2 className="font-display text-lg font-semibold text-shield-950">
                      {s.icon} {t(`bulletin.section.${s.key}`)}
                    </h2>
                    <div className="mt-2 space-y-1.5 text-[15px] leading-relaxed text-shield-900">
                      {s.lines.map((line, i) => (
                        <p key={i}>{line}</p>
                      ))}
                    </div>
                  </section>
                ) : (
                  <p key={s.key} className="px-1 text-[15px] font-semibold leading-relaxed text-shield-900">
                    {s.lines[0]}
                  </p>
                )
              )}
            </div>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
