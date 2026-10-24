import { useCallback, useEffect, useState } from "react";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import { api } from "../services/api";

// For community moderators (e.g. KVK staff), not farmers: English-only, and
// gated by MODERATOR_ACCESS_CODE (or EXPERT_ACCESS_CODE) from backend/.env.

const CODE_KEY = "kk_moderator_code";
const REASONS = { wrong_advice: "Wrong advice", rude: "Rude", selling: "Selling", spam: "Spam", other: "Other" };
const ACTIONS = [
  { id: "keep", text: "Keep — show it", tone: "bg-shield-900 text-cotton-50" },
  { id: "hide", text: "Hide", tone: "bg-turmeric-500 text-shield-950" },
  { id: "delete", text: "Delete", tone: "bg-alert-500 text-cotton-50" },
];

function readCode() {
  try {
    return sessionStorage.getItem(CODE_KEY) || "";
  } catch {
    return "";
  }
}

function PostCard({ code, post, onDone }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function act(action) {
    if (action === "delete" && !window.confirm("Delete this post for everyone? This cannot be undone.")) return;
    setBusy(true);
    setError("");
    try {
      await api.moderatePost(code, post.id, action);
      onDone();
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <article className="rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
      <div className="flex flex-wrap items-center gap-2 text-xs text-shield-700/80">
        <span className="font-bold text-shield-950">{post.author.name || "Farmer"}</span>
        <span>· {post.author.place || post.district || "—"}</span>
        <span>· {new Date(post.created_at).toLocaleString()}</span>
        <span className="rounded-full bg-shield-100 px-2 py-0.5 font-semibold">{post.topic}</span>
        {post.hidden && <span className="rounded-full bg-alert-500/10 px-2 py-0.5 font-bold text-alert-500">Hidden</span>}
      </div>
      <p className="mt-3 whitespace-pre-line text-[15px] text-shield-950">{post.body}</p>
      {post.has_image && <img src={api.moderationImageUrl(code, post.id)} alt="" className="mt-3 max-h-72 rounded-xl object-contain" />}
      {post.report_count > 0 && (
        <p className="mt-3 text-sm font-semibold text-alert-500">
          🚩 {post.report_count} report{post.report_count > 1 ? "s" : ""}:{" "}
          {Object.entries(post.report_reasons)
            .map(([reason, n]) => `${REASONS[reason] ?? reason} ×${n}`)
            .join(", ")}
        </p>
      )}
      <div className="mt-4 flex flex-wrap gap-2">
        {ACTIONS.map((a) => (
          <button key={a.id} type="button" disabled={busy} onClick={() => act(a.id)} className={`rounded-full px-4 py-2 text-sm font-bold disabled:opacity-40 ${a.tone}`}>
            {a.text}
          </button>
        ))}
      </div>
      {error && <p className="mt-2 text-sm font-semibold text-alert-500">{error}</p>}
    </article>
  );
}

export default function Moderate() {
  const [code, setCode] = useState(readCode);
  const [entered, setEntered] = useState(readCode);
  const [tab, setTab] = useState("reported");
  const [state, setState] = useState({ status: "idle" });

  const load = useCallback(() => {
    if (!code) return;
    setState({ status: "loading" });
    api
      .moderationQueue(code, tab)
      .then((posts) => {
        try {
          sessionStorage.setItem(CODE_KEY, code);
        } catch {
          // Code just won't survive a reload.
        }
        setState({ status: "ready", posts });
      })
      .catch((err) => setState({ status: "error", error: err.message }));
  }, [code, tab]);

  useEffect(load, [load]);

  return (
    <div className="min-h-screen bg-cotton-50 pb-16">
      <header className="container-px flex items-center gap-2.5 border-b border-shield-100 py-4">
        <ShieldMark className="h-8 w-8" />
        <span className="font-display text-lg font-semibold text-shield-950">CottonKavach · Community moderation</span>
      </header>

      <main className="container-px mx-auto max-w-3xl">
        {(!code || state.status === "error") && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setCode(entered.trim());
            }}
            className="mx-auto mt-10 max-w-sm rounded-xl2 border border-shield-100 bg-cotton-50 p-6 shadow-card"
          >
            <h1 className="font-display text-xl font-semibold text-shield-950">Moderator sign-in</h1>
            <p className="mt-1 text-sm text-shield-800/75">
              Enter the code set in the server&apos;s <code>MODERATOR_ACCESS_CODE</code> (or <code>EXPERT_ACCESS_CODE</code>).
            </p>
            <input
              type="password"
              value={entered}
              onChange={(e) => setEntered(e.target.value)}
              className="mt-4 w-full rounded-xl border-2 border-shield-100 px-3 py-3 outline-none focus:border-shield-700"
              autoFocus
            />
            {state.status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500">{state.error}</p>}
            <Button type="submit" className="mt-4 w-full">Open moderation queue</Button>
          </form>
        )}

        {code && state.status !== "error" && (
          <>
            <div className="mt-6 flex gap-2">
              {[
                ["reported", "Reported"],
                ["hidden", "Hidden"],
              ].map(([id, text]) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => setTab(id)}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${tab === id ? "bg-shield-900 text-cotton-50" : "bg-shield-100 text-shield-800"}`}
                >
                  {text}
                </button>
              ))}
            </div>
            <p className="mt-3 text-xs text-shield-700/80">
              Posts hide automatically after 3 reports. <strong>Keep</strong> shows a post again and clears its reports.
            </p>

            {state.status === "loading" && <p className="mt-6 text-sm text-shield-700/70">Loading…</p>}
            {state.status === "ready" && state.posts.length === 0 && (
              <p className="mt-6 rounded-xl2 border-2 border-dashed border-shield-100 p-8 text-center text-sm text-shield-700/80">
                {tab === "reported" ? "No reported posts. 🎉" : "No hidden posts."}
              </p>
            )}
            {state.status === "ready" && (
              <div className="mt-6 space-y-4">
                {state.posts.map((post) => (
                  <PostCard key={post.id} code={code} post={post} onDone={load} />
                ))}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
