import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import { api } from "../services/api";

export default function GetStarted() {
  const [mobile, setMobile] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const valid = /^[6-9]\d{9}$/.test(mobile);

  async function handleSubmit(e) {
    e.preventDefault();

    if (!valid) {
      setError("Enter a valid 10-digit mobile number.");
      return;
    }

    setError("");
    setLoading(true);

    try {
      const response = await api.sendOtp(mobile);

      console.log("OTP sent successfully:", response);

      navigate("/verify-otp", {
        state: { mobile },
      });
    } catch (err) {
      console.error("OTP sending failed:", err);

      setError(
        err.message || "Unable to send OTP. Please try again."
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
          <h1 className="font-display text-3xl font-semibold text-shield-950">
            Let's get your crop protected.
          </h1>
          <p className="mt-2 text-shield-800/80">
            Enter your mobile number to continue. We'll send a one-time code.
          </p>

          <form onSubmit={handleSubmit} className="mt-8">
            <label htmlFor="mobile" className="text-sm font-semibold text-shield-900">
              Mobile number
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
              {loading ? "Sending code..." : "Send OTP"}
            </Button>
          </form>

          <p className="mt-6 text-xs leading-relaxed text-shield-700/70">
            By continuing, you agree that KapasKavach's AI analysis is
            advisory only. You will receive a verification code on your
            mobile number.
          </p>
        </div>
      </main>
    </div>
  );
}
