import { useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import PageHero from "../components/PageHero";

// Modules from the project plan that are not built yet.
const FUTURE_MODULES = [
  { icon: "🌱", key: "advice" },
  { icon: "📈", key: "yield" },
  { icon: "🎙", key: "assistant" },
];

export default function More() {
  const { userId, profile, setProfile, logout } = useApp();

  // The cached profile may be missing (new browser, cleared storage).
  useEffect(() => {
    if (userId) api.getProfile(userId).then(setProfile).catch(() => {});
  }, [userId, setProfile]);
  const { t, stateName } = useI18n();
  const navigate = useNavigate();

  const place = [profile?.village, profile?.district, profile?.state && stateName(profile.state)]
    .filter(Boolean)
    .join(", ");

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">
      <PageHero image="farmers-melghat.webp" icon="🌾" title={t("more.title")} />

      <main className="container-px mx-auto max-w-3xl pt-6">
        <section className="flex items-center justify-between gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
          <div className="min-w-0">
            <p className="text-base font-bold text-shield-900">{profile?.name || t("dashboard.farmer")}</p>
            <p className="truncate text-sm text-shield-700/70">{place || t("more.profileIncomplete")}</p>
          </div>
          <Link
            to="/profile"
            className="shrink-0 rounded-full bg-shield-100 px-4 py-2 text-sm font-semibold text-shield-800"
          >
            ✏️ {t("common.editProfile")}
          </Link>
        </section>

        <h3 className="mt-8 text-sm font-bold uppercase tracking-wide text-shield-700">{t("more.coming")}</h3>
        <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
          {FUTURE_MODULES.map((m) => (
            <div key={m.key} className="relative rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
              <span className="absolute right-3 top-3 rounded-full bg-turmeric-500/15 px-2 py-0.5 text-[9px] font-bold uppercase text-turmeric-600">
                {t("common.soon")}
              </span>
              <div className="text-xl">{m.icon}</div>
              <p className="mt-2 pr-8 text-sm font-bold text-shield-950">{t(`more.module.${m.key}`)}</p>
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
          {t("more.logout")}
        </button>

        <Link to="/credits" className="mt-4 block text-center text-xs font-semibold text-shield-700/70 underline underline-offset-2">
          📷 {t("landing.credits")}
        </Link>
      </main>

      <BottomNav />
    </div>
  );
}
