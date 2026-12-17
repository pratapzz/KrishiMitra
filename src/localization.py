"""Centralized Python localization layer (English, Hindi, Bengali) for KrishiMitra AI.

Provides structured message codes, localized parameter names, farm-context labels,
validation/OOD warnings, advisor explanations, and 22-crop factual descriptions.
Bengali uses natural, clear everyday West Bengal phrasing; Hindi uses clear everyday phrasing.
"""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGS: tuple[str, ...] = ("en", "hi", "bn")


def normalize_lang(lang: str | None) -> str:
    """Return a supported language code ('en', 'hi', or 'bn'), defaulting to 'en'."""
    if not lang:
        return "en"
    code = str(lang).strip().lower()
    return code if code in SUPPORTED_LANGS else "en"


FEATURE_LOCALIZED: dict[str, dict[str, dict[str, str]]] = {
    "en": {
        "N": {"name": "Nitrogen (N)", "unit": "Soil nutrient measurement (unit unspecified in source)"},
        "P": {"name": "Phosphorus (P)", "unit": "Soil nutrient measurement (unit unspecified in source)"},
        "K": {"name": "Potassium (K)", "unit": "Soil nutrient measurement (unit unspecified in source)"},
        "temperature": {"name": "Temperature", "unit": "°C (Celsius)"},
        "humidity": {"name": "Relative Humidity", "unit": "% (Relative Humidity)"},
        "ph": {"name": "Soil pH", "unit": "pH scale (0–14)"},
        "rainfall": {"name": "Rainfall", "unit": "mm (millimeters)"},
    },
    "hi": {
        "N": {"name": "नाइट्रोजन (N)", "unit": "मिट्टी पोषक मान (इकाई स्रोत में निर्दिष्ट नहीं)"},
        "P": {"name": "फॉस्फोरस (P)", "unit": "मिट्टी पोषक मान (इकाई स्रोत में निर्दिष्ट नहीं)"},
        "K": {"name": "पोटाश (K)", "unit": "मिट्टी पोषक मान (इकाई स्रोत में निर्दिष्ट नहीं)"},
        "temperature": {"name": "तापमान", "unit": "°C (सेल्सियस)"},
        "humidity": {"name": "सापेक्ष नमी", "unit": "% (प्रतिशत)"},
        "ph": {"name": "मिट्टी का pH", "unit": "pH पैमाना (0–14)"},
        "rainfall": {"name": "वर्षा", "unit": "mm (मिलीमीटर)"},
    },
    "bn": {
        "N": {"name": "নাইট্রোজেন (N)", "unit": "মাটির পুষ্টি মান (সূত্রে একক উল্লেখ নেই)"},
        "P": {"name": "ফসফরাস (P)", "unit": "মাটির পুষ্টি মান (সূত্রে একক উল্লেখ নেই)"},
        "K": {"name": "পটাশিয়াম (K)", "unit": "মাটির পুষ্টি মান (সূত্রে একক উল্লেখ নেই)"},
        "temperature": {"name": "তাপমাত্রা", "unit": "°C (সেলসিয়াস)"},
        "humidity": {"name": "আপেক্ষিক আর্দ্রতা", "unit": "% (শতাংশ)"},
        "ph": {"name": "মাটির pH", "unit": "pH স্কেল (০–১৪)"},
        "rainfall": {"name": "বৃষ্টিপাত", "unit": "mm (মিলিমিটার)"},
    },
}

FARM_OPTION_LABELS: dict[str, dict[str, dict[str, str]]] = {
    "en": {
        "land_unit": {"bigha": "bigha", "katha": "katha", "acre": "acre"},
        "irrigation": {
            "Unknown": "Unknown",
            "Rainfed Only": "Rainfed Only",
            "Limited / Seasonal": "Limited / Seasonal",
            "Canal / Pond Available": "Canal / Pond Available",
            "Borewell / Pump Available": "Borewell / Pump Available",
            "Drip / Sprinkler Available": "Drip / Sprinkler Available",
        },
        "soil_type": {
            "Unknown / Not Tested": "Unknown / Not Tested",
            "Alluvial": "Alluvial",
            "Clay / Heavy Loam": "Clay / Heavy Loam",
            "Sandy / Loamy Sand": "Sandy / Loamy Sand",
            "Loamy": "Loamy",
            "Red / Laterite": "Red / Laterite",
            "Black (Regur)": "Black (Regur)",
        },
        "season": {
            "Kharif (Monsoon)": "Kharif (Monsoon)",
            "Rabi (Winter)": "Rabi (Winter)",
            "Zaid (Summer)": "Zaid (Summer)",
            "Perennial / Year-round": "Perennial / Year-round",
            "Not Sure": "Not Sure",
        },
    },
    "hi": {
        "land_unit": {"bigha": "बीघा", "katha": "कट्ठा", "acre": "एकड़"},
        "irrigation": {
            "Unknown": "अज्ञात",
            "Rainfed Only": "केवल वर्षा आधारित",
            "Limited / Seasonal": "सीमित / मौसमी",
            "Canal / Pond Available": "नहर / तालाब उपलब्ध",
            "Borewell / Pump Available": "बोरवेल / पंप उपलब्ध",
            "Drip / Sprinkler Available": "ड्रिप / स्प्रिंकलर उपलब्ध",
        },
        "soil_type": {
            "Unknown / Not Tested": "अज्ञात / जांच नहीं हुई",
            "Alluvial": "जलोढ़ मिट्टी",
            "Clay / Heavy Loam": "चिकनी / भारी दोमट",
            "Sandy / Loamy Sand": "बलुई मिट्टी",
            "Loamy": "दोमट मिट्टी",
            "Red / Laterite": "लाल / लैटेराइट",
            "Black (Regur)": "काली मिट्टी (रेगुर)",
        },
        "season": {
            "Kharif (Monsoon)": "खरीफ (मानसून)",
            "Rabi (Winter)": "रबी (सर्दी)",
            "Zaid (Summer)": "जायद (गर्मी)",
            "Perennial / Year-round": "साल भर",
            "Not Sure": "निश्चित नहीं",
        },
    },
    "bn": {
        "land_unit": {"bigha": "বিঘা", "katha": "কাঠা", "acre": "একর"},
        "irrigation": {
            "Unknown": "অজানা",
            "Rainfed Only": "শুধু বৃষ্টিনির্ভর",
            "Limited / Seasonal": "সীমিত / মৌসুমি",
            "Canal / Pond Available": "খাল / পুকুর আছে",
            "Borewell / Pump Available": "টিউবওয়েল / পাম্প আছে",
            "Drip / Sprinkler Available": "ড্রিপ / স্প্রিংকলার আছে",
        },
        "soil_type": {
            "Unknown / Not Tested": "অজানা / পরীক্ষা হয়নি",
            "Alluvial": "পলি মাটি",
            "Clay / Heavy Loam": "এঁটেল / ভারী দোআঁশ",
            "Sandy / Loamy Sand": "বেলে মাটি",
            "Loamy": "দোআঁশ মাটি",
            "Red / Laterite": "লাল / কাঁকুড়ে মাটি",
            "Black (Regur)": "কালো মাটি",
        },
        "season": {
            "Kharif (Monsoon)": "খরিফ (বর্ষা)",
            "Rabi (Winter)": "রবি (শীত)",
            "Zaid (Summer)": "জায়েদ (গ্রীষ্ম)",
            "Perennial / Year-round": "সারা বছর",
            "Not Sure": "নিশ্চিত নই",
        },
    },
}

MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "MISSING_INPUT": "Missing required input: {feature} ({key}).",
        "INVALID_BOOLEAN": "{feature} ({key}) must be a number, not boolean.",
        "INVALID_NUMBER": "{feature} ({key}) must be a valid number.",
        "NON_FINITE": "{feature} ({key}) must be finite (not NaN or infinity).",
        "BELOW_BOUND": "{feature} ({key}) cannot be less than {bound} (received {value}).",
        "ABOVE_BOUND": "{feature} ({key}) cannot exceed {bound} (received {value}).",
        "OUT_OF_DISTRIBUTION": (
            "Out-of-distribution input for {feature}: entered {entered:.2f}, "
            "while training data spans [{train_min:.2f}, {train_max:.2f}]. "
            "The value was NOT clipped; prediction relies on model extrapolation."
        ),
        "SCOPE_NOTE": (
            "Model Scope Transparency: The Random Forest model ONLY evaluates 7 numerical inputs "
            "(N, P, K, temperature, humidity, pH, rainfall). It does NOT know irrigation, budget, "
            "land size, crop rotation, market prices, yield, or guaranteed profit. The suitability "
            "checks below are transparent rule-based reminders using your My Farm profile."
        ),
        "WHY_PROB": (
            "The trained {model_name} model matched your 7 soil and weather readings "
            "most closely to {crop_name} ({prob_pct:.1f}% statistical similarity in the 2,200-sample dataset)."
        ),
        "WHY_NOPROB": (
            "The trained {model_name} model selected {crop_name} based on your 7 soil and weather readings."
        ),
        "IN_IQR": "Typical for {crop_name} — {items}.",
        "OUTSIDE_CROP_RANGE_ITEM": "{feature} {entered:.1f} (usually {c_min:.1f}–{c_max:.1f})",
        "OUTSIDE_CROP_RANGE": "Check these readings — {details}.",
        "NO_FARM_PROFILE": "No My Farm (Amar Jomi) profile saved yet — irrigation, land size, budget, season, and previous crop are unknown.",
        "IRRIGATION_UNKNOWN": "Irrigation availability is marked as Unknown in My Farm.",
        "WATER_RISK": (
            "Water risk: {crop_name} is associated with higher rainfall/moisture in the dataset "
            "(median {median_rain:.0f} mm), while your farm is recorded as {irrigation}. Verify water availability before sowing."
        ),
        "IRRIGATION_OK": "Irrigation access recorded ({irrigation}), which provides flexibility if rainfall fluctuates.",
        "PREV_CROP_MISSING": "Previous crop is not recorded — crop rotation compatibility cannot be checked.",
        "ROTATION_REPEAT": (
            "Crop rotation note: Your previous crop ({prev_crop}) matches the predicted crop. "
            "Planting the same crop consecutively can increase soil nutrient depletion and pest buildup; consult KVK on rotation."
        ),
        "ROTATION_DIVERSE": "Crop rotation diversity: Moving from {prev_crop} to {crop_name} avoids immediate monocropping.",
        "SOIL_UNKNOWN": "Soil texture/type is marked as Unknown / Not Tested in My Farm.",
        "SOIL_RECORDED": "Recorded soil type ({soil_type}) — verify drainage and local suitability, as the ML model does not use soil texture.",
        "LAND_MISSING": "Land area is not recorded (0) in My Farm.",
        "LAND_RECORDED": "Farm size recorded: {land_area:g} {land_unit} (note: ML predictions are independent of land area).",
        "BUDGET_MISSING": "Available farming budget (INR) is not recorded in My Farm.",
        "BUDGET_RECORDED": "Recorded available budget: Rs. {budget:,.0f}. Check local seed, fertilizer, and labour rates before sowing.",
        "SEASON_NOT_SURE": "Current farming season is set to Not Sure.",
        "VERIFY_SEASON": "Check whether {season} suits {crop_name} in your district.",
        "VERIFY_KVK_SEED": "Verify a recommended local seed variety and exact sowing window with your nearest Krishi Vigyan Kendra (KVK).",
        "VERIFY_LAB_UNITS": "Nutrient units are unknown. Check with your soil lab before using these numbers.",
        "VERIFY_MANDI": "Check local mandi demand, storage, and transport availability before committing land or budget.",
        "BUDGET_ESTIMATE_NOTICE": (
            "Actual recorded expenses only. No local price API is connected, so KrishiMitra "
            "does not display fabricated cost estimates, expected income, or profit."
        ),
        "API_FARM_REQUIRED": "Please save your My Farm profile before managing crop journeys or expenses.",
    },
    "hi": {
        "MISSING_INPUT": "आवश्यक मान गायब है: {feature} ({key})।",
        "INVALID_BOOLEAN": "{feature} ({key}) एक संख्या होनी चाहिए।",
        "INVALID_NUMBER": "{feature} ({key}) एक मान्य संख्या होनी चाहिए।",
        "NON_FINITE": "{feature} ({key}) एक सीमित संख्या होनी चाहिए।",
        "BELOW_BOUND": "{feature} ({key}) का मान {bound} से कम नहीं हो सकता (दर्ज: {value})।",
        "ABOVE_BOUND": "{feature} ({key}) का मान {bound} से अधिक नहीं हो सकता (दर्ज: {value})।",
        "OUT_OF_DISTRIBUTION": (
            "सीमा से बाहर मान ({feature}): दर्ज किया गया मान {entered:.2f} है, "
            "जबकि प्रशिक्षण डेटा की सीमा [{train_min:.2f}, {train_max:.2f}] है। "
            "मान को बदला नहीं गया है; यह अनुमान डेटा सीमा से बाहर की स्थिति पर आधारित है।"
        ),
        "SCOPE_NOTE": (
            "मॉडल पारदर्शिता: Random Forest मॉडल केवल 7 संख्यात्मक मान (N, P, K, तापमान, नमी, pH, वर्षा) "
            "पढ़ता है। यह सिंचाई, बजट, खेत का आकार, फसल चक्र, बाजार भाव या उपज नहीं जानता। "
            "नीचे दी गई जाँच आपके 'मेरा खेत' प्रोफ़ाइल के सरल नियमों पर आधारित है।"
        ),
        "WHY_PROB": (
            "प्रशिक्षित {model_name} मॉडल ने आपकी 7 मिट्टी और मौसम संख्याओं का सबसे नजदीकी मिलान "
            "{crop_name} से किया (2,200 नमूनों के डेटासेट में {prob_pct:.1f}% सांख्यिकीय समानता)।"
        ),
        "WHY_NOPROB": (
            "प्रशिक्षित {model_name} मॉडल ने आपकी 7 मिट्टी और मौसम संख्याओं के आधार पर {crop_name} चुना।"
        ),
        "IN_IQR": "{crop_name} के लिए सामान्य मान — {items}।",
        "OUTSIDE_CROP_RANGE_ITEM": "{feature} {entered:.1f} (सामान्य {c_min:.1f}–{c_max:.1f})",
        "OUTSIDE_CROP_RANGE": "ये मान जाँचें — {details}।",
        "NO_FARM_PROFILE": "'मेरा खेत' प्रोफ़ाइल अभी सहेजा नहीं गया है — सिंचाई, ज़मीन, बजट, मौसम और पिछली फसल की जानकारी उपलब्ध नहीं है।",
        "IRRIGATION_UNKNOWN": "'मेरा खेत' में सिंचाई की सुविधा 'अज्ञात' चुनी गई है।",
        "WATER_RISK": (
            "पानी का जोखिम: डेटासेट में {crop_name} अधिक वर्षा/नमी से जुड़ी है (माध्यिका {median_rain:.0f} mm), "
            "जबकि आपके खेत में सिंचाई '{irrigation}' दर्ज है। बुवाई से पहले पानी की उपलब्धता जरूर जाँचें।"
        ),
        "IRRIGATION_OK": "सिंचाई की सुविधा दर्ज है ({irrigation}), जो वर्षा कम होने पर मददगार है।",
        "PREV_CROP_MISSING": "पिछली फसल दर्ज नहीं है — फसल चक्र की जाँच नहीं हो सकी।",
        "ROTATION_REPEAT": (
            "फसल चक्र चेतावनी: आपकी पिछली फसल ({prev_crop}) और सुझाई गई फसल समान हैं। "
            "लगातार एक ही फसल उगाने से मिट्टी के पोषक तत्व कम हो सकते हैं और कीट-रोग बढ़ सकते हैं; KVK से सलाह लें।"
        ),
        "ROTATION_DIVERSE": "फसल चक्र विविधता: {prev_crop} के बाद {crop_name} उगाने से लगातार एक ही फसल दोहराने से बचाव होता है।",
        "SOIL_UNKNOWN": "'मेरा खेत' में मिट्टी का प्रकार 'अज्ञात / जांच नहीं हुई' दर्ज है।",
        "SOIL_RECORDED": "दर्ज मिट्टी का प्रकार ({soil_type}) — जल निकासी और स्थानीय उपयुक्तता जाँचें, क्योंकि ML मॉडल मिट्टी की बनावट नहीं पढ़ता।",
        "LAND_MISSING": "'मेरा खेत' में ज़मीन का क्षेत्रफल (0) दर्ज नहीं है।",
        "LAND_RECORDED": "खेत का आकार दर्ज है: {land_area:g} {land_unit} (नोट: ML अनुमान खेत के आकार से स्वतंत्र है)।",
        "BUDGET_MISSING": "'मेरा खेत' में उपलब्ध खेती बजट (रु.) दर्ज नहीं है।",
        "BUDGET_RECORDED": "उपलब्ध बजट दर्ज है: रु. {budget:,.0f}। बुवाई से पहले स्थानीय बीज, खाद और मजदूरी की दरें जाँचें।",
        "SEASON_NOT_SURE": "वर्तमान खेती मौसम 'निश्चित नहीं' चुना गया है।",
        "VERIFY_SEASON": "जाँचें कि {season} में {crop_name} आपके ज़िले के लिए सही है।",
        "VERIFY_KVK_SEED": "अपने नजदीकी कृषि विज्ञान केंद्र (KVK) से उपयुक्त स्थानीय बीज किस्म और सही बुवाई समय की पुष्टि करें।",
        "VERIFY_LAB_UNITS": "पोषक मान की इकाई स्पष्ट नहीं है। मिट्टी जाँच केंद्र से पूछें।",
        "VERIFY_MANDI": "ज़मीन या बजट लगाने से पहले स्थानीय मंडी की मांग, भंडारण और परिवहन की सुविधा जाँचें।",
        "BUDGET_ESTIMATE_NOTICE": (
            "केवल किसान द्वारा दर्ज वास्तविक खर्च दिखाया गया है। कोई स्थानीय मूल्य API जुड़ा नहीं है, "
            "इसलिए कृषिमित्र नकली लागत, आय या मुनाफा नहीं दिखाता।"
        ),
        "API_FARM_REQUIRED": "फसल सफर या खर्च जोड़ने से पहले कृपया 'मेरा खेत' प्रोफ़ाइल सहेजें।",
    },
    "bn": {
        "MISSING_INPUT": "প্রয়োজনীয় তথ্য দেওয়া হয়নি: {feature} ({key})।",
        "INVALID_BOOLEAN": "{feature} ({key}) অবশ্যই একটি সংখ্যা হতে হবে।",
        "INVALID_NUMBER": "{feature} ({key}) অবশ্যই একটি সঠিক সংখ্যা হতে হবে।",
        "NON_FINITE": "{feature} ({key}) অবশ্যই একটি নির্দিষ্ট সংখ্যা হতে হবে।",
        "BELOW_BOUND": "{feature} ({key}) মানটি {bound}-এর কম হতে পারে না (আপনি দিয়েছেন {value})।",
        "ABOVE_BOUND": "{feature} ({key}) মানটি {bound}-এর বেশি হতে পারে না (আপনি দিয়েছেন {value})।",
        "OUT_OF_DISTRIBUTION": (
            "সীমার বাইরের মান ({feature}): আপনি {entered:.2f} দিয়েছেন, কিন্তু প্রশিক্ষণ ডেটার "
            "পর্যবেক্ষিত সীমা [{train_min:.2f}, {train_max:.2f}]। মানটি কাটা হয়নি; "
            "এই পরামর্শ ডেটা সীমার বাইরে থেকে অনুমান করা হয়েছে।"
        ),
        "SCOPE_NOTE": (
            "মডেলের স্বচ্ছতা: Random Forest মডেলটি কেবল ৭টি সংখ্যা (N, P, K, তাপমাত্রা, আর্দ্রতা, pH, বৃষ্টিপাত) "
            "বিচার করে। এটি সেচ, বাজেট, জমির মাপ, ফসল চক্র, বাজারদর বা ফলন জানে না। "
            "নিচের উপযুক্ততা যাচাইগুলো আপনার 'আমার জমি' তথ্যের ওপর ভিত্তি করে তৈরি।"
        ),
        "WHY_PROB": (
            "প্রশিক্ষিত {model_name} মডেলটি আপনার ৭টি মাটি ও আবহাওয়ার মানের সাথে সবচেয়ে কাছাকাছি মিল পেয়েছে "
            "{crop_name}-এর সাথে (২,২০০ নমুনার ডেটাসেটে {prob_pct:.1f}% পরিসংখ্যানগত মিল)।"
        ),
        "WHY_NOPROB": (
            "প্রশিক্ষিত {model_name} মডেলটি আপনার ৭টি মাটি ও আবহাওয়ার মান অনুযায়ী {crop_name} বেছে নিয়েছে।"
        ),
        "IN_IQR": "{crop_name} চাষে সাধারণত দেখা যায় — {items}।",
        "OUTSIDE_CROP_RANGE_ITEM": "{feature} {entered:.1f} (সাধারণত {c_min:.1f}–{c_max:.1f})",
        "OUTSIDE_CROP_RANGE": "এই মানগুলি যাচাই করুন — {details}।",
        "NO_FARM_PROFILE": "এখনো 'আমার জমি' প্রোফাইল সংরক্ষণ করা হয়নি — সেচ, জমির মাপ, বাজেট, মৌসুম ও আগের ফসলের তথ্য জানা নেই।",
        "IRRIGATION_UNKNOWN": "'আমার জমি'-তে সেচের সুবিধা 'অজানা' হিসেবে রাখা আছে।",
        "WATER_RISK": (
            "জলের ঝুঁকি: ডেটাসেটে {crop_name} বেশি বৃষ্টি বা জলের সাথে যুক্ত (মধ্যমা {median_rain:.0f} mm), "
            "অথচ আপনার জমিতে সেচ '{irrigation}' লেখা আছে। বপনের আগে জলের ব্যবস্থা ভালোভাবে যাচাই করুন।"
        ),
        "IRRIGATION_OK": "সেচের ব্যবস্থা উল্লেখ আছে ({irrigation}), যা বৃষ্টি কম-বেশি হলে সহায়ক হবে।",
        "PREV_CROP_MISSING": "আগের মৌসুমের ফসলের নাম লেখা নেই — ফসল চক্র যাচাই করা যায়নি।",
        "ROTATION_REPEAT": (
            "ফসল চক্র সতর্কতা: আপনার আগের ফসল ({prev_crop}) এবং সম্ভাব্য ফসল একই। "
            "পরপর একই ফসল চাষ করলে মাটির নির্দিষ্ট পুষ্টি কমে যায় এবং পোকা-রোগ বাড়তে পারে; KVK-তে পরামর্শ নিন।"
        ),
        "ROTATION_DIVERSE": "ফসল চক্রের বৈচিত্র্য: {prev_crop}-এর পরে {crop_name} চাষ করলে একই ফসল পরপর রিপিট হওয়া এড়ানো যায়।",
        "SOIL_UNKNOWN": "'আমার জমি'-তে মাটির ধরন 'অজানা / পরীক্ষা হয়নি' লেখা আছে।",
        "SOIL_RECORDED": "মাটির ধরন লেখা আছে ({soil_type}) — জল নিকাশি ও স্থানীয় উপযুক্ততা যাচাই করুন, কারণ ML মডেল মাটির গঠন দেখে না।",
        "LAND_MISSING": "'আমার জমি'-তে জমির পরিমাণ (০) দেওয়া হয়নি।",
        "LAND_RECORDED": "জমির মাপ লেখা আছে: {land_area:g} {land_unit} (নোট: ML পরামর্শ জমির মাপের ওপর নির্ভর করে না)।",
        "BUDGET_MISSING": "'আমার জমি'-তে চাষের বাজেট (টাকা) লেখা হয়নি।",
        "BUDGET_RECORDED": "আপনার বাজেট লেখা আছে: Rs. {budget:,.0f}। বপনের আগে স্থানীয় বীজ, সার ও মজুরির দাম যাচাই করুন।",
        "SEASON_NOT_SURE": "বর্তমান চাষের মৌসুম 'নিশ্চিত নই' হিসেবে রাখা আছে।",
        "VERIFY_SEASON": "আপনার জেলায় {season} মৌসুমে {crop_name} চাষ উপযুক্ত কি না জেনে নিন।",
        "VERIFY_KVK_SEED": "কাছের কৃষি বিজ্ঞান কেন্দ্র (KVK) থেকে ভালো স্থানীয় বীজের জাত ও সঠিক বপন সময় জেনে নিন।",
        "VERIFY_LAB_UNITS": "পুষ্টির একক জানা নেই। মাটি পরীক্ষা কেন্দ্রে মিলিয়ে নিন।",
        "VERIFY_MANDI": "জমি বা টাকা খাটানোর আগে স্থানীয় হাট/মান্ডির চাহিদা, সংরক্ষণ ও পরিবহন সুবিধা যাচাই করুন।",
        "BUDGET_ESTIMATE_NOTICE": (
            "শুধুমাত্র আপনার লেখা আসল খরচ দেখানো হচ্ছে। কোনো স্থানীয় বাজারদরের API যুক্ত নেই, "
            "তাই কৃষিমিত্র কোনো আনুমানিক খরচ, আয় বা লাভের হিসাব বানিয়ে দেখায় না।"
        ),
        "API_FARM_REQUIRED": "ফসল রেকর্ড বা খরচ যোগ করার আগে অনুগ্রহ করে 'আমার জমি' প্রোফাইল সংরক্ষণ করুন।",
    },
}

