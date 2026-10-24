// Export the app's farming guidance (crop stages, pests, spraying, claims,
// schemes, selling tips, helplines) in English, Marathi and Hindi to
// backend/knowledge/app_guidance.json, so Kapas Sahayak answers from the
// same text the farmer sees in the app.
//
// Run from frontend/:  node scripts/export-guidance.mjs
// Then rebuild the index from backend/:  python -m services.sahayak.build

import { writeFileSync } from "node:fs";
import { register } from "node:module";
import { fileURLToPath } from "node:url";

// The i18n files import each other without ".js" (Vite resolves that, Node doesn't).
register(
  "data:text/javascript," +
    encodeURIComponent(`
      export async function resolve(specifier, context, next) {
        try {
          return await next(specifier, context);
        } catch (error) {
          if (specifier.startsWith(".") && !specifier.endsWith(".js")) return next(specifier + ".js", context);
          throw error;
        }
      }`)
);
const { MESSAGES } = await import("../src/i18n/messages.js");
const { HELPLINES, VERIFIED_ON } = await import("../src/data/helplines.js");

const LANGS = ["en", "mr", "hi"];
const OUT = fileURLToPath(new URL("../../backend/knowledge/app_guidance.json", import.meta.url));

const SOURCES = {
  stage: { title: "CottonKavach crop calendar", publisher: "Based on the ICAR-CICR Nagpur package of practices for rainfed Bt cotton", url: "https://cicr.org.in" },
  pest: { title: "CottonKavach pest guide", publisher: "Economic threshold levels from the ICAR-CICR / NIPHM cotton IPM package", url: "https://niphm.gov.in" },
  spray: { title: "CottonKavach spray safety", publisher: "General pesticide-safety guidance (CIB&RC labels, state agricultural universities)", url: "https://ppqs.gov.in" },
  claim: { title: "PMFBY crop-loss reporting", publisher: "Pradhan Mantri Fasal Bima Yojana", url: "https://pmfby.gov.in" },
  scheme: { title: "CottonKavach scheme guide", publisher: "Official scheme websites, checked Oct 2026", url: null },
  disease: { title: "CottonKavach disease guide", publisher: "Symptoms of the leaf diseases CottonNet recognises (to be reviewed by a KVK)", url: null },
  yield: { title: "CottonKavach yield estimate", publisher: "Boll-count method used by cotton extension services", url: null },
  selling: { title: "CottonKavach selling help", publisher: "CCI MSP procurement rules and WDRA warehouse receipts, checked Oct 2026", url: "https://cotcorp.org.in" },
  market: { title: "CottonKavach selling tips", publisher: "CCI / Kapas Kisan and mandi practice", url: "https://cotcorp.org.in" },
  helpline: { title: "CottonKavach helplines", publisher: `Official sources, checked ${VERIFIED_ON}`, url: null },
};

const SCHEME_URLS = {
  pmfby: "https://pmfby.gov.in",
  pmkisan: "https://pmkisan.gov.in",
  cci_msp: "https://cotcorp.org.in",
  soil_health: "https://soilhealth.dac.gov.in",
  pmksy_drip: "https://pmksy.gov.in",
  mahadbt: "https://mahadbt.maharashtra.gov.in",
};

const t = (lang, key) => MESSAGES[lang][key] ?? MESSAGES.en[key] ?? "";
const keysWith = (prefix) => Object.keys(MESSAGES.en).filter((k) => k.startsWith(prefix));
const lines = (lang, keys) => keys.map((k) => t(lang, k)).filter(Boolean).join("\n");

const passages = [];

function add(id, kind, { title, keys, extra, url }) {
  const passage = { id, kind, source: { ...SOURCES[kind], ...(url ? { url } : {}) }, title: {}, text: {} };
  for (const lang of LANGS) {
    passage.title[lang] = typeof title === "function" ? title(lang) : title;
    passage.text[lang] = [lines(lang, keys), extra?.(lang)].filter(Boolean).join("\n");
  }
  passages.push(passage);
}

// Crop stages: name, description and this week's tasks.
const DAYS_AFTER_SOWING = { en: "Days after sowing", mr: "पेरणीनंतरचे दिवस", hi: "बुवाई के बाद के दिन" };
const STAGE_DAYS = {
  emergence: "0–15", vegetative: "16–45", squaring: "46–65", flowering: "66–95",
  boll_development: "96–130", boll_opening: "131–180", season_end: "181+",
};
for (const [stage, days] of Object.entries(STAGE_DAYS)) {
  add(`stage_${stage}`, "stage", {
    title: (lang) => t(lang, `stage.${stage}.name`),
    keys: [`stage.${stage}.desc`, ...keysWith(`stage.${stage}.task`)],
    extra: (lang) => `${DAYS_AFTER_SOWING[lang]}: ${days}`,
  });
}

