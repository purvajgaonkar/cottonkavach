// Minimal service worker so phones offer "Install app". It caches nothing:
// every request goes to the network, so the app never shows stale data.
//
// It also shows notifications: tapping one opens its page, and on an
// installed app Chrome wakes this worker now and then (Periodic Background
// Sync) to check for new notifications while the app is closed. The app
// stores what this needs (farmer id, sign-in token, API address, wording) in Cache Storage;
// see src/notifications/phone.js.
const CONFIG_CACHE = "kk-config";
const CONFIG_URL = "/__kk_config";
const SHOWN_URL = "/__kk_shown";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (event) => {
  if (event.request.mode === "navigate") {
    event.respondWith(fetch(event.request));
  }
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = new URL(event.notification.data?.url || "/notifications", self.location.origin).href;
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((windows) => {
      const open = windows.find((w) => w.url.startsWith(self.location.origin));
      if (open) return open.navigate(url).then((w) => (w || open).focus());
      return self.clients.openWindow(url);
    })
  );
});

async function checkInBackground() {
  const cache = await caches.open(CONFIG_CACHE);
  const configResponse = await cache.match(CONFIG_URL);
  if (!configResponse) return;
  const config = await configResponse.json();

  const response = await fetch(`${config.apiBase}/api/notifications/${config.userId}`, {
    headers: config.token ? { Authorization: `Bearer ${config.token}` } : {},
  });
  if (!response.ok) return;
  const { items } = await response.json();

  const shown = new Set(await cache.match(SHOWN_URL).then((r) => (r ? r.json() : [])).catch(() => []));
  const fresh = items.filter((item) => !item.seen && !shown.has(item.key));
  if (!fresh.length) return;
  fresh.forEach((item) => shown.add(item.key));
  await cache.put(SHOWN_URL, new Response(JSON.stringify([...shown].slice(-300))));

  await self.registration.showNotification(config.title.replace("{n}", fresh.length), {
    body: config.body,
    tag: "kk-summary",
    icon: "/icons/icon-192.png",
    badge: "/icons/icon-192.png",
    data: { url: "/notifications" },
  });
}

self.addEventListener("periodicsync", (event) => {
  if (event.tag === "kk-notifications") event.waitUntil(checkInBackground().catch(() => {}));
});
