import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useTimeAgo } from "../components/MarketNews";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { shrinkPhoto } from "../utils/stampPhoto";

// Must match TOPICS in backend/routes/community.py.
const TOPICS = [
  { key: "crop", icon: "🌿" },
  { key: "pests", icon: "🐛" },
  { key: "market", icon: "📈" },
  { key: "weather", icon: "🌦" },
  { key: "schemes", icon: "🏛" },
  { key: "general", icon: "💬" },
];
const TOPIC_ICON = Object.fromEntries(TOPICS.map((tp) => [tp.key, tp.icon]));
const SCOPES = ["near", "state", "all", "mine"];

const LIVE_CHECK_MS = 30 * 1000;

export default function Community() {
  const { userId } = useApp();
  const { t } = useI18n();
  const [scope, setScope] = useState("near");
  const [topic, setTopic] = useState(null);
  const [feed, setFeed] = useState(null);
  const [error, setError] = useState("");
  const [loadingMore, setLoadingMore] = useState(false);
  const [composing, setComposing] = useState(false);
  const [newCount, setNewCount] = useState(0);

  const load = useCallback(() => {
    setFeed(null);
    api
      .getCommunityPosts(userId, { scope: scope === "mine" ? "all" : scope, mine: scope === "mine", topic })
      .then((data) => {
        setFeed(data);
        setError("");
      })
      .catch(() => setError("community.loadError"));
  }, [userId, scope, topic]);

  useEffect(load, [load]);

  // Live updates: check for newer posts every 30 seconds while the page is on screen.
  const newest = feed?.posts[0]?.created_at;
  useEffect(() => {
    setNewCount(0);
    if (!feed) return undefined;
    const since = newest ?? new Date().toISOString();
    const check = () => {
      if (document.visibilityState !== "visible") return;
      api
        .communityNewCount(userId, since, { scope: scope === "mine" ? "all" : scope, mine: scope === "mine", topic })
        .then((body) => setNewCount(body.count))
        .catch(() => {});
    };
    const timer = setInterval(check, LIVE_CHECK_MS);
    return () => clearInterval(timer);
  }, [feed, newest, userId, scope, topic]);

  async function loadMore() {
    const last = feed.posts[feed.posts.length - 1];
    setLoadingMore(true);
    try {
      const more = await api.getCommunityPosts(userId, {
        scope: scope === "mine" ? "all" : scope,
        mine: scope === "mine",
        topic,
        before: last.created_at,
      });
      setFeed((f) => ({ ...more, posts: [...f.posts, ...more.posts] }));
    } catch {
      setError("community.loadError");
    } finally {
      setLoadingMore(false);
    }
  }

  async function toggleLike(post) {
    const result = await api.toggleCommunityLike(userId, post.id).catch(() => null);
    if (!result) return;
    setFeed((f) => ({
      ...f,
      posts: f.posts.map((p) => (p.id === post.id ? { ...p, liked_by_me: result.liked, like_count: result.like_count } : p)),
    }));
  }

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmers-field.webp" icon="👥" title={t("community.title")} subtitle={t("community.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        <p className="mt-6 flex items-start gap-2 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-xs leading-relaxed text-shield-900">
          <span>🛡</span>
          <span>{t("community.safety")}</span>
        </p>

        {!composing && (
          <Button className="mt-5 w-full text-lg" onClick={() => setComposing(true)}>
            ✍️ {t("community.ask")}
          </Button>
        )}
        {composing && (
          <Composer
            onCancel={() => setComposing(false)}
            onPosted={(post) => {
              setComposing(false);
              setFeed((f) => (f ? { ...f, posts: [post, ...f.posts] } : f));
            }}
          />
        )}

        {/* Scope tabs */}
        <div className="mt-6 grid grid-cols-4 gap-1 rounded-xl2 bg-shield-100 p-1" role="tablist">
          {SCOPES.map((s) => (
            <button
              key={s}
              type="button"
              role="tab"
              aria-selected={scope === s}
              onClick={() => setScope(s)}
              className={`rounded-xl px-1 py-2.5 text-xs font-bold transition sm:text-sm ${
                scope === s ? "bg-cotton-50 text-shield-950 shadow-card" : "text-shield-700"
              }`}
            >
              {t(`community.scope.${s}`)}
            </button>
          ))}
        </div>
        {scope === "near" && feed && (
          <p className="mt-2 text-xs text-shield-700/70">
            📍 {feed.district ? t("community.nearHint", { district: feed.district }) : t("community.nearHintNoDistrict")}
          </p>
        )}

        {/* Topic filter */}
        <div className="-mx-4 mt-3 flex gap-2 overflow-x-auto px-4 pb-1">
          <TopicChip active={!topic} onClick={() => setTopic(null)} label={t("community.allTopics")} />
          {TOPICS.map((tp) => (
            <TopicChip
              key={tp.key}
              active={topic === tp.key}
              onClick={() => setTopic(tp.key)}
              label={`${tp.icon} ${t(`topic.${tp.key}`)}`}
            />
          ))}
        </div>

        {newCount > 0 && (
          <button
            type="button"
            onClick={load}
            className="sticky top-3 z-20 mx-auto mt-4 block rounded-full bg-shield-900 px-5 py-2.5 text-sm font-bold text-cotton-50 shadow-soft"
          >
            ⬆️ {t("community.newPosts", { n: newCount })}
          </button>
        )}

        {error && (
          <p className="mt-4 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
            ⚠️ {t(error)}
          </p>
        )}

        {!feed && !error && (
          <div className="mt-4 space-y-3">
            {[0, 1, 2].map((i) => (
              <div key={i} className="h-28 animate-pulse rounded-xl2 bg-shield-100/60" />
            ))}
          </div>
        )}

        {feed && feed.posts.length === 0 && (
          <p className="mt-4 rounded-xl2 border-2 border-dashed border-shield-100 p-6 text-center text-sm text-shield-700/80">
            👥 {t("community.empty")}
          </p>
        )}

        {feed && feed.posts.length > 0 && (
          <ul className="mt-4 space-y-3">
            {feed.posts.map((post) => (
              <li key={post.id}>
                <PostCard post={post} onLike={() => toggleLike(post)} />
              </li>
            ))}
          </ul>
        )}

        {feed?.has_more && (
          <button
            type="button"
            onClick={loadMore}
            disabled={loadingMore}
            className="mt-4 w-full rounded-xl2 border-2 border-shield-100 py-3 text-sm font-semibold text-shield-800 hover:border-shield-700 disabled:opacity-50"
          >
            {t("community.loadMore")}
          </button>
        )}
      </main>

      <BottomNav />
    </div>
  );
}

