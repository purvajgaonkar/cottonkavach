# KapasKavach – Updated Project Plan

Oct 3, 2026 · @tanisha

## Overview

KapasKavach is a final-year research project: an AI assistant that helps cotton farmers from sowing to selling, starting in Maharashtra with Marathi as the first language.

It combines crop-photo diagnosis, weather and pest warnings, stage-timed recommendations, market and scheme support, and a new Marathi RAG assistant that answers from official cotton guidance. Because it is a research project, the 16 modules serve as the platform; the graded output is one or two measured research contributions (see Research contribution).

**Decided:** final-year research project; languages are Marathi, Hindi and English; a RAG assistant is added; disease detection, pest/disease prediction and treatment recommendations work only in Maharashtra, while all other features are open to cotton farmers anywhere in India.

**Proposed, awaiting confirmation:** within Maharashtra, start in Vidarbha (Yavatmal, Amravati, Akola, Wardha) with rainfed kharif cotton; Android app plus WhatsApp bot.

## Updated feature set

The original 16 modules stay, plus one new module: a RAG assistant that also acts as the voice front door to the others. Coverage is decided: disease and pest features are Maharashtra only, everything else is India-wide. Priority is a proposal for a research-project MVP, not yet agreed.

| # | Module | Coverage | What it uses or changes | Proposed priority |
| --- | --- | --- | --- | --- |
| New | Kapas Sahayak: RAG assistant | India; disease and treatment answers only in Maharashtra | Voice/text in Marathi, Hindi, English; answers from CICR, state university, agro-met and scheme documents with citations; calls the other modules as tools | MVP (research core) |
| 1 | Farmer and farm profiling | India | State, district, taluka; the farm's state decides which features unlock | MVP |
| 2 | AI crop health analysis | Maharashtra only | Trained and tested on Maharashtra field photos | MVP |
| 3 | Growth stage identification | India | Days-after-sowing calendar; Vidarbha rainfed kharif calendar validated first | MVP |
| 4 | Recommendation engine | Maharashtra only | State university package of practices; only CIB&RC-approved pesticides | MVP |
| 5 | Weather intelligence | India | IMD/Meghdoot nationally; MahaVedh village stations in Maharashtra | MVP |
| 6 | Disease and pest early warning | Maharashtra only | Pink bollworm and whitefly risk from weather plus pheromone-trap counts | Research extension |
| 7 | Yield prediction | India | Disease-related yield loss shown only in Maharashtra | Later |
| 8 | Boll health and quality | India | Boll photos; link to CCI quality grading | Later |
| 9 | Market intelligence | India | Agmarknet/eNAM mandi prices vs MSP at CCI centres | Later |
| 10 | Warehouse and storage | India | WDRA-registered warehouses; MSWC in Maharashtra | Later |
| 11 | Government scheme advisor | India; state schemes for Maharashtra only | PMFBY claim walkthrough and central schemes; MahaDBT and state relief | Later |
| 12 | Multilingual and voice | India | Marathi, Hindi, English; handle Varhadi speech in Vidarbha | MVP |
| 13 | Farm activity log | India | Voice entry in all three languages | Later |
| 14 | Farm finance and profit | India | Per-acre cotton profit and loss in rupees | Later |
| 15 | Explainable AI | India | Every answer shows its source document and the reason (e.g. trap count above threshold) | MVP |
| 16 | Post-harvest and selling | India | Hand-off to CCI Kapas Kisan slot booking instead of rebuilding it | Later |

## Existing apps

The closest competitor is MahaVISTAAR-AI, Maharashtra's free Marathi voice advisory (May 2025), but it covers all crops; cotton-specific tools each cover only one task. "?" means Marathi support was not verified.

