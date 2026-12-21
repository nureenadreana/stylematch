import re

NEUTRAL_COLORS = {"black", "white", "grey", "beige", "brown", "navy"}

# Susun frasa panjang dahulu supaya "light blue" / "dark blue" tak terpotong
COLOR_KEYWORDS_EN = [
    ("off white", "white"),
    ("ivory", "white"),
    ("cream", "beige"),
    ("dark blue", "navy"),
    ("navy blue", "navy"),
    ("navy", "navy"),
    ("light blue", "blue"),
    ("sky blue", "blue"),
    ("cobalt", "blue"),
    ("blue", "blue"),
    ("light pink", "pink"),
    ("dark pink", "pink"),
    ("blush", "pink"),
    ("rose", "pink"),
    ("pink", "pink"),
    ("dark grey", "grey"),
    ("light grey", "grey"),
    ("charcoal", "grey"),
    ("silver", "grey"),
    ("grey", "grey"),
    ("gray", "grey"),
    ("yellowish brown", "brown"),
    ("dark brown", "brown"),
    ("camel", "brown"),
    ("tan", "brown"),
    ("brown", "brown"),
    ("khaki", "beige"),
    ("nude", "beige"),
    ("sand", "beige"),
    ("beige", "beige"),
    ("taupe", "beige"),
    ("burgundy", "red"),
    ("maroon", "red"),
    ("crimson", "red"),
    ("red", "red"),
    ("olive", "green"),
    ("sage", "green"),
    ("emerald", "green"),
    ("mint", "green"),
    ("green", "green"),
    ("mustard", "yellow"),
    ("gold", "yellow"),
    ("yellow", "yellow"),
    ("lavender", "purple"),
    ("lilac", "purple"),
    ("violet", "purple"),
    ("purple", "purple"),
    ("coral", "orange"),
    ("peach", "orange"),
    ("rust", "orange"),
    ("orange", "orange"),
    ("black", "black"),
    ("white", "white"),
]

# Termasuk nama warna sebenar dalam seed_pengesyoran.py & imej_dan_warna.py
COLOR_MAP_BM_TO_EN = {
    "hitam": "black",
    "putih": "white",
    "perang muda": "beige",
    "coklat muda": "beige",
    "beige": "beige",
    "krim": "beige",
    "krem": "beige",
    "khaki": "beige",
    "perang": "brown",
    "perang gelap": "brown",
    "coklat": "brown",
    "kelabu": "grey",
    "perak": "grey",
    "biru": "blue",
    "biru muda": "blue",
    "biru gelap": "navy",
    "navy": "navy",
    "merah jambu": "pink",
    "pink": "pink",
    "merah": "red",
    "maroon": "red",
    "hijau": "green",
    "hijau muda": "green",
    "hijau gelap": "green",
    "kuning": "yellow",
    "emas": "yellow",
    "ungu": "purple",
    "oren": "orange",
    "jingga": "orange",
}

GAYA_MAP_BM_TO_EN = {
    "kasual": "casual",
    "santai": "casual",
    "formal": "formal",
    "elegan": "formal",
    "minimalis": "minimalist",
    "klasik": "minimalist",
    "feminin": "feminine",
    "floral": "feminine",
    "sporty": "sporty",
    "streetwear": "streetwear",
    "moden": "modern",
}

MAJLIS_MAP_BM_TO_EN = {
    "makan malam": "dinner",
    "pejabat": "office",
    "kerja": "office",
    "harian": "everyday",
    "santai": "everyday",
    "bersiar-siar": "everyday",
    "kolej": "everyday",
    "kenduri": "party",
    "parti": "party",
    "majlis rasmi": "formal_event",
}

