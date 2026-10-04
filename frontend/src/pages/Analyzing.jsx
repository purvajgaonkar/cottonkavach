import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";

const STAGE_KEYS = ["an.stage1", "an.stage2", "an.stage3", "an.stage4", "an.stage5"];

export default function Analyzing() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const { userId } = useApp();
  const { t } = useI18n();
  const [stage, setStage] = useState(0);
  // React may run effects twice (StrictMode); each photo must be sent once,
  // or the scan is saved twice.
  const submitted = useRef(false);

  useEffect(() => {
    if (!state?.imageUrl) {
      navigate("/scan");
      return;
    }

    const stageTimer = setInterval(() => {
      setStage((s) => Math.min(s + 1, STAGE_KEYS.length - 1));
    }, 900);

    if (submitted.current) return () => clearInterval(stageTimer);
    submitted.current = true;

    const minDelay = new Promise((resolve) => setTimeout(resolve, 2600));

    async function run() {
      try {
        // Turn the preview URL back into a file and send it to the API.
        const blob = await (await fetch(state.imageUrl)).blob();
        const file = new File([blob], state.fileName || "cotton-leaf.jpg", {
          type: blob.type || "image/jpeg",
        });

        const result = await api.predict(userId, file);
        await minDelay;

        navigate("/result", { state: { result, imageUrl: state.imageUrl } });
      } catch (err) {
        // Scan shows this message (e.g. the region restriction or a bad image).
        navigate("/scan", { state: { error: err.message || null } });
      }
    }

    run();

    return () => clearInterval(stageTimer);
  }, [navigate, state, userId]);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-shield-950 px-6 text-center text-cotton-50">
      <div className="relative flex h-28 w-28 items-center justify-center">
        <div className="absolute inset-0 animate-pulseSoft rounded-full bg-shield-800" />
        <ShieldMark className="relative h-14 w-14" tone="light" animate />
      </div>

      <h1 className="mt-8 font-display text-2xl font-semibold">{t("an.title")}</h1>

      <ul className="mt-6 space-y-3">
        {STAGE_KEYS.map((key, i) => (
          <li
            key={key}
            className={`text-sm font-medium text-cotton-50 transition-opacity duration-300 ${
              i <= stage ? "opacity-100" : "opacity-30"
            }`}
          >
            {i < stage ? "✓ " : i === stage ? "· " : "  "}
            {t(key)}
          </li>
        ))}
      </ul>

      <p className="mt-10 max-w-xs text-xs text-cotton-50/60">{t("an.note")}</p>
    </div>
  );
}
