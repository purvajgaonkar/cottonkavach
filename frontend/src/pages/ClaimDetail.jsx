import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import BottomNav from "../components/BottomNav";
import Button from "../components/Button";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import { getPosition, localIsoDateTime, stampPhoto } from "../utils/stampPhoto";
import { CAUSES, ClaimHeader } from "./Claims";

/**
 * One damage report: the 72-hour reporting countdown, reporting steps,
 * geo-tagged photos, and a printable evidence pack (print / save as PDF).
 */
export default function ClaimDetail() {
  const { claimId } = useParams();
  const { userId } = useApp();
  const { t, dateTime, date, stateName } = useI18n();
  const [claim, setClaim] = useState(null);
  const [error, setError] = useState(false);

  const reload = useCallback(() => {
    api
      .getClaim(userId, claimId)
      .then(setClaim)
      .catch(() => setError(true));
  }, [userId, claimId]);

  useEffect(reload, [reload]);

  if (error) {
    return (
      <div className="min-h-screen bg-cotton-50">
        <ClaimHeader />
        <p className="container-px mt-6 text-sm font-semibold text-alert-500">⚠️ {t("claim.loadError")}</p>
      </div>
    );
  }

  if (!claim) return <div className="min-h-screen bg-cotton-50" />;

  const farmer = claim.farmer;
  const place = [farmer.village, farmer.taluka, farmer.district, farmer.state && stateName(farmer.state)]
    .filter(Boolean)
    .join(", ");

  return (
    <div className="min-h-screen bg-cotton-50 pb-28 print:pb-0">
      <ClaimHeader />

      <main className="container-px mx-auto max-w-3xl print:max-w-none print:px-0">
        <Link to="/claim" className="text-sm font-semibold text-shield-700 print:hidden">
          ← {t("claim.back")}
        </Link>

        {/* Pack header — also the top of the printed page */}
        <section className="mt-3 rounded-xl2 border border-shield-100 bg-cotton-50 p-5 shadow-card print:border-0 print:p-0 print:shadow-none">
          <h1 className="font-display text-2xl font-semibold text-shield-950">{t("claim.packTitle")}</h1>
          <dl className="mt-3 grid gap-x-6 gap-y-2 text-sm sm:grid-cols-2">
            <Detail label={t("claim.farmer")} value={farmer.name || "—"} />
            <Detail label={t("claim.mobile")} value={farmer.mobile} />
            <Detail label={t("claim.location")} value={place || "—"} />
            <Detail
              label={t("claim.crop")}
              value={
                farmer.sowing_date
                  ? t("claim.cottonSown", { date: date(farmer.sowing_date, { day: "numeric", month: "short", year: "numeric" }) })
                  : "—"
              }
            />
            <Detail label={t("claim.cause")} value={`${CAUSES.find((c) => c.id === claim.cause)?.icon} ${t(`cause.${claim.cause}`)}`} />
            <Detail label={t("claim.noticedAt")} value={dateTime(claim.noticed_at)} />
            {claim.affected_acres != null && <Detail label={t("claim.acres")} value={claim.affected_acres} />}
            {claim.report_reference && <Detail label={t("claim.reference")} value={claim.report_reference} />}
          </dl>
          {claim.notes && <p className="mt-3 whitespace-pre-line text-sm text-shield-800/90">{claim.notes}</p>}
        </section>

        <Countdown claim={claim} />

        <ReportSteps claim={claim} onChange={setClaim} />

        <PhotoSection claim={claim} onChanged={reload} />

        <p className="mt-6 hidden text-xs text-shield-700 print:block">
          {t("claim.generated", { when: new Date().toLocaleString("en-IN") })}
        </p>
      </main>

      <div className="print:hidden">
        <BottomNav />
      </div>
    </div>
  );
}


function Detail({ label, value }) {
  return (
    <div>
      <dt className="text-xs font-semibold uppercase tracking-wide text-shield-700/60">{label}</dt>
      <dd className="font-semibold text-shield-950">{value}</dd>
    </div>
  );
}


function Countdown({ claim }) {
  const { t, dateTime } = useI18n();
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 30000);
    return () => clearInterval(timer);
  }, []);

  if (claim.reported) return null;

  const msLeft = new Date(claim.report_deadline).getTime() - now;
  const late = msLeft <= 0;
  const hours = Math.floor(msLeft / 3600000);
  const minutes = Math.floor((msLeft % 3600000) / 60000);

  return (
    <section
      className={`mt-4 rounded-xl2 p-5 print:hidden ${
        late ? "bg-alert-500 text-cotton-50" : hours < 24 ? "bg-alert-500 text-cotton-50" : "bg-turmeric-500 text-shield-950"
      }`}
    >
      <p className="font-body text-2xl font-bold">
        ⏱ {late ? t("claim.late") : t("claim.timeLeft", { h: hours, m: minutes })}
      </p>
      <p className="mt-1 text-sm font-semibold opacity-90">{t("claim.deadline", { when: dateTime(claim.report_deadline) })}</p>
    </section>
  );
}