function TopicChip({ active, onClick, label }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={`shrink-0 rounded-full border-2 px-3 py-1.5 text-xs font-semibold transition ${
        active ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 text-shield-800 hover:border-shield-700"
      }`}
    >
      {label}
    </button>
  );
}

export function AuthorLine({ author, isMine, createdAt }) {
  const { t } = useI18n();
  const timeAgo = useTimeAgo();
  const name = isMine ? t("community.you") : author?.name || t("community.farmer");
  return (
    <div className="flex items-center gap-2.5">
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-shield-100 text-sm font-bold text-shield-800">
        {name.slice(0, 1).toUpperCase()}
      </span>
      <span className="min-w-0">
        <span className="block truncate text-sm font-bold text-shield-950">{name}</span>
        <span className="block truncate text-xs text-shield-700/70">
          {[author?.place, timeAgo(createdAt)].filter(Boolean).join(" · ")}
        </span>
      </span>
    </div>
  );
}

export function PostCard({ post, onLike, full = false }) {
  const { t } = useI18n();
  const body = (
    <>
      <div className="flex items-start justify-between gap-2">
        <AuthorLine author={post.author} isMine={post.is_mine} createdAt={post.created_at} />
        <span className="shrink-0 rounded-full bg-shield-100 px-2.5 py-1 text-[11px] font-bold text-shield-800">
          {TOPIC_ICON[post.topic]} {t(`topic.${post.topic}`)}
        </span>
      </div>
      {post.hidden && (
        <p className="mt-3 rounded-xl bg-alert-500/10 p-2 text-xs font-semibold text-alert-500">{t("community.hiddenNotice")}</p>
      )}
      <p className={`mt-3 whitespace-pre-line text-[15px] leading-relaxed text-shield-950 ${full ? "" : "line-clamp-4"}`}>
        {post.body}
      </p>
      {post.has_image && (
        <img
          src={api.communityImageUrl(post.id)}
          alt=""
          loading="lazy"
          className={`mt-3 w-full rounded-xl object-cover ${full ? "max-h-[28rem]" : "max-h-56"}`}
        />
      )}
    </>
  );

  return (
    <article className="rounded-xl2 border border-shield-100 bg-cotton-50 p-4 shadow-card">
      {full ? body : <Link to={`/community/${post.id}`} className="block">{body}</Link>}
      <div className="mt-3 flex items-center gap-2 border-t border-shield-100 pt-3">
        <button
          type="button"
          onClick={onLike}
          aria-pressed={post.liked_by_me}
          className={`flex items-center gap-1.5 rounded-full px-3 py-2 text-sm font-semibold transition ${
            post.liked_by_me ? "bg-shield-900 text-cotton-50" : "bg-shield-100 text-shield-800 hover:bg-shield-100/70"
          }`}
        >
          👍 {t("community.useful")}
          {post.like_count > 0 && <span className="tabular-nums">· {post.like_count}</span>}
        </button>
        {!full && (
          <Link
            to={`/community/${post.id}`}
            className="flex items-center gap-1.5 rounded-full bg-shield-100 px-3 py-2 text-sm font-semibold text-shield-800 hover:bg-shield-100/70"
          >
            💬 {post.reply_count > 0 ? t("community.replyCount", { n: post.reply_count }) : t("community.reply")}
          </Link>
        )}
      </div>
    </article>
  );
}

