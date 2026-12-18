"""Private, local screening for the 38 PlantVillage classes."""
import base64
import json
from functools import lru_cache
from io import BytesIO

import numpy as np
from fastapi import HTTPException
from PIL import Image, ImageOps

from src.config import PROJECT_ROOT

ROOT = PROJECT_ROOT / "models" / "leaf"


@lru_cache(maxsize=1)
def model():
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    return ort.InferenceSession(str(ROOT / "model.onnx"), options, providers=["CPUExecutionProvider"])


@lru_cache(maxsize=1)
def field_model():
    path = ROOT/"field.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return np.asarray(data["weights"]), np.asarray(data["bias"]), data["classes"]


def screen(scores):
    probs = np.exp(scores - scores.max(axis=1,keepdims=True))
    probs /= probs.sum(axis=1,keepdims=True)
    votes = probs.argmax(axis=1)
    index = int(votes[0])
    if votes[1]==index and probs[:,index].min()>=.75:
        return index, "match"
    # A field hint is never treated as a confirmed match or a healthy finding.
    adapter = field_model()
    if adapter is not None:
        weights,bias,labels = adapter
        logits = weights @ scores.mean(0) + bias
        distribution = np.exp(logits-logits.max())
        distribution /= distribution.sum()
        best = labels[int(distribution.argmax())]
        if best==index and (votes[1]==index or distribution.max()>=.6) and distribution.max()>=.4:
            return best, "tentative"
    return None, "uncertain"


def classify(encoded):
    try:
        if len(encoded) > 3000000:
            raise ValueError
        with Image.open(BytesIO(base64.b64decode(encoded, validate=True)), formats=["JPEG","PNG","WEBP"]) as img:
            if img.width * img.height > 4000000 or min(img.size) < 96:
                raise ValueError
            img = ImageOps.fit(ImageOps.exif_transpose(img).convert("RGB"), (256,256), Image.Resampling.BILINEAR)
            pixels = np.asarray(img.crop((16,16,240,240)), dtype=np.float32)
    except (ValueError, OSError, Image.DecompressionBombError):
        raise HTTPException(400, "Please choose a clear leaf photo.") from None
    red, green, blue = pixels.transpose(2,0,1)
    if green.std() < 12 or ((green > blue + 12) & (green > red * .8)).mean() < .09:
        return None, "lighting"
    batch = np.stack([pixels,pixels[:,::-1]]).transpose(0,3,1,2) / 127.5 - 1
    try:
        scores = model().run(None, {"pixel_values":batch})[0]
    except Exception as exc:
        # ONNX Runtime also raises its own exceptions for missing weights or
        # failed execution. Keep malformed image errors outside this boundary.
        if not isinstance(exc, (ImportError, RuntimeError, OSError)) and not type(exc).__module__.startswith("onnxruntime"):
            raise
        raise HTTPException(503, "Photo check unavailable") from None
    return screen(scores)