function ReportSteps({ claim, onChange }) {
  const { userId } = useApp();
  const { t } = useI18n();
  const [reference, setReference] = useState(claim.report_reference || "");

  async function save(changes) {
    const updated = await api.updateClaim(userId, claim.id, changes).catch(() => null);
    if (updated) onChange({ ...claim, ...updated });
  }

  return (
    <section className="mt-4 rounded-xl2 border border-shield-100 bg-cotton-100 p-5 print:hidden">
      <h2 className="font-display text-lg font-semibold text-shield-950">📞 {t("claim.stepsTitle")}</h2>
      <ol className="mt-3 space-y-2">
        {["claim.step1", "claim.step2", "claim.step3"].map((key, i) => (
          <li key={key} className="flex items-start gap-3 text-sm leading-relaxed text-shield-800/90">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-shield-900 text-xs font-bold text-cotton-50">
              {i + 1}
            </span>
            {t(key)}
          </li>
        ))}
      </ol>

      <a href="tel:14447" className="mt-4 inline-block">
        <Button>📞 {t("claim.callNow")}</Button>
      </a>

      <div className="mt-5 border-t border-shield-100 pt-4">
        <label className="block">
          <span className="text-sm font-semibold text-shield-900">{t("claim.reference")}</span>
          <div className="mt-1.5 flex gap-2">
            <input
              value={reference}
              maxLength={100}
              onChange={(e) => setReference(e.target.value)}
              className="w-full flex-1 rounded-xl border-2 border-shield-100 bg-cotton-50 px-3 py-2.5 text-base font-medium outline-none focus:border-shield-700"
            />
            <Button variant="secondary" className="min-h-0 px-4 py-2.5" onClick={() => save({ report_reference: reference.trim() || null })}>
              {t("claim.saveReference")}
            </Button>
          </div>
        </label>

        <label className="mt-4 flex cursor-pointer items-center gap-3 text-base font-semibold text-shield-950">
          <input
            type="checkbox"
            checked={claim.reported}
            onChange={(e) => save({ reported: e.target.checked })}
            className="h-6 w-6 accent-[#153A2B]"
          />
          {t("claim.markReported")}
        </label>
      </div>
    </section>
  );
}


function PhotoSection({ claim, onChanged }) {
  const { userId } = useApp();
  const { t, dateTime } = useI18n();
  const cameraInput = useRef(null);
  const [status, setStatus] = useState("idle");
  const [noGps, setNoGps] = useState(false);

  async function addPhoto(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;

    setStatus("uploading");
    try {
      const takenAt = new Date();
      const position = await getPosition();
      setNoGps(!position);
      const stamped = await stampPhoto(file, takenAt, position);
      await api.addClaimPhoto(userId, claim.id, stamped, { takenAt: localIsoDateTime(takenAt), position });
      setStatus("idle");
      onChanged();
    } catch {
      setStatus("error");
    }
  }

  async function remove(photo) {
    if (!window.confirm(`${t("claim.deletePhoto")}?`)) return;
    await api.deleteClaimPhoto(userId, claim.id, photo.id).catch(() => {});
    onChanged();
  }

  return (
    <section className="mt-6">
      <div className="flex flex-wrap items-end justify-between gap-3 print:hidden">
        <div>
          <h2 className="font-display text-xl font-semibold text-shield-950">📷 {t("claim.photosTitle")}</h2>
          <p className="mt-0.5 max-w-md text-sm text-shield-800/70">{t("claim.photosHint")}</p>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2 print:hidden">
        <Button onClick={() => cameraInput.current.click()} disabled={status === "uploading"}>
          {status === "uploading" ? t("claim.uploading") : `📷 ${t("claim.addPhoto")}`}
        </Button>
        <Button variant="secondary" onClick={() => window.print()} disabled={claim.photos.length === 0}>
          🖨 {t("claim.print")}
        </Button>
        <input ref={cameraInput} type="file" accept="image/*" capture="environment" className="hidden" onChange={addPhoto} />
      </div>

      {noGps && <p className="mt-2 text-sm font-semibold text-turmeric-600 print:hidden">📍 {t("claim.noGps")}</p>}
      {status === "error" && <p className="mt-2 text-sm font-semibold text-alert-500 print:hidden">{t("claim.photoError")}</p>}

      {claim.photos.length === 0 ? (
        <p className="mt-4 rounded-xl2 border-2 border-dashed border-shield-100 p-6 text-center text-sm text-shield-700/70">
          {t("claim.noPhotos")}
        </p>
      ) : (
        <ul className="mt-4 grid gap-3 sm:grid-cols-2 print:grid-cols-2">
          {claim.photos.map((photo) => (
            <li key={photo.id} className="break-inside-avoid overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card print:shadow-none">
              <img
                src={api.claimPhotoUrl(userId, claim.id, photo.id)}
                alt={t(`cause.${claim.cause}`)}
                className="aspect-[4/3] w-full object-cover"
              />
              <div className="flex items-start justify-between gap-2 p-3 text-xs">
                <p className="text-shield-800">
                  🕒 {dateTime(photo.taken_at)}
                  <br />
                  📍{" "}
                  {photo.latitude != null
                    ? `${photo.latitude.toFixed(5)}, ${photo.longitude.toFixed(5)} (±${Math.round(photo.accuracy_m)} m)`
                    : t("claim.photoNoGps")}
                </p>
                <button
                  type="button"
                  onClick={() => remove(photo)}
                  aria-label={t("claim.deletePhoto")}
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
