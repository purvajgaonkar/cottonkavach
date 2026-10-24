import { useCallback, useEffect, useState } from "react";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import { api } from "../services/api";

// For KVK experts, not farmers: English-only, and gated by the
// EXPERT_ACCESS_CODE from backend/.env instead of a farmer login.

const CODE_KEY = "kk_expert_code";
// CottonNet's five classes first, so answered cases form a field test set for the model.
const LABELS = [
  { id: "healthy", text: "Healthy" },
  { id: "bacterial_blight", text: "Bacterial blight" },
  { id: "curl_virus", text: "Leaf curl virus" },
  { id: "fusarium_wilt", text: "Fusarium wilt" },
  { id: "verticillium_wilt", text: "Verticillium wilt" },
  { id: "other_disease", text: "Another disease" },
  { id: "not_cotton", text: "Not a cotton leaf" },
  { id: "unclear", text: "Photo not clear" },
];
const RESULT_NAMES = {
  ...Object.fromEntries(LABELS.map((l) => [l.id, l.text])),
  retake: "Refused — asked to retake",
  unhealthy: "Diseased",
  uncertain: "Models disagreed",
};

function readCode() {
  try {
    return sessionStorage.getItem(CODE_KEY) || "";
  } catch {
    return "";
  }
}

export default function ExpertReview() {
  const [code, setCode] = useState(readCode);
  const [entered, setEntered] = useState(readCode);
  const [tab, setTab] = useState("pending");
  const [state, setState] = useState({ status: "idle" });

  const load = useCallback(() => {
    if (!code) return;
    setState({ status: "loading" });
    api
      .expertQueue(code, tab)
      .then((queries) => {
        try {
          sessionStorage.setItem(CODE_KEY, code);
        } catch {
          // Code just won't survive a reload.
        }
        setState({ status: "ready", queries });
      })
      .catch((err) => setState({ status: "error", error: err.message }));
  }, [code, tab]);

  useEffect(load, [load]);

  return (
    <div className="min-h-screen bg-cotton-50 pb-16">
      <header className="container-px flex items-center justify-between gap-3 border-b border-shield-100 py-4">
        <div className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">CottonKavach · Expert review</span>
        </div>
        {code && state.status === "ready" && (
          <a
            href={api.expertExportUrl(code)}
            className="rounded-full bg-shield-100 px-3 py-2 text-sm font-bold text-shield-800"
          >
            ⬇ Export labelled cases (CSV)
          </a>
        )}
      </header>

      <main className="container-px mx-auto max-w-4xl">
        {(!code || state.status === "error") && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setCode(entered.trim());
            }}
            className="mx-auto mt-10 max-w-sm rounded-xl2 border border-shield-100 bg-cotton-50 p-6 shadow-card"
          >
            <h1 className="font-display text-xl font-semibold text-shield-950">Expert sign-in</h1>
            <p className="mt-1 text-sm text-shield-800/75">
              Enter the expert access code set in the server&apos;s <code>EXPERT_ACCESS_CODE</code>.
            </p>
            <input
              type="password"
              value={entered}
              onChange={(e) => setEntered(e.target.value)}
              className="mt-4 w-full rounded-xl border-2 border-shield-100 px-3 py-3 outline-none focus:border-shield-700"
              autoFocus
            />
            {state.status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500">{state.error}</p>}
            <Button type="submit" className="mt-4 w-full">Open review queue</Button>
          </form>
        )}

        {code && state.status !== "error" && (
          <>
            <div className="mt-6 flex gap-2">
              {["pending", "answered"].map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setTab(t)}
                  className={`rounded-full px-4 py-2 text-sm font-semibold capitalize ${
                    tab === t ? "bg-shield-900 text-cotton-50" : "bg-shield-100 text-shield-800"
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>

            {state.status === "loading" && <p className="mt-6 text-sm text-shield-700/70">Loading…</p>}

            {state.status === "ready" && state.queries.length === 0 && (
              <p className="mt-6 rounded-xl2 border-2 border-dashed border-shield-100 p-8 text-center text-sm text-shield-700/80">
                {tab === "pending" ? "No questions waiting. 🎉" : "No answered questions yet."}
              </p>
            )}

            {state.status === "ready" && (
              <div className="mt-6 space-y-4">
                {state.queries.map((query) => (
                  <QueryCard key={query.id} code={code} query={query} onAnswered={load} />
                ))}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}


function QueryCard({ code, query, onAnswered }) {
  const [label, setLabel] = useState(query.expert_label || "");
  const [disease, setDisease] = useState(query.expert_disease || "");
  const [reply, setReply] = useState(query.expert_reply || "");
  const [name, setName] = useState(query.expert_name || readName());
  const [status, setStatus] = useState("idle");

  async function submit(e) {
    e.preventDefault();
    setStatus("saving");
    try {
      await api.expertAnswer(code, query.id, { label, disease: disease || null, reply, expert_name: name });
      try {
        localStorage.setItem("kk_expert_name", name);
      } catch {
        // Name just won't be prefilled next time.
      }
      onAnswered();
    } catch (err) {
      setStatus(err.message);
    }
  }

  const { scan, farm } = query;

  return (
    <article className="grid gap-4 rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card md:grid-cols-[280px_1fr]">
      <img
        src={api.expertImageUrl(code, query.id)}
        alt="Leaf photo sent by the farmer"
        className="aspect-square w-full rounded-xl object-cover"
      />

      <div>
        <dl className="grid grid-cols-2 gap-x-4 gap-y-1 text-sm">
          <dt className="text-shield-700/70">Farm</dt>
          <dd className="font-semibold text-shield-950">{[farm.district, farm.state].filter(Boolean).join(", ") || "—"}</dd>
          <dt className="text-shield-700/70">Variety / stage</dt>
          <dd className="font-semibold text-shield-950">
            {farm.variety || "—"} · {farm.stage ? farm.stage.replace("_", " ") : "—"}
          </dd>
          <dt className="text-shield-700/70">Sent</dt>
          <dd className="font-semibold text-shield-950">{new Date(query.created_at).toLocaleString("en-IN")}</dd>
          <dt className="text-shield-700/70">AI result</dt>
          <dd className="font-semibold text-shield-950">
            {RESULT_NAMES[scan.prediction] ?? scan.prediction}
            {scan.reject_reason && ` (${scan.reject_reason.replace("_", " ")})`}
            {scan.is_demo && " (demo)"}
          </dd>
        </dl>

        <ul className="mt-2 space-y-0.5 text-xs text-shield-800/80">
          {scan.model_version && <li className="font-semibold">{scan.model_version}</li>}
          {scan.top.map((item) => (
            <li key={item.label}>
              {RESULT_NAMES[item.label] ?? item.label}: {Math.round(item.probability * 100)}%
            </li>
          ))}
          {scan.models.map((m) => (
            <li key={m.name}>
              {m.name}: {m.prediction} ({Math.round((m.confidence ?? 0) * 100)}%)
            </li>
          ))}
        </ul>

        {query.symptoms && (
          <div className="mt-3 rounded-xl bg-shield-100 p-3 text-sm text-shield-900">
            <p className="font-bold">Farmer&apos;s description ({query.symptoms.language})</p>
            {query.symptoms.description && <p className="mt-1 italic">“{query.symptoms.description}”</p>}
            <p className="mt-1 text-xs">
              Symptom check: {query.symptoms.likely.map((l) => `${l.condition.replaceAll("_", " ")} (${l.level})`).join(", ") || "no clear match"}
              {query.symptoms.verdict && ` · photo vs description: ${query.symptoms.verdict.replace("_", " ")}`}
            </p>
            <p className="mt-1 text-xs text-shield-800/80">
              Answers: {Object.entries(query.symptoms.answers).map(([k, v]) => `${k.replaceAll("_", " ")}: ${v}`).join("; ") || "—"}
            </p>
          </div>
        )}

        {query.note && (
          <p className="mt-3 rounded-xl bg-cotton-100 p-3 text-sm text-shield-900">
            <span className="font-bold">Farmer&apos;s note: </span>
            {query.note}
          </p>
        )}

        <form onSubmit={submit} className="mt-4 space-y-3">
          <div className="flex flex-wrap gap-2">
            {LABELS.map((l) => (
              <button
                key={l.id}
                type="button"
                onClick={() => setLabel(l.id)}
                className={`rounded-full border-2 px-3 py-1.5 text-sm font-semibold ${
                  label === l.id ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 text-shield-800"
                }`}
              >
                {l.text}
              </button>
            ))}
          </div>
          <input
            value={disease}
            onChange={(e) => setDisease(e.target.value)}
            maxLength={100}
            placeholder="Disease or pest name, if known (e.g. Alternaria leaf spot)"
            className="w-full rounded-xl border-2 border-shield-100 px-3 py-2 text-sm outline-none focus:border-shield-700"
          />
          <textarea
            value={reply}
            onChange={(e) => setReply(e.target.value)}
            required
            rows={3}
            maxLength={2000}
            placeholder="Advice for the farmer (write in Marathi or Hindi if you can)"
            className="w-full rounded-xl border-2 border-shield-100 px-3 py-2 text-sm outline-none focus:border-shield-700"
          />
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            maxLength={100}
            placeholder="Your name and KVK"
            className="w-full rounded-xl border-2 border-shield-100 px-3 py-2 text-sm outline-none focus:border-shield-700"
          />
          {status !== "idle" && status !== "saving" && <p className="text-sm font-semibold text-alert-500">{status}</p>}
          <Button type="submit" className="w-full" disabled={!label || status === "saving"}>
            {query.status === "answered" ? "Update answer" : "Send answer to farmer"}
          </Button>
        </form>
      </div>
    </article>
  );
}

function readName() {
  try {
    return localStorage.getItem("kk_expert_name") || "";
  } catch {
    return "";
  }
}
