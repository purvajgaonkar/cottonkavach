// Notification text, and showing notifications on the phone.
//
// While the app is open, NotificationWatcher checks for new notifications
// every 15 minutes and shows each one once. When the app is installed on an
// Android phone, the service worker (public/sw.js) also checks in the
// background (Periodic Background Sync) and shows a summary. Both read the
// same settings, which are kept in Cache Storage so the service worker can
// see them.

const ENABLED_KEY = "kk_phone_notifications";
const SHOWN_KEY = "kk_notified";
const CONFIG_CACHE = "kk-config";
const CONFIG_URL = "/__kk_config";
const SYNC_TAG = "kk-notifications";
const SYNC_INTERVAL_MS = 6 * 60 * 60 * 1000;
const MAX_SHOWN = 300;

export const phoneSupported = typeof window !== "undefined" && "Notification" in window && "serviceWorker" in navigator;

/** One notification as a sentence in the app's language. */
export function notificationText(item, { t, rupees, date }) {
  const p = item.params;
  switch (item.kind) {
    case "weather":
      return t(`alert.${p.type}`, { day: date(p.day, { weekday: "long", day: "numeric", month: "short" }), value: Math.round(p.value ?? 0) });
    case "price_alert":
      return t("notif.price_alert", { market: p.market, price: rupees(p.price) });
    case "task_overdue":
      return t("notif.task_overdue", { title: p.title, date: date(p.date) });
    case "outbreak_nearby":
      return t("notif.outbreak_nearby", { pest: t(`pest.${p.pest}`), district: p.district });
    case "pest_high":
      return t("notif.pest_high", { pest: t(`pest.${p.pest}`) });
    case "expert_answer":
      return t("notif.expert_answer", { label: t(`expert.label.${p.label}`) });
    default:
      return t(`notif.${item.kind}`, p);
  }
}

export function phoneEnabled() {
  try {
    return phoneSupported && Notification.permission === "granted" && localStorage.getItem(ENABLED_KEY) === "1";
  } catch {
    return false;
  }
}

function shownKeys() {
  try {
    return new Set(JSON.parse(localStorage.getItem(SHOWN_KEY) || "[]"));
  } catch {
    return new Set();
  }
}

function rememberShown(keys) {
  try {
    localStorage.setItem(SHOWN_KEY, JSON.stringify([...keys].slice(-MAX_SHOWN)));
  } catch {
    // Not remembered: a notification may show again next time.
  }
}

/** Settings the service worker needs for background checks. */
export async function saveBackgroundConfig(config) {
  if (!("caches" in window)) return;
  try {
    const cache = await caches.open(CONFIG_CACHE);
    if (config) await cache.put(CONFIG_URL, new Response(JSON.stringify(config), { headers: { "Content-Type": "application/json" } }));
    else await cache.delete(CONFIG_URL);
  } catch {
    // Background checks just won't run.
  }
}

/** Ask for permission and switch phone notifications on. Returns the permission. */
export async function turnOnPhoneNotifications() {
  const permission = await Notification.requestPermission();
  if (permission !== "granted") return permission;
  try {
    localStorage.setItem(ENABLED_KEY, "1");
  } catch {
    // Not remembered.
  }
  const registration = await navigator.serviceWorker.ready;
  try {
    await registration.periodicSync?.register(SYNC_TAG, { minInterval: SYNC_INTERVAL_MS });
  } catch {
    // Only installed apps get background sync; notifications still come while the app is open.
  }
  return permission;
}

export async function turnOffPhoneNotifications() {
  try {
    localStorage.removeItem(ENABLED_KEY);
  } catch {
    // Nothing to forget.
  }
  await saveBackgroundConfig(null);
  const registration = await navigator.serviceWorker.ready;
  await registration.periodicSync?.unregister(SYNC_TAG).catch(() => {});
}

/** Show each unseen notification that this phone hasn't shown yet. `initial` only records them. */
export async function showNewOnPhone(items, helpers, { initial = false } = {}) {
  const shown = shownKeys();
  const fresh = items.filter((item) => !item.seen && !shown.has(item.key));
  fresh.forEach((item) => shown.add(item.key));
  rememberShown(shown);
  if (initial || !fresh.length || !phoneEnabled()) return;

  const registration = await navigator.serviceWorker.ready;
  for (const item of fresh.slice(0, 3)) {
    registration.showNotification(`${item.icon} CottonKavach`, {
      body: notificationText(item, helpers),
      tag: item.key,
      icon: "/icons/icon-192.png",
      badge: "/icons/icon-192.png",
      data: { url: item.link },
    });
  }
}
