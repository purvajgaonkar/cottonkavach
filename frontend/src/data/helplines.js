// Helpline numbers and where to send each kind of complaint.
//
// Every number was checked against an official source (listed in `source`)
// on 4 Oct 2026. Numbers change — re-check them each season, and before
// release. Names and descriptions are translated under `help.line.<id>.*`.
//
// `states`: shown only to farms in these states (null = all of India).

export const VERIFIED_ON = "2026-10-04";

export const HELPLINES = [
  // Emergency
  { id: "emergency", group: "emergency", icon: "🚨", phones: ["112"], source: "https://112.gov.in" },
  { id: "ambulance", group: "emergency", icon: "🚑", phones: ["108"], source: "https://nhm.gov.in" },
  {
    id: "poison",
    group: "emergency",
    icon: "☠️",
    phones: ["1800-116-117"],
    source: "https://aiims.edu/index.php?Itemid=4115&id=167&lang=en&option=com_content&view=article",
  },
  {
    id: "telemanas",
    group: "emergency",
    icon: "💚",
    phones: ["14416"],
    web: "https://telemanas.mohfw.gov.in",
    source: "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1866498",
  },

  // Farming
  {
    id: "kcc",
    group: "farming",
    icon: "📞",
    phones: ["1800-180-1551"],
    source: "https://mkisan.gov.in/Alpha/aboutkcc.aspx",
  },
  {
    id: "pmfby",
    group: "farming",
    icon: "🛡",
    phones: ["14447"],
    whatsapp: "7065514447",
    web: "https://pmfby.gov.in",
    source: "https://x.com/pmfby/status/1894260326625108084",
  },
  {
    id: "pmkisan",
    group: "farming",
    icon: "💰",
    phones: ["155261", "1800-115-526"],
    web: "https://pmkisan.gov.in",
    source: "https://pmkisan.gov.in",
  },
  { id: "enam", group: "farming", icon: "📈", phones: ["1800-270-0224"], web: "https://enam.gov.in", source: "https://enam.gov.in/contact-us" },
  {
    id: "cci",
    group: "farming",
    icon: "🧺",
    phones: [],
    web: "https://cotcorp.org.in",
    app: "https://play.google.com/store/apps/details?id=com.cotcorp.kapaskisan",
    source: "https://cotcorp.org.in",
  },

  // Complaints
  {
    id: "mh_agri",
    group: "complaints",
    icon: "🌱",
    phones: [],
    whatsapp: "9822446655",
    states: ["Maharashtra"],
    source: "https://www.khetivyapar.com/en/agriculture-minister-launches-whatsapp-helpline-for-farmers-report-issues-now-2604",
  },
  {
    id: "aaple_sarkar",
    group: "complaints",
    icon: "🏛",
    phones: ["1800-120-8040"],
    web: "https://grievances.maharashtra.gov.in",
    states: ["Maharashtra"],
    source: "https://grievances.maharashtra.gov.in/en",
  },
  {
    id: "consumer",
    group: "complaints",
    icon: "🧾",
    phones: ["1915", "1800-11-4000"],
    whatsapp: "8800001915",
    web: "https://consumerhelpline.gov.in",
    source: "https://consumerhelpline.gov.in/public/contact",
  },
  {
    id: "cyber",
    group: "complaints",
    icon: "💳",
    phones: ["1930"],
    web: "https://cybercrime.gov.in",
    source: "https://i4c.mha.gov.in/ncrp.aspx",
  },
  { id: "rbi", group: "complaints", icon: "🏦", phones: ["14448"], web: "https://cms.rbi.org.in", source: "https://cms.rbi.org.in" },
  {
    id: "mahavitaran",
    group: "complaints",
    icon: "⚡",
    phones: ["1912", "1800-233-3435"],
    web: "https://wss.mahadiscom.in",
    states: ["Maharashtra"],
    source: "https://x.com/MSEDCL/status/1949043050186981422",
  },
  {
    id: "power",
    group: "complaints",
    icon: "⚡",
    phones: ["1912"],
    notStates: ["Maharashtra"],
    source: "https://www.saubhagya.gov.in/assets//download/Discom%20List%20(Toll%20free%20no).pdf",
  },
  { id: "cpgrams", group: "complaints", icon: "🏛", phones: [], web: "https://pgportal.gov.in", source: "https://pgportal.gov.in" },
];

export const GROUPS = ["emergency", "farming", "complaints"];

const BY_ID = Object.fromEntries(HELPLINES.map((h) => [h.id, h]));

export function helplinesFor(state) {
  return HELPLINES.filter(
    (h) => (!h.states || h.states.includes(state)) && !(h.notStates && h.notStates.includes(state))
  );
}

// Complaint types (must match CATEGORIES in backend/routes/complaints.py) and
// where to send each, best first. Maharashtra farms get the state channels.
export const COMPLAINT_CATEGORIES = [
  { key: "fake_seed", icon: "🫘", mh: ["mh_agri", "aaple_sarkar", "kcc"], india: ["consumer", "kcc", "cpgrams"] },
  { key: "fake_pesticide", icon: "🧴", mh: ["mh_agri", "aaple_sarkar", "kcc"], india: ["consumer", "kcc", "cpgrams"] },
  { key: "fertilizer_price", icon: "🧪", mh: ["mh_agri", "aaple_sarkar"], india: ["consumer", "cpgrams"] },
  { key: "crop_insurance", icon: "🛡", mh: ["pmfby", "aaple_sarkar"], india: ["pmfby", "cpgrams"] },
  { key: "pm_kisan", icon: "💰", mh: ["pmkisan", "cpgrams"], india: ["pmkisan", "cpgrams"] },
  { key: "mandi", icon: "⚖️", mh: ["aaple_sarkar", "enam"], india: ["enam", "cpgrams"] },
  { key: "cci", icon: "🧺", mh: ["cci", "cpgrams"], india: ["cci", "cpgrams"] },
  { key: "electricity", icon: "⚡", mh: ["mahavitaran", "aaple_sarkar"], india: ["power", "cpgrams"] },
  { key: "bank_loan", icon: "🏦", mh: ["rbi"], india: ["rbi"] },
  { key: "fraud", icon: "💳", mh: ["cyber"], india: ["cyber"] },
  { key: "other", icon: "📝", mh: ["aaple_sarkar", "cpgrams"], india: ["cpgrams"] },
];

export function sendTargets(category, state) {
  const entry = COMPLAINT_CATEGORIES.find((c) => c.key === category);
  if (!entry) return [];
  return (state === "Maharashtra" ? entry.mh : entry.india).map((id) => BY_ID[id]).filter(Boolean);
}

export const telHref = (number) => `tel:${number.replace(/[^\d+]/g, "")}`;
export const whatsappHref = (number, text) =>
  `https://wa.me/91${number}${text ? `?text=${encodeURIComponent(text)}` : ""}`;
