import { Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import LanguageSelector from "../components/LanguageSelector";
import { useI18n } from "../i18n/I18nProvider";
import credits from "../data/photoCredits.json";

/** Attribution for every photo in public/images, as their licences require. */
export default function Credits() {
  const { t } = useI18n();

  return (
    <div className="min-h-screen bg-cotton-50 pb-16">
      <header className="container-px flex items-center justify-between py-5">
        <Link to="/" className="flex items-center gap-2.5">
          <ShieldMark className="h-8 w-8" />
          <span className="font-display text-lg font-semibold text-shield-950">CottonKavach</span>
        </Link>
        <LanguageSelector />
      </header>

      <main className="container-px mx-auto max-w-4xl">
        <h1 className="font-display text-3xl font-semibold text-shield-950">📷 {t("credits.title")}</h1>
        <p className="mt-2 max-w-2xl text-sm text-shield-800/80">{t("credits.body")}</p>

        <ul className="stagger mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {credits.map((photo) => (
            <li key={photo.file} className="overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card">
              <img src={`/images/${photo.file}`} alt={photo.alt} loading="lazy" className="h-40 w-full object-cover" />
              <div className="p-4 text-sm">
                <p className="font-semibold text-shield-950">{photo.title.replace(/\.(jpe?g|png)$/i, "")}</p>
                <p className="mt-1 text-shield-800/80">{t("credits.by", { author: photo.author || "—" })}</p>
                <p className="mt-1 text-xs text-shield-700/80">
                  {photo.licenseUrl ? (
                    <a href={photo.licenseUrl} target="_blank" rel="noreferrer" className="underline underline-offset-2">
                      {photo.license}
                    </a>
                  ) : (
                    photo.license
                  )}{" "}
                  ·{" "}
                  <a href={photo.source} target="_blank" rel="noreferrer" className="underline underline-offset-2">
                    {t("credits.view")}
                  </a>
                </p>
              </div>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
