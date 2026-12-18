"""Multilingual passages and example questions for grounded E5 retrieval."""
import re
import unicodedata
from src.assistant import FAQ_TOPICS

# Each entry contains paraphrases and a grounded reply in Bengali, English and Hindi.
GUIDE = {
    "rice_water": (
        ("ধানের জমিতে কখন সেচ দেব", "ধান গাছে কত জল লাগে", "when to irrigate paddy", "धान में पानी कब दें"),
        "রোপা ধানের চারা বসার পর জমিতে অল্প জল রাখুন। কুশি গজানোর সময় জমির জল নেমে গেলে মাটি দেখুন। মাটি ফাটার আগেই সেচ দিন। শীষ বের হওয়া ও ফুল ফোটার সময় জলের অভাব যেন না হয়। সরাসরি বোনা ধানের ক্ষেত্রে নিয়ম আলাদা।",
        "Keep transplanted rice shallowly flooded while seedlings establish. During tillering check the soil as water recedes and irrigate before cracks develop. Avoid water stress around flowering. Direct-seeded rice needs different management.",
        "रोपे हुए धान की जड़ें जमते समय हल्का पानी रखें। कल्ले निकलते समय पानी उतरने पर मिट्टी देखें और दरार पड़ने से पहले सिंचाई करें। फूल आते समय पानी की कमी न होने दें। सीधे बोए धान का तरीका अलग है।"),
    "waterlogging": (
        ("জমিতে জল জমে গেছে কী করব", "অতিরিক্ত বৃষ্টিতে ক্ষেত ডুবে গেছে", "field flooded after rain", "खेत में पानी भर गया"),
        "আগে সেচ বন্ধ করুন। নিরাপদ হলে জমির নালা থেকে বাধা সরিয়ে অতিরিক্ত জল বের করে দিন। ভেজা মাটিতে ভারী যন্ত্র চালাবেন না। জল নামলে শিকড় ও গাছের গোড়া দেখুন। ক্ষতি বেশি হলে স্থানীয় কৃষি আধিকারিককে ছবি দেখান।",
        "Pause irrigation. When safe, unblock drains to release excess water. Keep heavy equipment off wet soil. Inspect roots and stems once water recedes and show extensive damage to a local agronomist.",
        "सिंचाई रोकें। सुरक्षित होने पर नालियाँ साफ करके अतिरिक्त पानी निकालें। गीली मिट्टी पर भारी मशीन न चलाएँ। पानी निकलने पर जड़ें और तना देखें। अधिक नुकसान पर कृषि अधिकारी से मिलें।"),
    "watering": (
        ("গাছে কখন জল দেব", "কত দিন পর পর পানি দিতে হবে", "how often should I water vegetables", "सिंचाई कब करें"),
        "গোড়ার পাশে মাটির ওপরের স্তর সরিয়ে শিকড়ের কাছে আর্দ্রতা দেখুন। মাটি ভেজা থাকলে অপেক্ষা করুন। শুকনো হলে সকালে ধীরে ধীরে গোড়ায় জল দিন। বেলে মাটি দ্রুত শুকোয়। নির্দিষ্ট দিনের ব্যবধান ঠিক করতে ফসলের নাম ও বয়স জানা দরকার।",
        "Check moisture below the surface near the roots. Wait if the soil is moist. If dry, water slowly at the base in the morning. Sandy soil dries faster. The interval depends on the crop and its stage.",
        "जड़ के पास ऊपर की मिट्टी हटाकर नमी देखें। नम हो तो रुकें। सूखी हो तो सुबह जड़ के पास धीरे पानी दें। रेतीली मिट्टी जल्दी सूखती है। अंतराल फसल और उसकी उम्र पर निर्भर है।"),
    "compost": (
        ("জৈব সার কীভাবে বানাবো", "কম্পোস্ট তৈরির পদ্ধতি", "make compost from kitchen waste", "जैविक खाद कैसे बनाएं"),
        "ছায়ায় শুকনো পাতা ও খড়ের সঙ্গে কাটা সবজির খোসা স্তরে স্তরে দিন। মুঠোয় চাপলে ভেজা লাগবে, কিন্তু জল ঝরবে না। মাঝে মাঝে উল্টে বাতাস ঢোকান। সার ঠান্ডা, ঝুরঝুরে আর মাটির মতো গন্ধ হলে ব্যবহার করুন।",
        "Layer dry leaves and straw with chopped vegetable scraps in shade. Keep it damp without dripping. Turn occasionally for air. Use once cool, crumbly and earthy smelling.",
        "छाया में सूखे पत्ते और भूसे के साथ सब्जियों के छिलके परतों में रखें। नमी रखें पर पानी न टपके। बीच में पलटें। ठंडी, भुरभुरी और मिट्टी जैसी गंध वाली खाद इस्तेमाल करें।"),
    "nutrition": (
        ("জমিতে কী সার ব্যবহার করব", "ধানের সার ব্যবস্থাপনা", "what fertilizer does my crop need", "खेत में कौन सी खाद डालूँ"),
        "সার বাছার আগে মাটি পরীক্ষার রিপোর্টে অম্লতা, জৈব কার্বন, নাইট্রোজেন, ফসফরাস ও পটাশের মান দেখুন। আগের ফসল ও দেওয়া সারের হিসাব রাখুন। ফসলের বয়স ও জমির পরিমাণ জানিয়ে স্থানীয় কৃষি কেন্দ্র থেকে সারের সুপারিশ নিন।",
        "Check soil pH, organic carbon, nitrogen, phosphorus and potassium before choosing fertilizer. Record the previous crop and inputs. Take those results, crop stage and field size to local extension for a nutrient plan.",
        "खाद चुनने से पहले मिट्टी की अम्लता, जैविक कार्बन, नाइट्रोजन, फॉस्फोरस और पोटाश की रिपोर्ट देखें। पिछली फसल और खाद का रिकॉर्ड रखें। फसल की उम्र और क्षेत्रफल के साथ कृषि केंद्र से सलाह लें।"),
    "seeds": (
        ("বীজ থেকে চারা বের হচ্ছে না", "বীজের অঙ্কুরোদগম পরীক্ষা", "seeds not germinating", "बीज अंकुरित नहीं हुए"),
        "একই বস্তা থেকে কিছু বীজ নিয়ে ভেজা কাপড়ে রাখুন। কাপড় স্যাঁতসেঁতে রাখুন, জলে ডোবাবেন না। ফসলের স্বাভাবিক অঙ্কুরোদগমের সময় পেরোলে কতগুলো চারা বেরোল গুনুন। মাঠে বোনার গভীরতা, তাপমাত্রা ও জল জমার সমস্যাও দেখুন।",
        "Test a sample from the same seed lot on damp cloth. Keep it moist without soaking. Count sprouts after the normal germination period for this crop. Check sowing depth, temperature and drainage in the field too.",
        "उसी थैली से कुछ बीज नम कपड़े में रखें। पानी में न डुबोएँ। सामान्य अंकुरण समय के बाद अंकुर गिनें। खेत में बुवाई की गहराई, तापमान और जल निकासी भी जाँचें।"),
    "rice_grow": (
        ("ধান চাষ কিভাবে করব", "ধান লাগানোর পদ্ধতি", "how to grow rice", "धान की खेती कैसे करें"),
        "আগে ঠিক করুন বৃষ্টির জলে আমন করবেন, নাকি সেচে বোরো। এলাকার উপযোগী প্রত্যয়িত বীজ নিন। রোপা ধানের জন্য বীজতলায় সুস্থ চারা তৈরি করুন। মূল জমি সমান করে জল ঢোকা ও বেরোনোর নালা রাখুন। সার দেওয়ার আগে মাটি পরীক্ষা করুন।",
        "Choose a locally suitable rice variety for your season and water supply. Use certified seed. For transplanted rice, raise healthy seedlings in a nursery, level the field and provide inlet and drainage channels. Test soil before fertilizing.",
        "मौसम और पानी के अनुसार स्थानीय धान की किस्म और प्रमाणित बीज चुनें। रोपाई के लिए नर्सरी में स्वस्थ पौधे तैयार करें। खेत समतल करें और पानी आने व निकलने की नाली रखें। खाद से पहले मिट्टी जाँचें।"),
    "tomato": (
        ("টমেটো চাষের নিয়ম", "টমেটো গাছের যত্ন", "how to grow tomatoes", "टमाटर की खेती"),
        "রোদ পায় আর জল জমে না এমন উঁচু বেডে সুস্থ টমেটোর চারা বসান। গোড়ায় খুঁটি দিন, যাতে ফল মাটিতে না লাগে। গোড়ার মাটি সমানভাবে আর্দ্র রাখুন। হঠাৎ বেশি জল দিলে ফল ফাটতে পারে।",
        "Plant healthy tomato seedlings in a sunny, well-drained raised bed. Stake plants to keep fruit off the ground. Maintain even moisture at the roots to reduce fruit cracking.",
        "धूप वाली, अच्छी जल निकासी वाली उठी क्यारी में टमाटर की स्वस्थ पौध लगाएँ। सहारा दें ताकि फल जमीन से न लगें। फल फटने से बचाने के लिए जड़ों के पास नमी समान रखें।"),
    "onion": (
        ("পেঁয়াজ কিভাবে চাষ করব", "পেঁয়াজের চারা লাগানোর নিয়ম", "how to grow onions", "प्याज की खेती"),
        "পেঁয়াজের জন্য রোদ পায় এমন ঝুরঝুরে মাটিতে উঁচু বেড বানান। স্থানীয় মৌসুমের জাত বেছে সুস্থ চারা অগভীর করে বসান। কন্দ বড় হওয়ার সময় মাটিতে সমান আর্দ্রতা রাখুন। গোড়ায় জল জমতে দেবেন না।",
        "Choose an onion variety for your local season. Set seedlings shallowly in loose soil on sunny raised beds. Keep moisture even during bulb development and avoid standing water.",
        "मौसम के अनुसार प्याज की किस्म चुनें। धूप में भुरभुरी मिट्टी की ऊँची क्यारी बनाकर पौधे कम गहराई पर लगाएँ। कंद बनते समय नमी समान रखें और पानी जमा न होने दें।"),
    "rice_season": (
        ("ধান কখন লাগাব", "ধান চাষের সঠিক সময় কোন মাস", "when to sow rice", "धान की बुवाई कब करें"),
        "বাংলায় সাধারণত আউশ গ্রীষ্মের শুরুতে, আমন বর্ষায় এবং বোরো শীতকালে শুরু হয়। বোরোতে নিয়মিত সেচ দরকার। বীজতলা আর রোপণের তারিখ আলাদা। আপনার জেলা ও ধানের জাত অনুযায়ী কৃষি কেন্দ্রের বপনপঞ্জি মিলিয়ে নিন।",
        "In Bengal, Aus usually starts before the monsoon, Aman during the monsoon and irrigated Boro in winter. Nursery sowing and transplanting dates differ. Check the district calendar for your variety.",
        "बंगाल में आम तौर पर आउस मानसून से पहले, अमन बरसात में और बोरो सर्दियों में शुरू होता है। बोरो में नियमित सिंचाई चाहिए। नर्सरी और रोपाई की तारीख जिले और किस्म के अनुसार जाँचें।"),
    "potato": (
        ("আলু চাষের পদ্ধতি", "আলু কীভাবে লাগাতে হয়", "planting potatoes", "आलू की खेती"),
        "ঠান্ডা মৌসুমে ঝুরঝুরে, জলনিকাশযুক্ত মাটিতে প্রত্যয়িত বীজ আলু লাগান। সারির মাঝে নালা রাখুন। গাছ বড় হলে গোড়ায় মাটি তুলে দিন যাতে আলু আলোয় সবুজ না হয়। জমিতে জল দাঁড়াতে দেবেন না।",
        "Use certified seed potatoes in loose, well-drained soil in the cool season. Leave drainage furrows. Hill soil around stems as plants grow to keep tubers out of sunlight and prevent greening.",
        "ठंडे मौसम में भुरभुरी मिट्टी में प्रमाणित बीज आलू लगाएँ। कतारों के बीच नालियाँ रखें। बढ़ते पौधों पर मिट्टी चढ़ाएँ ताकि आलू धूप से हरे न हों। पानी जमा न होने दें।"),
    "weeds": (
        ("আগাছা কীভাবে নিয়ন্ত্রণ করব", "ক্ষেতে ঘাস বেড়ে গেছে", "weed management", "खरपतवार कैसे हटाएं"),
        "আগাছা ছোট থাকতেই শিকড়সহ তুলুন। ফসলের শিকড়ের কাছে গভীরভাবে কোপাবেন না। সবজির সারির মাঝে পরিষ্কার খড়ের আচ্ছাদন দিন। আগাছায় বীজ ধরার আগেই সরিয়ে ফেলুন।",
        "Pull young weeds before they seed. Avoid deep hoeing near crop roots. Cover bare soil between vegetable rows with clean straw to suppress new weeds.",
        "खरपतवार छोटे हों तभी जड़ से निकालें। फसल की जड़ के पास गहरी गुड़ाई न करें। सब्जियों की कतारों के बीच साफ पुआल बिछाएँ। बीज बनने से पहले खरपतवार हटाएँ।"),
    "harvest": (
        ("ধান কখন কাটব", "পাকা ধান চেনার উপায়", "when to harvest rice", "धान की कटाई कब करें"),
        "জমির বিভিন্ন জায়গা থেকে শীষ দেখুন। বেশির ভাগ দানা সোনালি ও শক্ত হয়ে এলে কাটার সময় ঘনিয়ে আসে। আবহাওয়ার পূর্বাভাস দেখে শুকনো দিন বেছে নিন। মাড়াইয়ের পর পরিষ্কার জায়গায় ধান শুকিয়ে তারপর সংরক্ষণ করুন।",
        "Check panicles across the field. When most grains are golden and firm, harvest is near. Choose a dry day and dry threshed grain on a clean surface before storage.",
        "खेत के अलग हिस्सों में बालियाँ देखें। अधिकांश दाने सुनहरे और सख्त हों तो कटाई करीब है। सूखा दिन चुनें और मड़ाई के बाद साफ जगह पर धान सुखाकर भंडारण करें।"),
}

