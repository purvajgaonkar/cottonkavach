import { useState } from "react";
import Button from "./Button";
import VoiceButton from "./VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";

/**
 * Send a scan's photo (and, if given, the farmer's symptom description) to a
 * KVK expert. `unsure` highlights it when the app's own answer is uncertain.
 */
export default function AskExpert({ scanId, imageUrl, unsure, symptomCheckId = null }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [note, setNote] = useState("");
  const [status, setStatus] = useState("idle");

  async function send() {
    setStatus("sending");
    try {
      const blob = await (await fetch(imageUrl)).blob();
      await api.askExpert(userId, scanId, blob, note.trim(), symptomCheckId);
      setStatus("sent");
    } catch {
      setStatus("error");
    }
  }

  if (status === "sent") {
    return (
      <p className="mt-5 rounded-xl2 border-2 border-shield-600/30 bg-shield-100 p-4 text-sm font-semibold text-shield-900">
        ✅ {t("expert.sent")}
      </p>
    );
  }

  return (
    <section
      className={`mt-5 rounded-xl2 border-2 p-5 ${
        unsure ? "border-turmeric-500/50 bg-turmeric-500/10" : "border-shield-100 bg-cotton-50"
      }`}
    >
      <h2 className="font-body text-base font-bold text-shield-950">👩‍🌾 {t("expert.askTitle")}</h2>
      <p className="mt-1 text-sm leading-relaxed text-shield-800/80">
        {unsure ? t("expert.askBody.unsure") : t("expert.askBody.other")}
      </p>
      <div className="mt-3 flex justify-end">
        <VoiceButton onText={(text) => setNote((n) => (n ? `${n} ${text}` : text))} />
      </div>
      <textarea
        rows={2}
        maxLength={1000}
        value={note}
        onChange={(e) => setNote(e.target.value)}
        placeholder={t("expert.notePlaceholder")}
        className="mt-2 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-2.5 text-sm outline-none focus:border-shield-700"
      />
      {status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500">{t("expert.sendError")}</p>}
      <Button
        variant={unsure ? "primary" : "secondary"}
        className="mt-3 w-full"
        onClick={send}
        disabled={status === "sending"}
      >
        {status === "sending" ? t("expert.sending") : `📤 ${t("expert.send")}`}
      </Button>
    </section>
  );
}