def analyze(photo, result):
    lang = result["lang"]
    def tr(en,bn,hi):
        return {"en":en,"bn":bn,"hi":hi}[lang]
    try:
        index, status = classify(photo)
    except HTTPException as exc:
        if exc.status_code != 503:
            raise
        index,status = None,"unavailable"
    labels = json.loads((ROOT/"config.json").read_text())["id2label"]
    label = labels.get(str(index),"")
    crop = result["crop_label"].lower().strip()
    aliases = ("apple আপেল सेब","blueberry ব্লুবেরি ब्लूबेरी","cherry চেরি चेरी","corn maize ভুট্টা मक्का",
               "grape grapes আঙুর আঙ্গুর अंगूर","orange কমলালেবু संतरा","peach পিচ आड़ू","capsicum ক্যাপসিকাম शिमलामिर्च",
               "potato আলু आलू","raspberry রাস্পবেরি रास्पबेरी","soybean soybean soyabean সয়াবিন सोयाबीन",
               "squash স্কোয়াশ स्क्वैश","strawberry স্ট্রবেরি स्ट्रॉबेरी","tomato টমেটো टमाटर")
    expected = next((i for i,names in enumerate(aliases) if crop in names.split()),None)
    ends = [3,4,6,10,14,15,17,19,22,23,24,25,27,37]
    if crop in "rice paddy wheat jute ধান চাল গম পাট धान गेहूं गेहूँ जूट".split():
        index,status = None,"unsupported"
    elif index is not None and expected is not None and expected!=next(i for i,end in enumerate(ends) if index<=end):
        index,status = None,"conflict"
    if status=="tentative" and label.startswith("Healthy"):
        index,status = None,"uncertain"
    if index is None:
        label = ""
    if index is not None and lang != 'en':
        crops = 'আপেল ব্লুবেরি চেরি ভুট্টা আঙুর কমলালেবু পিচ ক্যাপসিকাম আলু রাস্পবেরি সয়াবিন স্কোয়াশ স্ট্রবেরি টমেটো'.split() if lang=='bn' else 'सेब ब्लूबेरी चेरी मक्का अंगूर संतरा आड़ू शिमलामिर्च आलू रसभरी सोयाबीन स्क्वैश स्ट्रॉबेरी टमाटर'.split()
        crop_id = next(i for i,end in enumerate(ends) if index<=end)
        names = 'স্ক্যাব|কালো পচা|মরিচা|সাদা ছত্রাক|ধূসর পাতার দাগ|পাতা ঝলসানো|এস্কা|পাতার দাগ|সাইট্রাস গ্রিনিং|ব্যাকটেরিয়ার দাগ|আগাম ধসা|নাবি ধসা|পাতা পোড়া|পাতায় ছত্রাক|সেপ্টোরিয়া দাগ|মাকড়|গোলাকার দাগ|হলুদ পাতা কোঁকড়ানো ভাইরাস|মোজাইক ভাইরাস' if lang=='bn' else 'स्कैब|काली सड़न|रतुआ|सफेद फफूंद|धूसर धब्बे|पत्ती झुलसा|एस्का|पत्ती के धब्बे|सिट्रस ग्रीनिंग|जीवाणु धब्बे|अगेती झुलसा|पछेती झुलसा|पत्ती झुलसन|पत्ती की फफूंद|सेप्टोरिया धब्बे|मकड़ी घुन|गोल धब्बे|पीली पत्ती मोड़क विषाणु|मोज़ेक विषाणु'
        disease = [0,1,2,None,None,3,None,4,2,5,None,1,6,7,None,8,9,None,9,None,10,11,None,None,None,3,12,None,9,10,11,13,14,15,16,17,18,None][index]
        if disease is not None:
            label = crops[crop_id]+' · '+names.split('|')[disease]
    result.update(automated_cv_available=True,has_image=True,
        safety_notice=tr("Photo estimate only. Confirm with a local crop expert before treatment.",
                         "ছবির ভিত্তিতে সম্ভাব্য ফল। চিকিৎসার আগে স্থানীয় কৃষি বিশেষজ্ঞের পরামর্শ নিন।",
                         "यह तस्वीर के आधार पर अनुमान है। उपचार से पहले कृषि विशेषज्ञ से पुष्टि करें।"))
    result["assessment"] = status
    if status != "match":
        reasons = {
            "unsupported":tr("This crop is outside our local photo guide.","এই ফসলটি এখনও আমাদের ছবি পরীক্ষার তালিকায় নেই।","यह फसल अभी हमारी फोटो सूची में नहीं है।"),
            "conflict":tr("The leaf does not clearly match the crop you entered.","ছবির পাতার সঙ্গে লেখা ফসলের নাম মিলছে না।","तस्वीर और लिखी फसल का मेल स्पष्ट नहीं है।"),
            "lighting":tr("The leaf is hard to distinguish from the background.","ছবিতে পাতা আর পটভূমি আলাদা বোঝা যাচ্ছে না।","पत्ती और पृष्ठभूमि अलग पहचानना मुश्किल है।"),
            "unavailable":tr("Photo checking is temporarily unavailable.","এখন ছবি পরীক্ষা করা যাচ্ছে না।","अभी फोटो की जाँच उपलब्ध नहीं है।"),
            "tentative":tr("One possibility to check, still uncertain — ","মিল থাকতে পারে, তবে নিশ্চিত নয় — ","संभावना है, पुष्टि नहीं हुई — ")+label,
            "uncertain":tr("Several conditions look alike in this photo. A disease cannot be identified reliably.","এই ছবিতে কয়েকটি রোগের লক্ষণ একই রকম দেখাচ্ছে। নির্দিষ্ট রোগ বলা যাচ্ছে না।","इस फोटो में कई रोगों के लक्षण एक जैसे दिखते हैं। रोग की पहचान पक्की नहीं है।")
        }
        result["summary"] = reasons[status]
        result["next_steps"] = [
            tr("Photograph one leaf in daylight against a plain background. Keep the spots in focus.","দিনের আলোয় সাদা কাগজের ওপর একটি পাতা রেখে দাগের স্পষ্ট ছবি তুলুন।","दिन में एक पत्ती सादे कागज़ पर रखकर धब्बों की साफ तस्वीर लें।"),
            tr("Check the underside too. Add the crop name and when the spots appeared.","পাতার উল্টো পিঠও দেখুন। ফসলের নাম ও কবে থেকে দাগ হয়েছে লিখুন।","पत्ती के पीछे भी देखें। फसल का नाम और धब्बे कब दिखे लिखें।"),
            tr("Avoid spraying based on this result. Show both sides and the whole plant to a local agricultural adviser.","শুধু এই ফল দেখে স্প্রে করবেন না। কৃষি বিশেষজ্ঞকে পাতার দুই পিঠ ও পুরো গাছ দেখান।","केवल इस नतीजे पर छिड़काव न करें। कृषि विशेषज्ञ को दोनों तरफ और पूरे पौधे की तस्वीर दिखाएँ।")]
    elif label.startswith("Healthy"):
        result["summary"] = tr("No clear sign of a supported disease.","পরিচিত রোগের স্পষ্ট লক্ষণ নেই।","पहचाने गए रोगों के स्पष्ट संकेत नहीं मिले।")
    else:
        result["summary"] = tr("Possible issue — ","সম্ভাব্য সমস্যা — ","संभावित समस्या — ") + label
    return result
