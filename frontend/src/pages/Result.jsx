import { useLocation, useNavigate, Link } from "react-router-dom";
import Button from "../components/Button";
import ShieldMark from "../components/ShieldMark";

export default function Result() {
  const { state } = useLocation();
  const navigate = useNavigate();

  if (!state?.result) {
    navigate("/dashboard");
    return null;
  }

  const { result, imageUrl } = state;

  const model1 = result?.model1 || {
    prediction: "unhealthy",
    confidence: 0.96,
  };

  const model2 = result?.model2 || {
    prediction: "unhealthy",
    confidence: 0.94,
  };

  const model1Healthy = model1.prediction === "healthy";
  const model2Healthy = model2.prediction === "healthy";

  const modelsAgree = model1Healthy === model2Healthy;

  const finalPrediction = modelsAgree
    ? model1Healthy
      ? "healthy"
      : "unhealthy"
    : "uncertain";

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center gap-3 py-5">
        <Link to="/dashboard" className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">KapasKavach</span>
        </Link>
      </header>

      <main className="container-px flex-1 pb-12">
        <div className="mx-auto w-full max-w-md">
          {imageUrl && (
            <img src={imageUrl} alt="Scanned cotton leaf" className="h-48 w-full rounded-xl2 object-cover shadow-card" />
          )}

          <div
            className={`mt-5 rounded-xl2 p-6 text-center shadow-soft ${
              finalPrediction === "unhealthy"
                ? "border-2 border-alert-500/30 bg-alert-500/10"
                : finalPrediction === "healthy"
                  ? "border-2 border-shield-700/20 bg-shield-100"
                  : "border-2 border-turmeric-500/30 bg-turmeric-500/10"
            }`}
          >
            <div className="text-4xl">
              {finalPrediction === "healthy"
                ? "🌱"
                : finalPrediction === "unhealthy"
                  ? "⚠️"
                  : "⚠️"}
            </div>

            <h1
              className={`mt-3 font-display text-2xl font-semibold ${
                finalPrediction === "unhealthy"
                  ? "text-alert-500"
                  : finalPrediction === "healthy"
                    ? "text-shield-900"
                    : "text-turmeric-700"
              }`}
            >
              {finalPrediction === "healthy"
                ? "Healthy"
                : finalPrediction === "unhealthy"
                  ? "Unhealthy"
                  : "Uncertain"}
            </h1>

            <p className="mt-2 text-sm leading-relaxed text-shield-800/80">
              {modelsAgree
                ? "Both AI models agree on this prediction."
                : "The two AI models produced different predictions."}
            </p>

            {modelsAgree && (
              <div className="mt-4 inline-flex items-center rounded-full bg-cotton-50 px-4 py-2 text-xs font-bold text-shield-800">
                ✓ Model Agreement
              </div>
            )}
          </div>

          <div className="mt-5 grid gap-3 sm:grid-cols-2">

            <ModelCard
              name="Model 1"
              prediction={model1.prediction}
              confidence={model1.confidence}
            />

            <ModelCard
              name="Model 2"
              prediction={model2.prediction}
              confidence={model2.confidence}
            />

          </div>

          <div className="mt-5 rounded-xl2 border border-shield-100 bg-cotton-50 p-5">
            <p className="text-sm font-bold text-shield-900">What you should do next</p>
            <p className="mt-1.5 text-sm leading-relaxed text-shield-800/80">
                {finalPrediction === "unhealthy"
                  ? "Consider consulting your local agricultural advisory and monitor the affected area closely."
                  : finalPrediction === "healthy"
                    ? "No unhealthy pattern was detected. Continue monitoring your crop regularly."
                    : "The models disagree. Consider taking another clear image or consulting your local agricultural advisory."}
            </p>
          </div>

          <div className="mt-4 flex items-start gap-2 rounded-xl2 bg-shield-100/50 p-4 text-xs leading-relaxed text-shield-800/70">
            <span>🛡</span>
            AI-based crop analysis is an advisory tool. Actual field
            conditions may vary — this result does not guarantee a crop
            outcome.
          </div>

          <div className="mt-6 flex flex-col gap-3">
            <Link to="/scan">
              <Button variant="secondary" className="w-full">Scan Another Leaf</Button>
            </Link>
            <Link to="/dashboard">
              <Button className="w-full">Back to Dashboard</Button>
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
function ModelCard({ name, prediction, confidence }) {
  const healthy = prediction === "healthy";

  return (
    <div className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">

      <div className="flex items-center justify-between">
        <p className="text-sm font-bold text-shield-950">
          {name}
        </p>

        <span className="rounded-full bg-shield-100 px-2.5 py-1 text-xs font-bold text-shield-800">
          {Math.round(confidence * 100)}%
        </span>
      </div>

      <p className="mt-3 text-lg font-semibold text-shield-950">
        {healthy ? "🌱 Healthy" : "⚠️ Unhealthy"}
      </p>

      <div className="mt-3 h-2 overflow-hidden rounded-full bg-shield-100">
        <div
          className="h-full rounded-full bg-shield-700"
          style={{
            width: `${confidence * 100}%`,
          }}
        />
      </div>

      <p className="mt-2 text-xs text-shield-700/70">
        Confidence
      </p>

    </div>
  );
}