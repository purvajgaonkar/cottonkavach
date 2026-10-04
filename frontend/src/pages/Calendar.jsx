import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

// Task categories (must match CATEGORIES in backend/routes/calendar.py).
const CATEGORIES = [
  { key: "spraying", icon: "🧴" },
  { key: "fertilizer", icon: "🧪" },
  { key: "irrigation", icon: "💧" },
  { key: "weeding", icon: "🌿" },
  { key: "labour", icon: "👷" },
  { key: "picking", icon: "☁️" },
  { key: "market", icon: "💰" },
  { key: "purchase", icon: "🛒" },
  { key: "meeting", icon: "👥" },
  { key: "other", icon: "📝" },
];
const CATEGORY_ICON = Object.fromEntries(CATEGORIES.map((c) => [c.key, c.icon]));
const ACTIVITY_ICON = {
  seed: "🫘", sowing: "🌱", fertilizer: "🧪", spraying: "🧴", irrigation: "💧",
  weeding: "🌿", labour: "👷", picking: "☁️", sale: "💰", other: "📝",
};

function iso(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

// The 6-week grid shown for a month, Sunday first.
function monthGrid(year, month) {
  const first = new Date(year, month, 1);
  const start = new Date(year, month, 1 - first.getDay());
  return Array.from({ length: 42 }, (_, i) => new Date(start.getFullYear(), start.getMonth(), start.getDate() + i));
}

function groupBy(list, key) {
  const out = {};
  for (const item of list) (out[item[key]] ??= []).push(item);
  return out;
}

export default function Calendar() {
  const { userId } = useApp();
  const { t, date } = useI18n();
  const todayIso = iso(new Date());
  const [cursor, setCursor] = useState(() => ({ year: new Date().getFullYear(), month: new Date().getMonth() }));
  const [selected, setSelected] = useState(todayIso);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [adding, setAdding] = useState(false);
  const [cropStatus, setCropStatus] = useState(null);

  const grid = useMemo(() => monthGrid(cursor.year, cursor.month), [cursor]);
  const rangeStart = iso(grid[0]);
  const rangeEnd = iso(grid[grid.length - 1]);

  const reload = useCallback(() => {
    api
      .getCalendar(userId, rangeStart, rangeEnd)
      .then((result) => {
        setData(result);
        setError("");
      })
      .catch(() => setError("calendar.loadError"));
  }, [userId, rangeStart, rangeEnd]);

  useEffect(reload, [reload]);

  useEffect(() => {
    api.getCropStatus(userId).then(setCropStatus).catch(() => {});
  }, [userId]);

  const tasksByDay = useMemo(() => groupBy(data?.tasks ?? [], "task_date"), [data]);
  const stagesByDay = useMemo(() => groupBy(data?.stage_events ?? [], "date"), [data]);
  const diaryByDay = useMemo(() => groupBy(data?.activities ?? [], "date"), [data]);

  function moveMonth(step) {
    setCursor(({ year, month }) => {
      const d = new Date(year, month + step, 1);
      return { year: d.getFullYear(), month: d.getMonth() };
    });
  }

  function goToday() {
    const now = new Date();
    setCursor({ year: now.getFullYear(), month: now.getMonth() });
    setSelected(todayIso);
  }

  function pick(day) {
    setSelected(iso(day));
    if (day.getMonth() !== cursor.month) setCursor({ year: day.getFullYear(), month: day.getMonth() });
  }

  async function toggleDone(task) {
    setData((d) => ({ ...d, tasks: d.tasks.map((x) => (x.id === task.id ? { ...x, done: !x.done } : x)) }));
    await api.updateTask(userId, task.id, { done: !task.done }).catch(reload);
  }

  async function remove(task) {
    if (!window.confirm(t("calendar.confirmDelete"))) return;
    await api.deleteTask(userId, task.id).catch(() => {});
    reload();
  }

  async function addSuggestion(title) {
    await api.addTask(userId, { title, category: "other", task_date: selected }).catch(() => {});
    reload();
  }

  const weekdays = grid.slice(0, 7).map((d) => date(iso(d), { weekday: "narrow" }));
  const dayTasks = tasksByDay[selected] ?? [];
  const dayStages = stagesByDay[selected] ?? [];
  const dayDiary = diaryByDay[selected] ?? [];
  const isEmptyDay = !dayTasks.length && !dayStages.length && !dayDiary.length;

  // Suggested work for the crop's current stage (texts in i18n/farm.js).
  const stage = cropStatus?.stage && cropStatus.stage !== "not_sown" ? cropStatus.stage : null;
  const suggestions = stage
    ? [1, 2, 3, 4, 5].map((n) => `stage.${stage}.task${n}`).filter((key) => t(key) !== key).map((key) => t(key))
    : [];
  const existingTitles = new Set(dayTasks.map((task) => task.title));

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmer-picking.webp" icon="📅" title={t("calendar.title")} subtitle={t("calendar.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        {error && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            ⚠️ {t(error)}
          </p>
        )}

        {/* Month */}
        <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
          <div className="flex items-center justify-between gap-2">
            <button
              type="button"
              onClick={() => moveMonth(-1)}
              aria-label={t("calendar.prevMonth")}
              className="flex h-11 w-11 items-center justify-center rounded-full text-xl font-bold text-shield-800 hover:bg-shield-100"
            >
              ‹
            </button>
            <div className="text-center">
              <p className="font-display text-xl font-semibold text-shield-950">
                {date(`${cursor.year}-${String(cursor.month + 1).padStart(2, "0")}-01`, { month: "long", year: "numeric" })}
              </p>
              <button type="button" onClick={goToday} className="text-xs font-bold text-shield-700 underline underline-offset-2">
                {t("calendar.today")}
              </button>
            </div>
            <button
              type="button"
              onClick={() => moveMonth(1)}
              aria-label={t("calendar.nextMonth")}
              className="flex h-11 w-11 items-center justify-center rounded-full text-xl font-bold text-shield-800 hover:bg-shield-100"
            >
              ›
            </button>
          </div>

          <div className="mt-3 grid grid-cols-7 text-center text-xs font-bold text-shield-700/70">
            {weekdays.map((w, i) => (
              <div key={i} className="py-1">
                {w}
              </div>
            ))}
          </div>
          <div className="grid grid-cols-7 gap-1">
            {grid.map((day) => {
              const key = iso(day);
              const inMonth = day.getMonth() === cursor.month;
              const isSelected = key === selected;
              const isToday = key === todayIso;
              const tasks = tasksByDay[key] ?? [];
              const pending = tasks.some((task) => !task.done);
              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => pick(day)}
                  aria-pressed={isSelected}
                  aria-label={date(key, { day: "numeric", month: "long" })}
                  className={`flex aspect-square flex-col items-center justify-center rounded-xl text-sm font-semibold transition ${
                    isSelected
                      ? "bg-shield-900 text-cotton-50"
                      : isToday
                        ? "bg-turmeric-400/25 text-shield-950 ring-2 ring-turmeric-500"
                        : inMonth
                          ? "text-shield-950 hover:bg-shield-100"
                          : "text-shield-700/35 hover:bg-shield-100/50"
                  }`}
                >
                  {day.getDate()}
                  <span className="mt-0.5 flex h-1.5 gap-0.5">
                    {tasks.length > 0 && (
                      <span className={`h-1.5 w-1.5 rounded-full ${pending ? "bg-turmeric-500" : "bg-shield-600/50"}`} />
                    )}
                    {stagesByDay[key] && <span className="h-1.5 w-1.5 rounded-full bg-shield-600" />}
                    {diaryByDay[key] && <span className="h-1.5 w-1.5 rounded-full bg-soil-500" />}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="mt-3 flex flex-wrap justify-center gap-x-4 gap-y-1 text-[11px] font-semibold text-shield-700/80">
            <span className="flex items-center gap-1">
              <span className="h-2 w-2 rounded-full bg-turmeric-500" /> {t("calendar.legend.task")}
            </span>
            <span className="flex items-center gap-1">
              <span className="h-2 w-2 rounded-full bg-shield-600" /> {t("calendar.legend.stage")}
            </span>
            <span className="flex items-center gap-1">
              <span className="h-2 w-2 rounded-full bg-soil-500" /> {t("calendar.legend.diary")}
            </span>
          </div>
        </section>

        {/* Selected day */}
        <section className="mt-6">
          <h2 className="font-display text-xl font-semibold text-shield-950">
            {selected === todayIso && `${t("calendar.today")} · `}
            {date(selected, { weekday: "long", day: "numeric", month: "long" })}
          </h2>

          {data && isEmptyDay && !adding && (
            <p className="mt-3 rounded-xl2 border-2 border-dashed border-shield-100 p-5 text-center text-sm text-shield-700/80">
              {t("calendar.nothing")}
            </p>
          )}

          <ul className="mt-3 space-y-2">
            {dayStages.map((event) => (
              <li key={event.stage} className="flex items-center gap-3 rounded-xl2 bg-shield-100 p-4">
                <span className="text-2xl">🌱</span>
                <p className="font-bold text-shield-950">
                  {event.stage === "sowing"
                    ? t("calendar.sown")
                    : t("calendar.stageBegins", { stage: t(`stage.${event.stage}.name`) })}
                </p>
              </li>
            ))}

            {dayTasks.map((task) => {
              const overdue = !task.done && task.task_date < todayIso;
              return (
                <li
                  key={task.id}
                  className={`flex items-start gap-3 rounded-xl2 border bg-cotton-50 p-4 shadow-card ${
                    overdue ? "border-alert-500/40" : "border-shield-100"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => toggleDone(task)}
                    aria-pressed={task.done}
                    aria-label={task.done ? t("calendar.markNotDone") : t("calendar.markDone")}
                    className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 text-sm font-bold transition ${
                      task.done ? "border-shield-700 bg-shield-700 text-cotton-50" : "border-shield-700/40 hover:border-shield-700"
                    }`}
                  >
                    {task.done ? "✓" : ""}
                  </button>
                  <div className="min-w-0 flex-1">
                    <p className={`font-bold ${task.done ? "text-shield-700/60 line-through" : "text-shield-950"}`}>
                      {CATEGORY_ICON[task.category]} {task.title}
                    </p>
                    <p className="text-xs text-shield-700/70">
                      {[task.task_time, t(`calcat.${task.category}`)].filter(Boolean).join(" · ")}
                      {overdue && <span className="ml-2 font-bold text-alert-500">{t("calendar.overdue")}</span>}
                    </p>
                    {task.notes && <p className="mt-1 text-sm text-shield-800/85">{task.notes}</p>}
                  </div>
                  <button
                    type="button"
                    onClick={() => remove(task)}
                    aria-label={t("calendar.delete")}
                    className="shrink-0 rounded-full p-2 text-shield-700/50 hover:bg-alert-500/10 hover:text-alert-500"
                  >
                    🗑
                  </button>
                </li>
              );
            })}

            {dayDiary.map((entry) => (
              <li key={entry.id}>
                <Link to="/diary" className="flex items-center gap-3 rounded-xl2 border border-soil-500/30 bg-soil-500/5 p-4">
                  <span className="text-xl">{ACTIVITY_ICON[entry.activity_type] ?? "📒"}</span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-xs font-bold uppercase tracking-wide text-soil-700">{t("calendar.diary")}</span>
                    <span className="block truncate font-semibold text-shield-950">
                      {t(`activity.${entry.activity_type}`)}
                      {entry.notes && ` — ${entry.notes}`}
                    </span>
                  </span>
                  <span className="text-shield-700/60">›</span>
                </Link>
              </li>
            ))}
          </ul>

          {!adding && (
            <Button className="mt-4 w-full text-lg" onClick={() => setAdding(true)}>
              ➕ {t("calendar.add")}
            </Button>
          )}
          {adding && (
            <TaskForm
              initialDate={selected}
              onCancel={() => setAdding(false)}
              onSaved={(savedDate) => {
                setAdding(false);
                setSelected(savedDate);
                reload();
              }}
            />
          )}
        </section>

        {/* Suggestions from the crop stage */}
        {suggestions.length > 0 && (
          <section className="mt-8">
            <h3 className="text-sm font-bold uppercase tracking-wide text-shield-700">
              🌿 {t("calendar.suggested")} · {t(`stage.${stage}.name`)}
            </h3>
            <p className="mt-1 text-xs text-shield-700/70">{t("calendar.suggestedHint")}</p>
            <ul className="mt-3 space-y-2">
              {suggestions.map((text) => (
                <li key={text} className="flex items-center gap-3 rounded-xl2 border border-shield-100 bg-cotton-100 p-3">
                  <p className="flex-1 text-sm font-semibold text-shield-900">{text}</p>
                  {existingTitles.has(text) ? (
                    <span className="shrink-0 px-3 text-lg text-shield-700">✓</span>
                  ) : (
                    <button
                      type="button"
                      onClick={() => addSuggestion(text)}
                      aria-label={t("calendar.addSuggestion")}
                      className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-shield-900 text-xl font-bold text-cotton-50 hover:bg-shield-800"
                    >
                      +
                    </button>
                  )}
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

function TaskForm({ initialDate, onCancel, onSaved }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [category, setCategory] = useState("other");
  const [title, setTitle] = useState("");
  const [taskDate, setTaskDate] = useState(initialDate);
  const [taskTime, setTaskTime] = useState("");
  const [repeat, setRepeat] = useState("none");
  const [repeatCount, setRepeatCount] = useState(4);
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function save(e) {
    e.preventDefault();
    const cleanTitle = title.trim() || t(`calcat.${category}`);
    setSaving(true);
    setError("");
    try {
      await api.addTask(userId, {
        title: cleanTitle,
        category,
        task_date: taskDate,
        task_time: taskTime || null,
        notes: notes.trim() || null,
        repeat,
        repeat_count: repeat === "none" ? 1 : Number(repeatCount),
      });
      onSaved(taskDate);
    } catch {
      setError(t("calendar.saveError"));
    } finally {
      setSaving(false);
    }
  }

  const inputClass =
    "w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700";

  return (
    <form onSubmit={save} className="mt-4 rounded-xl2 border-2 border-shield-700 bg-cotton-50 p-5 shadow-soft animate-riseIn">
      <p className="text-sm font-bold text-shield-900">{t("calendar.whatWork")}</p>
      <div className="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-5">
        {CATEGORIES.map((c) => (
          <button
            key={c.key}
            type="button"
            onClick={() => setCategory(c.key)}
            aria-pressed={category === c.key}
            className={`flex flex-col items-center gap-1 rounded-xl border-2 px-1 py-3 text-xs font-semibold transition ${
              category === c.key
                ? "border-shield-900 bg-shield-900 text-cotton-50"
                : "border-shield-100 text-shield-800 hover:border-shield-700"
            }`}
          >
            <span className="text-2xl">{c.icon}</span>
            {t(`calcat.${c.key}`)}
          </button>
        ))}
      </div>

      <label className="mt-4 block">
        <span className="flex items-center justify-between gap-2">
          <span className="text-sm font-semibold text-shield-900">{t("calendar.task")}</span>
          <VoiceButton onText={(text) => setTitle((v) => (v ? `${v} ${text}` : text))} />
        </span>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          maxLength={200}
          placeholder={t("calendar.taskPlaceholder")}
          className={`mt-1.5 ${inputClass}`}
        />
      </label>

      <div className="mt-4 grid grid-cols-2 gap-4">
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("calendar.date")}</span>
          <input type="date" required value={taskDate} onChange={(e) => setTaskDate(e.target.value)} className={`mt-1.5 ${inputClass}`} />
        </label>
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("calendar.time")}</span>
          <input type="time" value={taskTime} onChange={(e) => setTaskTime(e.target.value)} className={`mt-1.5 ${inputClass}`} />
        </label>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-4">
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("calendar.repeat")}</span>
          <select value={repeat} onChange={(e) => setRepeat(e.target.value)} className={`mt-1.5 ${inputClass}`}>
            {["none", "daily", "weekly"].map((r) => (
              <option key={r} value={r}>
                {t(`calendar.repeat.${r}`)}
              </option>
            ))}
          </select>
        </label>
        {repeat !== "none" && (
          <label className="block">
            <span className="text-sm font-semibold text-shield-900">{t("calendar.repeatCount")}</span>
            <input
              type="number"
              inputMode="numeric"
              min="2"
              max="30"
              value={repeatCount}
              onChange={(e) => setRepeatCount(e.target.value)}
              className={`mt-1.5 ${inputClass}`}
            />
          </label>
        )}
      </div>

      <label className="mt-4 block">
        <span className="text-sm font-semibold text-shield-900">{t("calendar.notes")}</span>
        <textarea value={notes} onChange={(e) => setNotes(e.target.value)} rows={2} maxLength={500} className={`mt-1.5 ${inputClass}`} />
      </label>

      {error && <p className="mt-3 text-sm font-semibold text-alert-500">{error}</p>}

      <div className="mt-5 flex gap-3">
        <Button type="button" variant="secondary" className="flex-1" onClick={onCancel}>
          {t("calendar.cancel")}
        </Button>
        <Button type="submit" className="flex-1" disabled={saving}>
          {saving ? t("calendar.saving") : t("calendar.save")}
        </Button>
      </div>
    </form>
  );
}
