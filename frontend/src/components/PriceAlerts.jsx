import { useCallback, useEffect, useState } from "react";
import Button from "./Button";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

/** Price alerts (USP 9) for the Market page: reach MSP, or reach my price. */
export default function PriceAlerts({ state, selectedMarket }) {
  const { userId } = useApp();
  const { t, rupees, stateName } = useI18n();
  const [alerts, setAlerts] = useState([]);
  const [scope, setScope] = useState("any");
  const [kind, setKind] = useState("above_msp");
  const [target, setTarget] = useState("");
  const [status, setStatus] = useState("idle");

  const reload = useCallback(() => {
    api.getAlerts(userId).then(setAlerts).catch(() => {});
  }, [userId]);

  useEffect(reload, [reload]);

  async function add(e) {
    e.preventDefault();
    setStatus("saving");
    try {
      await api.addAlert(userId, {
        state,
        market: scope === "this" ? selectedMarket : null,
        kind,
        target_price: kind === "above_target" ? Number(target) : null,
      });
      setTarget("");
      setStatus("idle");
      reload();
    } catch {
      setStatus("error");
    }
  }

  async function remove(alert) {
    await api.deleteAlert(userId, alert.id).catch(() => {});
    reload();
  }

  const option = (active) =>
    `rounded-xl border-2 px-3 py-2.5 text-left text-sm font-semibold transition ${
      active ? "border-shield-900 bg-shield-900 text-cotton-50" : "border-shield-100 bg-cotton-50 text-shield-800 hover:border-shield-700"
    }`;

  return (
    <section className="mt-10">
      <h2 className="font-display text-xl font-semibold text-shield-950">🔔 {t("alerts.title")}</h2>
      <p className="mt-0.5 text-sm text-shield-800/70">{t("alerts.subtitle")}</p>

      {alerts.length > 0 && (
        <ul className="mt-4 space-y-2">
          {alerts.map((alert) => {
            const where = alert.market
              ? t("alerts.thisMandi", { market: alert.market })
              : t("alerts.anyMandi", { state: stateName(alert.state) });
            const top = alert.matches[0];
            return (
              <li
                key={alert.id}
                className={`flex items-start gap-3 rounded-xl2 border-2 p-4 ${
                  alert.triggered ? "border-shield-600/40 bg-shield-100" : "border-shield-100 bg-cotton-50"
                }`}
              >
                <span className="text-2xl">{alert.triggered ? "🔔" : "⏳"}</span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-bold text-shield-950">
                    {alert.kind === "above_msp"
                      ? t("alerts.labelMsp", { where, threshold: rupees(alert.threshold) })
                      : t("alerts.labelTarget", { where, threshold: rupees(alert.threshold) })}
                  </p>
                  <p className={`mt-0.5 text-sm ${alert.triggered ? "font-semibold text-shield-700" : "text-shield-800/70"}`}>
                    {alert.triggered
                      ? `✅ ${t("alerts.triggered", { market: top.market, price: rupees(top.price) })}`
                      : alert.best
                        ? t("alerts.waiting", { market: alert.best.market, price: rupees(alert.best.price) })
                        : t("alerts.noRecent")}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => remove(alert)}
                  aria-label={t("alerts.delete")}
                  className="shrink-0 rounded-full p-2 text-shield-700/50 hover:bg-alert-500/10 hover:text-alert-500"
                >
                  🗑
                </button>
              </li>
            );
          })}
        </ul>
      )}

      <form onSubmit={add} className="mt-4 rounded-xl2 border border-shield-100 bg-cotton-100 p-4">
        <div className="grid gap-2 sm:grid-cols-2">
          <button type="button" className={option(scope === "any")} onClick={() => setScope("any")}>
            📍 {t("alerts.anyMandi", { state: stateName(state) })}
          </button>
          {selectedMarket && (
            <button type="button" className={option(scope === "this")} onClick={() => setScope("this")}>
              🏪 {t("alerts.thisMandi", { market: selectedMarket })}
            </button>
          )}
        </div>
        <div className="mt-2 grid gap-2 sm:grid-cols-2">
          <button type="button" className={option(kind === "above_msp")} onClick={() => setKind("above_msp")}>
            🏛 {t("alerts.whenMsp")}
          </button>
          <button type="button" className={option(kind === "above_target")} onClick={() => setKind("above_target")}>
            🎯 {t("alerts.whenTarget")}
          </button>
        </div>
        {kind === "above_target" && (
          <label className="mt-3 block">
            <span className="text-sm font-semibold text-shield-900">{t("alerts.myPrice")}</span>
            <input
              type="number"
              inputMode="numeric"
              min="1"
              required
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              className="mt-1.5 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium outline-none focus:border-shield-700"
            />
          </label>
        )}
        {status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500">{t("alerts.saveError")}</p>}
        <Button type="submit" className="mt-3 w-full" disabled={status === "saving"}>
          🔔 {t("alerts.add")}
        </Button>
        <p className="mt-2 text-xs text-shield-700/70">{t("alerts.note")}</p>
      </form>
    </section>
  );
}
