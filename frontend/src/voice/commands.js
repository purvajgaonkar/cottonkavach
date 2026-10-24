// Voice navigation: turn what the farmer says into "open this page".
//
// Speech recognition returns Devanagari for Marathi/Hindi and Latin script
// for English (and sometimes for Hinglish), so each feature lists words in
// all of them. A match scores the total length of the keywords it contains,
// so a specific phrase ("पीक तपास") beats a short generic word.
// To teach the assistant a new word, add it to the right list.

export const FEATURES = [
  {
    id: "home",
    path: "/dashboard",
    icon: "🏠",
    keywords: ["home", "dashboard", "main page", "ghar", "mukhya", "मुख्य पान", "मुख्यपृष्ठ", "मुख्य पेज", "होम", "डॅशबोर्ड", "डैशबोर्ड", "डॅशबोर्ड", "घर", "मेन पेज"],
  },
  {
    id: "scan",
    path: "/scan",
    icon: "📷",
    regional: true,
    keywords: [
      "scan", "photo", "camera", "disease", "leaf", "check crop", "fasal jaanch", "fasal check", "patti", "bimari", "rog",
      "स्कॅन", "स्कैन", "फोटो", "फ़ोटो", "कॅमेरा", "कैमरा", "रोग", "पान तपास", "पीक तपास", "तपासणी",
      "पत्ती", "फसल जांच", "फ़सल जाँच", "जाँच", "जांच", "बीमारी", "स्कॅन", "फोटो काढ", "पानाचा", "पानावर", "क्रॉप",
    ],
  },
  {
    id: "market",
    path: "/market",
    icon: "📈",
    keywords: [
      "market", "price", "rate", "mandi", "msp", "bazaar", "bazar", "bhav", "bhaav", "kimat",
      "बाजार", "बाज़ार", "भाव", "दर", "मंडी", "हमीभाव", "किंमत", "कीमत", "रेट", "मार्केट", "प्राइस", "प्राईस", "एमएसपी", "विक्री",
    ],
  },
  {
    id: "weather",
    path: "/weather",
    icon: "🌦",
    keywords: [
      "weather", "rain", "forecast", "spray", "temperature", "mausam", "baarish", "barish", "chidkav",
      "हवामान", "पाऊस", "पावसा", "मौसम", "बारिश", "बरसात", "फवारणी", "छिड़काव", "छिडकाव", "स्प्रे", "तापमान", "वेदर", "वेदर", "ऊन", "गर्मी", "हवा",
    ],
  },
  {
    id: "pests",
    path: "/pests",
    icon: "🐛",
    regional: true,
    keywords: [
      "pest", "insect", "bollworm", "whitefly", "jassid", "trap", "keet", "keeda", "kida", "sundi",
      "कीड", "किडी", "अळी", "बोंडअळी", "माशी", "तुडतुड", "सापळा",
      "कीट", "कीड़े", "कीडे", "सुंडी", "मक्खी", "इल्ली", "ट्रैप", "पेस्ट", "कीटक", "रोग इशारा",
    ],
  },
  {
    id: "diary",
    path: "/diary",
    icon: "📒",
    keywords: [
      "diary", "log", "expense", "profit", "account", "hisab", "hisaab", "kharcha", "munafa",
      "नोंदवही", "नोंद", "खर्च", "नफा", "हिशेब", "हिशोब", "डायरी", "हिसाब", "मुनाफा", "मुनाफ़ा", "खाता", "कमाई", "उत्पन्न",
    ],
  },
  {
    id: "schemes",
    path: "/schemes",
    icon: "🏛",
    keywords: [
      "scheme", "yojana", "subsidy", "government", "pm kisan", "sarkari",
      "योजना", "अनुदान", "सबसिडी", "सब्सिडी", "सरकारी", "शासकीय", "किसान सम्मान", "स्कीम", "पीएम किसान", "कर्ज", "लोन",
    ],
  },
  {
    id: "claim",
    path: "/claim",
    icon: "📸",
    keywords: [
      "claim", "damage", "insurance", "loss", "pmfby", "hail", "fasal bima", "bima", "nuksan", "nuksaan",
      "नुकसान", "विमा", "दावा", "बीमा", "गारपीट", "ओलावृष्टि", "भरपाई", "क्लेम", "इन्शुरन्स", "इंश्योरेंस", "ओले",
    ],
  },
  {
    id: "calendar",
    path: "/calendar",
    icon: "📅",
    keywords: [
      "calendar", "reminder", "schedule", "plan", "today's work", "kaam", "yaad",
      "दिनदर्शिका", "कॅलेंडर", "कॅलेंडर", "आजचे काम", "नियोजन", "आठवण", "रिमाइंडर",
      "कैलेंडर", "आज का काम", "योजना बना", "याद दिला",
    ],
  },
  {
    id: "community",
    path: "/community",
    icon: "👥",
    keywords: [
      "community", "farmers group", "other farmers", "chaupal", "katta", "group",
      "कट्टा", "शेतकरी गट", "इतर शेतकरी", "शेतकऱ्यांशी", "कम्युनिटी", "ग्रुप",
      "चौपाल", "किसान समूह", "दूसरे किसान", "किसानों से",
    ],
  },
  {
    id: "help",
    path: "/help",
    icon: "🆘",
    keywords: [
      "help", "helpline", "complaint", "complain", "phone number", "emergency", "shikayat", "takrar", "madad",
      "मदत", "तक्रार", "हेल्पलाइन", "हेल्पलाईन", "फोन नंबर", "आपत्कालीन", "फसवणूक", "बोगस",
      "मदद", "शिकायत", "आपातकाल", "ठगी", "नकली",
    ],
  },
  {
    id: "yield",
    path: "/yield",
    icon: "📊",
    keywords: [
      "yield", "harvest estimate", "production", "how much cotton", "boll count", "upaj", "utpadan",
      "उत्पादन", "उत्पन्न अंदाज", "उतारा", "बोंडे मोज", "किती कापूस", "उपज", "पैदावार", "टिंडे गिन", "कितनी कपास",
    ],
  },
  {
    id: "sell",
    path: "/sell",
    icon: "🏪",
    keywords: [
      "sell", "selling", "store", "warehouse", "godown", "cci", "kapas kisan", "bechna", "vikri",
      "विक्री", "विकू", "विकायचा", "साठव", "गोदाम", "वखार", "बेच", "बिक्री", "भंडारण", "सीसीआई", "कापूस किसान", "कपास किसान",
    ],
  },
  {
    id: "symptoms",
    path: "/symptoms",
    icon: "🗣",
    regional: true,
    keywords: [
      "symptom", "describe problem", "what is wrong", "lakshan",
      "लक्षणे", "लक्षण", "समस्या सांग", "रोग ओळख", "काय झाले", "समस्या बता", "क्या हुआ", "रोग पहचान",
    ],
  },
  {
    id: "labels",
    path: "/label-check",
    icon: "🔍",
    keywords: [
      "label", "check pesticide", "fake seed", "banned", "htbt", "seed packet",
      "लेबल", "बनावट बियाणे", "बोगस बियाणे", "बंदी", "कीटकनाशक तपास", "नकली बीज", "प्रतिबंधित", "बीज पैकेट", "एचटीबीटी",
    ],
  },
  {
    id: "outbreaks",
    path: "/outbreaks",
    icon: "🗺",
    regional: true,
    keywords: ["pest map", "outbreak", "map", "nakasha", "nearby pests", "कीड नकाशा", "नकाशा", "प्रादुर्भाव", "कीट नक्शा", "नक्शा", "प्रकोप"],
  },
  {
    id: "bulletin",
    path: "/bulletin",
    icon: "📻",
    keywords: ["bulletin", "weekly news", "this week", "बुलेटिन", "या आठवड्याचे", "आठवड्याची माहिती", "इस हफ़्ते", "इस हफ्ते", "साप्ताहिक"],
  },
  {
    id: "notifications",
    path: "/notifications",
    icon: "🔔",
    keywords: ["notification", "alerts", "updates", "suchna", "सूचना", "नोटिफिकेशन", "अलर्ट", "इशारे"],
  },
  {
    id: "assistant",
    path: "/assistant",
    icon: "🌱",
    keywords: [
      "assistant", "sahayak", "ask question", "chat", "kapas sahayak", "cotton assistant",
      "सहायक", "कापूस सहायक", "प्रश्न विचार", "विचारायचे", "कपास सहायक", "सवाल पूछ", "सवाल", "असिस्टंट", "असिस्टेंट",
    ],
  },
  {
    id: "history",
    path: "/history",
    icon: "🕘",
    keywords: ["history", "old scan", "previous scan", "itihas", "इतिहास", "जुन्या", "पुराने", "पिछली जांच", "पिछली जाँच", "हिस्टरी", "हिस्ट्री"],
  },
  {
    id: "profile",
    path: "/profile",
    icon: "✏️",
    keywords: ["profile", "my farm", "edit farm", "प्रोफाइल", "प्रोफ़ाइल", "माहिती बदल", "शेताची माहिती", "खेत की जानकारी", "माझे शेत", "मेरा खेत"],
  },
  {
    id: "more",
    path: "/more",
    icon: "⋯",
    keywords: ["more", "settings", "menu", "अधिक", "सेटिंग", "मेनू", "मेन्यू", "लॉग आउट", "logout"],
  },
];