| App | What it does | Marathi | Cotton focus | AI chat / voice | Model |
| --- | --- | --- | --- | --- | --- |
| [MahaVISTAAR-AI](https://thebetterindia.com/farming/mahavistaar-ai-voice-assistant-farmers-nagpur-12061604) | State voice advisory: weather, pests (photo), schemes, market; cites sources; 30 lakh farmers claimed | Yes | General | Yes, LLM with sources | Free, Maharashtra govt |
| [Bharat-VISTAAR](https://newsonair.gov.in/union-agriculture-minister-launches-farmers-digital-companion-bharat-vistaar) | National advisory on AgriStack and ICAR practices (Feb 2026) | Not yet | General | Yes | Free, central govt |
| [Farmer.CHAT](https://arxiv.org/pdf/2409.08916) | GenAI assistant, text/voice/photo, 40+ crops | ? | General | Yes, RAG | Free, Digital Green |
| [Kisan e-Mitra](https://wadhwaniai.org/impact/agriculture-solutions/kisan-e-mitra/) | PM-Kisan questions and complaints | Yes | None | Yes, voice | Free, govt |
| [CottonAce](https://wadhwaniai.org/impact/agriculture-solutions/) | Counts bollworm moths in trap photos, gives spray advice; standalone status unclear | ? | Deep (pests only) | No | Free, Wadhwani AI |
| [NPSS](https://www.drishtiias.com/daily-updates/daily-news-analysis/national-pest-surveillance-system-npss) | Pest ID from photos plus control advice | ? | Yes | No | Free, govt |
| [CCI Kapas Kisan](https://newsonair.gov.in/textiles-minister-giriraj-singh-launches-kapas-kisan-app-to-aid-cotton-farmers) | MSP sale registration and slot booking (Sep 2025) | ? | Deep (selling only) | No | Free, CCI |
| [ICAR-CICR apps](https://play.google.com/store/apps/details?id=com.zappkode.cicrirm) | Cotton practices, pink bollworm surveys, voice-call advisories | ? | Deep | No | Free, ICAR |
| [Plantix](https://plantix.net/en/business/plantix-vision-api/) | Photo diagnosis for many crops | ? | Yes | No | Free; sells inputs |
| [AgroStar](https://play.google.com/store/apps/details?id=com.ulink.agrostar) | Agri-doctor helpline, diagnosis, input shop | Yes | Yes | Human experts | Free; sells inputs |
| [BharatAgri](https://bharatagri.com) | Crop calendars, expert chat, input shop | Yes | Yes | Human experts | Freemium |
| [DeHaat](https://frontiertech.niti.gov.in/story/dehaats-ai-enabled-agriculture-network-driving-market-access-and-efficiency-for-1-8-million-farmers/) | Inputs, advisory, selling; mainly East/North India | ? | Limited | GenAI pilot | Free app, paid services |
| [KissanAI / Dhenu](https://www.cioinsiderindia.com) | Agricultural LLM and voice assistant | Not confirmed | General | Yes | B2B |
| [Kisan Suvidha](https://www.indiafilings.com/learn/kisan-suvidha-app) | Weather, mandi prices, godown directory | ? | General | No | Free, govt |
| [Meghdoot](https://pib.gov.in/PressReleaseIframePage.aspx?PRID=1913976) | Block-level agro-met advisories | Yes | General | No | Free, IMD/ICAR |
| [MahaVedh](https://www.newkerala.com/news/o/maha-cabinet-clears-construction-weather-stations-villages-extends-mahavedh-700) | Village weather stations, 15-day forecast | Yes | General | AI planned | Free, Maharashtra govt |

Maharashtra also approved the [MahaAgri-AI policy 2025–29](https://newsonair.gov.in/maharashtra-cabinet-approves-mahaagri-ai-2025-29-to-transform-agri-sector), so MahaVISTAAR will keep growing. Sources were checked by a research agent in October 2026; the Marathi "?" entries are still unverified.

## How KapasKavach stands out

KapasKavach should go deep on cotton where MahaVISTAAR goes broad: one Marathi assistant for the whole cotton season, timed to each farmer's own field. A general Marathi farm chatbot alone is no longer novel, so positioning rests on the gaps below.

| Gap | Closest existing tool | What KapasKavach does |
| --- | --- | --- |
| No single app for the whole cotton season | CottonAce, NPSS, Kapas Kisan, CICR each cover one task | One app from sowing to selling, cotton only |
| Advice not timed to growth stage | None found | Tracks days after sowing per field; times fertilizer, spray and irrigation advice |
| Pest risk is diagnosed after damage, not forecast | CottonAce (trap counts only) | Pink bollworm and whitefly risk from weather, MahaVedh data and trap counts |
| No yield or boll-quality estimate | None found | Yield-loss and boll-quality estimates from photos and field data |
| No help deciding when and where to sell | Kisan Suvidha lists godowns; Kapas Kisan books slots | Compares APMC price, MSP at CCI and warehouse storage |
| No per-acre cotton profit tracking in Marathi | BharatAgri (calendars only) | Voice-entered costs and per-acre profit and loss |
| Advice without reasons | MahaVISTAAR cites sources but gives no reasoning | Shows the source and the reason, e.g. trap count above threshold |
| No help with PMFBY cotton claims | Kisan e-Mitra covers PM-Kisan only | Step-by-step claim guide with deadlines and photo evidence |
| No Marathi assistant grounded in cotton guidance | MahaVISTAAR (general crops) | RAG over CICR, state university and agro-met cotton documents |

Two framing choices for the report: present MahaVISTAAR as complementary (a cotton specialist that could plug into it) rather than a rival, and keep advice neutral by not selling inputs, unlike Plantix, AgroStar and BharatAgri.

### Additional USPs (proposed)

Nine more USPs, ranked by value for a research project; the top five are recommended. None of the apps reviewed offers them for cotton.

| Rank | USP | Why it matters | Coverage | Effort |
| --- | --- | --- | --- | --- |
| 1 | Spray safety and spray-window advisor | Says when not to spray (rain, wind, heat) and which protective gear to wear; Vidarbha saw pesticide-poisoning deaths during the 2017 Yavatmal spraying season | India | Low |
| 2 | Village outbreak map | Anonymised disease detections from nearby farms build a live map and warn neighbours; also produces data for pest forecasting | Maharashtra | Medium |
| 3 | Expert escalation when unsure | Low-confidence answers go to a KVK expert instead of guessing; expert replies grow the test set (a research angle in its own right) | Maharashtra | Medium |
| 4 | Offline disease detection | Photo model runs on the phone without internet, for fields with poor signal; compressed vs full model is a measurable result | Maharashtra | Medium |
| 5 | PMFBY claim evidence pack | Geo-tagged, time-stamped crop photos compiled into a claim pack, with a reminder of the 72-hour reporting deadline | India | Low |
| 6 | Seed and pesticide label check | Scan a label to confirm the product is registered for cotton; flags unapproved HTBt seed and unregistered chemicals | India | Medium |
| 7 | Brand-neutral shopping list | Recommends the active ingredient and quantity, not brands, so farmers can compare dealer prices | India | Low |
| 8 | Proactive weekly voice bulletin | A personalised voice note on WhatsApp each week based on growth stage, weather and local alerts | India | Low |
| 9 | Price alerts | Notifies when the mandi price crosses MSP or the farmer's target price | India | Low |

## Research contribution

Proposed (not yet confirmed): a cotton-specific, growth-stage-aware Marathi RAG assistant that can start from a crop photo, shown to give more correct and better-grounded answers than a general Marathi advisory chatbot.

**Research question:** does grounding answers in cotton documents and the field's growth stage improve the correctness and faithfulness of Marathi farm advice, compared with a general LLM and a general-crop RAG system?

**Optional second contribution:** forecasting pink bollworm and whitefly risk from weather and trap-count data, if historical pest data can be obtained.

### Knowledge base

- ICAR-CICR (Nagpur) cotton package of practices
- PDKV Akola, VNMKV Parbhani and MPKV Rahuri cotton advisories
- Weekly Maharashtra agro-met advisories
- PMFBY and MahaDBT scheme guidelines
- CIB&RC-approved pesticide labels
- No agrochemical company marketing material

### Evaluation plan

1. Build a test set of 200–300 real cotton questions in Marathi, with reference answers checked by an agronomist.
2. Compare three systems: a plain LLM, a general-crop RAG system, and KapasKavach.
3. Measure answer correctness, faithfulness to sources, citation accuracy and Marathi fluency, using expert and automatic scoring.
4. Report the photo model's accuracy (precision, recall, F1) separately on Maharashtra field images.
5. Run a small user study with 10–20 cotton farmers on usefulness and ease of voice use.

The related-work section must cover MahaVISTAAR, Farmer.CHAT, CottonAce and Plantix.

## Open decisions

Eight decisions are still open; the recommendation for each is shown, and the next round (MVP scope, tech stack, datasets) waits on them.

| # | Decision | Recommendation |
| --- | --- | --- |
| Q2 | Role of the RAG system | Voice/chat front door that calls the other modules as tools |
| Q3 | Languages | Decided: Marathi, Hindi, English |
| Q4 | Channel | Android app plus WhatsApp bot; a web app is acceptable for the prototype |
| Q5 | Pilot region | Vidarbha, rainfed kharif cotton |
| Q6 | Knowledge-base sources | Official and university sources only; confirm whether Marathi versions exist |
| Q7 | Research contribution | Cotton-specific, stage-aware Marathi RAG with photo input, as above |
| Q8 | Team, deadline, deliverables | Unknown: team size, submission date, paper target needed |
| Q9 | Access to experts and farmers | Unknown: KVK, agricultural university or farmer contacts needed |

- [ ] Decide what a farmer outside Maharashtra sees after uploading a diseased-crop photo
- [ ] Confirm or change Q2–Q7
- [ ] Share team size, submission date and paper plans (Q8)
- [ ] Identify an agronomist or KVK contact (Q9)
- [ ] Verify Marathi support in Plantix, NPSS and Kapas Kisan