LEAF_CHECK_TEMPLATES: dict[str, dict[str, str]] = {
    "en": {
        "header": "Recorded observation for {crop_label}.",
        "no_crop": "your crop",
        "no_cv_notice": "No automated leaf-image disease model is connected, so KrishiMitra does not guess a disease name or chemical spray dose from photos.",
        "steps": (
            "1. Keep affected leaves separate and note whether spots or insects are spreading.\n"
            "2. Avoid spraying unverified chemicals or mixing random pesticides.\n"
            "3. Save this date and symptom note in Crop Journey and show your photo or leaf sample at your nearest Krishi Vigyan Kendra (KVK)."
        ),
    },
    "hi": {
        "header": "{crop_label} के लिए अवलोकन दर्ज किया गया।",
        "no_crop": "आपकी फसल",
        "no_cv_notice": "फोटो से स्वतः रोग पहचानने वाला मॉडल जुड़ा नहीं है, इसलिए कृषिमित्र किसी रोग का नाम या रासायनिक दवा की मात्रा का अनुमान नहीं लगाता।",
        "steps": (
            "1. प्रभावित पत्तियों को अलग रखें और देखें कि धब्बे या कीट बढ़ रहे हैं या नहीं।\n"
            "2. बिना सलाह के कोई रासायनिक छिड़काव न करें।\n"
            "3. यह तारीख और लक्षण 'मेरी फसल' में सहेजें और फोटो या पत्ती नजदीकी कृषि विज्ञान केंद्र (KVK) को दिखाएँ।"
        ),
    },
    "bn": {
        "header": "{crop_label}-এর প্রাথমিক পর্যবেক্ষণ নথিভুক্ত হয়েছে।",
        "no_crop": "আপনার ফসল",
        "no_cv_notice": "ছবি দেখে স্বয়ংক্রিয়ভাবে রোগ শনাক্ত করার মডেল যুক্ত নেই, তাই কৃষিমিত্র কোনো রোগের নাম বা রাসায়নিক স্প্রের মাত্রা অনুমান করে বলে না।",
        "steps": (
            "১. আক্রান্ত পাতা আলাদা করে রাখুন এবং দাগ বা পোকা ছড়াচ্ছে কি না লক্ষ্য করুন।\n"
            "২. নিশ্চিত না হয়ে আন্দাজে কোনো কীটনাশক বা রাসায়নিক স্প্রে করবেন না।\n"
            "৩. তারিখ ও লক্ষণ 'আমার ফসল'-এ লিখে রাখুন এবং ছবি বা আক্রান্ত পাতা কাছের কৃষি বিজ্ঞান কেন্দ্র (KVK) বা ব্লক কৃষি অফিসে দেখান।"
        ),
    },
}


