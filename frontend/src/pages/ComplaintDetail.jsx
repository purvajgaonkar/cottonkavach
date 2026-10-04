import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import PageHero from "../components/PageHero";
import Button from "../components/Button";
import VoiceButton from "../components/VoiceButton";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGES, MESSAGES } from "../i18n/messages";
import { api } from "../services/api";
import { sendTargets } from "../data/helplines";
import { getPosition, localIsoDateTime, stampPhoto } from "../utils/stampPhoto";
import { HelplineCard, STATUS_STYLE } from "./Help";

// Text in a given language (the complaint can be written in a language other than the app's).
function translator(lang) {
  return (key, vars = {}) => {
    const template = MESSAGES[lang]?.[key] ?? MESSAGES.en[key] ?? key;
    return template.replace(/\{(\w+)\}/g, (match, name) => (name in vars ? String(vars[name]) : match));
  };
}

function formatDate(isoDate, lang) {
  const { locale } = LANGUAGES.find((l) => l.code === lang);
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString(`${locale}-u-nu-latn`, {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

/** The written complaint, as plain text — the same text is shared, copied and printed. */
function buildLetter(complaint, lang) {
  const tl = translator(lang);
  const farmer = complaint.farmer ?? {};
  const name = farmer.name || tl("help.letter.farmer");
  const place = [farmer.village, farmer.taluka, farmer.district, farmer.state].filter(Boolean).join(", ");
  const facts = [
    `${tl("help.letter.problem")}: ${tl(`complaint.cat.${complaint.category}`)}`,
    complaint.against_name || complaint.against_place
      ? `${tl("help.letter.against")}: ${[complaint.against_name, complaint.against_place].filter(Boolean).join(", ")}`
      : null,
    complaint.incident_date ? `${tl("help.letter.when")}: ${formatDate(complaint.incident_date, lang)}` : null,
    complaint.amount != null ? `${tl("help.letter.amount")}: ₹${complaint.amount.toLocaleString("en-IN")}` : null,
  ].filter(Boolean);

  return [
    tl("help.letter.to"),
    "",
    tl("help.letter.subject", { category: tl(`complaint.cat.${complaint.category}`) }),
    "",
    tl("help.letter.greeting"),
    "",
    tl("help.letter.intro", { name, place: place || "—" }),
    "",
    ...facts,
    "",
    `${tl("help.letter.details")}:`,
    complaint.description,
    "",
    complaint.photos.length > 0 ? tl("help.letter.proof", { n: complaint.photos.length }) : null,
    tl("help.letter.request"),
    "",
    tl("help.letter.closing"),
    name,
    place,
    `${tl("help.letter.mobile")}: ${farmer.mobile ?? ""}`,
    `${tl("help.letter.date")}: ${formatDate(localIsoDateTime().slice(0, 10), lang)}`,
  ]
    .filter((line) => line !== null)
    .join("\n");
}

export default function ComplaintDetail() {
  const { complaintId } = useParams();
  const { userId } = useApp();
  const { t, lang, dateTime } = useI18n();
  const navigate = useNavigate();
  const [complaint, setComplaint] = useState(null);
  const [error, setError] = useState("");
  const [letterLang, setLetterLang] = useState(lang);

  const load = useCallback(() => {
    api
      .getComplaint(userId, complaintId)
      .then((data) => {
        setComplaint(data);
        setError("");
      })
      .catch(() => setError("complaint.loadError"));
  }, [userId, complaintId]);

  useEffect(load, [load]);

  async function update(changes) {
    const updated = await api.updateComplaint(userId, complaintId, changes);
    setComplaint((c) => ({ ...c, ...updated }));
  }

  async function remove() {
    if (!window.confirm(t("complaint.confirmDelete"))) return;
    await api.deleteComplaint(userId, complaintId).catch(() => {});
    navigate("/help", { replace: true });
  }

  if (!complaint) {
    return (
      <div className="min-h-screen bg-cotton-50 pb-28">
        <PageHero image="farmer-portrait.webp" icon="📝" title={t("complaint.new")} back="/help" backLabel={t("complaint.back")} />
        <main className="container-px mx-auto max-w-3xl">
          {error ? (
            <p className="mt-6 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-4 text-sm font-semibold text-shield-900">
              ⚠️ {t(error)}
            </p>
          ) : (
            <div className="mt-6 h-64 animate-pulse rounded-xl2 bg-shield-100/60" />
          )}
        </main>
        <BottomNav />
      </div>
    );
  }

  const letter = buildLetter(complaint, letterLang);
  const targets = sendTargets(complaint.category, complaint.farmer?.state);

  return (
    <div className="min-h-screen bg-cotton-50 pb-28 print:pb-0">
      <PageHero
        image="farmer-portrait.webp"
        icon="📝"
        title={t(`complaint.cat.${complaint.category}`)}
        back="/help"
        backLabel={t("complaint.back")}
      >
        <span className="mt-3 inline-block rounded-full bg-cotton-50 px-3 py-1 text-xs font-bold text-shield-950">
          {t(`complaint.status.${complaint.status}`)}
          {complaint.reference && ` · #${complaint.reference}`}
        </span>
      </PageHero>

      <main className="container-px mx-auto max-w-3xl print:max-w-none print:px-0">
        <StatusPanel complaint={complaint} targets={targets} onUpdate={update} />

        {/* Letter */}
        <section className="mt-6">
          <div className="flex flex-wrap items-end justify-between gap-2 print:hidden">
            <h2 className="font-display text-xl font-semibold text-shield-950">{t("complaint.letter")}</h2>
            <label className="flex items-center gap-2 text-xs font-semibold text-shield-700">
              {t("complaint.letterLang")}
              <select
                value={letterLang}
                onChange={(e) => setLetterLang(e.target.value)}
                className="rounded-full border-2 border-shield-100 bg-cotton-50 px-3 py-1.5 text-sm font-semibold text-shield-900"
              >
                {LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.native}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <DescriptionEditor complaint={complaint} onSave={(description) => update({ description })} />
          <pre className="mt-3 whitespace-pre-wrap break-words rounded-xl2 border border-shield-100 bg-cotton-100 p-5 font-body text-[15px] leading-relaxed text-shield-950 print:border-0 print:bg-transparent print:p-0">
            {letter}
          </pre>
        </section>

        <Photos complaint={complaint} onChange={load} />

        <SendPanel complaint={complaint} letter={letter} targets={targets} />

        <button
          type="button"
          onClick={remove}
          className="mt-10 w-full rounded-xl2 border-2 border-shield-100 py-3 text-sm font-semibold text-alert-500 print:hidden"
        >
          🗑 {t("complaint.delete")}
        </button>

        <p className="mt-4 text-center text-xs text-shield-700/60 print:hidden">
          {dateTime(complaint.created_at)}
        </p>
      </main>

      <div className="print:hidden">
        <BottomNav />
      </div>
    </div>
  );
}

function DescriptionEditor({ complaint, onSave }) {
  const { t } = useI18n();
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(complaint.description);
  const [saving, setSaving] = useState(false);

  if (!editing) {
    return (
      <button
        type="button"
        onClick={() => {
          setText(complaint.description);
          setEditing(true);
        }}
        className="mt-2 text-sm font-semibold text-shield-700 underline underline-offset-2 print:hidden"
      >
        ✏️ {t("complaint.edit")}
      </button>
    );
  }

  return (
    <div className="mt-3 rounded-xl2 border-2 border-shield-700 bg-cotton-50 p-4 print:hidden">
      <div className="flex justify-end">
        <VoiceButton onText={(spoken) => setText((v) => (v ? `${v} ${spoken}` : spoken))} />
      </div>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={6}
        maxLength={3000}
        aria-label={t("complaint.step2")}
        className="mt-2 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base outline-none focus:border-shield-700"
      />
      <div className="mt-3 flex gap-3">
        <Button type="button" variant="secondary" className="flex-1" onClick={() => setEditing(false)}>
          {t("complaint.cancel")}
        </Button>
        <Button
          type="button"
          className="flex-1"
          disabled={saving || !text.trim()}
          onClick={async () => {
            setSaving(true);
            await onSave(text.trim()).catch(() => {});
            setSaving(false);
            setEditing(false);
          }}
        >
          {t("complaint.save")}
        </Button>
      </div>
    </div>
  );
}

function Photos({ complaint, onChange }) {
  const { userId } = useApp();
  const { t, dateTime } = useI18n();
  const cameraRef = useRef(null);
  const galleryRef = useRef(null);
  const [status, setStatus] = useState("idle");

  async function addPhoto(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setStatus("uploading");
    try {
      const takenAt = new Date();
      const position = await getPosition();
      const stamped = await stampPhoto(file, takenAt, position);
      await api.addComplaintPhoto(userId, complaint.id, stamped, { takenAt: localIsoDateTime(takenAt), position });
      setStatus("idle");
      onChange();
    } catch {
      setStatus("error");
    }
  }

  async function removePhoto(photoId) {
    await api.deleteComplaintPhoto(userId, complaint.id, photoId).catch(() => {});
    onChange();
  }

  return (
    <section className="mt-8">
      <h2 className="font-display text-xl font-semibold text-shield-950 print:hidden">📸 {t("complaint.photos")}</h2>
      <p className="mt-1 text-sm text-shield-700/80 print:hidden">{t("complaint.photosHint")}</p>

      <div className="mt-3 grid grid-cols-2 gap-2 print:hidden">
        <Button onClick={() => cameraRef.current?.click()} disabled={status === "uploading"}>
          📷 {t("complaint.takePhoto")}
        </Button>
        <Button variant="secondary" onClick={() => galleryRef.current?.click()} disabled={status === "uploading"}>
          🖼 {t("complaint.pickPhoto")}
        </Button>
      </div>
      <input ref={cameraRef} type="file" accept="image/*" capture="environment" onChange={addPhoto} className="hidden" />
      <input ref={galleryRef} type="file" accept="image/*" onChange={addPhoto} className="hidden" />

      {status === "uploading" && <p className="mt-2 text-sm font-semibold text-shield-700 print:hidden">{t("complaint.uploading")}</p>}
      {status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500 print:hidden">{t("complaint.photoError")}</p>}

      {complaint.photos.length === 0 ? (
        <p className="mt-3 rounded-xl2 border-2 border-dashed border-shield-100 p-5 text-center text-sm text-shield-700/80 print:hidden">
          {t("complaint.noPhotos")}
        </p>
      ) : (
        <ul className="mt-4 grid grid-cols-2 gap-3 print:grid-cols-2">
          {complaint.photos.map((photo) => (
            <li key={photo.id} className="break-inside-avoid overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card print:shadow-none">
              <img src={api.complaintPhotoUrl(userId, complaint.id, photo.id)} alt="" className="aspect-[4/3] w-full object-cover" />
              <div className="flex items-center justify-between gap-1 p-2">
                <span className="text-[11px] text-shield-700/80">{dateTime(photo.taken_at)}</span>
                <button
                  type="button"
                  onClick={() => removePhoto(photo.id)}
                  aria-label={t("complaint.delete")}
                  className="shrink-0 rounded-full p-1.5 text-shield-700/50 hover:bg-alert-500/10 hover:text-alert-500 print:hidden"
                >
                  🗑
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function SendPanel({ complaint, letter, targets }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [copied, setCopied] = useState(false);
  const [sharing, setSharing] = useState(false);
  const canShare = typeof navigator !== "undefined" && Boolean(navigator.share);

  async function shareWithPhotos() {
    setSharing(true);
    try {
      const files = await Promise.all(
        complaint.photos.map(async (photo, i) => {
          const blob = await fetch(api.complaintPhotoUrl(userId, complaint.id, photo.id)).then((r) => r.blob());
          return new File([blob], `proof-${i + 1}.jpg`, { type: blob.type || "image/jpeg" });
        })
      );
      const withFiles = files.length > 0 && navigator.canShare?.({ files });
      await navigator.share(withFiles ? { text: letter, files } : { text: letter });
    } catch {
      // The farmer closed the share sheet, or sharing failed — nothing to do.
    } finally {
      setSharing(false);
    }
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(letter);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      // Clipboard blocked (non-HTTPS); the farmer can still select the text.
    }
  }

  return (
    <section className="mt-8 print:hidden">
      <h2 className="font-display text-xl font-semibold text-shield-950">📤 {t("complaint.send")}</h2>
      <p className="mt-1 text-sm text-shield-700/80">{t("complaint.sendHint")}</p>

      {canShare && (
        <div className="mt-3">
          <Button className="w-full text-lg" onClick={shareWithPhotos} disabled={sharing}>
            📤 {t("complaint.share")}
          </Button>
          <p className="mt-1.5 text-xs text-shield-700/70">{t("complaint.shareHint")}</p>
        </div>
      )}

      <div className="mt-3 grid grid-cols-2 gap-2">
        <Button variant="secondary" onClick={copy}>
          📋 {copied ? t("complaint.copied") : t("complaint.copy")}
        </Button>
        <Button variant="secondary" onClick={() => window.print()}>
          🖨 {t("complaint.print")}
        </Button>
      </div>

      <h3 className="mt-6 text-sm font-bold uppercase tracking-wide text-shield-700">{t("complaint.whereToSend")}</h3>
      <ul className="mt-3 space-y-3">
        {targets.map((line, i) => (
          <li key={line.id}>
            <HelplineCard line={line} whatsappText={letter}>
              {i === 0 && (
                <span className="mt-2 inline-block rounded-full bg-turmeric-500/15 px-2.5 py-1 text-[11px] font-bold text-turmeric-600">
                  ⭐ {t("complaint.recommended")}
                </span>
              )}
              {line.whatsapp && complaint.photos.length > 0 && (
                <p className="mt-2 text-xs text-shield-700/70">{t("complaint.whatsappPhotosNote")}</p>
              )}
            </HelplineCard>
          </li>
        ))}
      </ul>
    </section>
  );
}

function StatusPanel({ complaint, targets, onUpdate }) {
  const { t, dateTime } = useI18n();
  const [sentVia, setSentVia] = useState(targets[0]?.id ?? "other");
  const [reference, setReference] = useState(complaint.reference ?? "");
  const [saving, setSaving] = useState(false);
  const [open, setOpen] = useState(false);

  async function run(changes) {
    setSaving(true);
    await onUpdate(changes).catch(() => {});
    setSaving(false);
    setOpen(false);
  }

  const viaLabel = (id) => (t(`help.line.${id}.name`) !== `help.line.${id}.name` ? t(`help.line.${id}.name`) : t("complaint.cat.other"));

  if (complaint.status === "draft") {
    return (
      <section className="mt-6 rounded-xl2 border-2 border-turmeric-500/40 bg-turmeric-500/10 p-4 print:hidden">
        {!open ? (
          <Button variant="turmeric" className="w-full" onClick={() => setOpen(true)}>
            ✅ {t("complaint.markSent")}
          </Button>
        ) : (
          <div className="space-y-3">
            <label className="block">
              <span className="text-sm font-semibold text-shield-900">{t("complaint.sentVia")}</span>
              <select
                value={sentVia}
                onChange={(e) => setSentVia(e.target.value)}
                className="mt-1.5 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium"
              >
                {targets.map((line) => (
                  <option key={line.id} value={line.id}>
                    {viaLabel(line.id)}
                  </option>
                ))}
                <option value="other">{t("complaint.cat.other")}</option>
              </select>
            </label>
            <label className="block">
              <span className="text-sm font-semibold text-shield-900">{t("complaint.reference")}</span>
              <input
                value={reference}
                onChange={(e) => setReference(e.target.value)}
                maxLength={100}
                className="mt-1.5 w-full rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-3 text-base font-medium"
              />
              <span className="mt-1 block text-xs text-shield-700/70">{t("complaint.referenceHint")}</span>
            </label>
            <div className="flex gap-3">
              <Button variant="secondary" className="flex-1" onClick={() => setOpen(false)}>
                {t("complaint.cancel")}
              </Button>
              <Button
                className="flex-1"
                disabled={saving}
                onClick={() => run({ status: "sent", sent_via: sentVia, reference: reference.trim() || null })}
              >
                {t("complaint.save")}
              </Button>
            </div>
          </div>
        )}
      </section>
    );
  }

  return (
    <section className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-100 p-4 print:hidden">
      {complaint.sent_at && (
        <p className="text-sm font-semibold text-shield-900">
          📤 {t("complaint.sentOn", { date: dateTime(complaint.sent_at) })}
          {complaint.sent_via && ` · ${viaLabel(complaint.sent_via)}`}
        </p>
      )}
      {complaint.reference && <p className="mt-1 text-sm text-shield-800">#{complaint.reference}</p>}
      <Button
        variant={complaint.status === "resolved" ? "secondary" : "primary"}
        className="mt-3 w-full"
        disabled={saving}
        onClick={() => run({ status: complaint.status === "resolved" ? "sent" : "resolved" })}
      >
        {complaint.status === "resolved" ? `↩ ${t("complaint.reopen")}` : `🎉 ${t("complaint.markResolved")}`}
      </Button>
    </section>
  );
}

