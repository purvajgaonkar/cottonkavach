import { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";

export default function GetStarted() {
  const [mobile, setMobile] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  // Which sign-in methods the server has switched on (GET /api/auth/config).
  const [config, setConfig] = useState({ pin_login: true, otp_login: false, demo_login: false });
  const navigate = useNavigate();
  const { setUserId } = useApp();
  const { t } = useI18n();

  const valid = /^[6-9]\d{9}$/.test(mobile);

  useEffect(() => {
    api.authConfig().then(setConfig).catch(() => {});
  }, []);

  function requireValid() {
    if (valid) return true;
    setError(t("gs.invalid"));
    return false;
  }

  async function continueWithPin(e) {
    e.preventDefault();
    if (!requireValid()) return;
    setError("");
    setLoading(true);
    try {
      const { has_pin } = await api.pinStatus(mobile);
      navigate("/pin", { state: { mobile, hasPin: has_pin, otpEnabled: config.otp_login } });
    } catch {
      setError(t("pin.error"));
    } finally {
      setLoading(false);
    }
  }

  async function continueWithOtp(e) {
    e?.preventDefault();
    if (!requireValid()) return;
    setError("");
    setLoading(true);
    try {
      await api.sendOtp(mobile);
      navigate("/verify-otp", { state: { mobile } });
    } catch (err) {
      // Cooldown / limit messages from the server are worth showing as-is.
      setError(err.status === 429 ? err.message : t("gs.sendError"));
    } finally {
      setLoading(false);
    }
  }

  async function handleDemoLogin() {
    setError("");
    setLoading(true);
    try {
      const res = await api.demoLogin();
      setUserId(res.user_id);
      navigate(res.is_new_user ? "/onboarding" : "/dashboard");
    } catch {
      setError(t("gs.demoError"));
    } finally {
      setLoading(false);
    }
  }

  const pinFirst = config.pin_login;

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center justify-between py-6">
        <Link to="/" className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">CottonKavach</span>
        </Link>
        <LanguageSelector />
      </header>

      <main className="container-px flex flex-1 flex-col justify-center pb-16">
        <div className="mx-auto w-full max-w-sm animate-riseIn">
          <h1 className="font-display text-3xl font-semibold text-shield-950">{t("gs.title")}</h1>
          <p className="mt-2 text-shield-800/80">{pinFirst ? t("gs.subtitlePin") : t("gs.subtitle")}</p>

          <form onSubmit={pinFirst ? continueWithPin : continueWithOtp} className="mt-8">
            <label htmlFor="mobile" className="text-sm font-semibold text-shield-900">
              {t("gs.mobile")}
            </label>
            <div className="mt-2 flex items-center rounded-xl2 border-2 border-shield-100 bg-cotton-50 focus-within:border-shield-700">
              <span className="pl-4 pr-2 text-lg font-semibold text-shield-800">+91</span>
              <input
                id="mobile"
                type="tel"
                inputMode="numeric"
                maxLength={10}
                autoFocus
                placeholder="98765 43210"
                value={mobile}
                onChange={(e) => setMobile(e.target.value.replace(/\D/g, "").slice(0, 10))}
                className="w-full bg-transparent py-4 pr-4 text-lg font-semibold tracking-wide outline-none placeholder:text-shield-800/30"
              />
            </div>
            {error && <p className="mt-2 text-sm font-medium text-alert-500">{error}</p>}

            <Button type="submit" disabled={loading} className="mt-6 w-full text-lg">
              {loading ? t("gs.checking") : pinFirst ? `🔐 ${t("gs.pinContinue")}` : t("gs.send")}
            </Button>
          </form>

          {pinFirst && config.otp_login && (
            <button
              type="button"
              onClick={continueWithOtp}
              disabled={loading}
              className="mt-4 w-full text-center text-sm font-semibold text-shield-700 underline-offset-2 hover:underline"
            >
              📩 {t("gs.otpContinue")}
            </button>
          )}

          {config.demo_login && (
            <Button type="button" variant="secondary" disabled={loading} onClick={handleDemoLogin} className="mt-4 w-full">
              {t("gs.demo")}
            </Button>
          )}

          <p className="mt-6 text-xs leading-relaxed text-shield-700/70">{t("gs.terms")}</p>
        </div>
      </main>
    </div>
  );
}
