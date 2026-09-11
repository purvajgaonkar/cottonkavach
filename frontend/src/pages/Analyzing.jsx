import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

const STAGES = [
  "Preparing image",
  "Running Model 1",
  "Running Model 2",
  "Comparing predictions",
  "Preparing your result",
];

export default function Analyzing() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const { userId } = useApp();
  const [stage, setStage] = useState(0);

  useEffect(() => {
    if (!state?.imageUrl) {
      navigate("/scan");
      return;
    }

    const stageTimer = setInterval(() => {
      setStage((s) => Math.min(s + 1, STAGES.length - 1));
    }, 900);

    const minDelay = new Promise((resolve) => setTimeout(resolve, 2600));

    async function run() {
      try {
        if (!userId) {
          throw new Error("User session not found.");
        }

        // Convert the preview URL back into an image file.
        const response = await fetch(state.imageUrl);
        const blob = await response.blob();

        const file = new File(
          [blob],
          state.fileName || "cotton-leaf.jpg",
          {
            type: blob.type || "image/jpeg",
          }
        );

        // Send the real image to FastAPI.
        const result = await api.predict(userId, file);

        await minDelay;

        navigate("/result", {
          state: {
            result,
            imageUrl: state.imageUrl,
          },
        });
      } catch (err) {
        console.error("Prediction failed:", err);

        navigate("/scan", {
          state: {
            error:
              err.message ||
              "Unable to analyze the image. Please try again.",
          },
        });
      }
    }

    run();

    return () => clearInterval(stageTimer);
  }, [navigate, state]);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-shield-950 px-6 text-center text-cotton-50">
      <div className="relative flex h-28 w-28 items-center justify-center">
        <div className="absolute inset-0 animate-pulseSoft rounded-full bg-shield-800" />

        <ShieldMark
          className="relative h-14 w-14"
          tone="light"
          animate
        />
      </div>

      <h1 className="mt-8 font-display text-2xl font-semibold">
        Analyzing your crop...
      </h1>

      <ul className="mt-6 space-y-3">
        {STAGES.map((s, i) => (
          <li
            key={s}
            className={`text-sm font-medium transition-opacity duration-300 ${
              i <= stage
                ? "opacity-100 text-cotton-50"
                : "opacity-30 text-cotton-50"
            }`}
          >
            {i < stage ? "✓ " : i === stage ? "· " : "  "}
            {s}
          </li>
        ))}
      </ul>

      <p className="mt-10 max-w-xs text-xs text-cotton-50/50">
        Review 1 prototype — two-model comparison UI is ready.
        The trained models will be connected through the prediction API.
      </p>
    </div>
  );
}