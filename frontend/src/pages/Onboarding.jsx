import { useState } from "react";
import { useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import ProgressSteps from "../components/ProgressSteps";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { OPTION_KEYS } from "../i18n/farm";
import { INDIAN_STATES } from "../i18n/messages";

const STEP_KEYS = ["onboarding.step.about", "onboarding.step.farm", "onboarding.step.crop", "onboarding.step.ready"];

// Stored values stay in English; labels are translated through OPTION_KEYS.
const SOIL_TYPES = ["Black soil", "Red soil", "Alluvial soil", "Sandy loam", "Other"];
const IRRIGATION = ["Rain-fed", "Drip irrigation", "Canal", "Borewell", "Other"];
const VARIETIES = ["Bt Cotton", "Desi Cotton", "Hybrid Cotton", "Not sure yet"];

const EMPTY_FORM = {
  name: "",
  state: "",
  district: "",
  taluka: "",
  village: "",
  farm_size_acres: "",
  soil_type: "",
  irrigation_method: "",
  cotton_variety: "",
  previous_crop: "",
  sowing_date: "",
  farming_experience_years: "",
};

// Older profiles may have the state in any case ("maharashtra").
function matchState(value) {
  if (!value) return "";
  return INDIAN_STATES.find((s) => s.toLowerCase() === value.trim().toLowerCase()) || "";
}

function initialForm(profile) {
  if (!profile) return EMPTY_FORM;
  const form = { ...EMPTY_FORM };
  for (const key of Object.keys(EMPTY_FORM)) {
    if (profile[key] != null) form[key] = String(profile[key]);
  }
  form.state = matchState(profile.state);
  return form;
}

function Field({ label, hint, children }) {
  return (
    <label className="block">
      <span className="text-sm font-semibold text-shield-900">{label}</span>
      <div className="mt-2">{children}</div>
      {hint && <span className="mt-1.5 block text-xs text-shield-700/70">{hint}</span>}
    </label>
  );
}

const inputClass =
  "w-full rounded-xl2 border-2 border-shield-100 bg-cotton-50 px-4 py-3.5 text-base font-medium outline-none focus:border-shield-700 placeholder:text-shield-800/30";

function Pills({ options, value, onChange }) {
  const { t } = useI18n();
  return (
    <div className="flex flex-wrap gap-2">
      {options.map((opt) => (
        <button
          type="button"
          key={opt}
          onClick={() => onChange(opt)}
          className={`rounded-full border-2 px-4 py-2.5 text-sm font-semibold transition-colors ${
            value === opt
              ? "border-shield-900 bg-shield-900 text-cotton-50"
              : "border-shield-100 text-shield-800 hover:border-shield-700"
          }`}
        >
          {t(OPTION_KEYS[opt])}
        </button>
      ))}
    </div>
  );
}

/**
 * First-run onboarding, and (with `editing`) the profile editor at /profile.
 */
export default function Onboarding({ editing = false }) {
  const { userId, profile, setProfile } = useApp();
  const { t, stateName } = useI18n();
  const navigate = useNavigate();

  const [step, setStep] = useState(0);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState(() => initialForm(editing ? profile : null));

  function update(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function finish() {
    setSaving(true);
    // Blank fields go as null: the API rejects "" for numeric fields.
    const payload = Object.fromEntries(
      Object.entries(form).map(([key, value]) => [key, value === "" ? null : value])
    );
    try {
      const res = await api.saveProfile(userId, payload);
      setProfile(res.profile);
      navigate("/dashboard");
    } catch {
      // Even if the API call fails (e.g. backend not running for a quick
      // demo), let the farmer continue with locally held profile data.
      setProfile(form);
      navigate("/dashboard");
    } finally {
      setSaving(false);
    }
  }

  const lastStep = STEP_KEYS.length - 1;
  const outsideRegion = form.state && form.state !== "Maharashtra";

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center justify-between py-6">
        <div className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">
            {editing ? t("onboarding.editTitle") : "CottonKavach"}
          </span>
        </div>
        <LanguageSelector />
      </header>

      <main className="container-px flex-1 pb-24">
        <div className="mx-auto w-full max-w-md">
          <ProgressSteps total={STEP_KEYS.length} current={step} labels={STEP_KEYS.map((k) => t(k))} />

          {step === 0 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">{t("onboarding.about.title")}</h1>
              <Field label={t("onboarding.name")}>
                <input className={inputClass} value={form.name} onChange={(e) => update("name", e.target.value)} placeholder={t("onboarding.namePlaceholder")} />
              </Field>
              <Field label={t("onboarding.state")}>
                <select
                  className={`${inputClass} cursor-pointer`}
                  value={form.state}
                  onChange={(e) => update("state", e.target.value)}
                >
                  <option value="">{t("onboarding.statePlaceholder")}</option>
                  {INDIAN_STATES.map((s) => (
                    <option key={s} value={s}>
                      {stateName(s)}
                    </option>
                  ))}
                </select>
              </Field>
              {outsideRegion && (
                <p className="flex items-start gap-2 rounded-xl bg-turmeric-500/10 p-3 text-xs leading-relaxed text-shield-800/80">
                  <span>ℹ️</span>
                  {t("onboarding.regionNote")}
                </p>
              )}
              <Field label={t("onboarding.district")}>
                <input className={inputClass} value={form.district} onChange={(e) => update("district", e.target.value)} placeholder={t("onboarding.districtPlaceholder")} />
              </Field>
              <div className="grid grid-cols-2 gap-4">
                <Field label={t("onboarding.taluka")}>
                  <input className={inputClass} value={form.taluka} onChange={(e) => update("taluka", e.target.value)} placeholder={t("onboarding.taluka")} />
                </Field>
                <Field label={t("onboarding.village")}>
                  <input className={inputClass} value={form.village} onChange={(e) => update("village", e.target.value)} placeholder={t("onboarding.village")} />
                </Field>
              </div>
            </div>
          )}

          {step === 1 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">{t("onboarding.farm.title")}</h1>
              <Field label={t("onboarding.farmSize")}>
                <input type="number" min="0" className={inputClass} value={form.farm_size_acres} onChange={(e) => update("farm_size_acres", e.target.value)} placeholder="5" />
              </Field>
              <Field label={t("onboarding.soil")}>
                <Pills options={SOIL_TYPES} value={form.soil_type} onChange={(v) => update("soil_type", v)} />
              </Field>
              <Field label={t("onboarding.irrigation")}>
                <Pills options={IRRIGATION} value={form.irrigation_method} onChange={(v) => update("irrigation_method", v)} />
              </Field>
              <Field label={t("onboarding.experience")}>
                <input type="number" min="0" className={inputClass} value={form.farming_experience_years} onChange={(e) => update("farming_experience_years", e.target.value)} placeholder="12" />
              </Field>
            </div>
          )}

          {step === 2 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">{t("onboarding.crop.title")}</h1>
              <Field label={t("onboarding.variety")}>
                <Pills options={VARIETIES} value={form.cotton_variety} onChange={(v) => update("cotton_variety", v)} />
              </Field>
              <Field label={t("onboarding.previousCrop")}>
                <input className={inputClass} value={form.previous_crop} onChange={(e) => update("previous_crop", e.target.value)} placeholder={t("onboarding.previousCropPlaceholder")} />
              </Field>
              <Field label={t("onboarding.sowingDate")} hint={t("onboarding.sowingHint")}>
                <input type="date" className={inputClass} value={form.sowing_date} onChange={(e) => update("sowing_date", e.target.value)} />
              </Field>
            </div>
          )}

          {step === lastStep && (
            <div className="mt-8 animate-riseIn text-center">
              <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-shield-100">
                <ShieldMark className="h-11 w-11" animate />
              </div>
              <h1 className="mt-5 font-display text-2xl font-semibold text-shield-950">{t("onboarding.ready.title")}</h1>
              <p className="mt-2 text-shield-800/80">
                {form.name
                  ? t("onboarding.ready.welcomeName", { name: form.name.split(" ")[0] })
                  : t("onboarding.ready.welcome")}{" "}
                {t("onboarding.ready.body")}
              </p>
              <div className="mt-6 rounded-xl2 border border-shield-100 bg-shield-100/40 p-5 text-left text-sm">
                <p className="font-semibold text-shield-900">{t("onboarding.summary")}</p>
                <ul className="mt-2 space-y-1 text-shield-800/80">
                  <li>
                    📍 {[form.village, form.district, form.state && stateName(form.state)].filter(Boolean).join(", ") || "—"}
                  </li>
                  <li>
                    📐 {form.farm_size_acres ? t("dashboard.snapshot.acres", { n: form.farm_size_acres }) : "—"}
                    {form.soil_type && ` · ${t(OPTION_KEYS[form.soil_type])}`}
                  </li>
                  <li>🌿 {form.cotton_variety ? t(OPTION_KEYS[form.cotton_variety]) : "—"}</li>
                </ul>
              </div>
            </div>
          )}
        </div>
      </main>

      <div className="sticky bottom-0 border-t border-shield-100 bg-cotton-50/95 px-5 py-4 backdrop-blur">
        <div className="mx-auto flex max-w-md gap-3">
          {step > 0 && (
            <Button variant="secondary" className="flex-1" onClick={() => setStep((s) => s - 1)}>
              {t("onboarding.back")}
            </Button>
          )}
          {step < lastStep ? (
            <Button className="flex-1" onClick={() => setStep((s) => s + 1)}>
              {t("onboarding.continue")}
            </Button>
          ) : (
            <Button className="flex-1" onClick={finish} disabled={saving}>
              {saving
                ? t("onboarding.saving")
                : editing
                  ? t("onboarding.save")
                  : t("onboarding.finish")}
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