def get_leaf_check_guidance(
    crop_name: str,
    symptoms: str,
    has_image: bool,
    lang: str = "bn",
) -> dict[str, Any]:
    """Return honest, localized safe next steps for leaf/pest observations."""
    safe_lang = normalize_lang(lang)
    tpl = LEAF_CHECK_TEMPLATES[safe_lang]
    clean_crop = crop_name.strip() or tpl["no_crop"]
    return {
        "lang": safe_lang,
        "automated_cv_available": False,
        "crop_label": clean_crop,
        "has_image": bool(has_image),
        "symptoms_recorded": symptoms.strip(),
        "summary": tpl["header"].format(crop_label=clean_crop),
        "safety_notice": tpl["no_cv_notice"],
        "next_steps": tpl["steps"].split("\n"),
        "recommend_kvk": True,
    }

CROP_TRANSLATIONS: dict[str, dict[str, dict[str, str]]] = {
    "apple": {
        "en": {
            "display_name": "Apple",
            "category": "Fruit (Temperate Pome Fruit)",
            "description": "A deciduous pome fruit tree in the family Rosaceae, widely cultivated globally for fresh consumption and processing.",
        },
        "hi": {
            "display_name": "सेब",
            "category": "फल (शीतोष्ण फल)",
            "description": "रोसेसी परिवार का एक पर्णपाती फलदार वृक्ष, जो ठंडे क्षेत्रों में ताज़े फल और प्रसंस्करण के लिए उगाया जाता है।",
        },
        "bn": {
            "display_name": "আপেল",
            "category": "ফল (শীতল অঞ্চলের ফল)",
            "description": "Rosaceae পরিবারের একটি পাতাঝরা ফলের গাছ, যা মূলত শীতল অঞ্চলে তাজা ফল হিসেবে চাষ করা হয়।",
        },
    },
    "banana": {
        "en": {
            "display_name": "Banana",
            "category": "Fruit (Tropical Herbaceous Fruit)",
            "description": "A large tropical herbaceous flowering plant of the genus Musa, producing elongated edible berries consumed as both dessert fruit and staple food.",
        },
        "hi": {
            "display_name": "केला",
            "category": "फल (उष्णकटिबंधीय फल)",
            "description": "मूसा वंश का एक बड़ा उष्णकटिबंधीय पौधा, जिसके फल भारत में ताज़े फल और सब्जी दोनों रूप में उपयोग होते हैं।",
        },
        "bn": {
            "display_name": "কলা",
            "category": "ফল (গ্রীষ্মমণ্ডলীয় ফল)",
            "description": "Musa প্রজাতির একটি পরিচিত গ্রীষ্মমণ্ডলীয় উদ্ভিদ, যার পাকা ও কাঁচা ফল খাদ্য হিসেবে ব্যাপকভাবে ব্যবহৃত হয়।",
        },
    },
    "blackgram": {
        "en": {
            "display_name": "Black Gram (Urad)",
            "category": "Pulse / Legume",
            "description": "An annual leguminous pulse crop native to the Indian subcontinent, valued as a protein-rich food grain (urad dal).",
        },
        "hi": {
            "display_name": "उड़द",
            "category": "दलहन / फली",
            "description": "भारतीय उपमहाद्वीप की एक प्रमुख दलहन फसल, जो प्रोटीन से भरपूर उड़द दाल के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "কলাই ডাল (উড়দ)",
            "category": "ডাল শস্য",
            "description": "ভারতীয় উপমহাদেশের একটি পরিচিত প্রোটিনসমৃদ্ধ ডাল ফসল, যা বিউলির ডাল বা উড়দ ডাল হিসেবে পরিচিত।",
        },
    },
    "chickpea": {
        "en": {
            "display_name": "Chickpea (Chana)",
            "category": "Pulse / Legume",
            "description": "An annual legume of the family Fabaceae, widely grown for its edible protein-dense seeds (garbanzo beans / Bengal gram).",
        },
        "hi": {
            "display_name": "चना",
            "category": "दलहन / फली",
            "description": "फैबेसी परिवार की एक प्रमुख दलहन फसल, जो प्रोटीन से भरपूर देसी और काबुली चने के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "ছোলা",
            "category": "ডাল শস্য",
            "description": "Fabaceae পরিবারের একটি বার্ষিক ডাল ফসল, যা প্রোটিনসমৃদ্ধ বীজের (ছোলা) জন্য চাষ করা হয়।",
        },
    },
    "coconut": {
        "en": {
            "display_name": "Coconut",
            "category": "Plantation / Palm Crop",
            "description": "A member of the palm family (Arecaceae) cultivated across tropical coastal regions for coconut water, kernel, oil, and coir fiber.",
        },
        "hi": {
            "display_name": "नारियल",
            "category": "बागवानी / ताड़ फसल",
            "description": "ताड़ परिवार का एक प्रमुख वृक्ष, जो तटीय और उष्णकटिबंधीय क्षेत्रों में नारियल पानी, गरी, तेल और रेशे के लिए उगाया जाता है।",
        },
        "bn": {
            "display_name": "নারকেল",
            "category": "বাগিচা / তাল জাতীয় ফসল",
            "description": "উপকূলীয় ও উষ্ণ অঞ্চলের একটি বহুবর্ষজীবী গাছ, যা ডাবের জল, শাঁস, তেল ও ছোবড়ার জন্য চাষ করা হয়।",
        },
    },
    "coffee": {
        "en": {
            "display_name": "Coffee",
            "category": "Beverage / Plantation Crop",
            "description": "A perennial flowering shrub of the family Rubiaceae whose roasted seeds (coffee beans) are used to brew coffee worldwide.",
        },
        "hi": {
            "display_name": "कॉफी",
            "category": "पेय / बागवानी फसल",
            "description": "रूबिएसी परिवार की एक सदाबहार झाड़ी, जिसके भुने हुए बीजों से पेय कॉफी तैयार की जाती है।",
        },
        "bn": {
            "display_name": "কফি",
            "category": "পানীয় / বাগিচা ফসল",
            "description": "Rubiaceae পরিবারের একটি বহুবর্ষজীবী ঝোপজাতীয় গাছ, যার ভাজা বীজ থেকে কফি তৈরি হয়।",
        },
    },
    "cotton": {
        "en": {
            "display_name": "Cotton",
            "category": "Fiber Crop",
            "description": "A soft, staple natural fiber shrub of the genus Gossypium grown primarily for textile lint and cottonseed oil.",
        },
        "hi": {
            "display_name": "कपास",
            "category": "रेशेदार फसल",
            "description": "गॉसिपियम वंश की एक प्रमुख रेशेदार फसल, जो मुख्य रूप से वस्त्र उद्योग के रेशे और बिनौला तेल के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "তুলা",
            "category": "তন্তু ফসল",
            "description": "Gossypium প্রজাতির একটি প্রাকৃতিক তন্তু ফসল, যা প্রধানত বস্ত্রশিল্পের সুতা ও তুলার বীজের তেলের জন্য চাষ হয়।",
        },
    },
    "grapes": {
        "en": {
            "display_name": "Grapes",
            "category": "Fruit (Viticulture Berry)",
            "description": "A perennial woody vine of the genus Vitis producing clusters of berries used for table consumption, raisins, juice, and wine.",
        },
        "hi": {
            "display_name": "अंगूर",
            "category": "फल (लता फल)",
            "description": "वाइटिस वंश की एक बहुवर्षीय लता, जिसके गुच्छेदार फल ताज़े खाने, किशमिश और रस के लिए उगाए जाते हैं।",
        },
        "bn": {
            "display_name": "আঙুর",
            "category": "ফল (লতানো ফল)",
            "description": "Vitis প্রজাতির একটি বহুবর্ষজীবী লতা, যার গুচ্ছবদ্ধ ফল তাজা খাওয়া, কিশমিশ ও রস তৈরিতে ব্যবহৃত হয়।",
        },
    },
    "jute": {
        "en": {
            "display_name": "Jute",
            "category": "Fiber Crop",
            "description": "A long, soft, shiny bast fiber plant of the genus Corchorus widely used for burlap, sacking, and biodegradable textiles.",
        },
        "hi": {
            "display_name": "जूट",
            "category": "रेशेदार फसल",
            "description": "कोर्कोरस वंश का एक लंबा, मुलायम रेशेदार पौधा, जिसका उपयोग बोरे, टाट और पर्यावरण-अनुकूल वस्त्र बनाने में होता है।",
        },
        "bn": {
            "display_name": "পাট",
            "category": "তন্তু ফসল",
            "description": "Corchorus প্রজাতির দীর্ঘ ও নরম আঁশযুক্ত ফসল, যা চট, বস্তা ও পরিবেশবান্ধব তন্তু তৈরিতে ব্যাপকভাবে ব্যবহৃত হয়।",
        },
    },
    "kidneybeans": {
        "en": {
            "display_name": "Kidney Beans (Rajma)",
            "category": "Pulse / Legume",
            "description": "A variety of the common bean (Phaseolus vulgaris) named for its kidney-like shape, consumed globally as a dried pulse.",
        },
        "hi": {
            "display_name": "राजमा",
            "category": "दलहन / फली",
            "description": "फैसियोलस वल्गेरिस की एक लोकप्रिय दलहन किस्म, जो सूखे प्रोटीनयुक्त दाने (राजमा) के रूप में खाई जाती है।",
        },
        "bn": {
            "display_name": "রাজমা",
            "category": "ডাল / শিম জাতীয় ফসল",
            "description": "Phaseolus vulgaris প্রজাতির একটি শিম জাতীয় ডাল ফসল, যা শুকনো বীজ (রাজমা) হিসেবে খাওয়া হয়।",
        },
    },
    "lentil": {
        "en": {
            "display_name": "Lentil (Masoor)",
            "category": "Pulse / Legume",
            "description": "An edible annual legume known for its lens-shaped seeds, cultivated as a major dietary source of plant protein and fiber.",
        },
        "hi": {
            "display_name": "मसूर",
            "category": "दलहन / फली",
            "description": "एक वार्षिक दलहन फसल, जो पौधों से मिलने वाले प्रोटीन और फाइबर के प्रमुख स्रोत मसूर दाल के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "মসুর ডাল",
            "category": "ডাল শস্য",
            "description": "একটি বার্ষিক ডাল ফসল, যা উদ্ভিজ্জ প্রোটিন ও আঁশের অন্যতম প্রধান উৎস মসুর ডালের জন্য চাষ করা হয়।",
        },
    },
    "maize": {
        "en": {
            "display_name": "Maize (Corn)",
            "category": "Cereal Grain",
            "description": "A tall annual cereal grain of the grass family Poaceae cultivated globally for human food, livestock feed, and industrial products.",
        },
        "hi": {
            "display_name": "मक्का",
            "category": "अनाज फसल",
            "description": "घास परिवार (Poaceae) की एक प्रमुख वार्षिक अनाज फसल, जो भोजन, पशु चारे और औद्योगिक उपयोग के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "ভুট্টা",
            "category": "দানা শস্য",
            "description": "Poaceae পরিবারের একটি লম্বা বার্ষিক দানা শস্য, যা মানুষের খাবার, পশুখাদ্য ও শিল্পজাত পণ্যের জন্য চাষ হয়।",
        },
    },
    "mango": {
        "en": {
            "display_name": "Mango",
            "category": "Fruit (Tropical Stone Fruit)",
            "description": "An evergreen tropical tree producing edible stone fruits (drupes) native to South Asia and cultivated across frost-free regions.",
        },
        "hi": {
            "display_name": "आम",
            "category": "फल (उष्णकटिबंधीय फल)",
            "description": "दक्षिण एशिया का एक सदाबहार फलदार वृक्ष, जो पाला-रहित क्षेत्रों में मीठे रसीले आम के फलों के लिए उगाया जाता है।",
        },
        "bn": {
            "display_name": "আম",
            "category": "ফল (গ্রীষ্মমণ্ডলীয় ফল)",
            "description": "দক্ষিণ এশিয়ার চিরসবুজ ফলের গাছ, যা তুষারপাতহীন অঞ্চলে সুস্বাদু আমের জন্য ব্যাপকভাবে চাষ করা হয়।",
        },
    },
    "mothbeans": {
        "en": {
            "display_name": "Moth Bean (Matki)",
            "category": "Pulse / Legume",
            "description": "An annual creeping legume native to South Asia, grown for its small edible beans and fodder.",
        },
        "hi": {
            "display_name": "मोठ",
            "category": "दलहन / फली",
            "description": "दक्षिण एशिया की एक लतानुमा दलहन फसल, जो छोटे खाद्य दानों और पशु चारे के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "মটকি ডাল",
            "category": "ডাল শস্য",
            "description": "দক্ষিণ এশিয়ার একটি লতানো ডাল ফসল, যা ছোট খাওয়ার যোগ্য বীজ ও পশুখাদ্যের জন্য চাষ করা হয়।",
        },
    },
    "mungbean": {
        "en": {
            "display_name": "Mung Bean (Moong)",
            "category": "Pulse / Legume",
            "description": "A warm-season annual legume of the family Fabaceae cultivated across Asia for split pulses, whole beans, and sprouts.",
        },
        "hi": {
            "display_name": "मूंग",
            "category": "दलहन / फली",
            "description": "फैबेसी परिवार की एक गर्म मौसम की दलहन फसल, जो मूंग दाल, साबुत मूंग और अंकुरित दानों के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "মুগ ডাল",
            "category": "ডাল শস্য",
            "description": "Fabaceae পরিবারের একটি ডাল ফসল, যা মুগ ডাল ও অঙ্কুরিত বীজের জন্য এশিয়া জুড়ে চাষ করা হয়।",
        },
    },
    "muskmelon": {
        "en": {
            "display_name": "Muskmelon",
            "category": "Fruit (Cucurbit)",
            "description": "A species of melon in the gourd family Cucurbitaceae encompassing sweet aromatic cultivars such as cantaloupe and netted melons.",
        },
        "hi": {
            "display_name": "खरबूजा",
            "category": "फल (बेल वाली फसल)",
            "description": "कद्दू परिवार (Cucurbitaceae) की एक मीठी सुगंधित बेल वाली फल फसल।",
        },
        "bn": {
            "display_name": "খরবুজ / ফুটি",
            "category": "ফল (লতানো শসা জাতীয় ফল)",
            "description": "Cucurbitaceae পরিবারের একটি সুগন্ধি ও মিষ্টি লতানো ফল ফসল।",
        },
    },
    "orange": {
        "en": {
            "display_name": "Orange",
            "category": "Fruit (Citrus)",
            "description": "A widely cultivated evergreen citrus tree bearing sweet hesperidium fruits rich in vitamin C.",
        },
        "hi": {
            "display_name": "संतरा",
            "category": "फल (नींबू वर्गीय)",
            "description": "एक सदाबहार नींबू वर्गीय फलदार वृक्ष, जो विटामिन C से भरपूर मीठे रसीले फलों के लिए जाना जाता है।",
        },
        "bn": {
            "display_name": "কমলালেবু",
            "category": "ফল (লেবু জাতীয়)",
            "description": "একটি চিরসবুজ লেবু জাতীয় ফলের গাছ, যা ভিটামিন সি-সমৃদ্ধ মিষ্টি ফলের জন্য চাষ করা হয়।",
        },
    },
    "papaya": {
        "en": {
            "display_name": "Papaya",
            "category": "Fruit (Tropical Berry)",
            "description": "A fast-growing tropical herbaceous tree-like plant cultivated for its large sweet berry fruits.",
        },
        "hi": {
            "display_name": "पपीता",
            "category": "फल (उष्णकटिबंधीय फल)",
            "description": "तेज़ी से बढ़ने वाला उष्णकटिबंधीय पौधा, जो पके मीठे फल और कच्चे पपीते दोनों के लिए उगाया जाता है।",
        },
        "bn": {
            "display_name": "পেঁপে",
            "category": "ফল (গ্রীষ্মমণ্ডলীয় ফল)",
            "description": "দ্রুত বর্ধনশীল একটি গ্রীষ্মমণ্ডলীয় গাছ, যা কাঁচা সবজি ও পাকা মিষ্টি ফল—উভয় হিসেবেই চাষ করা হয়।",
        },
    },
    "pigeonpeas": {
        "en": {
            "display_name": "Pigeon Pea (Tur / Arhar)",
            "category": "Pulse / Legume",
            "description": "A perennial woody legume commonly grown as an annual pulse crop for split peas (toor/arhar dal) across tropical and subtropical regions.",
        },
        "hi": {
            "display_name": "अरहर / तूर",
            "category": "दलहन / फली",
            "description": "उष्णकटिबंधीय और उपोष्णकटिबंधीय क्षेत्रों में अरहर (तूर) दाल के लिए उगाई जाने वाली प्रमुख दलहन फसल।",
        },
        "bn": {
            "display_name": "অড়হর ডাল",
            "category": "ডাল শস্য",
            "description": "গ্রীষ্মমণ্ডলীয় ও উপ-গ্রীষ্মমণ্ডলীয় অঞ্চলে অড়হর ডালের জন্য চাষ করা একটি প্রধান ডাল জাতীয় ফসল।",
        },
    },
    "pomegranate": {
        "en": {
            "display_name": "Pomegranate",
            "category": "Fruit (Shrub Berry)",
            "description": "A fruit-bearing deciduous shrub or small tree in the family Lythraceae known for leathery fruits packed with edible arils.",
        },
        "hi": {
            "display_name": "अनार",
            "category": "फल (झाड़ीदार फल)",
            "description": "लिथ्रेसी परिवार का एक छोटा फलदार वृक्ष/झाड़ी, जो रसदार लाल दानों वाले अनार के लिए उगाया जाता है।",
        },
        "bn": {
            "display_name": "ডালিম / বেদানা",
            "category": "ফল (ঝোপজাতীয় ফল)",
            "description": "Lythraceae পরিবারের একটি ছোট ফলের গাছ, যা রসালো লাল বীজসমৃদ্ধ ডালিমের জন্য চাষ করা হয়।",
        },
    },
    "rice": {
        "en": {
            "display_name": "Rice",
            "category": "Cereal Grain",
            "description": "A primary cereal grain and staple food crop for a large share of the global population, belonging to the grass family Poaceae.",
        },
        "hi": {
            "display_name": "धान / चावल",
            "category": "अनाज फसल",
            "description": "घास परिवार (Poaceae) की एक प्रमुख खाद्यान्न फसल, जो भारत और विश्व की बड़ी आबादी का मुख्य भोजन है।",
        },
        "bn": {
            "display_name": "ধান / চাল",
            "category": "দানা শস্য",
            "description": "Poaceae পরিবারের একটি প্রধান দানা শস্য, যা বাংলা ও ভারতের বিপুল মানুষের প্রধান খাদ্য ফসল।",
        },
    },
    "watermelon": {
        "en": {
            "display_name": "Watermelon",
            "category": "Fruit (Cucurbit)",
            "description": "A flowering vine of the family Cucurbitaceae grown for its large, high-water-content pepo fruits.",
        },
        "hi": {
            "display_name": "तरबूज",
            "category": "फल (बेल वाली फसल)",
            "description": "कद्दू परिवार (Cucurbitaceae) की एक बेल वाली फसल, जो बड़े और अधिक रस वाले तरबूज के फलों के लिए उगाई जाती है।",
        },
        "bn": {
            "display_name": "তরমুজ",
            "category": "ফল (লতানো ফল)",
            "description": "Cucurbitaceae পরিবারের একটি লতানো ফসল, যা বড় ও প্রচুর জলসমৃদ্ধ মিষ্টি ফলের জন্য চাষ করা হয়।",
        },
    },
}


