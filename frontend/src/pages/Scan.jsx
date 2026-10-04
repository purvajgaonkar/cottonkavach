import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/I18nProvider";
import { api } from "../services/api";
import PageHero from "../components/PageHero";

const TIP_KEYS = ["scan.tip1", "scan.tip2", "scan.tip3"];

export default function Scan() {
  const { userId } = useApp();
  const { t, stateName } = useI18n();
  const [image, setImage] = useState(null);
  const [file, setFile] = useState(null);
  const [cropStatus, setCropStatus] = useState(null);
  const cameraInput = useRef(null);
  const galleryInput = useRef(null);
  const navigate = useNavigate();
  // Set by Analyzing when the prediction request fails.
  const analysisError = useLocation().state?.error;

  useEffect(() => {
    if (userId) api.getCropStatus(userId).then(setCropStatus).catch(() => {});
  }, [userId]);

  function handleFile(e) {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setImage(URL.createObjectURL(f));
  }

  function goAnalyze() {
    navigate("/analyzing", {
      state: {
        imageUrl: image,
        fileName: file?.name,
      },
    });
  }

  // The backend also refuses scans outside Maharashtra; this explains why up front.
  const blocked = cropStatus && !cropStatus.features.disease_detection;

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <PageHero image="cotton-crop.webp" icon="📷" title={t("scan.title")} subtitle={t("dash.sub.scan")} />

      <main className="container-px flex-1 pb-10 pt-6">
        <div className="mx-auto w-full max-w-md">
          {blocked ? (
            <div className="mt-4 rounded-xl2 border border-turmeric-500/30 bg-turmeric-500/10 p-6 text-center">
              <span className="text-4xl">🗺</span>
              <h1 className="mt-3 font-display text-xl font-semibold text-shield-950">
                {cropStatus.state
                  ? t("dashboard.scan.unavailableTitle", { state: stateName(cropStatus.state) })
                  : t("dashboard.scan.noStateTitle")}
              </h1>
              <p className="mt-2 text-sm leading-relaxed text-shield-800/75">
                {t("dashboard.scan.unavailableBody")}
              </p>
              <div className="mt-5 flex flex-col gap-2">
                <Link to="/market">
                  <Button className="w-full">📈 {t("dashboard.actions.market")}</Button>
                </Link>
                <Link to="/profile">
                  <Button variant="secondary" className="w-full">{t("common.editProfile")}</Button>
                </Link>
              </div>
            </div>
          ) : (
            <>
              {analysisError !== undefined && !image && (
                <div className="mb-4 rounded-xl2 border border-alert-500/30 bg-alert-500/10 p-4">
                  <p className="text-sm font-bold text-alert-500">⚠️ {t("scan.errorTitle")}</p>
                  <p className="mt-1 text-sm text-shield-800/80">{analysisError || t("an.error")}</p>
                </div>
              )}

              <div className="aspect-square w-full overflow-hidden rounded-xl2 border-2 border-dashed border-shield-100 bg-shield-100/40">
                {image ? (
                  <img src={image} alt="" className="h-full w-full object-cover" />
                ) : (
                  <div className="flex h-full flex-col items-center justify-center gap-3 p-6 text-center">
                    <ShieldMark className="h-12 w-12 opacity-40" />
                    <p className="text-sm font-medium text-shield-700/70">{t("scan.placeholder")}</p>
                  </div>
                )}
              </div>

              <div className="mt-5 grid grid-cols-2 gap-3">
                <Button variant="secondary" onClick={() => cameraInput.current.click()}>
                  📷 {t("scan.takePhoto")}
                </Button>
                <Button variant="secondary" onClick={() => galleryInput.current.click()}>
                  🖼 {t("scan.upload")}
                </Button>
                <input ref={cameraInput} type="file" accept="image/*" capture="environment" className="hidden" onChange={handleFile} />
                <input ref={galleryInput} type="file" accept="image/*" className="hidden" onChange={handleFile} />
              </div>

              <div className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-4">
                <p className="text-sm font-bold text-shield-900">{t("scan.tipsTitle")}</p>
                <ul className="mt-2 space-y-1.5">
                  {TIP_KEYS.map((key) => (
                    <li key={key} className="flex items-start gap-2 text-sm text-shield-800/80">
                      <span className="mt-0.5 text-shield-600">✔</span> {t(key)}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="mt-6 rounded-xl2 border border-shield-100 bg-shield-100/40 p-4">
                <p className="text-sm font-bold text-shield-900">🧠 {t("scan.twoModelTitle")}</p>
                <p className="mt-1 text-xs leading-relaxed text-shield-800/80">{t("scan.twoModelBody")}</p>
              </div>

              <Button className="mt-6 w-full text-lg" disabled={!image} onClick={goAnalyze}>
                {t("scan.analyze")}
              </Button>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