function Composer({ onCancel, onPosted }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [topic, setTopic] = useState("crop");
  const [body, setBody] = useState("");
  const [photo, setPhoto] = useState(null);
  const [preview, setPreview] = useState(null);
  const [posting, setPosting] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef(null);

  useEffect(() => () => preview && URL.revokeObjectURL(preview), [preview]);

  async function pickPhoto(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    const small = await shrinkPhoto(file).catch(() => file);
    setPhoto(small);
    setPreview(URL.createObjectURL(small));
  }

  async function submit(e) {
    e.preventDefault();
    if (!body.trim()) return;
    setPosting(true);
    setError("");
    try {
      onPosted(await api.createCommunityPost(userId, { body: body.trim(), topic, image: photo }));
    } catch (err) {
      setError(err.message && err.message !== "Post failed" ? err.message : t("community.postError"));
    } finally {
      setPosting(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-5 rounded-xl2 border-2 border-shield-700 bg-cotton-50 p-5 shadow-soft animate-riseIn">
      <p className="text-sm font-bold text-shield-900">{t("community.topic")}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        {TOPICS.map((tp) => (
          <TopicChip key={tp.key} active={topic === tp.key} onClick={() => setTopic(tp.key)} label={`${tp.icon} ${t(`topic.${tp.key}`)}`} />
        ))}
      </div>

      <div className="mt-4 flex items-center justify-end">
        <VoiceButton onText={(text) => setBody((b) => (b ? `${b} ${text}` : text))} />
      </div>
      <textarea
        value={body}
        onChange={(e) => setBody(e.target.value)}
        rows={4}
        maxLength={2000}
        required
        aria-label={t("community.ask")}
        placeholder={t("community.placeholder")}
        className="mt-2 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700"
      />

      {preview ? (
        <div className="relative mt-3">
          <img src={preview} alt="" className="max-h-56 w-full rounded-xl object-cover" />
          <button
            type="button"
            onClick={() => {
              setPhoto(null);
              setPreview(null);
            }}
            className="absolute right-2 top-2 rounded-full bg-shield-950/80 px-3 py-1.5 text-xs font-bold text-cotton-50"
          >
            ✕ {t("community.removePhoto")}
          </button>
        </div>
      ) : (
        <button
          type="button"
          onClick={() => fileRef.current?.click()}
          className="mt-3 w-full rounded-xl border-2 border-dashed border-shield-100 py-3 text-sm font-semibold text-shield-800 hover:border-shield-700"
        >
          📷 {t("community.addPhoto")}
        </button>
      )}
      <input ref={fileRef} type="file" accept="image/*" onChange={pickPhoto} className="hidden" />

      <p className="mt-3 text-xs text-shield-700/70">🔒 {t("community.privacy")}</p>
      {error && <p className="mt-2 text-sm font-semibold text-alert-500">{error}</p>}

      <div className="mt-4 flex gap-3">
        <Button type="button" variant="secondary" className="flex-1" onClick={onCancel}>
          {t("community.cancel")}
        </Button>
        <Button type="submit" className="flex-1" disabled={posting || !body.trim()}>
          {posting ? t("community.posting") : t("community.post")}
        </Button>
      </div>
    </form>
  );
}
