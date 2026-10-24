import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { notificationText, phoneEnabled, phoneSupported, turnOffPhoneNotifications, turnOnPhoneNotifications } from "../notifications/phone";
import { api } from "../services/api";

function PhoneSetting() {
  const { t } = useI18n();
  const [on, setOn] = useState(phoneEnabled);
  const [blocked, setBlocked] = useState(phoneSupported && Notification.permission === "denied");

  if (!phoneSupported) {
    return <p className="mt-6 rounded-xl2 bg-shield-100 p-4 text-sm text-shield-800">ℹ️ {t("notif.unsupported")}</p>;
  }

  async function toggle() {
    if (on) {
      await turnOffPhoneNotifications();
      setOn(false);
      return;
    }
    const permission = await turnOnPhoneNotifications();
    setBlocked(permission === "denied");
    setOn(permission === "granted");
  }

  return (
    <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="font-display text-lg font-semibold text-shield-950">📱 {t("notif.phoneTitle")}</h2>
          <p className="mt-1 text-sm text-shield-800/80">{on ? t("notif.phoneOn") : t("notif.phoneOff")}</p>
        </div>
        <button
          type="button"
          onClick={toggle}
          disabled={blocked && !on}
          className={`shrink-0 rounded-full px-4 py-2 text-sm font-bold disabled:opacity-40 ${on ? "bg-shield-100 text-shield-900" : "bg-shield-900 text-cotton-50"}`}
        >
          {on ? t("notif.turnOff") : t("notif.turnOn")}
        </button>
      </div>
      {blocked && <p className="mt-3 text-xs font-semibold text-alert-500">⚠️ {t("notif.blocked")}</p>}
      {on && <p className="mt-3 text-xs leading-relaxed text-shield-800/70">ℹ️ {t("notif.background")}</p>}
    </section>
  );
}

export default function Notifications() {
  const { userId } = useApp();
  const { t, rupees, date } = useI18n();
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api
      .notifications(userId)
      .then((body) => {
        setState({ status: "ready", items: body.items });
        const unseen = body.items.filter((i) => !i.seen).map((i) => i.key);
        if (unseen.length) api.markNotificationsSeen(userId, unseen).catch(() => {});
      })
      .catch(() => setState({ status: "error" }));
  }, [userId]);

  return (
    <div className="min-h-screen bg-cotton-50 pb-28">
      <PageHero image="farmers-field.webp" icon="🔔" title={t("notif.title")} subtitle={t("notif.subtitle")} />

      <main className="container-px mx-auto max-w-3xl">
        <PhoneSetting />

        {state.status === "loading" && <div className="mt-6 h-48 animate-pulseSoft rounded-xl2 bg-shield-100" />}
        {state.status === "error" && (
          <p className="mt-6 rounded-xl2 bg-alert-500/10 p-4 text-sm font-semibold text-alert-500">⚠️ {t("notif.loadError")}</p>
        )}
        {state.status === "ready" && state.items.length === 0 && (
          <p className="mt-6 rounded-xl2 bg-shield-100 p-5 text-center text-sm font-semibold text-shield-800">✅ {t("notif.empty")}</p>
        )}

        {state.status === "ready" && state.items.length > 0 && (
          <ul className="mt-6 space-y-3">
            {state.items.map((item) => (
              <li key={item.key}>
                <Link
                  to={item.link}
                  className={`flex items-start gap-3 rounded-xl2 border p-4 shadow-card transition active:scale-[0.99] ${
                    item.seen ? "border-shield-100 bg-cotton-50" : "border-turmeric-500/50 bg-turmeric-500/10"
                  }`}
                >
                  <span className="text-2xl">{item.icon}</span>
                  <span className="min-w-0 flex-1 text-sm leading-relaxed text-shield-950">
                    {notificationText(item, { t, rupees, date })}
                  </span>
                  {!item.seen && (
                    <span className="shrink-0 rounded-full bg-turmeric-500 px-2 py-0.5 text-[10px] font-bold uppercase text-shield-950">
                      {t("notif.new")}
                    </span>
                  )}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
