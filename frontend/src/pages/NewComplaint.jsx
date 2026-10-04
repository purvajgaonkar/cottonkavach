import { useState } from "react";
import { useNavigate } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { COMPLAINT_CATEGORIES } from "../data/helplines";
import { localIsoDateTime } from "../utils/stampPhoto";

/** Step 1: pick what the complaint is about. Step 2: speak what happened. */
export default function NewComplaint() {
  const { userId } = useApp();
  const { t } = useI18n();
  const navigate = useNavigate();
  const [category, setCategory] = useState(null);
  const [description, setDescription] = useState("");
  const [againstName, setAgainstName] = useState("");
  const [againstPlace, setAgainstPlace] = useState("");
  const [incidentDate, setIncidentDate] = useState("");
  const [amount, setAmount] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    if (!description.trim()) {
      setError(t("complaint.needDescription"));
      return;
    }
    setSaving(true);
    setError("");
    try {
      const created = await api.createComplaint(userId, {
        category,
        description: description.trim(),
        against_name: againstName.trim() || null,
        against_place: againstPlace.trim() || null,
        incident_date: incidentDate || null,
        amount: amount === "" ? null : Number(amount),
      });
      navigate(`/complaints/${created.id}`, { replace: true });
    } catch {
      setError(t("complaint.saveError"));
      setSaving(false);
    }
  }

  const inputClass =
    "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmer-portrait.webp" icon="📝" title={t("complaint.new")} back="/help" backLabel={t("complaint.back")} />

      <main className="container-px mx-auto max-w-3xl">
        <h2 className="mt-6 font-display text-xl font-semibold text-shield-950">1. {t("complaint.step1")}</h2>
        <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3">
          {COMPLAINT_CATEGORIES.map((c) => (
            <button
              key={c.key}
              type="button"
              onClick={() => setCategory(c.key)}
              aria-pressed={category === c.key}
              className={`flex items-center gap-2 rounded-xl border-2 p-3 text-left text-sm font-semibold transition ${
                category === c.key
                  ? "border-shield-900 bg-shield-900 text-cotton-50"
                  : "border-shield-100 bg-cotton-50 text-shield-900 hover:border-shield-700"
              }`}
            >
              <span className="text-2xl">{c.icon}</span>
              <span className="leading-tight">{t(`complaint.cat.${c.key}`)}</span>
            </button>
          ))}
        </div>

        {category && (
          <form onSubmit={submit} className="animate-riseIn">
            <h2 className="mt-8 font-display text-xl font-semibold text-shield-950">2. {t("complaint.step2")}</h2>
            <p className="mt-1 text-sm text-shield-700/80">{t("complaint.speakHint")}</p>

            <div className="mt-5 flex justify-center">
              <VoiceButton large onText={(text) => setDescription((d) => (d ? `${d} ${text}` : text))} />
            </div>

            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={6}
              maxLength={3000}
              aria-label={t("complaint.step2")}
              placeholder={t("complaint.descPlaceholder")}
              className={`mt-5 ${inputClass}`}
            />

            <details className="mt-4 rounded-xl2 border border-shield-100 bg-cotton-100 p-4">
              <summary className="cursor-pointer text-sm font-bold text-shield-900">{t("complaint.optional")}</summary>
              <div className="mt-4 grid gap-4 sm:grid-cols-2">
                <label className="block">
                  <span className="text-sm font-semibold text-shield-900">{t("complaint.againstName")}</span>
                  <input value={againstName} onChange={(e) => setAgainstName(e.target.value)} maxLength={200} className={`mt-1.5 ${inputClass}`} />
                </label>
                <label className="block">
                  <span className="text-sm font-semibold text-shield-900">{t("complaint.againstPlace")}</span>
                  <input value={againstPlace} onChange={(e) => setAgainstPlace(e.target.value)} maxLength={200} className={`mt-1.5 ${inputClass}`} />
                </label>
                <label className="block">
                  <span className="text-sm font-semibold text-shield-900">{t("complaint.incidentDate")}</span>
                  <input
                    type="date"
                    value={incidentDate}
                    max={localIsoDateTime().slice(0, 10)}
                    onChange={(e) => setIncidentDate(e.target.value)}
                    className={`mt-1.5 ${inputClass}`}
                  />
                </label>
                <label className="block">
                  <span className="text-sm font-semibold text-shield-900">{t("complaint.amount")}</span>
                  <input
                    type="number"
                    inputMode="decimal"
                    min="0"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className={`mt-1.5 ${inputClass}`}
                  />
                </label>
              </div>
            </details>

            {error && <p className="mt-3 text-sm font-semibold text-alert-500">{error}</p>}

            <Button type="submit" className="mt-5 w-full text-lg" disabled={saving}>
              ✍️ {saving ? t("complaint.creating") : t("complaint.create")}
            </Button>
          </form>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