def localized(values, lang):
    return values[{"bn": 0, "en": 1, "hi": 2}[lang]]


def normalize(text):
    return unicodedata.normalize("NFC", text.casefold()).strip(" ?!।.")


def select(question, lang, search, result):
    q = normalize(question)
    rice = re.search(r"(?:^|\s)ধান|धान|\b(rice|paddy)\b", q)
    growing = re.search(r"চাষ|লাগা|যত্ন|রোপণ|ফলাব|खेती|उगाना|grow|planting|cultivat", q)
    topic = None
    if re.search(r"রাজধানী|রাজধানি|কবিতা|গল্প বল|মোবাইল|কোড লিখ|ক্রিকেট|ফুটবল|সিনেমা|রাজনীতি|প্রধানমন্ত্রী|গান শোন|রান্না|capital of|write code|poem|joke|cricket|football|movie|politic|prime minister|recipe|sing a song|क्रिकेट|फिल्म|राजनीति", q):
        return "outside", None
    if re.search(r"বৃষ্টি হবে|বৃষ্টির সম্ভাবনা|will it rain|बारिश होगी", q):
        return "clarify", None
    if re.search(r"জল জম|পানি জম|ডুবে|জলাবদ্ধ|waterlog|flood|पानी भर", q):
        topic = "waterlogging"
    elif re.search(r"সেচ|পানি দি|পানি দেব|জল দি|জল দেব|irrigat|watering|water my|सिंचाई|पानी कब", q):
        topic = "rice_water" if rice else "watering"
    elif re.search(r"কম্পোস্ট|জৈব সার.*(বান|তৈরি)|compost|जैविक खाद", q):
        topic = "compost"
    elif re.search(r"(?:^|\s)সার(?:$|ে|\s)|ইউরিয়া|fertili[sz]|खाद|उर्वरक", q):
        topic = "nutrition"
    elif re.search(r"আগাছা|weed|खरपतवार", q):
        topic = "weeds"
    elif re.search(r"অঙ্কুর|অংকুর|বীজ.*চারা.*(?:বের|গজ|উঠ)|germinat|अंकुर", q):
        topic = "seeds"
    elif rice and re.search(r"কাট|পাকা|harvest|कटाई", q):
        topic = "harvest"
    elif rice and re.search(r"কখন|কোন মাস|কোন সময়|when.*(sow|plant|grow)|बुवाई कब", q):
        topic = "rice_season"
    elif growing and not re.search(r"কখন|কোন মাস|when|कब", q):
        if rice:
            topic = "rice_grow"
        elif re.search("টমেটো|টমাটো|tomato|टमाटर", q):
            topic = "tomato"
        elif re.search("পেঁয়াজ|পেয়াজ|পিয়াজ|onion|प्याज", q):
            topic = "onion"
        elif re.search("আলু|potato|आलू", q):
            topic = "potato"
    if search:
        # Similar phrasing across different crops is not evidence of crop identity.
        compatible = {
            "rice_season": rice, "rice_grow": rice, "rice_water": rice, "harvest": rice,
            "onion": re.search("পেঁয়াজ|পেয়াজ|পিয়াজ|onion|प्याज", q),
            "potato": re.search("আলু|potato|आलू", q),
            "tomato": re.search("টমেটো|টমাটো|tomato|टमाटर", q),
        }
        embed, entries, vectors = search
        scores = vectors @ embed([q[:500]])[0]
        best = int(scores.argmax())
        match = entries[best][1]
        if match in GUIDE and compatible.get(match, True) and (
            match == topic or (not topic and scores[best] >= 0.90 and not growing)
        ):
            return match, "E5"
        if not topic and not growing and scores[best] >= 0.92 and match in {t["id"] for t in FAQ_TOPICS}:
            return match, "E5"
    if topic:
        return topic, "Guide"
    if re.search(r"মাটি.*পরীক্ষা|soil test|मिट्टी.*जां", q):
        return "soil_test", "Guide"
    if growing:
        return None, None
    if re.search(r"মাটি পরীক্ষা|মাটির পরীক্ষা|soil test|soil ph|मिट्टी.*जां|ফসল চক্র|crop rotation|ফসল পরামর্শ|crop advisor|फसल चक्र|फसल सलाह|বাজেট|budget|बजट", q):
        return result["matched_topic"], "Guide"
    return None, None


