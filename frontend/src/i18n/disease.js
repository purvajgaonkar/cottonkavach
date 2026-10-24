// UI text for CottonNet disease results. Merged into MESSAGES.
//
// Keys follow backend/services/disease_detection.py: bacterial_blight,
// curl_virus, fusarium_wilt, verticillium_wilt, healthy, and "retake".
// "What to do" never names a chemical or dose — treatment advice is the
// KVK's job (module 4 is not built).

export const DISEASE_MESSAGES = {
  en: {
    "disease.bacterial_blight": "Bacterial blight",
    "disease.curl_virus": "Leaf curl virus",
    "disease.fusarium_wilt": "Fusarium wilt",
    "disease.verticillium_wilt": "Verticillium wilt",
    "disease.healthy": "Healthy leaf",
    "disease.retake": "Please retake the photo",

    "disease.about.bacterial_blight": "Angular, water-soaked spots on the leaf that turn brown, often along the veins.",
    "disease.about.curl_virus": "Leaves curl upwards or downwards, veins thicken and plants stay small. Spread by whitefly.",
    "disease.about.fusarium_wilt": "Leaves turn yellow and droop from the bottom up; the stem inside turns brown. Comes from the soil.",
    "disease.about.verticillium_wilt": "Yellow patches between the veins that turn brown; leaves dry and fall. Comes from the soil.",
    "disease.about.healthy": "No signs of disease were found on this leaf.",

    "result.next.bacterial_blight": "Remove and destroy badly spotted leaves. Don't work in the field or water from above while leaves are wet. Show the plant to your KVK before spraying anything.",
    "result.next.curl_virus": "Leaf curl spreads through whitefly — check whitefly counts on the Pest watch page and pull out badly curled plants early. Ask your KVK before any spray.",
    "result.next.fusarium_wilt": "Wilt comes from the soil. Mark the wilted plants, don't carry soil or water from them to healthy plants, and plan crop rotation. Ask your KVK — sprays on the leaves do not cure wilt.",
    "result.next.verticillium_wilt": "Wilt comes from the soil. Mark the wilted plants, keep the field well drained, and plan crop rotation. Ask your KVK — sprays on the leaves do not cure wilt.",
    "result.next.healthy": "Keep checking your crop every week, and record pest counts on the Pest watch page.",
    "result.next.retake": "Take ONE cotton leaf close-up, in daylight, in focus, filling most of the photo. Or send this photo to a KVK expert below.",

    "retake.too_dark": "The photo is too dark.",
    "retake.too_bright": "The photo is too bright or blank.",
    "retake.no_structure": "The photo has no clear detail.",
    "retake.noise": "The photo looks like noise, not a leaf.",
    "retake.no_leaf": "No leaf could be found in the photo.",
    "retake.low_confidence": "The model is not sure what this is.",
    "retake.unfamiliar": "The photo is unlike the photos the model learned from.",

    "result.confidenceLabel": "How sure the model is",
    "result.others": "Other possibilities",
    "result.byModel": "Checked by CottonNet, CottonKavach's own cotton model",
    "result.accuracyNote": "CottonNet was right 95 % of the time on test photos, but it can be wrong on photos taken elsewhere. Confirm with a KVK expert before acting.",
    "result.whitefly": "Check whitefly on Pest watch",

    "expert.label.bacterial_blight": "Bacterial blight",
    "expert.label.curl_virus": "Leaf curl virus",
    "expert.label.fusarium_wilt": "Fusarium wilt",
    "expert.label.verticillium_wilt": "Verticillium wilt",
    "expert.label.other_disease": "Another disease",
  },
  mr: {
    "disease.bacterial_blight": "जिवाणूजन्य करपा",
    "disease.curl_virus": "पाने गुंडाळणारा विषाणू (लीफ कर्ल)",
    "disease.fusarium_wilt": "फ्युजेरियम मर",
    "disease.verticillium_wilt": "व्हर्टिसिलियम मर",
    "disease.healthy": "निरोगी पान",
    "disease.retake": "कृपया पुन्हा फोटो घ्या",

    "disease.about.bacterial_blight": "पानावर कोनात्मक, पाणथळ ठिपके जे तपकिरी होतात, अनेकदा शिरांच्या कडेने.",
    "disease.about.curl_virus": "पाने वर किंवा खाली गुंडाळतात, शिरा जाड होतात आणि झाडे खुजी राहतात. पांढऱ्या माशीमुळे पसरतो.",
    "disease.about.fusarium_wilt": "खालून वर पाने पिवळी पडून कोमेजतात; खोडाचा आतील भाग तपकिरी होतो. जमिनीतून येतो.",
    "disease.about.verticillium_wilt": "शिरांच्या मधे पिवळे चट्टे जे तपकिरी होतात; पाने वाळून गळतात. जमिनीतून येतो.",
    "disease.about.healthy": "या पानावर रोगाची लक्षणे आढळली नाहीत.",

    "result.next.bacterial_blight": "जास्त ठिपके असलेली पाने काढून नष्ट करा. पाने ओली असताना शेतात काम करू नका किंवा वरून पाणी देऊ नका. कोणतीही फवारणी करण्यापूर्वी झाड KVK ला दाखवा.",
    "result.next.curl_virus": "लीफ कर्ल पांढऱ्या माशीमुळे पसरतो — कीड पूर्वसूचना पानावर पांढऱ्या माशीची संख्या तपासा आणि जास्त गुंडाळलेली झाडे लवकर उपटून टाका. फवारणीपूर्वी KVK ला विचारा.",
    "result.next.fusarium_wilt": "मर रोग जमिनीतून येतो. मर झालेली झाडे खूण करा, त्यांच्याकडील माती किंवा पाणी निरोगी झाडांकडे नेऊ नका, आणि पीक फेरपालट ठरवा. KVK ला विचारा — पानांवरील फवारणीने मर बरा होत नाही.",
    "result.next.verticillium_wilt": "मर रोग जमिनीतून येतो. मर झालेली झाडे खूण करा, शेतात पाण्याचा निचरा चांगला ठेवा, आणि पीक फेरपालट ठरवा. KVK ला विचारा — पानांवरील फवारणीने मर बरा होत नाही.",
    "result.next.healthy": "दर आठवड्याला पीक तपासत रहा आणि कीड पूर्वसूचना पानावर कीड नोंदी करा.",
    "result.next.retake": "दिवसाच्या उजेडात, एकाच कापसाच्या पानाचा जवळून, स्पष्ट फोटो घ्या — पान फोटोचा बहुतेक भाग व्यापेल असा. किंवा खाली हा फोटो KVK तज्ज्ञाला पाठवा.",

    "retake.too_dark": "फोटो खूप अंधारा आहे.",
    "retake.too_bright": "फोटो खूप उजळ किंवा रिकामा आहे.",
    "retake.no_structure": "फोटोत स्पष्ट तपशील नाही.",
    "retake.noise": "फोटो पानासारखा नाही, गोंधळलेला दिसतो.",
    "retake.no_leaf": "फोटोत पान सापडले नाही.",
    "retake.low_confidence": "हे काय आहे याबद्दल मॉडेलला खात्री नाही.",
    "retake.unfamiliar": "हा फोटो मॉडेलने शिकलेल्या फोटोंपेक्षा वेगळा आहे.",

    "result.confidenceLabel": "मॉडेलची खात्री",
    "result.others": "इतर शक्यता",
    "result.byModel": "CottonKavach चे स्वतःचे कापूस मॉडेल CottonNet ने तपासले",
    "result.accuracyNote": "चाचणी फोटोंवर CottonNet 95 % वेळा बरोबर होते, पण इतर ठिकाणी घेतलेल्या फोटोंवर चुकू शकते. काही करण्यापूर्वी KVK तज्ज्ञाकडून खात्री करा.",
    "result.whitefly": "कीड पूर्वसूचनेत पांढरी माशी तपासा",

    "expert.label.bacterial_blight": "जिवाणूजन्य करपा",
    "expert.label.curl_virus": "पाने गुंडाळणारा विषाणू",
    "expert.label.fusarium_wilt": "फ्युजेरियम मर",
    "expert.label.verticillium_wilt": "व्हर्टिसिलियम मर",
    "expert.label.other_disease": "दुसरा रोग",
  },
  hi: {
    "disease.bacterial_blight": "जीवाणु झुलसा (बैक्टीरियल ब्लाइट)",
    "disease.curl_virus": "पत्ती मरोड़ विषाणु (लीफ कर्ल)",
    "disease.fusarium_wilt": "फ्यूजेरियम उकठा",
    "disease.verticillium_wilt": "वर्टिसिलियम उकठा",
    "disease.healthy": "स्वस्थ पत्ती",
    "disease.retake": "कृपया दोबारा फ़ोटो लें",

    "disease.about.bacterial_blight": "पत्ती पर कोणदार, पानी जैसे धब्बे जो भूरे हो जाते हैं, अक्सर नसों के साथ-साथ।",
    "disease.about.curl_virus": "पत्तियाँ ऊपर या नीचे मुड़ती हैं, नसें मोटी होती हैं और पौधे छोटे रह जाते हैं। सफ़ेद मक्खी से फैलता है।",
    "disease.about.fusarium_wilt": "नीचे से ऊपर पत्तियाँ पीली होकर मुरझाती हैं; तने का भीतरी भाग भूरा हो जाता है। मिट्टी से आता है।",
    "disease.about.verticillium_wilt": "नसों के बीच पीले धब्बे जो भूरे हो जाते हैं; पत्तियाँ सूखकर गिरती हैं। मिट्टी से आता है।",
    "disease.about.healthy": "इस पत्ती पर रोग के लक्षण नहीं मिले।",

    "result.next.bacterial_blight": "ज़्यादा धब्बों वाली पत्तियाँ तोड़कर नष्ट करें। पत्तियाँ गीली हों तो खेत में काम न करें और ऊपर से पानी न दें। कोई भी छिड़काव करने से पहले पौधा KVK को दिखाएँ।",
    "result.next.curl_virus": "लीफ कर्ल सफ़ेद मक्खी से फैलता है — कीट निगरानी पेज पर सफ़ेद मक्खी की गिनती देखें और ज़्यादा मुड़े पौधे जल्दी उखाड़ दें। छिड़काव से पहले KVK से पूछें।",
    "result.next.fusarium_wilt": "उकठा मिट्टी से आता है। मुरझाए पौधों पर निशान लगाएँ, उनकी मिट्टी या पानी स्वस्थ पौधों तक न ले जाएँ, और फ़सल चक्र की योजना बनाएँ। KVK से पूछें — पत्तियों पर छिड़काव से उकठा ठीक नहीं होता।",
    "result.next.verticillium_wilt": "उकठा मिट्टी से आता है। मुरझाए पौधों पर निशान लगाएँ, खेत में पानी की निकासी अच्छी रखें, और फ़सल चक्र की योजना बनाएँ। KVK से पूछें — पत्तियों पर छिड़काव से उकठा ठीक नहीं होता।",
    "result.next.healthy": "हर हफ़्ते फ़सल जाँचते रहें, और कीट निगरानी पेज पर कीट गिनती दर्ज करें।",
    "result.next.retake": "दिन की रोशनी में, एक ही कपास की पत्ती का पास से, साफ़ फ़ोटो लें — पत्ती फ़ोटो का ज़्यादातर हिस्सा भरे। या नीचे यह फ़ोटो KVK विशेषज्ञ को भेजें।",

    "retake.too_dark": "फ़ोटो बहुत अँधेरी है।",
    "retake.too_bright": "फ़ोटो बहुत चमकीली या खाली है।",
    "retake.no_structure": "फ़ोटो में साफ़ बारीकी नहीं है।",
    "retake.noise": "फ़ोटो पत्ती जैसी नहीं, धुंधली गड़बड़ दिखती है।",
    "retake.no_leaf": "फ़ोटो में पत्ती नहीं मिली।",
    "retake.low_confidence": "मॉडल को पक्का नहीं पता कि यह क्या है।",
    "retake.unfamiliar": "यह फ़ोटो उन फ़ोटो से अलग है जिनसे मॉडल ने सीखा।",

    "result.confidenceLabel": "मॉडल कितना पक्का है",
    "result.others": "दूसरी संभावनाएँ",
    "result.byModel": "CottonKavach के अपने कपास मॉडल CottonNet से जाँचा गया",
    "result.accuracyNote": "जाँच फ़ोटो पर CottonNet 95 % बार सही रहा, पर दूसरी जगहों की फ़ोटो पर ग़लत हो सकता है। कुछ करने से पहले KVK विशेषज्ञ से पुष्टि करें।",
    "result.whitefly": "कीट निगरानी में सफ़ेद मक्खी देखें",

    "expert.label.bacterial_blight": "जीवाणु झुलसा",
    "expert.label.curl_virus": "पत्ती मरोड़ विषाणु",
    "expert.label.fusarium_wilt": "फ्यूजेरियम उकठा",
    "expert.label.verticillium_wilt": "वर्टिसिलियम उकठा",
    "expert.label.other_disease": "कोई दूसरा रोग",
  },
};

export const DISEASE_KEYS = ["bacterial_blight", "curl_virus", "fusarium_wilt", "verticillium_wilt", "healthy", "retake"];

/** A scan's result in words: CottonNet diseases, or the earlier healthy / unhealthy / uncertain. */
export function scanLabel(t, prediction) {
  return DISEASE_KEYS.includes(prediction) ? t(`disease.${prediction}`) : t(`health.${prediction}`);
}