GAYA_KEYWORDS_EN = {
    "formal": [
        "blazer",
        "tailored",
        "suit",
        "pleated",
        "satin",
        "silk",
        "elegant",
        "structured",
        "office",
        "trouser",
    ],
    "feminine": [
        "floral",
        "lace",
        "ruffle",
        "bow",
        "chiffon",
        "pastel",
        "wrap",
        "skater",
        "pleat",
        "midi",
    ],
    "minimalist": [
        "minimal",
        "basic",
        "solid",
        "clean",
        "ribbed",
        "essential",
        "plain",
        "classic",
        "straight",
    ],
    "sporty": [
        "sport",
        "active",
        "jogger",
        "hoodie",
        "sweat",
        "track",
        "jersey",
        "gym",
        "athletic",
    ],
    "streetwear": [
        "oversized",
        "cargo",
        "graphic",
        "denim",
        "baggy",
        "crop",
        "bomber",
        "street",
    ],
    "modern": ["modern", "contemporary", "sleek", "chic"],
    "casual": [
        "casual",
        "cotton",
        "linen",
        "relaxed",
        "t-shirt",
        "tee",
        "everyday",
        "knit",
        "cardigan",
    ],
}

MAJLIS_KEYWORDS_EN = {
    "office": [
        "blazer",
        "work",
        "office",
        "tailored",
        "button",
        "shirt",
        "slacks",
        "trouser",
        "collar",
    ],
    "dinner": [
        "dinner",
        "evening",
        "satin",
        "velvet",
        "silk",
        "cocktail",
        "draped",
        "wrap",
    ],
    "party": [
        "party",
        "sequin",
        "festive",
        "sparkle",
        "glitter",
        "occasion",
        "celebration",
    ],
    "formal_event": ["formal", "gown", "maxi", "ceremony", "wedding", "elegant"],
    "everyday": [
        "casual",
        "everyday",
        "t-shirt",
        "tee",
        "jeans",
        "knit",
        "jersey",
        "relaxed",
        "cotton",
    ],
}


def norm_color_en(text: str) -> str:
    s = (text or "").lower()
    for kw, canon in COLOR_KEYWORDS_EN:
        if re.search(rf"\b{re.escape(kw)}\b", s):
            return canon
    return "unknown"


def norm_color_bm(text: str) -> str:
    s = (text or "").strip().lower()
    if s in COLOR_MAP_BM_TO_EN:
        return COLOR_MAP_BM_TO_EN[s]
    return norm_color_en(s)


def extract_gaya_en(text: str) -> str:
    s = (text or "").lower()
    for gaya, keywords in GAYA_KEYWORDS_EN.items():
        if any(kw in s for kw in keywords):
            return gaya
    return "general"


def extract_majlis_en(text: str) -> str:
    s = (text or "").lower()
    for majlis, keywords in MAJLIS_KEYWORDS_EN.items():
        if any(kw in s for kw in keywords):
            return majlis
    return "everyday"


def norm_gaya_bm(text: str) -> str:
    s = (text or "").strip().lower()
    return GAYA_MAP_BM_TO_EN.get(s, s if s in GAYA_KEYWORDS_EN else "general")


def norm_majlis_bm(text: str) -> str:
    s = (text or "").strip().lower()
    return MAJLIS_MAP_BM_TO_EN.get(s, s if s in MAJLIS_KEYWORDS_EN else "everyday")


def bina_ciri_pasangan(
    top_color: str, bot_color: str, top_gaya: str, bot_gaya: str
) -> dict:
    """Ciri simetri yang sama tepat semasa latihan (Polyvore) dan ramalan (Flask)."""
    c1, c2 = sorted([top_color or "unknown", bot_color or "unknown"])
    g1, g2 = sorted([top_gaya or "general", bot_gaya or "general"])
    return {
        "warna_pair": f"{c1}__{c2}",
        "gaya_pair": f"{g1}__{g2}",
        "warna_sama": int(c1 == c2 and c1 != "unknown"),
        "ada_neutral": int(c1 in NEUTRAL_COLORS or c2 in NEUTRAL_COLORS),
        "keduanya_neutral": int(c1 in NEUTRAL_COLORS and c2 in NEUTRAL_COLORS),
        "gaya_sama": int(g1 == g2 and g1 != "general"),
    }