def answer(question, lang, result, search):
    from src.crop_information import get_crop_info, list_all_crops
    q = normalize(question)
    topic, mode = select(q, lang, search, result)
    faq = next((t for t in FAQ_TOPICS if t["id"] == topic), None)
    if topic in GUIDE:
        reply = localized(GUIDE[topic][1:], lang)
    elif faq:
        reply = faq["answer"][lang]
    else:
        crop = next((c for c in list_all_crops(lang)
                     if q in [normalize(name) for name in c["display_name"].split(" / ")]), None)
        if crop:
            topic = crop["label"]
            reply = get_crop_info(topic, lang)["description"]
        elif topic != "outside" and re.search(r"ফসল|(?:^|\s)ধান|বীজ|ক্ষেত|সেচ|গাছ|মাটি|চাষ|জমি|পাতা|কৃষি|আলু|আবহাও|টমেটো|ফুল|কৃষক|বৃষ্টি|crop|farm|soil|seed|wheat|rice|maize|plant|irrigat|weather|फसल|खेत|कृषि|बीज|मिट्टी|धान|पौध", q):
            topic = "clarify"
            reply = localized((
                "এই বিষয়ে নির্দিষ্ট পরামর্শ দেওয়ার মতো তথ্য আমার কাছে নেই। ফসলের নাম ও সমস্যাটা একসঙ্গে বলুন। যেমন, ধানের জমিতে কখন সেচ দেব? স্থানীয় চাষের সময় জানতে কাছের কৃষি কেন্দ্রে যোগাযোগ করুন।",
                "I need more detail to advise safely. Please ask with the crop and problem together, for example, when should I irrigate rice? Check local planting dates with your extension office.",
                "सही सलाह के लिए फसल का नाम और समस्या एक साथ बताएँ। जैसे, धान में सिंचाई कब करें? बुवाई की स्थानीय तारीख के लिए कृषि केंद्र से पूछें।"), lang)
        else:
            topic = "outside"
            reply = localized((
                "এই বিষয়ে আমার জানা নেই। আমি কৃষি নিয়ে সাহায্য করতে পারি। ফসল, মাটি, সেচ বা গাছের যত্ন নিয়ে প্রশ্ন করুন।",
                "I don't know about that topic. I can help with farming. Ask about crops, soil, irrigation or plant care.",
                "मुझे इस विषय की जानकारी नहीं है। मैं खेती में मदद कर सकता हूँ। फसल, मिट्टी, सिंचाई या पौधों की देखभाल के बारे में पूछें।"), lang)
    return dict(result, answer=reply, matched_topic=topic, recommend_kvk=False, mode=mode or "Guide")


