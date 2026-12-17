"""Multilingual UI translations (English, Bengali, Hindi) for KrishiMitra AI."""

from __future__ import annotations

from typing import Dict

SUPPORTED_LANGUAGES: Dict[str, str] = {
    "en": "English",
    "bn": "বাংলা (Bengali)",
    "hi": "हिन्दी (Hindi)",
}

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "app_title": "KrishiMitra",
        "app_tagline": "KrishiMitra – Your Farm, Your Mitra.",
        "hero_welcome": "Let's grow a smarter future together.",
        "hero_sub": (
            "Your personal farming companion to keep your land details, crop timeline, "
            "farm expenses, and soil-based crop suggestions organized in one simple place."
        ),
        "disclaimer_banner": (
            "Important Notice: KrishiMitra is a decision-support companion. Its crop suggestions "
            "come from a statistical ML pattern model trained on a 2,200-sample public dataset plus "
            "simple farm-context reminders. It does NOT guarantee yield, income, or profit. "
            "Always confirm major decisions with your local Krishi Vigyan Kendra (KVK) or agricultural officer."
        ),
        "nav_home": "Home",
        "nav_farm": "My Farm",
        "nav_predict": "Crop Advisor",
        "nav_journey": "Crop Journey",
        "nav_budget": "Budget",
        "nav_assistant": "Ask KrishiMitra",
        "nav_soil": "Soil Analysis",
        "nav_crops": "Crop Library",
        "nav_insights": "Model Insights",
        "nav_about": "About",
        "predict_button": "Check Crop Suggestion",
        "save_farm_btn": "Save My Farm Profile",
        "load_example_btn": "Load Example from Dataset",
        "reset_btn": "Reset",
        "my_farm_title": "My Farm – Amar Jomi",
        "my_farm_subtitle": "Save your land, water, season, and budget details once. Edit anytime.",
        "crop_journey_title": "Amar Fasal – Crop Journey",
        "crop_journey_subtitle": "Keep simple records of sowing, watering, fertilizer, observations, and harvest.",
        "budget_title": "My Farming Budget",
        "budget_subtitle": "Track actual spending across seeds, fertilizer, irrigation, labour, and pesticides.",
        "ask_title": "Ask KrishiMitra (Offline FAQ & Guide)",
        "ask_subtitle": "Simple, honest farming guidance in Bengali, Hindi, or English. No external AI API required.",
        "missing_model_error": (
            "Trained model artifacts were not found. Run `python train_model.py` "
            "to validate the dataset, compare models, and save the trained pipeline."
        ),
        "missing_dataset_error": (
            "Dataset CSV was not found at `data/raw/Crop_recommendation.csv`. "
            "Please download the Crop Recommendation Dataset from Kaggle or Hugging Face "
            "and place it at `data/raw/Crop_recommendation.csv`."
        ),
    },
    "bn": {
        "app_title": "কৃষিমিত্র",
        "app_tagline": "কৃষিমিত্র – আপনার জমি, আপনার মিত্র।",
        "hero_welcome": "চলুন একসাথে আরও বুদ্ধিমত্তার সাথে চাষ করি।",
        "hero_sub": (
            "আপনার জমির তথ্য, ফসলের সময়রেখা, চাষের খরচ এবং মাটির তথ্য-ভিত্তিক ফসল পরামর্শ "
            "সহজে এক জায়গায় রাখার ব্যক্তিগত কৃষি সঙ্গী।"
        ),
        "disclaimer_banner": (
            "গুরুত্বপূর্ণ তথ্য: কৃষিমিত্র একটি সহায়ক টুল। এখানে দেখানো ফসল পরামর্শ একটি পাবলিক "
            "ডেটাসেট থেকে শেখা প্যাটার্ন ও আপনার খামারের তথ্যের ওপর ভিত্তি করে তৈরি। এটি ফলন বা লাভের "
            "নিশ্চয়তা দেয় না। বড় সিদ্ধান্তের আগে স্থানীয় কৃষি বিজ্ঞান কেন্দ্র (KVK) বা কৃষি অফিসারের পরামর্শ নিন।"
        ),
        "nav_home": "হোম",
        "nav_farm": "আমার জমি",
        "nav_predict": "ফসল পরামর্শ",
        "nav_journey": "আমার ফসল",
        "nav_budget": "চাষের বাজেট",
        "nav_assistant": "কৃষিমিত্রকে জিজ্ঞাসা",
        "nav_soil": "মাটি বিশ্লেষণ",
        "nav_crops": "ফসল তথ্য",
        "nav_insights": "মডেল তথ্য",
        "nav_about": "পরিচিতি",
        "predict_button": "ফসল পরামর্শ দেখুন",
        "save_farm_btn": "আমার জমির তথ্য সংরক্ষণ করুন",
        "load_example_btn": "ডেটাসেট থেকে উদাহরণ নিন",
        "reset_btn": "রিসেট",
        "my_farm_title": "আমার জমি – My Farm",
        "my_farm_subtitle": "আপনার জমি, সেচ, মৌসুম ও বাজেটের তথ্য একবার সংরক্ষণ করুন, যেকোনো সময় পরিবর্তন করুন।",
        "crop_journey_title": "আমার ফসল – Crop Journey",
        "crop_journey_subtitle": "বীজ বপন, সেচ, সার, পর্যবেক্ষণ ও ফসল কাটার সহজ হিসাব রাখুন।",
        "budget_title": "আমার চাষের বাজেট",
        "budget_subtitle": "বীজ, সার, সেচ, মজুরি ও কীটনাশকের আসল খরচ লিখুন ও বাকি বাজেট দেখুন।",
        "ask_title": "কৃষিমিত্রকে জিজ্ঞাসা করুন (অফলাইন সহায়ক)",
        "ask_subtitle": "বাংলা, হিন্দি বা ইংরেজিতে সহজ ও নির্ভরযোগ্য কৃষি সহায়তা (কোনো বাহ্যিক AI API ছাড়াই)।",
        "missing_model_error": "প্রশিক্ষিত মডেল পাওয়া যায়নি। প্রথমে `python train_model.py` চালান।",
        "missing_dataset_error": "ডেটাসেট ফাইল `data/raw/Crop_recommendation.csv` পাওয়া যায়নি।",
    },
    "hi": {
        "app_title": "कृषिमित्र",
        "app_tagline": "कृषिमित्र – आपका खेत, आपका मित्र।",
        "hero_welcome": "आइए मिलकर स्मार्ट खेती की ओर कदम बढ़ाएँ।",
        "hero_sub": (
            "आपकी ज़मीन की जानकारी, फसल का सफर, खेती का खर्च और मिट्टी के आधार पर फसल सुझाव "
            "एक सरल जगह पर सहेजने वाला आपका व्यक्तिगत कृषि साथी।"
        ),
        "disclaimer_banner": (
            "जरूरी सूचना: कृषिमित्र केवल सहायता के लिए है। इसके फसल सुझाव 2,200 नमूनों के सार्वजनिक "
            "डेटासेट और आपके खेत की जानकारी पर आधारित हैं। यह उपज या मुनाफे की गारंटी नहीं देता। "
            "किसी भी बड़े निर्णय से पहले स्थानीय कृषि विज्ञान केंद्र (KVK) या कृषि अधिकारी से सलाह जरूर लें।"
        ),
        "nav_home": "होम",
        "nav_farm": "मेरा खेत",
        "nav_predict": "फसल सलाह",
        "nav_journey": "मेरी फसल",
        "nav_budget": "खेती बजट",
        "nav_assistant": "कृषिमित्र से पूछें",
        "nav_soil": "मिट्टी जांच",
        "nav_crops": "फसल पुस्तकालय",
        "nav_insights": "मॉडल जानकारी",
        "nav_about": "परिचय",
        "predict_button": "फसल सुझाव देखें",
        "save_farm_btn": "मेरे खेत की जानकारी सहेजें",
        "load_example_btn": "डेटासेट से उदाहरण लें",
        "reset_btn": "रीसेट",
        "my_farm_title": "मेरा खेत – Amar Jomi",
        "my_farm_subtitle": "अपनी ज़मीन, सिंचाई, मौसम और बजट की जानकारी सहेजें। कभी भी बदलें।",
        "crop_journey_title": "मेरी फसल – Crop Journey",
        "crop_journey_subtitle": "बुवाई, सिंचाई, खाद, फसल की स्थिति और कटाई का सरल रिकॉर्ड रखें।",
        "budget_title": "मेरा खेती बजट",
        "budget_subtitle": "बीज, खाद, सिंचाई, मजदूरी और दवाइयों का वास्तविक खर्च और शेष बजट देखें।",
        "ask_title": "कृषिमित्र से पूछें (ऑफलाइन गाइड)",
        "ask_subtitle": "हिंदी, बंगाली या अंग्रेज़ी में सरल और सुरक्षित कृषि जानकारी (बिना बाहरी AI API के)।",
        "missing_model_error": "प्रशिक्षित मॉडल नहीं मिला। कृपया `python train_model.py` चलाएँ।",
        "missing_dataset_error": "डेटासेट फ़ाइल `data/raw/Crop_recommendation.csv` नहीं मिली।",
    },
}


def get_text(key: str, lang: str = "en") -> str:
    """Return localized UI text, falling back cleanly to English if missing."""
    lang_dict = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return lang_dict.get(key, TRANSLATIONS["en"].get(key, key))
