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
        return None
    batch = np.stack([pixels,pixels[:,::-1]]).transpose(0,3,1,2) / 127.5 - 1
    try:
        scores = model().run(None, {"pixel_values":batch})[0]
    except (ImportError, RuntimeError, OSError):
        raise HTTPException(503, "Photo check unavailable") from None
    probs = np.exp(scores - scores.max(axis=1,keepdims=True))
    probs /= probs.sum(axis=1,keepdims=True)
    index = int(probs[0].argmax())
    if probs[1].argmax()!=index or probs[:,index].min()<.75:
        return None
    return index


def analyze(photo, result):
    lang = result["lang"]
    def tr(en,bn,hi):
        return {"en":en,"bn":bn,"hi":hi}[lang]
    index = classify(photo)
    labels = json.loads((ROOT/"config.json").read_text())["id2label"]
    label = labels.get(str(index),"")
    crop = result["crop_label"].lower().strip()
    if any(crop == c and c not in label.lower() for c in
           ("rice","paddy","wheat","jute","ধান","চাল","গম","পাট","धान","गेहूं","tomato","potato","apple","maize","grape")):
        index = None
    if index is not None and lang != 'en':
        crops = 'আপেল ব্লুবেরি চেরি ভুট্টা আঙুর কমলালেবু পিচ ক্যাপসিকাম আলু রাস্পবেরি সয়াবিন স্কোয়াশ স্ট্রবেরি টমেটো'.split() if lang=='bn' else 'सेब ब्लूबेरी चेरी मक्का अंगूर संतरा आड़ू शिमलामिर्च आलू रसभरी सोयाबीन स्क्वैश स्ट्रॉबेरी टमाटर'.split()
        crop_id = next(i for i,end in enumerate([3,4,6,10,14,15,17,19,22,23,24,25,27,37]) if index<=end)
        names = 'স্ক্যাব|কালো পচা|মরিচা|সাদা ছত্রাক|ধূসর পাতার দাগ|পাতা ঝলসানো|এস্কা|পাতার দাগ|সাইট্রাস গ্রিনিং|ব্যাকটেরিয়ার দাগ|আগাম ধসা|নাবি ধসা|পাতা পোড়া|পাতায় ছত্রাক|সেপ্টোরিয়া দাগ|মাকড়|গোলাকার দাগ|হলুদ পাতা কোঁকড়ানো ভাইরাস|মোজাইক ভাইরাস' if lang=='bn' else 'स्कैब|काली सड़न|रतुआ|सफेद फफूंद|धूसर धब्बे|पत्ती झुलसा|एस्का|पत्ती के धब्बे|सिट्रस ग्रीनिंग|जीवाणु धब्बे|अगेती झुलसा|पछेती झुलसा|पत्ती झुलसन|पत्ती की फफूंद|सेप्टोरिया धब्बे|मकड़ी घुन|गोल धब्बे|पीली पत्ती मोड़क विषाणु|मोज़ेक विषाणु'
        disease = [0,1,2,None,None,3,None,4,2,5,None,1,6,7,None,8,9,None,9,None,10,11,None,None,None,3,12,None,9,10,11,13,14,15,16,17,18,None][index]
        if disease is not None:
            label = crops[crop_id]+' · '+names.split('|')[disease]
    result.update(automated_cv_available=True,has_image=True,
        safety_notice=tr("Photo estimate only. Confirm with a local crop expert before treatment.",
                         "ছবির ভিত্তিতে সম্ভাব্য ফল। চিকিৎসার আগে স্থানীয় কৃষি বিশেষজ্ঞের পরামর্শ নিন।",
                         "यह तस्वीर के आधार पर अनुमान है। उपचार से पहले कृषि विशेषज्ञ से पुष्टि करें।"))
    if index is None:
        result["summary"] = tr("No reliable match. Try a close-up of one leaf in daylight.",
                               "স্পষ্ট মিল নেই। দিনের আলোয় একটি পাতার কাছ থেকে ছবি তুলুন।",
                               "स्पष्ट मिलान नहीं मिला। दिन में एक पत्ती की पास से तस्वीर लें।")
    elif label.startswith("Healthy"):
        result["summary"] = tr("No clear sign of a supported disease.","পরিচিত রোগের স্পষ্ট লক্ষণ নেই।","पहचाने गए रोगों के स्पष्ट संकेत नहीं मिले।")
    else:
        result["summary"] = tr("Possible issue — ","সম্ভাব্য সমস্যা — ","संभावित समस्या — ") + label
    return result
