"""Safe deterministic voice command router supporting en-IN, bn-IN, and hi-IN."""

from __future__ import annotations

from typing import Any

from src.crop_information import CROP_INFORMATION

DESTRUCTIVE_WORDS: tuple[str, ...] = (
    "delete",
    "remove",
    "erase",
    "clear all",
    "pay",
    "transfer",
    "send money",
    "মুছে",
    "ডিলিট",
    "টাকা পাঠাও",
    "हटाओ",
    "डिलीट",
    "पैसे भेजो",
)


def route_voice_command(transcript: str, lang: str = "en") -> dict[str, Any]:
    """Parse spoken text into a safe navigation/query intent or fallback to Ask Mitra.

    Never executes destructive operations (delete/payment/irreversible edits) via voice.
    """
    text = transcript.strip()
    lower = text.lower()
    safe_lang = lang if lang in ("en", "bn", "hi") else "en"

    if not text:
        return {
            "intent": "empty",
            "target_tab": None,
            "target_section": None,
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.emptyCommand",
        }

    if any(word in lower for word in DESTRUCTIVE_WORDS):
        return {
            "intent": "blocked_destructive",
            "target_tab": None,
            "target_section": None,
            "crop_label": None,
            "requires_confirmation": True,
            "blocked_destructive": True,
            "spoken_reply_key": "voice.blockedDestructive",
        }

    # Weather intent
    if any(k in lower for k in ("weather", "rain", "temperature", "আবহাওয়া", "বৃষ্টি", "তাপমাত্রা", "मौसम", "बारिश", "तापमान")):
        return {
            "intent": "open_weather",
            "target_tab": "more",
            "target_section": "weather",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navWeather",
        }

    # Expenses / Budget intent
    if any(k in lower for k in ("budget", "expense", "spending", "cost", "খরচ", "বাজেট", "হিসাব", "खर्च", "बजट", "हिसाब")):
        return {
            "intent": "open_budget",
            "target_tab": "more",
            "target_section": "budget",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navBudget",
        }

    # Leaf & Pest Check intent
    if any(k in lower for k in ("leaf", "pest", "disease", "পাতা", "পোকা", "রোগ", "पत्ती", "पत्ते", "कीट", "रोग")):
        return {
            "intent": "open_leaf_diagnosis",
            "target_tab": "crops",
            "target_section": "leaf",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navLeafDiagnosis",
        }

    # Crop Advisor intent
    if any(k in lower for k in ("advisor", "recommend", "suggest crop", "predict", "পরামর্শ", "ফসল পরামর্শ", "सलाह", "फसल सलाह")):
        return {
            "intent": "open_advisor",
            "target_tab": "crops",
            "target_section": "advisor",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navAdvisor",
        }

    # Crop info query (e.g., "Tell me about rice cultivation" / "ধান চাষ" / "धान की खेती")
    crop_aliases = {
        "rice": ("rice", "paddy", "ধান", "धान", "चावल"),
        "maize": ("maize", "corn", "ভুট্টা", "मक्का"),
        "jute": ("jute", "পাট", "जूट"),
        "mango": ("mango", "আম", "आम"),
        "banana": ("banana", "কলা", "केला"),
        "chickpea": ("chickpea", "chana", "ছোলা", "चना"),
        "lentil": ("lentil", "masoor", "মসুর", "मसूर"),
        "cotton": ("cotton", "তুলা", "कपास"),
        "coconut": ("coconut", "নারকেল", "नारियल"),
        "coffee": ("coffee", "কফি", "कॉफी"),
        "apple": ("apple", "আপেল", "सेब"),
        "grapes": ("grape", "আঙুর", "अंगूर"),
        "orange": ("orange", "কমলা", "संतरा"),
        "papaya": ("papaya", "পেঁপে", "पपीता"),
        "pomegranate": ("pomegranate", "ডালিম", "अनार"),
        "watermelon": ("watermelon", "তরমুজ", "तरबूज"),
        "muskmelon": ("muskmelon", "খরবুজ", "खरबूजा"),
        "blackgram": ("blackgram", "urad", "কলাই", "उड़द"),
        "mungbean": ("mung", "moong", "মুগ", "मूंग"),
        "pigeonpeas": ("pigeonpea", "arhar", "tur", "অড়হর", "अरहर", "तूर"),
        "kidneybeans": ("kidney", "rajma", "রাজমা", "राजमा"),
        "mothbeans": ("moth", "matki", "মটকি", "मोठ"),
    }
    for crop_key, aliases in crop_aliases.items():
        if any(alias in lower for alias in aliases):
            if crop_key in CROP_INFORMATION:
                return {
                    "intent": "crop_info",
                    "target_tab": "crops",
                    "target_section": "library",
                    "crop_label": crop_key,
                    "requires_confirmation": False,
                    "blocked_destructive": False,
                    "spoken_reply_key": "voice.navCropInfo",
                }

    # My Farm intent
    if any(k in lower for k in ("my farm", "farm profile", "amar jomi", "আমার জমি", "খামার", "मेरा खेत", "खेत")):
        return {
            "intent": "open_farm",
            "target_tab": "farm",
            "target_section": None,
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navFarm",
        }

    # My Crops / Crop Journey intent
    if any(k in lower for k in ("my crop", "crop journey", "amar fasal", "আমার ফসল", "ফসল", "मेरी फसल", "फसल")):
        return {
            "intent": "open_crops",
            "target_tab": "crops",
            "target_section": "journey",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navCrops",
        }

    # Model Insights intent
    if any(k in lower for k in ("model", "accuracy", "insights", "মডেল", "मॉडल")):
        return {
            "intent": "open_insights",
            "target_tab": "more",
            "target_section": "insights",
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navInsights",
        }

    # Home intent
    if any(k in lower for k in ("home", "start", "হোম", "শুরু", "होम", "शुरू")):
        return {
            "intent": "open_home",
            "target_tab": "home",
            "target_section": None,
            "crop_label": None,
            "requires_confirmation": False,
            "blocked_destructive": False,
            "spoken_reply_key": "voice.navHome",
        }

    # Otherwise route cleanly to Ask Mitra question answering
    return {
        "intent": "ask_question",
        "target_tab": "ask",
        "target_section": None,
        "crop_label": None,
        "requires_confirmation": False,
        "blocked_destructive": False,
        "spoken_reply_key": "voice.askFallback",
        "lang": safe_lang,
    }