# Match complete utterances only. A greeting must never hide a real farm question.
_SMALL_TALK = [
    (r"hi+|hey+|hello+|hlo|hi there|hello there|hi hello|hello hi|good (?:morning|evening|afternoon)|namaste|namaskar|হাই|হ্যালো|হেলো|হ্যালো হাই|হ্যালোও|হ্যালো স্যার|হ্যালো ভাই|হাই হ্যালো|নমস্কার|সুপ্রভাত|শুভ সকাল|আসসালামু আলাইকুম|नमस्कार|नमस्ते|हैलो|हेलो|हाय|हेल्लो|सुप्रभात",
     ("Hello! I’m Mitra. What are you growing?", "নমস্কার! আমি মিত্র। আপনার জমিতে এখন কী চাষ করছেন?", "नमस्ते! मैं मित्र हूँ। आप अभी कौन सी फसल उगा रहे हैं?")),
    (r"how are you(?: doing)?|how r u|কেমন আছো?|কেমন আছেন|কি খবর|কী খবর|कैसे हो|कैसे हैं|क्या हाल है",
     ("I’m doing well, thanks! How is your farm today?", "আমি ভালো আছি, ধন্যবাদ! আপনার চাষবাস কেমন চলছে?", "मैं ठीक हूँ, धन्यवाद! आपकी खेती कैसी चल रही है?")),
    (r"who (?:are|r) (?:you|u)|what(?:'s| is) your name|introduce yourself|tell me about yourself|what is krishi ?mitra(?: ai)?|"
     r"(?:তুমি|আপনি) কে|(?:তোমার|আপনার) নাম (?:কি|কী|কী বলো)|নিজের (?:পরিচয় দাও|সম্পর্কে বলো?)|কৃষি ?মিত্র (?:কি|কী)|"
     r"(?:आप|तुम) कौन (?:हो|हैं|है)|(?:आपका|तुम्हारा) नाम क्या (?:है|हैं)|अपना परिचय (?:दो|दीजिए)|"
     r"tumi ke|apni ke|tomar nam ki|aap kaun (?:ho|hain)|tum kaun ho|aapka naam kya hai",
     ("I’m Mitra, the farming assistant in KrishiMitra. What are you growing?",
      "আমি মিত্র, কৃষিমিত্রের কৃষি সহায়ক। আপনি এখন কী চাষ করছেন?",
      "मैं मित्र हूँ, कृषिमित्र का खेती सहायक। आप अभी कौन सी फसल उगा रहे हैं?")),
    (r"what (?:can (?:you|u) do(?: for me)?|do you do|can i ask(?: you)?|are your features)|how (?:can|do) you help(?: me)?|can you help(?: me)?|help(?: me)?|"
     r"(?:(?:তুমি|আপনি) )?(?:কি|কী)(?: (?:কি|কী))? (?:করতে (?:পারো?|পারেন)|করো?|করেন|কাজ করো?)|"
     r"(?:(?:তুমি|আপনি) )?(?:আমাকে )?(?:কীভাবে |কিভাবে )?(?:সাহায্য|সহায়তা) করতে (?:পারো?|পারেন)|(?:তোমার|আপনার) কাজ (?:কি|কী)|সাহায্য (?:করো?|করুন)|"
     r"(?:(?:आप|तुम) )?(?:मेरी )?(?:क्या(?: क्या)? (?:करते|कर सकते|कर सकती)|कैसे मदद कर सकते|मदद कर सकते) (?:हो|हैं|है)|"
     r"tumi ki(?: ki)? korte paro|tumi ki koro|aap kya kar sakte (?:ho|hain)|tum kya kar sakte ho",
     ("I can suggest crops, explain soil and irrigation, and check a leaf photo. I can also help you find market prices or plan your farm budget. Try asking “When should I water my rice?”",
      "আমি ফসল বাছতে, মাটি ও সেচ বুঝতে আর পাতার ছবি দেখে সমস্যা চিনতে সাহায্য করি। বাজারদর দেখা ও চাষের খরচ হিসাব করতেও সাহায্য করতে পারি। যেমন, জিজ্ঞেস করুন “ধানে কখন সেচ দেব?”",
      "मैं फसल चुनने, मिट्टी और सिंचाई समझने और पत्ते की तस्वीर देखकर समस्या पहचानने में मदद कर सकता हूँ। मंडी भाव और खेती का खर्च भी देख सकते हैं। जैसे पूछिए “धान में सिंचाई कब करूँ?”")),
    (r"what languages do you (?:speak|know|understand)|can you speak (?:bengali|hindi|english)|তুমি কোন কোন ভাষায় কথা বলতে পারো|তুমি বাংলা বোঝো|আপনি কি বাংলা বোঝেন|आप कौन सी भाषा बोलते हैं|क्या आप हिंदी बोलते हैं",
     ("I understand Bengali, Hindi and English. You can type or tap the microphone.",
      "আমি বাংলা, হিন্দি আর ইংরেজি বুঝি। লিখে বা মাইকে বলে প্রশ্ন করতে পারেন।",
      "मैं बांग्ला, हिंदी और अंग्रेज़ी समझता हूँ। आप लिखकर या माइक दबाकर पूछ सकते हैं।")),
    (r"thanks?(?: you)?(?: so much)?|thank you|ধন্যবাদ|অনেক ধন্যবাদ|থ্যাংক ইউ|धन्यवाद|शुक्रिया",
     ("You’re welcome! Happy farming.", "স্বাগতম! আপনার ফসল ভালো হোক।", "आपका स्वागत है! आपकी फसल अच्छी हो।")),
    (r"ok(?:ay)?|ঠিক আছে|আচ্ছা|ঠিক আছে ধন্যবাদ|ठीक है",
     ("All right. I’m here if you need anything else.", "আচ্ছা, আর কিছু জানতে চাইলে বলুন।", "ठीक है। कुछ और पूछना हो तो बताइए।")),
    (r"bye|goodbye|good night|বিদায়|শুভ রাত্রি|আবার দেখা হবে|अलविदा|शुभ रात्रि",
     ("See you soon! Take care.", "আবার কথা হবে। ভালো থাকবেন!", "फिर मिलेंगे। अपना ध्यान रखें!")),
]


def small_talk(question, lang):
    text = normalize(question).replace("’", "'")
    text = re.sub(r"[,!?।.…👋🙏😊🙂:\s-]+", " ", text).strip()
    name = r"(?:krishi ?mitra|mitra|মিত্র|কৃষি ?মিত্র|मित्र|कृषि ?मित्र)"
    greeting = r"(?:hi+|hey+|hello+|namaste|হাই|হ্যালো|হেলো|নমস্কার|नमस्ते|हैलो|हेलो|हाय)"
    # Preserve a complete question even if it ends in the name of the app.
    variants = [text]
    plain = re.sub(rf"^{greeting} +", "", text)
    variants.append(plain)
    plain = re.sub(rf"^{name} | {name}$", "", plain)
    plain = re.sub(r"^(?:তুমি|আপনি|आप|तुम) (?=কেমন|कैसे)", "", plain)
    variants.append("hello" if re.fullmatch(name, plain) else plain)
    for variant in variants:
        for pattern, replies in _SMALL_TALK:
            if re.fullmatch(unicodedata.normalize("NFC",pattern), variant):
                return replies[{"en":0,"bn":1,"hi":2}.get(lang,0)]
    return None
