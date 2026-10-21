import { useState } from "react";
import { Navigate, useLocation, Link } from "react-router-dom";
import Button from "../components/Button";
import ShieldMark from "../components/ShieldMark";
import LanguageSelector from "../components/LanguageSelector";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

// Below this averaged confidence the AI counts as unsure (matches the backend).
const LOW_CONFIDENCE = 0.7;

const STYLE = {
  healthy: { icon: "🌱", box: "border-shield-700/20 bg-shield-100", title: "text-shield-900" },
  unhealthy: { icon: "⚠️", box: "border-alert-500/30 bg-alert-500/10", title: "text-alert-500" },
  uncertain: { icon: "❔", box: "border-turmeric-500/30 bg-turmeric-500/10", title: "text-turmeric-600" },
};

export default function Result() {
  const { state } = useLocation();
  const { t } = useI18n();

  // Only ever show a real prediction from the API — never a placeholder.
  const result = state?.result;
  if (!result?.model1 || !result?.model2 || !result?.comparison) {
    return <Navigate to="/dashboard" replace />;
  }

  const { model1, model2, comparison } = result;
  const finalPrediction = comparison.final_prediction;
  const style = STYLE[finalPrediction] ?? STYLE.uncertain;

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center justify-between gap-3 py-5">
        <Link to="/dashboard" className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">CottonKavach</span>
        </Link>
        <LanguageSelector />
      </header>

      <main className="container-px flex-1 pb-12">
        <div className="mx-auto w-full max-w-md">
          {result.is_demo && (
            <p className="mb-4 rounded-xl2 bg-turmeric-500/15 px-4 py-3 text-sm font-bold text-shield-950">
              🧪 {t("result.demo")}
            </p>
          )}

          {state.imageUrl && (
            <img src={state.imageUrl} alt="" className="h-48 w-full rounded-xl2 object-cover shadow-card" />
          )}

          <div className={`mt-5 rounded-xl2 border-2 p-6 text-center shadow-soft ${style.box}`}>
            <div className="text-4xl">{style.icon}</div>
            <h1 className={`mt-3 font-display text-3xl font-semibold ${style.title}`}>
              {t(`health.${finalPrediction}`)}
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-shield-800/80">
              {comparison.agreement ? t("result.agree") : t("result.disagree")}
            </p>
            {comparison.agreement && (
              <div className="mt-4 inline-flex items-center rounded-full bg-cotton-50 px-4 py-2 text-xs font-bold text-shield-800">
                ✓ {t("result.agreementBadge")}
              </div>
            )}
          </div>

          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            <ModelCard n={1} model={model1} />
            <ModelCard n={2} model={model2} />
          </div>

          <div className="mt-5 rounded-xl2 border border-shield-100 bg-cotton-50 p-5">
            <p className="text-sm font-bold text-shield-900">{t("result.next")}</p>
            <p className="mt-1.5 text-sm leading-relaxed text-shield-800/80">{t(`result.next.${finalPrediction}`)}</p>
            {finalPrediction === "unhealthy" && (
              <Link to="/pests" className="mt-3 inline-block text-sm font-semibold text-shield-700 underline underline-offset-2">
                🐛 {t("result.pestsLink")}
              </Link>
            )}
          </div>

          {result.scan_id && state.imageUrl && (
            <AskExpert
              scanId={result.scan_id}
              imageUrl={state.imageUrl}
              unsure={
                finalPrediction === "uncertain" ||
                (model1.confidence + model2.confidence) / 2 < LOW_CONFIDENCE
              }
            />
          )}

          <div className="mt-4 flex items-start gap-2 rounded-xl2 bg-shield-100/50 p-4 text-xs leading-relaxed text-shield-800/70">
            <span>🛡</span>
            {t("result.disclaimer")}
          </div>

          <div className="mt-6 flex flex-col gap-3">
            <Link to="/scan">
              <Button variant="secondary" className="w-full">{t("result.again")}</Button>
            </Link>
            <Link to="/dashboard">
              <Button className="w-full">{t("result.back")}</Button>
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}


function ModelCard({ n, model }) {
  const { t } = useI18n();
  const healthy = model.prediction === "healthy";

  return (
    <div className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
      <div className="flex items-center justify-between">
        <p className="text-sm font-bold text-shield-950">
          {t("result.model", { n })} <span className="font-normal text-shield-700/60">· {model.name}</span>
        </p>
        <span className="rounded-full bg-shield-100 px-2.5 py-1 text-xs font-bold text-shield-800">
          {Math.round(model.confidence * 100)}%
        </span>
      </div>
      <p className="mt-3 text-lg font-semibold text-shield-950">
        {healthy ? "🌱" : "⚠️"} {t(`health.${model.prediction}`)}
      </p>
      <div className="mt-3 h-2 overflow-hidden rounded-full bg-shield-100">
        <div className="h-full rounded-full bg-shield-700" style={{ width: `${model.confidence * 100}%` }} />
      </div>
      <p className="mt-2 text-xs text-shield-700/70">{t("result.confidence")}</p>
    </div>
  );
}


function AskExpert({ scanId, imageUrl, unsure }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [note, setNote] = useState("");
  const [status, setStatus] = useState("idle");

  async function send() {
    setStatus("sending");
    try {
      const blob = await (await fetch(imageUrl)).blob();
      await api.askExpert(userId, scanId, blob, note.trim());
      setStatus("sent");
    } catch {
      setStatus("error");
    }
  }

  if (status === "sent") {
    return (
      <p className="mt-5 rounded-xl2 border-2 border-shield-600/30 bg-shield-100 p-4 text-sm font-semibold text-shield-900">
        ✅ {t("expert.sent")}
      </p>
    );
  }

  return (
    <section
      className={`mt-5 rounded-xl2 border-2 p-5 ${
        unsure ? "border-turmeric-500/50 bg-turmeric-500/10" : "border-shield-100 bg-cotton-50"
      }`}
    >
      <h2 className="font-body text-base font-bold text-shield-950">👩‍🌾 {t("expert.askTitle")}</h2>
      <p className="mt-1 text-sm leading-relaxed text-shield-800/80">
        {unsure ? t("expert.askBody.unsure") : t("expert.askBody.other")}
      </p>
      <div className="mt-3 flex justify-end">
        <VoiceButton onText={(text) => setNote((n) => (n ? `${n} ${text}` : text))} />
      </div>
      <textarea
        rows={2}
        maxLength={1000}
        value={note}
        onChange={(e) => setNote(e.target.value)}
        placeholder={t("expert.notePlaceholder")}
        className="mt-2 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-2.5 text-sm outline-none focus:border-shield-700"
      />
      {status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500">{t("expert.sendError")}</p>}
      <Button
        variant={unsure ? "primary" : "secondary"}
        className="mt-3 w-full"
        onClick={send}
        disabled={status === "sending"}
      >
        {status === "sending" ? t("expert.sending") : `📤 ${t("expert.send")}`}
      </Button>
    </section>
  );
}
