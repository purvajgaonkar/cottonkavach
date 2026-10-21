import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { localIsoDateTime } from "../utils/stampPhoto";
import PageHero from "../components/PageHero";

// Must match CAUSES in backend/routes/claims.py.
export const CAUSES = [
  { id: "heavy_rain", icon: "🌧" },
  { id: "flood", icon: "🌊" },
  { id: "hail", icon: "🧊" },
  { id: "drought", icon: "☀️" },
  { id: "pest_disease", icon: "🐛" },
  { id: "strong_wind", icon: "💨" },
  { id: "fire", icon: "🔥" },
  { id: "other", icon: "📝" },
];

/** List of damage reports, and the form to start a new one. */
export default function Claims() {
  const { userId } = useApp();
  const { t, dateTime } = useI18n();
  const navigate = useNavigate();
  const [claims, setClaims] = useState(null);
  const [cause, setCause] = useState("hail");
  const [noticedAt, setNoticedAt] = useState(localIsoDateTime().slice(0, 16));
  const [acres, setAcres] = useState("");
  const [notes, setNotes] = useState("");
  const [status, setStatus] = useState("idle");

  useEffect(() => {
    api.listClaims(userId).then(setClaims).catch(() => setClaims([]));
  }, [userId]);

  async function create(e) {
    e.preventDefault();
    setStatus("saving");
    try {
      const claim = await api.createClaim(userId, {
        cause,
        noticed_at: noticedAt,
        affected_acres: acres === "" ? null : Number(acres),
        notes: notes.trim() || null,
      });
      navigate(`/claim/${claim.id}`);
    } catch {
      setStatus("error");
    }
  }

  const inputClass =
    "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero
        image="farmer-picking.webp"
        icon="📸"
        title={t("claim.title")}
        subtitle={t("claim.subtitle")}
        back="/schemes"
        backLabel={`← ${t("schemes.title")}`}
      />

      <main className="container-px mx-auto max-w-3xl">

        <p className="mt-4 flex items-start gap-2 rounded-xl2 border-2 border-alert-500/30 bg-alert-500/5 p-4 text-sm font-semibold leading-relaxed text-shield-950">
          <span>⏱</span>
          {t("claim.rule")}
        </p>

        <form onSubmit={create} className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-100 p-5 shadow-card">
          <h2 className="font-display text-xl font-semibold text-shield-950">{t("claim.new")}</h2>

          <p className="mt-4 text-sm font-semibold text-shield-900">{t("claim.cause")}</p>
          <div className="mt-2 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {CAUSES.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setCause(c.id)}
                aria-pressed={cause === c.id}
                className={`flex items-center gap-2 rounded-xl border-2 px-3 py-2.5 text-left text-sm font-semibold transition ${
                  cause === c.id
                    ? "border-shield-900 bg-shield-900 text-cotton-50"
                    : "border-shield-100 bg-cotton-50 text-shield-800 hover:border-shield-700"
                }`}
              >
                <span className="text-xl">{c.icon}</span>
                {t(`cause.${c.id}`)}
              </button>
            ))}
          </div>

          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-sm font-semibold text-shield-900">{t("claim.noticedAt")}</span>
              <input
                type="datetime-local"
                required
                value={noticedAt}
                max={localIsoDateTime().slice(0, 16)}
                onChange={(e) => setNoticedAt(e.target.value)}
                className={`mt-1.5 ${inputClass}`}
              />
            </label>
            <label className="block">
              <span className="text-sm font-semibold text-shield-900">{t("claim.acres")}</span>
              <input
                type="number"
                inputMode="decimal"
                min="0"
                step="0.1"
                value={acres}
                onChange={(e) => setAcres(e.target.value)}
                className={`mt-1.5 ${inputClass}`}
              />
            </label>
          </div>

          <label className="mt-4 block">
            <span className="flex items-center justify-between gap-2">
              <span className="text-sm font-semibold text-shield-900">{t("claim.notes")}</span>
              <VoiceButton onText={(text) => setNotes((n) => (n ? `${n} ${text}` : text))} />
            </span>
            <textarea
              rows={3}
              maxLength={1000}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder={t("claim.notesPlaceholder")}
              className={`mt-1.5 ${inputClass}`}
            />
          </label>

          {status === "error" && <p className="mt-3 text-sm font-semibold text-alert-500">{t("claim.createError")}</p>}

          <Button type="submit" className="mt-5 w-full text-lg" disabled={status === "saving"}>
            {status === "saving" ? t("claim.creating") : `➡️ ${t("claim.create")}`}
          </Button>
        </form>

        {claims?.length > 0 && (
          <section className="mt-8">
            <h2 className="font-display text-xl font-semibold text-shield-950">{t("claim.past")}</h2>
            <ul className="mt-3 space-y-2">
              {claims.map((claim) => (
                <li key={claim.id}>
                  <Link
                    to={`/claim/${claim.id}`}
                    className="flex items-center gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card hover:border-shield-700"
                  >
                    <span className="text-2xl">{CAUSES.find((c) => c.id === claim.cause)?.icon}</span>
                    <span className="min-w-0 flex-1">
                      <span className="block font-bold text-shield-950">{t(`cause.${claim.cause}`)}</span>
                      <span className="text-xs text-shield-700/70">
                        {dateTime(claim.noticed_at)} · {t("claim.photosCount", { n: claim.photo_count })}
                      </span>
                    </span>
                    <span
                      className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-bold ${
                        claim.reported ? "bg-shield-100 text-shield-800" : "bg-alert-500/10 text-alert-500"
                      }`}
                    >
                      {claim.reported ? `✓ ${t("claim.reportedBadge")}` : t("claim.notReportedBadge")}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}
      </main>

      <BottomNav />
    </div>
  );
}


export function ClaimHeader() {
  const { t } = useI18n();
  return (
    <header className="container-px flex items-center justify-between gap-3 py-5 print:hidden">
      <Link to="/dashboard" className="flex items-center gap-2.5">
        <ShieldMark className="h-8 w-8" />
        <span className="hidden font-display text-lg font-semibold text-shield-950 sm:inline">CottonKavach</span>
      </Link>
      <div className="flex items-center gap-2">
        <LanguageSelector />
        <Link to="/schemes" className="rounded-full bg-shield-100 px-3 py-2 text-sm font-bold text-shield-800">
          ← {t("schemes.title")}
        </Link>
      </div>
    </header>
  );
}
