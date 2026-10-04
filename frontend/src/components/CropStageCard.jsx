import { Link } from "react-router-dom";
import { useI18n } from "../i18n/I18nProvider";
import { STAGE_KEYS, STAGE_TASK_COUNT } from "../i18n/farm";

const STAGE_ICON = {
  not_sown: "🗓",
  emergence: "🌱",
  vegetative: "🌿",
  squaring: "🍀",
  flowering: "🌼",
  boll_development: "🟢",
  boll_opening: "☁️",
  season_end: "🧺",
};

/** Growth stage of the farmer's cotton and what to do this week. */
export default function CropStageCard({ status }) {
  const { t } = useI18n();

  if (!status?.stage) {
    return (
      <section className="mt-6 flex items-start gap-4 rounded-xl2 border-2 border-dashed border-shield-100 bg-cotton-100 p-5">
        <span className="text-3xl">🗓</span>
        <div className="flex-1">
          <h2 className="font-display text-lg font-semibold text-shield-950">
            {t("crop.addSowingTitle")}
          </h2>
          <p className="mt-1 text-sm text-shield-800/75">{t("crop.addSowingBody")}</p>
          <Link
            to="/profile"
            className="mt-3 inline-block rounded-full bg-shield-900 px-4 py-2 text-sm font-semibold text-cotton-50"
          >
            {t("crop.addSowingButton")}
          </Link>
        </div>
      </section>
    );
  }

  if (status.stage === "not_sown") {
    return (
      <section className="mt-6 flex items-center gap-4 rounded-xl2 bg-cotton-100 p-5">
        <span className="text-3xl">{STAGE_ICON.not_sown}</span>
        <div>
          <h2 className="font-display text-lg font-semibold text-shield-950">
            {t("stage.not_sown.name")}
          </h2>
          <p className="mt-1 text-sm text-shield-800/75">
            {t("crop.sowsIn", { n: status.days_to_next_stage })}
          </p>
        </div>
      </section>
    );
  }

  const key = status.stage;
  const tasks = Array.from({ length: STAGE_TASK_COUNT[key] }, (_, i) =>
    t(`stage.${key}.task${i + 1}`)
  );
  const progressInStage = status.stage_length
    ? Math.min(1, (status.days_into_stage + 1) / status.stage_length)
    : 1;

  return (
    <section className="mt-6 overflow-hidden rounded-xl2 border border-shield-100 bg-cotton-50 shadow-card">
      <div className="p-5">
        <p className="text-xs font-bold uppercase tracking-wide text-shield-700/70">
          {t("crop.title")}
        </p>

        <div className="mt-2 flex items-center gap-3">
          <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-shield-100 text-3xl">
            {STAGE_ICON[key]}
          </span>
          <div>
            <h2 className="font-display text-2xl font-semibold leading-tight text-shield-950">
              {t(`stage.${key}.name`)}
            </h2>
            <p className="text-sm font-semibold text-turmeric-600">
              {t("crop.day", { n: status.das })}
            </p>
          </div>
        </div>

        <p className="mt-3 text-sm text-shield-800/80">{t(`stage.${key}.desc`)}</p>

        {/* Season progress: one segment per stage */}
        <div className="mt-4 flex gap-1" aria-hidden="true">
          {STAGE_KEYS.map((stageKey, i) => (
            <div
              key={stageKey}
              className="h-2 flex-1 overflow-hidden rounded-full bg-shield-100"
              title={t(`stage.${stageKey}.name`)}
            >
              <div
                className="h-full rounded-full bg-shield-700"
                style={{
                  width:
                    i < status.stage_index
                      ? "100%"
                      : i === status.stage_index
                        ? `${progressInStage * 100}%`
                        : "0%",
                }}
              />
            </div>
          ))}
        </div>
        <div className="mt-1.5 flex justify-between text-[10px] font-semibold text-shield-700/60">
          <span>{STAGE_ICON.emergence}</span>
          <span>{STAGE_ICON.season_end}</span>
        </div>
      </div>

      <div className="border-t border-shield-100 bg-cotton-100 p-5">
        <h3 className="font-body text-sm font-bold text-shield-900">
          ✅ {t("crop.thisWeek")}
        </h3>
        <ul className="mt-2 space-y-2">
          {tasks.map((task) => (
            <li key={task} className="flex items-start gap-2.5 text-sm leading-relaxed text-shield-800/85">
              <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-shield-600" />
              {task}
            </li>
          ))}
        </ul>

        {status.next_stage && (
          <p className="mt-4 text-sm font-semibold text-shield-800">
            ➡️{" "}
            {t("crop.next", {
              stage: t(`stage.${status.next_stage}.name`),
              n: status.days_to_next_stage,
            })}
          </p>
        )}

        <p className="mt-3 text-[11px] leading-relaxed text-shield-700/60">{t("crop.approx")}</p>
      </div>
    </section>
  );
}
