import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

const FALLBACK_SCANS = [
  { id: 3, date: "11 Aug", prediction: "unhealthy", confidence: 0.94 },
  { id: 2, date: "08 Aug", prediction: "healthy", confidence: 0.97 },
  { id: 1, date: "04 Aug", prediction: "healthy", confidence: 0.95 },
];

export default function History() {
  const { userId } = useApp();
  const [scans, setScans] = useState(null);

  useEffect(() => {
    if (!userId) {
      setScans(FALLBACK_SCANS);
      return;
    }
    api
      .getScans(userId)
      .then((res) => setScans(res.scans?.length ? res.scans : FALLBACK_SCANS))
      .catch(() => setScans(FALLBACK_SCANS));
  }, [userId]);

  return (
    <div className="min-h-screen bg-cotton-50 pb-24">
      <header className="container-px flex items-center gap-2.5 py-5">
        <ShieldMark className="h-8 w-8" />
        <span className="font-display text-lg font-semibold text-shield-950">Scan history</span>
      </header>

      <main className="container-px">
        {scans === null && <p className="text-sm text-shield-700/70">Loading your scans...</p>}

        {scans?.length === 0 && (
          <div className="mt-10 flex flex-col items-center rounded-xl2 border border-dashed border-shield-100 p-10 text-center">
            <ShieldMark className="h-10 w-10 opacity-40" />
            <p className="mt-3 font-semibold text-shield-900">No scans yet</p>
            <p className="mt-1 text-sm text-shield-700/70">Your first scan will show up here.</p>
            <Link to="/scan" className="mt-4">
              <Button>📷 Scan Crop</Button>
            </Link>
          </div>
        )}

        {scans?.length > 0 && (
          <ul className="mt-2 space-y-3">
            {scans.map((s) => {
              const isUnhealthy = s.prediction === "unhealthy";
              const isUncertain = s.prediction === "uncertain";
              return (
                <li
                  key={s.id}
                  className="flex items-center gap-4 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card"
                >
                  <div
                    className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-lg ${
                      isUnhealthy
                        ? "bg-alert-500/15"
                        : isUncertain
                          ? "bg-turmeric-500/15"
                          : "bg-shield-100"
                    }`}
                  >
                    {isUnhealthy ? "⚠️" : isUncertain ? "⚠️" : "🌱"}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-bold text-shield-950">
                      {isUnhealthy
                        ? "Unhealthy"
                        : isUncertain
                          ? "Uncertain"
                          : "Healthy"}
                    </p>
                    <p className="text-xs text-shield-700/70">{s.date}</p>
                  </div>
                  <span className="font-mono text-sm font-semibold text-shield-800/70">
                    {s.confidence ? `${Math.round(s.confidence * 100)}%` : "—"}
                  </span>
                </li>
              );
            })}
          </ul>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
