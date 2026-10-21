import { Link } from "react-router-dom";
import LanguageSelector from "./LanguageSelector";
import ShieldMark from "./ShieldMark";
import { useI18n } from "../i18n/I18nProvider";

/**
 * Photo header shared by the inner pages: the image slowly zooms behind a dark
 * green overlay (keeps white text readable on any photo), with the back link,
 * language picker, page title and an optional subtitle or extra content.
 *
 * `image` is a file in public/images (credited on the Photo credits page).
 */
export default function PageHero({ image, icon, title, subtitle, back = "/dashboard", backLabel, children }) {
  const { t } = useI18n();

  return (
    <section className="relative overflow-hidden rounded-b-[2rem] bg-shield-950 text-cotton-50 shadow-soft print:hidden">
      <img
        src={`/images/${image}`}
        alt=""
        aria-hidden="true"
        className="absolute inset-0 h-full w-full animate-kenburns object-cover"
      />
      <div aria-hidden className="absolute inset-0 bg-gradient-to-b from-shield-950/85 via-shield-950/65 to-shield-900/90" />

      <div className="relative">
        <header className="container-px flex items-center justify-between gap-3 py-5">
          <Link to="/dashboard" className="flex items-center gap-2.5" aria-label="CottonKavach">
            <ShieldMark className="h-8 w-8" tone="light" />
            <span className="hidden font-display text-lg font-semibold sm:inline">CottonKavach</span>
          </Link>
          <div className="flex items-center gap-2">
            <LanguageSelector light />
            <Link
              to={back}
              className="rounded-full bg-cotton-50/15 px-3 py-2 text-sm font-bold backdrop-blur hover:bg-cotton-50/25"
            >
              {backLabel ?? t("common.backToDashboard")}
            </Link>
          </div>
        </header>

        <div className="container-px mx-auto max-w-3xl pb-7 pt-2 animate-riseIn">
          <h1 className="font-display text-3xl font-semibold leading-tight drop-shadow sm:text-4xl">
            {icon && <span className="mr-2">{icon}</span>}
            {title}
          </h1>
          {subtitle && <p className="mt-2 max-w-xl text-sm leading-relaxed text-cotton-50/85">{subtitle}</p>}
          {children}
        </div>
      </div>
    </section>
  );
}
