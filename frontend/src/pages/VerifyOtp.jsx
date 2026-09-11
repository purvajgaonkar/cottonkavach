import { useState, useRef } from "react";
import { useNavigate, useLocation, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

export default function VerifyOtp() {
  const location = useLocation();
  const navigate = useNavigate();
  const { setUserId } = useApp();
  const mobile = location.state?.mobile;
  const [digits, setDigits] = useState(["", "", "", "", "", ""]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const inputs = useRef([]);

  if (!mobile) {
    navigate("/get-started");
    return null;
  }

  function updateDigit(i, value) {
    const v = value.replace(/\D/g, "").slice(-1);
    const next = [...digits];
    next[i] = v;
    setDigits(next);
    if (v && i < 3) inputs.current[i + 1]?.focus();
  }

  async function handleVerify() {
    const otp = digits.join("");

    if (otp.length !== 6) {
      setError("Enter the 6-digit code.");
      return;
    }

    setError("");
    setLoading(true);

    try {
      const res = await api.verifyOtp(mobile, otp);

      if (!res.user_id) {
        throw new Error("Backend did not return a user ID.");
      }

      setUserId(res.user_id);
      navigate("/onboarding");
    } catch (err) {
      console.error("OTP verification failed:", err);

      setError(
        err.message || "The OTP is incorrect or has expired."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleResend() {
    setError("");
    setLoading(true);

    try {
      await api.sendOtp(mobile);
    } catch (err) {
      console.error("OTP resend failed:", err);

      setError(
        err.message || "Unable to resend the OTP."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center gap-2.5 py-6">
        <Link to="/" className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">KapasKavach</span>
        </Link>
      </header>

      <main className="container-px flex flex-1 flex-col justify-center pb-16">
        <div className="mx-auto w-full max-w-sm animate-riseIn">
          <h1 className="font-display text-3xl font-semibold text-shield-950">Enter the code</h1>
          <p className="mt-2 text-shield-800/80">
            We sent a 6-digit code to <strong>+91 {mobile}</strong>.
          </p>
          <div className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-shield-100 px-3 py-1 text-xs font-bold text-shield-700">
            🔐 Enter the 6-digit OTP to continue
          </div>

          <div className="mt-8 flex justify-between gap-3">
            {digits.map((d, i) => (
              <input
                key={i}
                ref={(el) => (inputs.current[i] = el)}
                value={d}
                onChange={(e) => updateDigit(i, e.target.value)}
                inputMode="numeric"
                maxLength={1}
                className="h-16 w-16 rounded-xl2 border-2 border-shield-100 text-center text-2xl font-bold text-shield-950 outline-none focus:border-shield-700"
              />
            ))}
          </div>
          {error && <p className="mt-3 text-sm font-medium text-alert-500">{error}</p>}

          <Button onClick={handleVerify} disabled={loading} className="mt-8 w-full text-lg">
            {loading ? "Verifying..." : "Verify & Continue"}
          </Button>
          <button className="mt-4 w-full text-sm font-semibold text-shield-700 underline-offset-2 hover:underline">
            Resend code
          </button>
        </div>
      </main>
    </div>
  );
}
