"""Ask KrishiMitra - Clearly labeled offline FAQ & guided farming assistant (en / bn / hi).

No external AI API is required or simulated. High-risk questions (such as pesticide
dosage, chemical treatment, disease diagnosis, yield, or market price forecasts)
explicitly state uncertainty and refer the farmer to a local Krishi Vigyan Kendra (KVK).
"""

from __future__ import annotations

import re
from typing import Any

HIGH_RISK_KEYWORDS: tuple[str, ...] = (
    "pesticide",
    "insecticide",
    "fungicide",
    "herbicide",
    "chemical",
    "spray",
    "dose",
    "dosage",
    "ml",
    "disease",
    "blight",
    "pest",
    "insect",
    "yellow leaf",
    "rot",
    "wilt",
    "medicine",
    "cure",
    "price",
    "profit",
    "income",
    "yield",
    "কীটনাশক",
    "ওষুধ",
    "মাত্রা",
    "স্প্রে",
    "রোগ",
    "পোকা",
    "দাম",
    "লাভ",
    "ফলন",
    "कीटनाशक",
    "दवा",
    "मात्रा",
    "स्प्रे",
    "रोग",
    "कीड़ा",
    "भाव",
    "मुनाफा",
    "उपज",
)

FAQ_TOPICS: list[dict[str, Any]] = [
    {
        "id": "soil_test",
        "keywords": ("soil", "npk", "ph", "test", "card", "মাটি", "পিএইচ", "পরীক্ষা", "मिट्टी", "जांच"),
        "title": {
            "en": "How should I test my soil before sowing?",
            "bn": "চাষের আগে মাটি পরীক্ষা কীভাবে করব?",
            "hi": "बुवाई से पहले मिट्टी की जांच कैसे करें?",
        },
        "answer": {
            "en": (
                "Collect small soil samples from 4–5 spots of your field (about 15 cm deep), mix them cleanly "
                "in a bucket, and take ~500 g to your nearest Krishi Vigyan Kendra (KVK) or government soil "
                "testing lab for a Soil Health Card. Knowing local pH and NPK helps avoid wasting fertilizer."
            ),
            "bn": (
                "জমির ৪–৫টি জায়গা থেকে প্রায় ১৫ সেমি গভীর থেকে অল্প মাটি নিয়ে একসাথে মিশিয়ে প্রায় ৫০০ গ্রাম "
                "মাটি কাছের কৃষি বিজ্ঞান কেন্দ্র (KVK) বা সরকারি মাটি পরীক্ষাগারে নিয়ে যান। "
                "স্থানীয় pH ও পুষ্টিগুণ জানলে অপ্রয়োজনীয় সারের খরচ কমে।"
            ),
            "hi": (
                "खेत के 4–5 स्थानों से लगभग 15 सेमी गहराई से थोड़ी मिट्टी लेकर साफ बर्तन में मिलाएँ और लगभग "
                "500 ग्राम मिट्टी नजदीकी कृषि विज्ञान केंद्र (KVK) या सरकारी मिट्टी जांच प्रयोगशाला में दें। "
                "सही pH और पोषक तत्व जानने से अनावश्यक खाद का खर्च बचता है।"
            ),
        },
    },
    {
        "id": "advisor_scope",
        "keywords": ("model", "advisor", "predict", "accuracy", "ai", "পরামর্শ", "মডেল", "সঠিক", "सलाह", "मॉडल"),
        "title": {
            "en": "How does Crop Advisor choose suggestions and what are its limits?",
            "bn": "ফসল পরামর্শ কীভাবে কাজ করে এবং এর সীমাবদ্ধতা কী?",
            "hi": "फसल सलाह कैसे काम करती है और इसकी सीमाएँ क्या हैं?",
        },
        "answer": {
            "en": (
                "Crop Advisor uses a Random Forest model trained on 2,200 public benchmark rows across 22 crops "
                "using 7 numbers (N, P, K, temperature, humidity, pH, rainfall). It then checks your My Farm "
                "water, rotation, budget, and season notes separately. It does NOT know local market prices, "
                "exact seed varieties, or live weather, so always double-check with your local KVK."
            ),
            "bn": (
                "ফসল পরামর্শে ২২টি ফসলের ২,২০০টি পাবলিক নমুনার ওপর শেখা Random Forest মডেল ৭টি সংখ্যা "
                "(N, P, K, তাপমাত্রা, আর্দ্রতা, pH, বৃষ্টিপাত) দেখে সম্ভাব্য মিল খুঁজে বের করে। এরপর আপনার "
                "আমার জমি প্রোফাইলের সেচ, পূর্ববর্তী ফসল ও বাজেটের সাথে মিলিয়ে সতর্কতা দেখায়। এটি বাজারদর বা "
                "ফলনের নিশ্চয়তা দেয় না—চূড়ান্ত সিদ্ধান্তের আগে KVK-তে যাচাই করুন।"
            ),
            "hi": (
                "फसल सलाह में 22 फसलों के 2,200 सार्वजनिक नमूनों पर प्रशिक्षित Random Forest मॉडल 7 मानों "
                "(N, P, K, तापमान, नमी, pH, वर्षा) के आधार पर मिलान दिखाता है। इसके बाद यह आपके 'मेरा खेत' "
                "प्रोफाइल से सिंचाई, पिछली फसल और बजट की अलग जाँच करता है। यह बाजार भाव या उपज की गारंटी नहीं देता।"
            ),
        },
    },
    {
        "id": "water_irrigation",
        "keywords": ("water", "irrigation", "rain", "rice", "dry", "জল", "সেচ", "বৃষ্টি", "ধান", "सिंचाई", "पानी", "बारिश"),
        "title": {
            "en": "Why does irrigation availability matter alongside soil results?",
            "bn": "মাটির তথ্যের সাথে সেচের সুবিধা জানা কেন জরুরি?",
            "hi": "मिट्टी के साथ सिंचाई की उपलब्धता क्यों जरूरी है?",
        },
        "answer": {
            "en": (
                "Even if soil nutrients match a water-loving crop (like rice or jute), growing it without "
                "reliable monsoon rain or irrigation can cause severe crop stress. Record your real water "
                "source in My Farm so Crop Advisor can warn you about water mismatches."
            ),
            "bn": (
                "মাটির পুষ্টিগুণ মিললেও পর্যাপ্ত বৃষ্টি বা সেচের ব্যবস্থা না থাকলে বেশি জল লাগে এমন ফসল (যেমন ধান বা পাট) "
                "ক্ষতিগ্রস্ত হতে পারে। তাই 'আমার জমি' অংশে আপনার আসল সেচের তথ্য সংরক্ষণ করুন।"
            ),
            "hi": (
                "मिट्टी के पोषक तत्व मिलने पर भी यदि सिंचाई या बारिश पर्याप्त न हो, तो अधिक पानी वाली फसलें "
                "(जैसे धान या जूट) तनाव में आ सकती हैं। इसलिए 'मेरा खेत' में सिंचाई की सही स्थिति दर्ज करें।"
            ),
        },
    },
    {
        "id": "crop_rotation",
        "keywords": ("rotation", "previous", "pulse", "legume", "ফসল চক্র", "আগের ফসল", "ডাল", "फसल चक्र", "पिछली फसल", "दाल"),
        "title": {
            "en": "Why should I record my previous crop?",
            "bn": "আগের মৌসুমের ফসলের নাম কেন লিখব?",
            "hi": "पिछली फसल का नाम दर्ज करना क्यों जरूरी है?",
        },
        "answer": {
            "en": (
                "Growing the exact same crop repeatedly on one plot can deplete specific nutrients and allow "
                "crop-specific pests or weeds to build up. Recording your previous crop lets KrishiMitra flag "
                "when a suggestion repeats your previous crop so you can ask local experts about rotation."
            ),
            "bn": (
                "একই জমিতে বারবার একই ফসল চাষ করলে নির্দিষ্ট পুষ্টি কমে যায় এবং পোকা-রোগের ঝুঁকি বাড়ে। "
                "আগের ফসলের নাম লিখলে কৃষিমিত্র আপনাকে পুনরাবৃত্তি সম্পর্কে সতর্ক করতে পারে।"
            ),
            "hi": (
                "एक ही खेत में लगातार एक जैसी फसल उगाने से खास पोषक तत्व कम हो सकते हैं और कीट-रोग बढ़ सकते हैं। "
                "पिछली फसल दर्ज करने से कृषिमित्र आपको फसल चक्र के बारे में याद दिला सकता है।"
            ),
        },
    },
    {
        "id": "journey_budget",
        "keywords": ("journey", "expense", "budget", "cost", "money", "খরচ", "বাজেট", "হিসাব", "बजट", "खर्च", "हिसाब"),
        "title": {
            "en": "How do Crop Journey and My Farming Budget help me?",
            "bn": "আমার ফসল ও চাষের বাজেট কীভাবে সাহায্য করে?",
            "hi": "मेरी फसल और खेती बजट से क्या मदद मिलती है?",
        },
        "answer": {
            "en": (
                "Crop Journey lets you save sowing dates, watering, fertilizer logs, and field problems in your "
                "own language on a clean timeline. My Farming Budget totals your actual entered expenses across "
                "seeds, fertilizers, irrigation, labour, and pesticides so you always know how much budget remains."
            ),
            "bn": (
                "'আমার ফসল' অংশে আপনি নিজের ভাষায় বপন, সেচ, সার ও সমস্যার তারিখ অনুযায়ী হিসাব রাখতে পারবেন। "
                "'চাষের বাজেট' আপনার বীজ, সার, সেচ ও মজুরির আসল খরচ যোগ করে বাকি বাজেট দেখায়।"
            ),
            "hi": (
                "'मेरी फसल' में आप अपनी भाषा में बुवाई, सिंचाई, खाद और समस्या की तारीखवार जानकारी सहेज सकते हैं। "
                "'खेती बजट' आपके बीज, खाद, सिंचाई और मजदूरी के वास्तविक खर्च जोड़कर शेष बजट दिखाता है।"
            ),
        },
    },
]


