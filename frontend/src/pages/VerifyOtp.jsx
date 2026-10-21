import { useState, useRef } from "react";
import { Navigate, useNavigate, useLocation, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import LanguageSelector from "../components/LanguageSelector";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";

const OTP_LENGTH = 6;

export default function VerifyOtp() {
  const location = useLocation();
  const navigate = useNavigate();
  const { setUserId } = useApp();
  const { t } = useI18n();
  const mobile = location.state?.mobile;
  const [digits, setDigits] = useState(() => Array(OTP_LENGTH).fill(""));
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(false);
  const inputs = useRef([]);

  if (!mobile) return <Navigate to="/get-started" replace />;

  function updateDigit(i, value) {
    const v = value.replace(/\D/g, "").slice(-1);
    const next = [...digits];
    next[i] = v;
    setDigits(next);
    if (v && i < OTP_LENGTH - 1) inputs.current[i + 1]?.focus();
  }

  function onKeyDown(i, e) {
    if (e.key === "Backspace" && !digits[i] && i > 0) inputs.current[i - 1]?.focus();
  }

  // Pasting the whole code from the SMS fills every box.
  function onPaste(e) {
    const pasted = e.clipboardData.getData("text").replace(/\D/g, "").slice(0, OTP_LENGTH);
    if (!pasted) return;
    e.preventDefault();
    setDigits(Array.from({ length: OTP_LENGTH }, (_, i) => pasted[i] ?? ""));
    inputs.current[Math.min(pasted.length, OTP_LENGTH) - 1]?.focus();
  }

  async function handleVerify() {
    const otp = digits.join("");
    if (otp.length !== OTP_LENGTH) {
      setError(t("otp.incomplete"));
      return;
    }

    setError("");
    setNotice("");
    setLoading(true);
    try {
      const res = await api.verifyOtp(mobile, otp);
      setUserId(res.user_id);
      navigate(res.is_new_user ? "/onboarding" : "/dashboard");
    } catch {
      setError(t("otp.error"));
    } finally {
      setLoading(false);
    }
  }

  async function handleResend() {
    setError("");
    setNotice("");
    setLoading(true);
    try {
      await api.sendOtp(mobile);
      setNotice(t("otp.resent"));
    } catch {
      setError(t("otp.resendError"));
    } finally {
      setLoading(false);
    }
  }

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
          <h1 className="font-display text-3xl font-semibold text-shield-950">{t("otp.title")}</h1>
          <p className="mt-2 text-shield-800/80">{t("otp.sentTo", { mobile })}</p>
          <div className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-shield-100 px-3 py-1 text-xs font-bold text-shield-700">
            🔐 {t("otp.badge")}
          </div>

          <div className="mt-8 flex justify-between gap-2">
            {digits.map((d, i) => (
              <input
                key={i}
                ref={(el) => (inputs.current[i] = el)}
                value={d}
                onChange={(e) => updateDigit(i, e.target.value)}
                onKeyDown={(e) => onKeyDown(i, e)}
                onPaste={onPaste}
                inputMode="numeric"
                autoComplete={i === 0 ? "one-time-code" : "off"}
                maxLength={1}
                aria-label={t("otp.digit", { n: i + 1 })}
                className="h-14 w-12 rounded-xl2 border-2 border-shield-100 text-center text-2xl font-bold text-shield-950 outline-none focus:border-shield-700"
              />
            ))}
          </div>
          {error && <p className="mt-3 text-sm font-medium text-alert-500">{error}</p>}
          {notice && <p className="mt-3 text-sm font-medium text-shield-700">✅ {notice}</p>}

          <Button onClick={handleVerify} disabled={loading} className="mt-8 w-full text-lg">
            {loading ? t("otp.verifying") : t("otp.verify")}
          </Button>
          <button
            type="button"
            onClick={handleResend}
            disabled={loading}
            className="mt-4 w-full text-sm font-semibold text-shield-700 underline-offset-2 hover:underline disabled:opacity-50"
          >
            {t("otp.resend")}
          </button>
        </div>
      </main>
    </div>
  );
}
