import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { LANGUAGES } from "../i18n/messages";
import { COMPLAINT_CATEGORIES, GROUPS, VERIFIED_ON, helplinesFor, telHref, whatsappHref } from "../data/helplines";

const CATEGORY_ICON = Object.fromEntries(COMPLAINT_CATEGORIES.map((c) => [c.key, c.icon]));

export const STATUS_STYLE = {
  draft: "bg-turmeric-500/15 text-turmeric-600",
  sent: "bg-sky-400/20 text-sky-600",
  resolved: "bg-shield-100 text-shield-700",
};

export default function Help() {
  const { userId, profile, setProfile } = useApp();
  const { t, date, lang } = useI18n();
  const numberLocale = `${LANGUAGES.find((l) => l.code === lang).locale}-u-nu-latn`;
  const [complaints, setComplaints] = useState(null);

  useEffect(() => {
    api.getProfile(userId).then(setProfile).catch(() => {});
    api.listComplaints(userId).then(setComplaints).catch(() => setComplaints([]));
  }, [userId, setProfile]);

  const lines = helplinesFor(profile?.state);

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmer-portrait.webp" icon="🆘" title={t("help.title")} subtitle={t("help.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        {/* Complaint */}
        <Link
          to="/complaints/new"
          className="mt-6 flex items-center gap-4 rounded-xl2 bg-gradient-to-r from-alert-500 to-soil-500 p-5 text-cotton-50 shadow-soft transition active:scale-[0.99]"
        >
          <span className="relative flex h-16 w-16 shrink-0 items-center justify-center rounded-full bg-cotton-50/20 text-3xl">
            <span className="absolute inset-0 animate-pulseSoft rounded-full bg-cotton-50/20" />
            <span className="relative">🎤</span>
          </span>
          <span className="min-w-0">
            <span className="block font-display text-xl font-semibold">{t("help.complainCta")}</span>
            <span className="mt-0.5 block text-sm text-cotton-50/90">{t("help.complainCtaBody")}</span>
          </span>
        </Link>

        {complaints?.length > 0 && (
          <section className="mt-6">
            <h2 className="text-sm font-bold uppercase tracking-wide text-shield-700">{t("help.myComplaints")}</h2>
            <ul className="mt-3 space-y-2">
              {complaints.map((c) => (
                <li key={c.id}>
                  <Link
                    to={`/complaints/${c.id}`}
                    className="flex items-center gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card hover:border-shield-700"
                  >
                    <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xl">
                      {CATEGORY_ICON[c.category]}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block truncate font-bold text-shield-950">{t(`complaint.cat.${c.category}`)}</span>
                      <span className="block truncate text-xs text-shield-700/70">
                        {new Date(c.created_at).toLocaleDateString(numberLocale, { day: "numeric", month: "short", year: "numeric" })}
                        {c.photo_count > 0 && ` · ${t("complaint.photoCount", { n: c.photo_count })}`}
                        {c.reference && ` · #${c.reference}`}
                      </span>
                    </span>
                    <span className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-bold ${STATUS_STYLE[c.status]}`}>
                      {t(`complaint.status.${c.status}`)}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* Helplines */}
        {GROUPS.map((group) => (
          <section key={group} className="mt-8">
            <h2 className={`font-display text-xl font-semibold ${group === "emergency" ? "text-alert-500" : "text-shield-950"}`}>
              {t(`help.group.${group}`)}
            </h2>
            <ul className="mt-3 space-y-3">
              {lines
                .filter((line) => line.group === group)
                .map((line) => (
                  <li key={line.id}>
                    <HelplineCard line={line} urgent={group === "emergency"} />
                  </li>
                ))}
            </ul>
          </section>
        ))}

        <p className="mt-8 flex items-start gap-2 text-xs leading-relaxed text-shield-800/60">
          <span>🛡</span>
          <span>{t("help.verified", { date: date(VERIFIED_ON, { day: "numeric", month: "short", year: "numeric" }) })}</span>
        </p>
      </main>

      <BottomNav />
    </div>
  );
}

export function HelplineCard({ line, urgent = false, whatsappText, children }) {
  const { t } = useI18n();
  return (
    <article
      className={`rounded-xl2 border bg-cotton-50 p-4 shadow-card ${urgent ? "border-alert-500/30" : "border-shield-100"}`}
    >
      <div className="flex items-start gap-3">
        <span className="text-2xl">{line.icon}</span>
        <div className="min-w-0 flex-1">
          <p className="font-bold text-shield-950">{t(`help.line.${line.id}.name`)}</p>
          <p className="mt-0.5 text-sm leading-snug text-shield-800/80">{t(`help.line.${line.id}.desc`)}</p>
        </div>
      </div>
      {children}
      <div className="mt-3 flex flex-wrap gap-2">
        {line.phones.map((number) => (
          <a
            key={number}
            href={telHref(number)}
            aria-label={t("help.call", { number })}
            className={`inline-flex min-h-[44px] items-center gap-1.5 rounded-full px-4 py-2 text-sm font-bold tabular-nums ${
              urgent ? "bg-alert-500 text-cotton-50" : "bg-shield-900 text-cotton-50"
            }`}
          >
            📞 {number}
          </a>
        ))}
        {line.whatsapp && (
          <a
            href={whatsappHref(line.whatsapp, whatsappText)}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-[44px] items-center gap-1.5 rounded-full bg-[#1F7A4D] px-4 py-2 text-sm font-bold text-cotton-50"
          >
            💬 {t("help.whatsapp")} {line.whatsapp}
          </a>
        )}
        {line.web && (
          <a
            href={line.web}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-[44px] items-center gap-1.5 rounded-full bg-shield-100 px-4 py-2 text-sm font-semibold text-shield-800"
          >
            🌐 {t("help.website")}
          </a>
        )}
        {line.app && (
          <a
            href={line.app}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-[44px] items-center gap-1.5 rounded-full bg-shield-100 px-4 py-2 text-sm font-semibold text-shield-800"
          >
            📱 {t("help.app")}
          </a>
        )}
      </div>
    </article>
  );
}
