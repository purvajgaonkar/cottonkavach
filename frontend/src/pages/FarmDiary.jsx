import { useCallback, useEffect, useState } from "react";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

// Activity types (must match ACTIVITY_TYPES in the backend) with an icon and
// the unit a farmer usually counts that work in.
const ACTIVITIES = [
  { type: "seed", icon: "🫘", unit: "bag" },
  { type: "sowing", icon: "🌱", unit: "acre" },
  { type: "fertilizer", icon: "🧪", unit: "bag" },
  { type: "spraying", icon: "🧴", unit: "litre" },
  { type: "irrigation", icon: "💧", unit: "acre" },
  { type: "weeding", icon: "🌿", unit: "acre" },
  { type: "labour", icon: "👷", unit: "day" },
  { type: "picking", icon: "☁️", unit: "quintal" },
  { type: "sale", icon: "💰", unit: "quintal" },
  { type: "other", icon: "📝", unit: "kg" },
];
const ICON = Object.fromEntries(ACTIVITIES.map((a) => [a.type, a.icon]));
const UNITS = ["kg", "quintal", "litre", "bag", "acre", "day"];

function localIsoDate(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

export default function FarmDiary() {
  const { userId } = useApp();
  const { t, rupees, date } = useI18n();
  const [entries, setEntries] = useState(null);
  const [finance, setFinance] = useState(null);
  const [error, setError] = useState("");
  const [adding, setAdding] = useState(false);

  const reload = useCallback(() => {
    Promise.all([api.getActivities(userId), api.getFinance(userId)])
      .then(([list, summary]) => {
        setEntries(list);
        setFinance(summary);
        setError("");
      })
      .catch(() => setError("diary.loadError"));
  }, [userId]);

  useEffect(reload, [reload]);

  async function remove(entry) {
    if (!window.confirm(t("diary.confirmDelete"))) return;
    await api.deleteActivity(userId, entry.id).catch(() => {});
    reload();
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">

      <PageHero image="farmer-sowing.webp" icon="📒" title={t("diary.title")} subtitle={t("diary.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">

        {error && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            ⚠️ {t(error)}
          </p>
        )}

        {finance && <ProfitCard finance={finance} />}

        {!adding && (
          <Button className="mt-6 w-full text-lg" onClick={() => setAdding(true)}>
            ➕ {t("diary.add")}
          </Button>
        )}

        {adding && (
          <EntryForm
            onCancel={() => setAdding(false)}
            onSaved={() => {
              setAdding(false);
              reload();
            }}
          />
        )}

        {finance && Object.keys(finance.spent_by_type).length > 0 && (
          <Breakdown spentByType={finance.spent_by_type} />
        )}

        {/* Entries */}
        {entries && (
          <section className="mt-8">
            <h2 className="font-display text-xl font-semibold text-shield-950">{t("diary.entries")}</h2>
            {entries.length === 0 ? (
              <p className="mt-3 rounded-xl2 border-2 border-dashed border-shield-100 p-6 text-center text-sm text-shield-700/80">
                🌱 {t("diary.empty")}
              </p>
            ) : (
              <ul className="mt-3 space-y-2">
                {entries.map((entry) => {
                  const isSale = entry.activity_type === "sale";
                  return (
                    <li key={entry.id} className="flex items-start gap-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
                      <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-shield-100 text-xl">
                        {ICON[entry.activity_type]}
                      </span>
                      <div className="min-w-0 flex-1">
                        <div className="flex items-start justify-between gap-2">
                          <p className="font-bold text-shield-950">{t(`activity.${entry.activity_type}`)}</p>
                          {entry.amount != null && (
                            <p className={`shrink-0 font-bold ${isSale ? "text-shield-700" : "text-shield-950"}`}>
                              {isSale ? "+" : "−"} {rupees(entry.amount)}
                            </p>
                          )}
                        </div>
                        <p className="text-xs text-shield-700/70">
                          {date(entry.activity_date, { day: "numeric", month: "short", year: "numeric" })}
                          {entry.quantity != null && ` · ${entry.quantity} ${entry.unit ? t(`unit.${entry.unit}`) : ""}`}
                        </p>
                        {entry.notes && <p className="mt-1 text-sm text-shield-800/85">{entry.notes}</p>}
                      </div>
                      <button
                        type="button"
                        onClick={() => remove(entry)}
                        aria-label={t("diary.delete")}
                        className="shrink-0 rounded-full p-2 text-shield-700/50 hover:bg-alert-500/10 hover:text-alert-500"
                      >
                        🗑
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        )}
      </main>

      <BottomNav />
    </div>
  );
}


function ProfitCard({ finance }) {
  const { t, rupees } = useI18n();
  const isLoss = finance.profit < 0;

  return (
    <section className="mt-6 overflow-hidden rounded-xl2 bg-shield-900 text-cotton-50 shadow-soft">
      <div className="p-6">
        <p className="text-sm font-semibold text-turmeric-400">{t("diary.season", { season: finance.season })}</p>
        <p className="mt-2 text-sm text-cotton-50/70">{isLoss ? t("diary.loss") : t("diary.profit")}</p>
        <p className={`font-body text-5xl font-semibold tracking-tight ${isLoss ? "text-turmeric-400" : ""}`}>
          {rupees(Math.abs(finance.profit))}
        </p>
        <p className="mt-1 text-sm text-cotton-50/80">
          {finance.profit_per_acre != null
            ? t("diary.perAcre", { amount: `${isLoss ? "−" : ""}${rupees(Math.abs(finance.profit_per_acre))}` })
            : t("diary.perAcreHint")}
        </p>
      </div>
      <div className="grid grid-cols-2 divide-x divide-cotton-50/15 border-t border-cotton-50/15">
        <div className="p-4">
          <p className="text-xs text-cotton-50/70">⬇️ {t("diary.spent")}</p>
          <p className="mt-0.5 text-xl font-bold">{rupees(finance.spent)}</p>
        </div>
        <div className="p-4">
          <p className="text-xs text-cotton-50/70">⬆️ {t("diary.earned")}</p>
          <p className="mt-0.5 text-xl font-bold">{rupees(finance.earned)}</p>
        </div>
      </div>
    </section>
  );
}


// Spending per activity type, largest first, as simple horizontal bars.
function Breakdown({ spentByType }) {
  const { t, rupees } = useI18n();
  const rows = Object.entries(spentByType).sort((a, b) => b[1] - a[1]);
  const max = rows[0][1];

  return (
    <section className="mt-8">
      <h2 className="font-display text-xl font-semibold text-shield-950">{t("diary.breakdown")}</h2>
      <ul className="mt-3 space-y-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
        {rows.map(([type, amount]) => (
          <li key={type}>
            <div className="flex items-baseline justify-between gap-2 text-sm">
              <span className="font-semibold text-shield-900">
                {ICON[type]} {t(`activity.${type}`)}
              </span>
              <span className="font-bold tabular-nums text-shield-950">{rupees(amount)}</span>
            </div>
            <div className="mt-1 h-2 overflow-hidden rounded-full bg-shield-100">
              <div className="h-full rounded-full bg-shield-700" style={{ width: `${(amount / max) * 100}%` }} />
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}


function EntryForm({ onCancel, onSaved }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [type, setType] = useState("seed");
  const [entryDate, setEntryDate] = useState(localIsoDate());
  const [amount, setAmount] = useState("");
  const [quantity, setQuantity] = useState("");
  const [unit, setUnit] = useState("bag");
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function pickType(next) {
    setType(next.type);
    setUnit(next.unit);
  }

  async function save(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await api.addActivity(userId, {
        activity_type: type,
        activity_date: entryDate,
        amount: amount === "" ? null : Number(amount),
        quantity: quantity === "" ? null : Number(quantity),
        unit: quantity === "" ? null : unit,
        notes: notes.trim() || null,
      });
      onSaved();
    } catch {
      setError(t("diary.saveError"));
    } finally {
      setSaving(false);
    }
  }

  const inputClass =
    "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

  return (
    <form onSubmit={save} className="mt-6 rounded-xl2 border-2 border-shield-700 bg-cotton-50 p-5 shadow-soft animate-riseIn">
      <p className="text-sm font-bold text-shield-900">{t("diary.whatDid")}</p>
      <div className="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-5">
        {ACTIVITIES.map((a) => (
          <button
            key={a.type}
            type="button"
            onClick={() => pickType(a)}
            aria-pressed={type === a.type}
            className={`flex flex-col items-center gap-1 rounded-xl border-2 px-1 py-3 text-xs font-semibold transition ${
              type === a.type
                ? "border-shield-900 bg-shield-900 text-cotton-50"
                : "border-shield-100 text-shield-800 hover:border-shield-700"
            }`}
          >
            <span className="text-2xl">{a.icon}</span>
            {t(`activity.${a.type}`)}
          </button>
        ))}
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("diary.date")}</span>
          <input type="date" required value={entryDate} onChange={(e) => setEntryDate(e.target.value)} className={`mt-1.5 ${inputClass}`} />
        </label>
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">
            {type === "sale" ? t("diary.amountEarned") : t("diary.amountSpent")}
          </span>
          <input
            type="number"
            inputMode="decimal"
            min="0"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0"
            className={`mt-1.5 ${inputClass}`}
          />
        </label>
      </div>

      <div className="mt-4">
        <span className="text-sm font-semibold text-shield-900">{t("diary.quantity")}</span>
        <div className="mt-1.5 flex gap-2">
          <input
            type="number"
            inputMode="decimal"
            min="0"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            aria-label={t("diary.quantity")}
            className={`${inputClass} flex-1`}
          />
          <select value={unit} onChange={(e) => setUnit(e.target.value)} aria-label={t("diary.quantity")} className={`${inputClass} w-32`}>
            {UNITS.map((u) => (
              <option key={u} value={u}>
                {t(`unit.${u}`)}
              </option>
            ))}
          </select>
        </div>
      </div>

      <label className="mt-4 block">
        <span className="flex items-center justify-between gap-2">
          <span className="text-sm font-semibold text-shield-900">{t("diary.notes")}</span>
          <VoiceButton onText={(text) => setNotes((n) => (n ? `${n} ${text}` : text))} />
        </span>
        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          rows={2}
          maxLength={500}
          placeholder={t("diary.notesPlaceholder")}
          className={`mt-1.5 ${inputClass}`}
        />
      </label>

      {error && <p className="mt-3 text-sm font-semibold text-alert-500">{error}</p>}

      <div className="mt-5 flex gap-3">
        <Button type="button" variant="secondary" className="flex-1" onClick={onCancel}>
          {t("diary.cancel")}
        </Button>
        <Button type="submit" className="flex-1" disabled={saving}>
          {saving ? t("diary.saving") : t("diary.save")}
        </Button>
      </div>
    </form>
  );
}
