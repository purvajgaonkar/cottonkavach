import { useState } from "react";
import { useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import ProgressSteps from "../components/ProgressSteps";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

const STEP_LABELS = ["About You", "Your Farm", "Your Cotton Crop", "You're Ready"];

const SOIL_TYPES = ["Black soil", "Red soil", "Alluvial soil", "Sandy loam", "Other"];
const IRRIGATION = ["Rain-fed", "Drip irrigation", "Canal", "Borewell", "Other"];
const VARIETIES = ["Bt Cotton", "Desi Cotton", "Hybrid Cotton", "Not sure yet"];

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="text-sm font-semibold text-shield-900">{label}</span>
      <div className="mt-2">{children}</div>
    </label>
  );
}

const inputClass =
  "w-full rounded-xl2 border-2 border-shield-100 bg-cotton-50 px-4 py-3.5 text-base font-medium outline-none focus:border-shield-700 placeholder:text-shield-800/30";

function Pills({ options, value, onChange }) {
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
          {opt}
        </button>
      ))}
    </div>
  );
}

export default function Onboarding() {
  const [step, setStep] = useState(0);
  const [saving, setSaving] = useState(false);
  const { userId, setProfile } = useApp();
  const navigate = useNavigate();

  const [form, setForm] = useState({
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
  });

  function update(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function finish() {
    setSaving(true);
    try {
      const res = await api.saveProfile(userId, form);
      setProfile(res.profile);
      navigate("/dashboard");
    } catch (err) {
      // Even if the API call fails (e.g. backend not running for a quick
      // demo), let the farmer continue with locally held profile data.
      setProfile(form);
      navigate("/dashboard");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center gap-2.5 py-6">
        <ShieldMark className="h-8 w-8" />
        <span className="font-display text-lg font-semibold text-shield-950">KapasKavach</span>
      </header>

      <main className="container-px flex-1 pb-24">
        <div className="mx-auto w-full max-w-md">
          <ProgressSteps total={4} current={step} labels={STEP_LABELS} />

          {step === 0 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">About you</h1>
              <Field label="Your full name">
                <input className={inputClass} value={form.name} onChange={(e) => update("name", e.target.value)} placeholder="e.g. Ramesh Patil" />
              </Field>
              <Field label="State">
                <input className={inputClass} value={form.state} onChange={(e) => update("state", e.target.value)} placeholder="e.g. Maharashtra" />
              </Field>
              <Field label="District">
                <input className={inputClass} value={form.district} onChange={(e) => update("district", e.target.value)} placeholder="e.g. Yavatmal" />
              </Field>
              <div className="grid grid-cols-2 gap-4">
                <Field label="Taluka">
                  <input className={inputClass} value={form.taluka} onChange={(e) => update("taluka", e.target.value)} placeholder="Taluka" />
                </Field>
                <Field label="Village">
                  <input className={inputClass} value={form.village} onChange={(e) => update("village", e.target.value)} placeholder="Village" />
                </Field>
              </div>
            </div>
          )}

          {step === 1 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">Your farm</h1>
              <Field label="Farm size (in acres)">
                <input type="number" min="0" className={inputClass} value={form.farm_size_acres} onChange={(e) => update("farm_size_acres", e.target.value)} placeholder="e.g. 5" />
              </Field>
              <Field label="Soil type">
                <Pills options={SOIL_TYPES} value={form.soil_type} onChange={(v) => update("soil_type", v)} />
              </Field>
              <Field label="Irrigation method">
                <Pills options={IRRIGATION} value={form.irrigation_method} onChange={(v) => update("irrigation_method", v)} />
              </Field>
              <Field label="Years of farming experience">
                <input type="number" min="0" className={inputClass} value={form.farming_experience_years} onChange={(e) => update("farming_experience_years", e.target.value)} placeholder="e.g. 12" />
              </Field>
            </div>
          )}

          {step === 2 && (
            <div className="mt-8 animate-riseIn space-y-5">
              <h1 className="font-display text-2xl font-semibold text-shield-950">Your cotton crop</h1>
              <Field label="Cotton variety">
                <Pills options={VARIETIES} value={form.cotton_variety} onChange={(v) => update("cotton_variety", v)} />
              </Field>
              <Field label="Previous crop grown here">
                <input className={inputClass} value={form.previous_crop} onChange={(e) => update("previous_crop", e.target.value)} placeholder="e.g. Soybean" />
              </Field>
              <Field label="Sowing date">
                <input type="date" className={inputClass} value={form.sowing_date} onChange={(e) => update("sowing_date", e.target.value)} />
              </Field>
            </div>
          )}

          {step === 3 && (
            <div className="mt-8 animate-riseIn text-center">
              <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-shield-100">
                <ShieldMark className="h-11 w-11" animate />
              </div>
              <h1 className="mt-5 font-display text-2xl font-semibold text-shield-950">You're ready 🌱</h1>
              <p className="mt-2 text-shield-800/80">
                {form.name ? `Welcome, ${form.name.split(" ")[0]}.` : "Welcome."} Your
                farm profile is set up. You can update it anytime from Settings.
              </p>
              <div className="mt-6 rounded-xl2 border border-shield-100 bg-shield-100/40 p-5 text-left text-sm">
                <p className="font-semibold text-shield-900">Summary</p>
                <ul className="mt-2 space-y-1 text-shield-800/80">
                  <li>{form.village || "Village"}, {form.district || "District"}, {form.state || "State"}</li>
                  <li>{form.farm_size_acres || "—"} acres · {form.soil_type || "Soil not set"}</li>
                  <li>{form.cotton_variety || "Cotton variety not set"}</li>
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
              Back
            </Button>
          )}
          {step < 3 ? (
            <Button className="flex-1" onClick={() => setStep((s) => s + 1)}>
              Continue
            </Button>
          ) : (
            <Button className="flex-1" onClick={finish} disabled={saving}>
              {saving ? "Setting up..." : "Go to my dashboard"}
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