def get_quick_questions(lang: str = "en") -> list[dict[str, str]]:
    """Return localized quick-question prompts for the offline FAQ UI."""
    safe_lang = lang if lang in ("en", "bn", "hi") else "en"
    items = [
        {"id": topic["id"], "question": topic["title"][safe_lang]}
        for topic in FAQ_TOPICS
    ]
    safety_prompts = {
        "en": "My crop leaves look diseased — what pesticide dose should I spray?",
        "bn": "আমার ফসলের পাতায় রোগ দেখা যাচ্ছে — কোন কীটনাশক কতটা দেব?",
        "hi": "मेरी फसल के पत्तों में रोग दिख रहा है — कौन सी दवा कितनी डालूँ?",
    }
    items.append({"id": "safety_check", "question": safety_prompts[safe_lang]})
    return items


def answer_farmer_question(question: str, lang: str = "en") -> dict[str, Any]:
    """Answer a farmer question using grounded offline FAQs and strict safety guardrails."""
    safe_lang = lang if lang in ("en", "bn", "hi") else "en"
    q_clean = question.strip()
    q_lower = q_clean.lower()

    if not q_clean:
        prompts = {
            "en": "Please type a question or tap one of the quick questions above.",
            "bn": "অনুগ্রহ করে আপনার প্রশ্ন লিখুন অথবা ওপরের যেকোনো একটি প্রশ্নে চাপুন।",
            "hi": "कृपया अपना प्रश्न लिखें या ऊपर दिए गए किसी एक प्रश्न पर टैप करें।",
        }
        return {
            "mode": "Offline FAQ Guide (No External AI API)",
            "is_high_risk": False,
            "matched_topic": "empty",
            "answer": prompts[safe_lang],
            "recommend_kvk": False,
        }

    # Check high-risk / chemical / dosage / disease / market forecast queries FIRST
    if any((kw in q_lower if kw != "rot" else re.search(r"\brot(?:ting)?\b", q_lower)) for kw in HIGH_RISK_KEYWORDS):
        caution_answers = {
            "en": (
                "I cannot safely recommend pesticide names, chemical dosages, disease cures, or predict "
                "crop yield and market prices. Chemical doses depend on the exact pest/disease, crop stage, "
                "and local regulations — guessing can damage your crop or health.\n\n"
                "**What you can do safely right now:**\n"
                "1. Record the symptoms and date in **Crop Journey (Amar Fasal)**.\n"
                "2. Show a clear photo or affected leaf sample to your nearest **Krishi Vigyan Kendra (KVK)** "
                "or licensed agricultural officer before spraying anything."
            ),
            "bn": (
                "আমি নিরাপদভাবে কোনো কীটনাশকের নাম, রাসায়নিকের মাত্রা, রোগের ওষুধ বা ফসলের দাম ও ফলনের "
                "নিশ্চয়তা দিতে পারি না। ভুল মাত্রায় স্প্রে করলে ফসল ও স্বাস্থ্যের ক্ষতি হতে পারে।\n\n"
                "**এখন নিরাপদে যা করতে পারেন:**\n"
                "১. **আমার ফসল (Crop Journey)** অংশে লক্ষণ ও তারিখ লিখে রাখুন।\n"
                "২. কোনো ওষুধ স্প্রে করার আগে আক্রান্ত পাতার ছবি বা নমুনা নিয়ে কাছের **কৃষি বিজ্ঞান কেন্দ্র (KVK)** "
                "বা স্থানীয় কৃষি অফিসারের পরামর্শ নিন।"
            ),
            "hi": (
                "मैं सुरक्षित रूप से किसी कीटनाशक का नाम, दवा की मात्रा, रोग का इलाज या उपज व बाजार भाव "
                "की भविष्यवाणी नहीं बता सकता। गलत मात्रा में छिड़काव फसल और स्वास्थ्य को नुकसान पहुँचा सकता है।\n\n"
                "**अभी सुरक्षित कदम उठाएँ:**\n"
                "1. **मेरी फसल (Crop Journey)** में समस्या और तारीख नोट करें।\n"
                "2. कोई भी दवा छिड़कने से पहले प्रभावित पत्ते या फोटो को नजदीकी **कृषि विज्ञान केंद्र (KVK)** "
                "या कृषि अधिकारी को जरूर दिखाएँ।"
            ),
        }
        return {
            "mode": "Offline FAQ Guide (No External AI API)",
            "is_high_risk": True,
            "matched_topic": "high_risk_safety",
            "answer": caution_answers[safe_lang],
            "recommend_kvk": True,
        }

    # Score FAQ topics by keyword hits
    best_topic = None
    best_hits = 0
    for topic in FAQ_TOPICS:
        hits = sum(1 for kw in topic["keywords"] if (kw in q_lower if not kw.isascii() else re.search(r"\b" + kw + r"s?\b", q_lower)))
        if hits > best_hits:
            best_hits = hits
            best_topic = topic

    if best_topic is not None and best_hits > 0:
        return {
            "mode": "Offline FAQ Guide (No External AI API)",
            "is_high_risk": False,
            "matched_topic": best_topic["id"],
            "answer": best_topic["answer"][safe_lang],
            "recommend_kvk": False,
        }

    fallback = {
        "en": (
            "I am not sure "
            "about this specific question. Try asking about soil testing, Crop Advisor limits, irrigation, "
            "crop rotation, Crop Journey, or budget tracking — or contact your local **Krishi Vigyan Kendra (KVK)** "
            "for region-specific advice."
        ),
        "bn": (
            "আপনার এই নির্দিষ্ট প্রশ্নটির "
            "উত্তর আমার কাছে নিশ্চিতভাবে নেই। আপনি মাটি পরীক্ষা, ফসল পরামর্শ, সেচ, ফসল চক্র, আমার ফসল বা বাজেট "
            "নিয়ে জিজ্ঞাসা করতে পারেন — অথবা স্থানীয় **কৃষি বিজ্ঞান কেন্দ্র (KVK)**-এর পরামর্শ নিন।"
        ),
        "hi": (
            "मैं इस विशेष प्रश्न का "
            "सटीक उत्तर देने के प्रति अनिश्चित हूँ। आप मिट्टी जांच, फसल सलाह, सिंचाई, फसल चक्र, मेरी फसल या "
            "बजट के बारे में पूछ सकते हैं — या स्थानीय **कृषि विज्ञान केंद्र (KVK)** से सलाह लें।"
        ),
    }
    return {
        "mode": "Offline FAQ Guide (No External AI API)",
        "is_high_risk": False,
        "matched_topic": "fallback",
        "answer": fallback[safe_lang],
        "recommend_kvk": True,
    }
