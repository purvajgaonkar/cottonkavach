import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { AuthorLine, PostCard } from "./Community";

const REPORT_REASONS = ["wrong_advice", "rude", "selling", "spam", "other"];

export default function CommunityPost() {
  const { postId } = useParams();
  const { userId } = useApp();
  const { t } = useI18n();
  const navigate = useNavigate();
  const [post, setPost] = useState(null);
  const [error, setError] = useState("");
  const [reply, setReply] = useState("");
  const [sending, setSending] = useState(false);
  const [reporting, setReporting] = useState(false);

  const load = useCallback(() => {
    api
      .getCommunityPost(userId, postId)
      .then((data) => {
        setPost(data);
        setError("");
      })
      .catch((err) => setError(err.status === 404 ? "community.notFound" : "community.loadError"));
  }, [userId, postId]);

  useEffect(load, [load]);

  // Live updates: new replies show up without reopening the post.
  useEffect(() => {
    const timer = setInterval(() => document.visibilityState === "visible" && load(), 20 * 1000);
    return () => clearInterval(timer);
  }, [load]);

  async function toggleLike() {
    const result = await api.toggleCommunityLike(userId, postId).catch(() => null);
    if (result) setPost((p) => ({ ...p, liked_by_me: result.liked, like_count: result.like_count }));
  }

  async function sendReply(e) {
    e.preventDefault();
    if (!reply.trim()) return;
    setSending(true);
    try {
      await api.addCommunityReply(userId, postId, reply.trim());
      setReply("");
      load();
    } catch {
      setError("community.postError");
    } finally {
      setSending(false);
    }
  }

  async function deletePost() {
    if (!window.confirm(t("community.confirmDelete"))) return;
    await api.deleteCommunityPost(userId, postId).catch(() => {});
    navigate("/community", { replace: true });
  }

  async function deleteReply(replyId) {
    if (!window.confirm(t("community.confirmDeleteReply"))) return;
    await api.deleteCommunityReply(userId, postId, replyId).catch(() => {});
    load();
  }

  async function report(reason) {
    setReporting(false);
    await api.reportCommunityPost(userId, postId, reason).catch(() => {});
    setPost((p) => ({ ...p, reported_by_me: true }));
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero
        image="farmers-field.webp"
        icon="👥"
        title={t("community.title")}
        back="/community"
        backLabel={t("community.back")}
      />

      <main className="container-px mx-auto max-w-3xl">
        {error && (
          <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            ⚠️ {t(error)}
          </p>
        )}

        {!post && !error && <div className="mt-6 h-48 animate-pulse rounded-xl2 bg-shield-100/60" />}

        {post && (
          <>
            <div className="mt-6">
              <PostCard post={post} onLike={toggleLike} full />
            </div>

            <div className="mt-2 flex justify-end gap-2 text-xs font-semibold">
              {post.is_mine ? (
                <button type="button" onClick={deletePost} className="rounded-full px-3 py-2 text-alert-500 hover:bg-alert-500/10">
                  🗑 {t("community.delete")}
                </button>
              ) : post.reported_by_me ? (
                <span className="px-3 py-2 text-shield-700/70">✓ {t("community.reported")}</span>
              ) : (
                <button
                  type="button"
                  onClick={() => setReporting((r) => !r)}
                  className="rounded-full px-3 py-2 text-shield-700/70 hover:bg-shield-100"
                >
                  ⚑ {t("community.report")}
                </button>
              )}
            </div>

            {reporting && (
              <div className="mt-2 rounded-xl2 border-2 border-alert-500/30 bg-cotton-50 p-4 animate-riseIn">
                <p className="text-sm font-bold text-shield-950">{t("community.reportTitle")}</p>
                <div className="mt-3 grid gap-2">
                  {REPORT_REASONS.map((reason) => (
                    <button
                      key={reason}
                      type="button"
                      onClick={() => report(reason)}
                      className="rounded-xl border-2 border-shield-100 px-3 py-2.5 text-left text-sm font-semibold text-shield-900 hover:border-alert-500"
                    >
                      {t(`community.reason.${reason}`)}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <p className="mt-4 flex items-start gap-2 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-3 text-xs leading-relaxed text-shield-900">
              <span>🛡</span>
              <span>{t("community.safety")}</span>
            </p>

            <section className="mt-6">
              <h2 className="font-display text-xl font-semibold text-shield-950">
                💬 {t("community.replies")} {post.replies.length > 0 && `(${post.replies.length})`}
              </h2>
              {post.replies.length === 0 ? (
                <p className="mt-3 rounded-xl2 border-2 border-dashed border-shield-100 p-5 text-center text-sm text-shield-700/80">
                  {t("community.noReplies")}
                </p>
              ) : (
                <ul className="mt-3 space-y-2">
                  {post.replies.map((r) => (
                    <li key={r.id} className="rounded-xl2 border border-shield-100 bg-cotton-100 p-4">
                      <div className="flex items-start justify-between gap-2">
                        <AuthorLine author={r.author} isMine={r.is_mine} createdAt={r.created_at} />
                        {r.is_mine && (
                          <button
                            type="button"
                            onClick={() => deleteReply(r.id)}
                            aria-label={t("community.delete")}
                            className="shrink-0 rounded-full p-2 text-shield-700/50 hover:bg-alert-500/10 hover:text-alert-500"
                          >
                            🗑
                          </button>
                        )}
                      </div>
                      <p className="mt-2 whitespace-pre-line text-[15px] leading-relaxed text-shield-950">{r.body}</p>
                    </li>
                  ))}
                </ul>
              )}

              <form onSubmit={sendReply} className="mt-4 rounded-xl2 border-2 border-shield-100 bg-cotton-50 p-4 focus-within:border-shield-700">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-shield-900">{t("community.reply")}</span>
                  <VoiceButton onText={(text) => setReply((v) => (v ? `${v} ${text}` : text))} />
                </div>
                <textarea
                  value={reply}
                  onChange={(e) => setReply(e.target.value)}
                  rows={3}
                  maxLength={2000}
                  aria-label={t("community.reply")}
                  placeholder={t("community.replyPlaceholder")}
                  className="mt-2 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700"
                />
                <Button type="submit" className="mt-3 w-full" disabled={sending || !reply.trim()}>
                  {t("community.send")}
                </Button>
              </form>
            </section>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
