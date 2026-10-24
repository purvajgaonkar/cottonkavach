import { useEffect } from "react";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { API_BASE, api } from "../services/api";
import { getToken } from "../services/session";
import { phoneEnabled, phoneSupported, saveBackgroundConfig, showNewOnPhone } from "./phone";

const CHECK_EVERY_MS = 15 * 60 * 1000;

/**
 * While a farmer is signed in, checks for new notifications every 15 minutes
 * (and when the app comes back to the screen) and shows new ones on the phone.
 * Renders nothing.
 */
export default function NotificationWatcher() {
  const { userId } = useApp();
  const { t, rupees, date, lang } = useI18n();

  useEffect(() => {
    if (!userId || !phoneSupported) {
      saveBackgroundConfig(null);
      return undefined;
    }
    if (phoneEnabled()) {
      saveBackgroundConfig({
        userId,
        token: getToken(),
        apiBase: new URL(API_BASE || "/", window.location.origin).href.replace(/\/$/, ""),
        lang,
        title: t("notif.summary"),
        body: t("notif.summaryBody"),
      });
    }

    let first = true;
    const check = () =>
      api
        .notifications(userId)
        .then((body) => showNewOnPhone(body.items, { t, rupees, date }, { initial: first }))
        .catch(() => {})
        .finally(() => {
          first = false;
        });

    check();
    const timer = setInterval(check, CHECK_EVERY_MS);
    const onVisible = () => document.visibilityState === "visible" && check();
    document.addEventListener("visibilitychange", onVisible);
    return () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", onVisible);
    };
  }, [userId, lang, t, rupees, date]);

  return null;
}