const BACK_WORDS = ["go back", "back", "मागे", "पाठीमागे", "पीछे", "वापस"];

const LANGUAGE_WORDS = {
  mr: ["marathi", "मराठी"],
  hi: ["hindi", "हिंदी", "हिन्दी"],
  en: ["english", "इंग्रजी", "अंग्रेज़ी", "अंग्रेजी", "इंग्लिश"],
};
const LANGUAGE_CUE = ["language", "भाषा", "बोला", "बोलो", "बदला", "बदलो"];

// Speech engines spell the same word differently: nukta or not (फ़/फ),
// chandrabindu or anusvara (जाँच/जांच), joined or spaced (बाजारभाव/बाजार भाव).
function normalize(text) {
  return text
    .normalize("NFC")
    .toLowerCase()
    .replace(/\u093C/g, "") // nukta
    .replace(/\u0901/g, "\u0902") // chandrabindu -> anusvara
    .replace(/[\u200B-\u200D]/g, "") // zero-width (non-)joiners
    .replace(/[.,!?।॥'"“”‘’]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

const compact = (text) => text.replace(/\s+/g, "");

function score(text, keywords) {
  const joined = compact(text);
  return keywords.reduce((total, word) => {
    const w = normalize(word);
    return text.includes(w) || joined.includes(compact(w)) ? total + w.length : total;
  }, 0);
}

/**
 * Understand one spoken phrase. Returns
 *   { type: "navigate", feature } | { type: "back" } |
 *   { type: "language", code } | null (not understood).
 */
export function matchCommand(rawText) {
  // Several recognition alternatives: use the one that matches best.
  if (Array.isArray(rawText)) {
    const results = rawText.map((alt) => ({ alt, result: matchCommand(alt) })).filter((r) => r.result);
    const navigate = results.find((r) => r.result.type === "navigate");
    return (navigate ?? results[0])?.result ?? null;
  }

  const text = normalize(rawText);
  if (!text) return null;

  const ranked = FEATURES.map((feature) => ({ feature, score: score(text, feature.keywords) }))
    .filter((r) => r.score > 0)
    .sort((a, b) => b.score - a.score);

  // "मराठी" on its own, or with "language/भाषा", switches language;
  // "मराठीत बाजारभाव दाखवा" still opens the market.
  const languageCode = Object.keys(LANGUAGE_WORDS).find((code) => score(text, LANGUAGE_WORDS[code]) > 0);
  if (languageCode && (ranked.length === 0 || score(text, LANGUAGE_CUE) > 0)) {
    return { type: "language", code: languageCode };
  }

  if (ranked.length > 0) return { type: "navigate", feature: ranked[0].feature };
  if (score(text, BACK_WORDS) > 0) return { type: "back" };
  return null;
}
