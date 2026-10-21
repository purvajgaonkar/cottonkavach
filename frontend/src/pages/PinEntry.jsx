import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import DigitInput from "../components/DigitInput";
import LanguageSelector from "../components/LanguageSelector";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

/**
 * Mobile + PIN sign-in. `hasPin` (from GetStarted) decides between creating a
 * PIN and entering it; "Forgot PIN?" resets it with an SMS code when OTP is on.
 */
export default function PinEntry() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const { setUserId } = useApp();
  const { t } = useI18n();

  const mobile = state?.mobile;
  const [mode, setMode] = useState(state?.hasPin ? "enter" : "create");
  const [pin, setPin] = useState("");
  const [confirm, setConfirm] = useState("");
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (!mobile) return <Navigate to="/get-started" replace />;

  function signedIn(res) {
    setUserId(res.user_id);
    navigate(res.is_new_user ? "/onboarding" : "/dashboard");
  }

  async function run(action) {
    setError("");
    setBusy(true);
    try {
      await action();
    } catch (err) {
      setError(
        err.status === 401 ? t("pin.wrong") : err.status === 429 ? t("pin.locked") : err.status === 400 && mode === "reset" ? t("otp.error") : t("pin.error")
      );
      if (err.status === 401) setPin("");
    } finally {
      setBusy(false);
    }
  }

  function submit(e) {
    e.preventDefault();
    if (pin.length !== 4) return setError(t("pin.incomplete"));

    if (mode === "enter") return run(async () => signedIn(await api.pinLogin(mobile, pin)));

    if (mode === "create") {
      if (confirm.length !== 4) return setError(t("pin.incomplete"));
      if (confirm !== pin) {
        setConfirm("");
        return setError(t("pin.mismatch"));
      }
      return run(async () => signedIn(await api.pinRegister(mobile, pin)));
    }

    if (code.length !== 6) return setError(t("otp.incomplete"));
    return run(async () => signedIn(await api.pinReset(mobile, code, pin)));
  }

  function forgot() {
    run(async () => {
      await api.sendOtp(mobile);
      setPin("");
      setCode("");
      setMode("reset");
    });
  }

  const title = { enter: "pin.enterTitle", create: "pin.createTitle", reset: "pin.resetTitle" }[mode];
  const body = { enter: "pin.enterBody", create: "pin.createBody", reset: "pin.resetBody" }[mode];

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
        <form onSubmit={submit} className="mx-auto w-full max-w-sm animate-riseIn text-center">
          <span className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-shield-100 text-4xl">🔐</span>
          <h1 className="mt-5 font-display text-3xl font-semibold text-shield-950">{t(title)}</h1>
          <p className="mt-2 text-shield-800/80">{t(body, { mobile })}</p>

          {mode === "reset" && (
            <div className="mt-8">
              <p className="mb-3 text-sm font-semibold text-shield-900">{t("pin.code")}</p>
              <DigitInput length={6} value={code} onChange={setCode} autoFocus label={t("pin.code")} />
            </div>
          )}

          <div className="mt-8">
            {mode === "reset" && <p className="mb-3 text-sm font-semibold text-shield-900">{t("pin.newPin")}</p>}
            <DigitInput length={4} value={pin} onChange={setPin} masked autoFocus={mode !== "reset"} label={t("pin.digit", { n: "" })} />
          </div>

          {mode === "create" && pin.length === 4 && (
            <div className="mt-6 animate-riseIn">
              <p className="mb-3 text-sm font-semibold text-shield-900">{t("pin.confirm")}</p>
              <DigitInput length={4} value={confirm} onChange={setConfirm} masked autoFocus label={t("pin.confirm")} />
            </div>
          )}

          {error && <p className="mt-4 text-sm font-semibold text-alert-500">{error}</p>}

          <Button type="submit" disabled={busy} className="mt-8 w-full text-lg">
            {busy ? "…" : t(mode === "enter" ? "pin.signIn" : mode === "create" ? "pin.create" : "pin.resetButton")}
          </Button>

          <div className="mt-5 flex flex-wrap items-center justify-center gap-x-5 gap-y-2 text-sm font-semibold text-shield-700">
            {mode === "enter" && state?.otpEnabled && (
              <button type="button" onClick={forgot} disabled={busy} className="underline-offset-2 hover:underline">
                {t("pin.forgot")}
              </button>
            )}
            <Link to="/get-started" className="underline-offset-2 hover:underline">
              {t("pin.changeNumber")}
            </Link>
          </div>

          <p className="mt-6 text-xs text-shield-700/70">🔒 {t("pin.privacy")}</p>
        </form>
      </main>
    </div>
  );
}