def get_message(code: str, lang: str = "en", **kwargs: Any) -> str:
    """Format a localized backend message template by structured code."""
    safe_lang = normalize_lang(lang)
    template = MESSAGES.get(safe_lang, MESSAGES["en"]).get(
        code, MESSAGES["en"].get(code, code)
    )
    return template.format(**kwargs) if kwargs else template


def get_feature_label(feat: str, lang: str = "en") -> str:
    """Return localized display label for one of the 7 ML features."""
    safe_lang = normalize_lang(lang)
    return FEATURE_LOCALIZED.get(safe_lang, FEATURE_LOCALIZED["en"]).get(
        feat, {"name": feat}
    )["name"]


def get_feature_unit(feat: str, lang: str = "en") -> str:
    """Return localized unit note for one of the 7 ML features."""
    safe_lang = normalize_lang(lang)
    return FEATURE_LOCALIZED.get(safe_lang, FEATURE_LOCALIZED["en"]).get(
        feat, {"unit": ""}
    )["unit"]


def get_farm_option_label(group: str, value: str, lang: str = "en") -> str:
    """Return localized display label for a farm profile enum value."""
    safe_lang = normalize_lang(lang)
    return (
        FARM_OPTION_LABELS.get(safe_lang, FARM_OPTION_LABELS["en"])
        .get(group, {})
        .get(value, value)
    )


def get_localized_crop_fields(label: str, lang: str = "en") -> dict[str, str] | None:
    """Return localized display_name, category, and description for a crop label."""
    safe_lang = normalize_lang(lang)
    entry = CROP_TRANSLATIONS.get(label.strip().lower())
    if not entry:
        return None
    return entry.get(safe_lang, entry["en"])