// Pests: risk actions, how to count, and the method behind the warning.
const PEST_KINDS = { pink_bollworm: ["pbw_trap", "pbw_damage"], whitefly: ["whitefly"], jassid: ["jassid"] };
const ETL = { pbw_trap: 8, pbw_damage: 10, whitefly: 8, jassid: 2 };
for (const [pest, kinds] of Object.entries(PEST_KINDS)) {
  add(`pest_${pest}`, "pest", {
    title: (lang) => t(lang, `pest.${pest}`),
    keys: [
      ...["low", "medium", "high"].map((level) => `action.${pest}.${level}`),
      ...kinds.flatMap((kind) => [`obs.${kind}`, `obsHow.${kind}`]),
      "pests.method",
    ],
    extra: (lang) =>
      kinds.map((kind) => `${t(lang, `obs.${kind}`)}: ETL ${ETL[kind]} ${t(lang, `obsUnit.${kind}`)}`).join("\n"),
  });
}
add("pest_reasons", "pest", {
  title: (lang) => t(lang, "pests.title"),
  keys: keysWith("reason.").filter((k) => !k.includes("{")),
});

// Spraying: when it is safe, and how to protect yourself.
add("spray_window", "spray", {
  title: (lang) => t(lang, "weather.spray.title"),
  keys: ["weather.spray.rules", ...keysWith("weather.spray.blocker.")],
});
add("spray_safety", "spray", {
  title: (lang) => t(lang, "weather.safety.title"),
  keys: keysWith("weather.safety.").filter((k) => k !== "weather.safety.title"),
});

// Crop-damage claims (PMFBY).
add("pmfby_claim", "claim", {
  title: (lang) => t(lang, "claim.title"),
  keys: ["claim.rule", "claim.stepsTitle", ...keysWith("claim.step").filter((k) => /step\d$/.test(k))],
});

// Schemes: what you get and how to apply.
for (const id of [...new Set(keysWith("scheme.").map((k) => k.split(".")[1]))]) {
  add(`scheme_${id}`, "scheme", {
    title: (lang) => t(lang, `scheme.${id}.name`),
    keys: [`scheme.${id}.benefit`, `scheme.${id}.how`, `scheme.${id}.howMh`].filter((k) => MESSAGES.en[k]),
    url: SCHEME_URLS[id],
  });
}

// Selling tips.
add("market_tips", "market", {
  title: (lang) => t(lang, "market.tips.title"),
  keys: keysWith("market.tips.").filter((k) => k !== "market.tips.title" && k !== "market.tips.msp.body"),
});

// Leaf diseases CottonNet recognises: symptoms and what to do (no chemicals).
for (const disease of ["bacterial_blight", "curl_virus", "fusarium_wilt", "verticillium_wilt"]) {
  add(`disease_${disease}`, "disease", {
    title: (lang) => t(lang, `disease.${disease}`),
    keys: [`disease.about.${disease}`, `result.next.${disease}`],
  });
}

// Yield estimate: how to count bolls.
add("yield_estimate", "yield", {
  title: (lang) => t(lang, "yield.title"),
  keys: ["yield.subtitle", "yield.how1", "yield.how2", "yield.how3", "yield.bollWeightHint", "yield.notYet", "yield.note"],
});

// Selling: CCI at MSP, moisture rules, storing and warehouse loans.
const CCI_VARS = { full: 8, max: 12 };
add("selling_cci", "selling", {
  title: (lang) => t(lang, "sell.cciTitle"),
  keys: ["sell.cciWhen", "sell.cciStep1", "sell.cciStep2", "sell.cciStep3", "sell.cciCheck"],
  extra: (lang) =>
    ["sell.moistureTitle", "sell.moistureFull", "sell.moistureCut", "sell.moistureReject"]
      .map((k) => t(lang, k).replace(/\{(\w+)\}/g, (_, name) => CCI_VARS[name]))
      .join("\n"),
});
add("selling_storage", "selling", {
  title: (lang) => t(lang, "sell.storageTitle"),
  keys: ["sell.storeTitle", "sell.storeIntro", "sell.storeRisk", "sell.storage1", "sell.storage2", "sell.storage3", "sell.storageCheck"],
  url: "https://wdra.gov.in",
});

// Helplines, one passage per group.
for (const group of [...new Set(HELPLINES.map((h) => h.group))]) {
  const lines = HELPLINES.filter((h) => h.group === group);
  add(`helplines_${group}`, "helpline", {
    title: (lang) => t(lang, `help.group.${group}`),
    keys: [],
    extra: (lang) =>
      lines
        .map((h) => `${t(lang, `help.line.${h.id}.name`)}: ${[...h.phones, h.web].filter(Boolean).join(", ")} — ${t(lang, `help.line.${h.id}.desc`)}`)
        .join("\n"),
  });
}

writeFileSync(OUT, JSON.stringify({ generated: new Date().toISOString().slice(0, 10), passages }, null, 1) + "\n");
console.log(`Wrote ${passages.length} passages to ${OUT}`);
