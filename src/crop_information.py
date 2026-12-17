"""Factual crop metadata for all 22 labels present in the Crop Recommendation dataset."""

from __future__ import annotations

from typing import TypedDict


class CropInfo(TypedDict):
    """Structured metadata record for a dataset crop label."""

    label: str
    display_name: str
    scientific_name: str
    category: str
    description: str
    reference_name: str
    reference_url: str


CROP_INFORMATION: dict[str, CropInfo] = {
    "apple": {
        "label": "apple",
        "display_name": "Apple",
        "scientific_name": "Malus domestica",
        "category": "Fruit (Temperate Pome Fruit)",
        "description": (
            "A deciduous pome fruit tree in the family Rosaceae, widely cultivated globally "
            "for fresh consumption and processing."
        ),
        "reference_name": "FAO / Wikipedia: Apple",
        "reference_url": "https://en.wikipedia.org/wiki/Apple",
    },
    "banana": {
        "label": "banana",
        "display_name": "Banana",
        "scientific_name": "Musa spp.",
        "category": "Fruit (Tropical Herbaceous Fruit)",
        "description": (
            "A large tropical herbaceous flowering plant of the genus Musa, producing "
            "elongated edible berries consumed as both dessert fruit and staple food."
        ),
        "reference_name": "Wikipedia: Banana",
        "reference_url": "https://en.wikipedia.org/wiki/Banana",
    },
    "blackgram": {
        "label": "blackgram",
        "display_name": "Black Gram (Urad)",
        "scientific_name": "Vigna mungo",
        "category": "Pulse / Legume",
        "description": (
            "An annual leguminous pulse crop native to the Indian subcontinent, valued "
            "as a protein-rich food grain (urad dal)."
        ),
        "reference_name": "Wikipedia: Vigna mungo",
        "reference_url": "https://en.wikipedia.org/wiki/Vigna_mungo",
    },
    "chickpea": {
        "label": "chickpea",
        "display_name": "Chickpea (Chana)",
        "scientific_name": "Cicer arietinum",
        "category": "Pulse / Legume",
        "description": (
            "An annual legume of the family Fabaceae, widely grown for its edible "
            "protein-dense seeds (garbanzo beans / Bengal gram)."
        ),
        "reference_name": "Wikipedia: Chickpea",
        "reference_url": "https://en.wikipedia.org/wiki/Chickpea",
    },
    "coconut": {
        "label": "coconut",
        "display_name": "Coconut",
        "scientific_name": "Cocos nucifera",
        "category": "Plantation / Palm Crop",
        "description": (
            "A member of the palm family (Arecaceae) cultivated across tropical coastal "
            "regions for coconut water, kernel, oil, and coir fiber."
        ),
        "reference_name": "Wikipedia: Coconut",
        "reference_url": "https://en.wikipedia.org/wiki/Coconut",
    },
    "coffee": {
        "label": "coffee",
        "display_name": "Coffee",
        "scientific_name": "Coffea spp.",
        "category": "Beverage / Plantation Crop",
        "description": (
            "A perennial flowering shrub of the family Rubiaceae whose roasted seeds "
            "(coffee beans) are used to brew coffee worldwide."
        ),
        "reference_name": "Wikipedia: Coffee",
        "reference_url": "https://en.wikipedia.org/wiki/Coffee",
    },
    "cotton": {
        "label": "cotton",
        "display_name": "Cotton",
        "scientific_name": "Gossypium spp.",
        "category": "Fiber Crop",
        "description": (
            "A soft, staple natural fiber shrub of the genus Gossypium grown primarily "
            "for textile lint and cottonseed oil."
        ),
        "reference_name": "Wikipedia: Cotton",
        "reference_url": "https://en.wikipedia.org/wiki/Cotton",
    },
    "grapes": {
        "label": "grapes",
        "display_name": "Grapes",
        "scientific_name": "Vitis vinifera",
        "category": "Fruit (Viticulture Berry)",
        "description": (
            "A perennial woody vine of the genus Vitis producing clusters of berries "
            "used for table consumption, raisins, juice, and wine."
        ),
        "reference_name": "Wikipedia: Grape",
        "reference_url": "https://en.wikipedia.org/wiki/Grape",
    },
    "jute": {
        "label": "jute",
        "display_name": "Jute",
        "scientific_name": "Corchorus spp.",
        "category": "Fiber Crop",
        "description": (
            "A long, soft, shiny bast fiber plant of the genus Corchorus widely used "
            "for burlap, sacking, and biodegradable textiles."
        ),
        "reference_name": "Wikipedia: Jute",
        "reference_url": "https://en.wikipedia.org/wiki/Jute",
    },
    "kidneybeans": {
        "label": "kidneybeans",
        "display_name": "Kidney Beans (Rajma)",
        "scientific_name": "Phaseolus vulgaris",
        "category": "Pulse / Legume",
        "description": (
            "A variety of the common bean (Phaseolus vulgaris) named for its kidney-like "
            "shape, consumed globally as a dried pulse."
        ),
        "reference_name": "Wikipedia: Kidney bean",
        "reference_url": "https://en.wikipedia.org/wiki/Kidney_bean",
    },
    "lentil": {
        "label": "lentil",
        "display_name": "Lentil (Masoor)",
        "scientific_name": "Lens culinaris",
        "category": "Pulse / Legume",
        "description": (
            "An edible annual legume known for its lens-shaped seeds, cultivated as a "
            "major dietary source of plant protein and fiber."
        ),
        "reference_name": "Wikipedia: Lentil",
        "reference_url": "https://en.wikipedia.org/wiki/Lentil",
    },
    "maize": {
        "label": "maize",
        "display_name": "Maize (Corn)",
        "scientific_name": "Zea mays",
        "category": "Cereal Grain",
        "description": (
            "A tall annual cereal grain of the grass family Poaceae cultivated globally "
            "for human food, livestock feed, and industrial products."
        ),
        "reference_name": "Wikipedia: Maize",
        "reference_url": "https://en.wikipedia.org/wiki/Maize",
    },
    "mango": {
        "label": "mango",
        "display_name": "Mango",
        "scientific_name": "Mangifera indica",
        "category": "Fruit (Tropical Stone Fruit)",
        "description": (
            "An evergreen tropical tree producing edible stone fruits (drupes) native "
            "to South Asia and cultivated across frost-free regions."
        ),
        "reference_name": "Wikipedia: Mango",
        "reference_url": "https://en.wikipedia.org/wiki/Mango",
    },
    "mothbeans": {
        "label": "mothbeans",
        "display_name": "Moth Bean (Matki)",
        "scientific_name": "Vigna aconitifolia",
        "category": "Pulse / Legume",
        "description": (
            "An annual creeping legume native to South Asia, grown for its small edible "
            "beans and fodder."
        ),
        "reference_name": "Wikipedia: Vigna aconitifolia",
        "reference_url": "https://en.wikipedia.org/wiki/Vigna_aconitifolia",
    },
    "mungbean": {
        "label": "mungbean",
        "display_name": "Mung Bean (Moong)",
        "scientific_name": "Vigna radiata",
        "category": "Pulse / Legume",
        "description": (
            "A warm-season annual legume of the family Fabaceae cultivated across Asia "
            "for split pulses, whole beans, and sprouts."
        ),
        "reference_name": "Wikipedia: Mung bean",
        "reference_url": "https://en.wikipedia.org/wiki/Mung_bean",
    },
    "muskmelon": {
        "label": "muskmelon",
        "display_name": "Muskmelon",
        "scientific_name": "Cucumis melo",
        "category": "Fruit (Cucurbit)",
        "description": (
            "A species of melon in the gourd family Cucurbitaceae encompassing sweet "
            "aromatic cultivars such as cantaloupe and netted melons."
        ),
        "reference_name": "Wikipedia: Muskmelon",
        "reference_url": "https://en.wikipedia.org/wiki/Muskmelon",
    },
    "orange": {
        "label": "orange",
        "display_name": "Orange",
        "scientific_name": "Citrus x sinensis",
        "category": "Fruit (Citrus)",
        "description": (
            "A widely cultivated evergreen citrus tree bearing sweet hesperidium fruits "
            "rich in vitamin C."
        ),
        "reference_name": "Wikipedia: Orange (fruit)",
        "reference_url": "https://en.wikipedia.org/wiki/Orange_(fruit)",
    },
    "papaya": {
        "label": "papaya",
        "display_name": "Papaya",
        "scientific_name": "Carica papaya",
        "category": "Fruit (Tropical Berry)",
        "description": (
            "A fast-growing tropical herbaceous tree-like plant cultivated for its large "
            "sweet berry fruits."
        ),
        "reference_name": "Wikipedia: Papaya",
        "reference_url": "https://en.wikipedia.org/wiki/Papaya",
    },
    "pigeonpeas": {
        "label": "pigeonpeas",
        "display_name": "Pigeon Pea (Tur / Arhar)",
        "scientific_name": "Cajanus cajan",
        "category": "Pulse / Legume",
        "description": (
            "A perennial woody legume commonly grown as an annual pulse crop for split "
            "peas (toor/arhar dal) across tropical and subtropical regions."
        ),
        "reference_name": "Wikipedia: Pigeon pea",
        "reference_url": "https://en.wikipedia.org/wiki/Pigeon_pea",
    },
    "pomegranate": {
        "label": "pomegranate",
        "display_name": "Pomegranate",
        "scientific_name": "Punica granatum",
        "category": "Fruit (Shrub Berry)",
        "description": (
            "A fruit-bearing deciduous shrub or small tree in the family Lythraceae "
            "known for leathery fruits packed with edible arils."
        ),
        "reference_name": "Wikipedia: Pomegranate",
        "reference_url": "https://en.wikipedia.org/wiki/Pomegranate",
    },
    "rice": {
        "label": "rice",
        "display_name": "Rice",
        "scientific_name": "Oryza sativa",
        "category": "Cereal Grain",
        "description": (
            "A primary cereal grain and staple food crop for a large share of the global "
            "population, belonging to the grass family Poaceae."
        ),
        "reference_name": "Wikipedia: Rice",
        "reference_url": "https://en.wikipedia.org/wiki/Rice",
    },
    "watermelon": {
        "label": "watermelon",
        "display_name": "Watermelon",
        "scientific_name": "Citrullus lanatus",
        "category": "Fruit (Cucurbit)",
        "description": (
            "A flowering vine of the family Cucurbitaceae grown for its large, "
            "high-water-content pepo fruits."
        ),
        "reference_name": "Wikipedia: Watermelon",
        "reference_url": "https://en.wikipedia.org/wiki/Watermelon",
    },
}


from src.localization import get_localized_crop_fields, normalize_lang


def get_crop_info(label: str, lang: str = "en") -> CropInfo:
    """Return structured factual metadata for a dataset crop label in the requested language."""
    normalized = label.strip().lower()
    safe_lang = normalize_lang(lang)
    base = CROP_INFORMATION.get(normalized)
    if base is None:
        return {
            "label": normalized,
            "display_name": normalized.title(),
            "scientific_name": "Not cataloged",
            "category": "Uncategorized Dataset Label",
            "description": "Crop label present in the dataset without extended local metadata.",
            "reference_name": "Dataset Label",
            "reference_url": "",
        }
    loc = get_localized_crop_fields(normalized, safe_lang)
    if loc is None:
        return dict(base)  # type: ignore[return-value]
    return {
        **base,
        "display_name": loc["display_name"],
        "category": loc["category"],
        "description": loc["description"],
    }


def list_all_crops(lang: str = "en") -> list[CropInfo]:
    """Return sorted factual crop entries for all documented dataset labels."""
    return [get_crop_info(key, lang=lang) for key in sorted(CROP_INFORMATION.keys())]
