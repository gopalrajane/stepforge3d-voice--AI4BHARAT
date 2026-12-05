import re
from num_to_words import num_to_word

GLOSSARY = {
    "torque wrench": {
        "hindi": "टॉर्क रिंच",
        "tamil": "டார்க் ரென்ச்",
        "telugu": None,
    },
    "bolt": {
        "hindi": "बोल्ट",
        "tamil": "பொல்ட்",
    },
    "clutch plate": {
        "hindi": "क्लच प्लेट",
    },
}

UNIT_FULL_NAME = {
    "nm": {
        "hindi": "न्यूटन मीटर", "marathi": "न्यूटन मीटर",
        "tamil": "நியூட்டன் மீட்டர்", "telugu": "న్యూటన్ మీటర్",
        "kannada": "ನ್ಯೂಟನ್ ಮೀಟర్", "bengali": "নিউটন মিটার",
        "gujarati": "ન્યુટન મીટર",
    },
    "mm": {
        "hindi": "मिलीमीटर", "marathi": "मिलीमीटर",
        "tamil": "மில்லிமீட்டர்", "telugu": "మిల్లీమీటర్",
        "kannada": "ಮಿಲಿಮೀಟర్", "bengali": "মিলিমিটার",
        "gujarati": "મિલિમીટર",
    },
    "degreescelsius": {
        "hindi": "डिग्री सेल्सियस", "marathi": "डिग्री सेल्सिअस",
        "tamil": "டிகிரி செல்சியஸ்", "telugu": "డిగ్రీ సెల్సియస్",
        "kannada": "ಡಿಗ್ರಿ ಸೆಲ್ಸಿಯಸ್", "bengali": "ডিগ্রি সেলসিয়াস",
        "gujarati": "ડિગ્રી સેલ્સિયસ",
    },
    "degrees": {
        "hindi": "डिग्री", "marathi": "डिग्री",
        "tamil": "டிகிரி", "telugu": "డిగ్రీ",
        "kannada": "ಡಿಗ್ರಿ", "bengali": "ডিগ্রি",
        "gujarati": "ડિગ્રી",
    },
}

DIGIT_WORDS = {
    "hindi":    ["शून्य","एक","दो","तीन","चार","पांच","छह","सात","आठ","नौ"],
    "marathi":  ["शून्य","एक","दोन","तीन","चार","पाच","सहा","सात","आठ","नऊ"],
    "tamil":    ["பூஜ்ஜியம்","ஒன்று","இரண்டு","மூன்று","நான்கு","ஐந்து","ஆறு","ஏழு","எட்டு","ஒன்பது"],
    "telugu":   ["సున్నా","ఒకటి","రెండు","మూడు","నాలుగు","ఐదు","ఆరు","ఏడు","ఎనిమిది","తొమ్మిది"],
    "kannada":  ["ಸೊನ್ನೆ","ಒಂದು","ಎರಡು","ಮೂರು","ನಾಲ್ಕು","ಐದು","ಆರು","ಏಳು","ಎಂಟು","ಒಂಬತ್ತು"],
    "bengali":  ["শূন্য","এক","দুই","তিন","চার","পাঁচ","ছয়","সাত","আট","নয়"],
    "gujarati": ["શૂન્ય","એક","બે","ત્રણ","ચાર","પાંચ","છ","સાત","આઠ","નવ"],
}

DECIMAL_POINT_WORD = {
    "hindi": "दशमलव", "marathi": "दशांश", "tamil": "புள்ளி",
    "telugu": "దశాంశం", "kannada": "ದಶಮಾಂಶ", "bengali": "দশমিক",
    "gujarati": "દશાંશ",
}

LETTER_WORDS = {
    "hindi": {
        "A":"ए","B":"बी","C":"सी","D":"डी","E":"ई","F":"एफ","G":"जी","H":"एच",
        "I":"आई","J":"जे","K":"के","L":"एल","M":"एम","N":"एन","O":"ओ","P":"पी",
        "Q":"क्यू","R":"आर","S":"एस","T":"टी","U":"यू","V":"वी","W":"डब्ल्यू",
        "X":"एक्स","Y":"वाई","Z":"जेड"
    },
    "marathi": {
        "A":"ए","B":"बी","C":"सी","D":"डी","E":"ई","F":"एफ","G":"जी","H":"एच",
        "I":"आय","J":"जे","K":"के","L":"एल","M":"एम","N":"एन","O":"ओ","P":"पी",
        "Q":"क्यू","R":"आर","S":"एस","T":"टी","U":"यू","V":"व्ही","W":"डब्ल्यू",
        "X":"एक्स","Y":"वाय","Z":"झेड"
    },
    "tamil": {
        "A":"ஏ","B":"பி","C":"சி","D":"டி","E":"ஈ","F":"எஃப்","G":"ஜி","H":"எச்",
        "I":"ஐ","J":"ஜே","K":"கே","L":"எல்","M":"எம்","N":"என்","O":"ஓ","P":"பி",
        "Q":"க்யூ","R":"ஆர்","S":"எஸ்","T":"டி","U":"யூ","V":"வி","W":"டபுள்யூ",
        "X":"எக்ஸ்","Y":"வை","Z":"செட்"
    },
    "telugu": {
        "A":"ఏ","B":"బి","C":"సి","D":"డి","E":"ఈ","F":"ఎఫ్","G":"జి","H":"హెచ్",
        "I":"ఐ","J":"జే","K":"కే","L":"ఎల్","M":"ఎం","N":"ఎన్","O":"ఓ","P":"పి",
        "Q":"క్యూ","R":"ఆర్","S":"ఎస్","T":"టి","U":"యూ","V":"వి","W":"డబ్ల్యూ",
        "X":"ఎక్స్","Y":"వై","Z":"జెడ్"
    },
    "kannada": {
        "A":"ಏ","B":"ಬಿ","C":"ಸಿ","D":"ಡಿ","E":"ಈ","F":"ಎಫ್","G":"ಜಿ","H":"ಎಚ್",
        "I":"ಐ","J":"ಜೇ","K":"ಕೇ","L":"ಎಲ್","M":"ಎಂ","N":"ಎನ್","O":"ಓ","P":"ಪಿ",
        "Q":"ಕ್ಯೂ","R":"ಆರ್","S":"ಎಸ್","T":"ಟಿ","U":"ಯೂ","V":"ವಿ","W":"ಡಬ್ಲ್ಯೂ",
        "X":"ಎಕ್ಸ್","Y":"ವೈ","Z":"ಜೆಡ್"
    },
    "bengali": {
        "A":"এ","B":"বি","C":"সি","D":"ডি","E":"ই","F":"এফ","G":"জি","H":"এইচ",
        "I":"আই","J":"জে","K":"কে","L":"এল","M":"এম","N":"এন","O":"ও","P":"পি",
        "Q":"কিউ","R":"আর","S":"এস","T":"টি","U":"ইউ","V":"ভি","W":"ডাব্লিউ",
        "X":"এক্স","Y":"ওয়াই","Z":"জেড"
    },
    "gujarati": {
        "A":"એ","B":"બી","C":"સી","D":"ડી","E":"ઈ","F":"એફ","G":"જી","H":"એચ",
        "I":"આઈ","J":"જે","K":"કે","L":"એલ","M":"એમ","N":"એન","O":"ઓ","P":"પી",
        "Q":"ક્યૂ","R":"આર","S":"એસ","T":"ટી","U":"યુ","V":"વી","W":"ડબલ્યુ",
        "X":"એક્સ","Y":"વાય","Z":"ઝેડ"
    },
}

LANG_CODE = {
    "hindi": "hi", "marathi": "mr", "tamil": "ta",
    "telugu": "te", "kannada": "kn", "bengali": "bn", "gujarati": "gu",
}

# NOTE: order matters - more specific patterns (degrees Celsius) must come
# before more generic ones, since regex alternation matches left to right.
PROTECT_PATTERNS = [
    r"\bM\d+\b",
    r"\b\d+(?:\.\d+)?\s?degrees?\s?celsius\b",
    r"\b\d+(?:\.\d+)?\s?degrees?\s?fahrenheit\b",
    r"\b\d+(?:\.\d+)?\s?degrees?\b",
    r"\b\d+(?:\.\d+)?\s?[Nn][Mm]\b",
    r"\b\d+(?:\.\d+)?\s?[Mm][Mm]\b",
    r"\b[A-Za-z]{1,5}-\d+\b",
]


def _build_combined_pattern():
    glossary_terms = sorted(GLOSSARY.keys(), key=len, reverse=True)
    glossary_pattern = "|".join(re.escape(term) for term in glossary_terms)
    all_patterns = PROTECT_PATTERNS + ([glossary_pattern] if glossary_pattern else [])
    return re.compile("(" + "|".join(all_patterns) + ")", re.IGNORECASE)

COMBINED_PATTERN = _build_combined_pattern()


def split_protected(text: str):
    parts = COMBINED_PATTERN.split(text)
    result = []
    for part in parts:
        if part is None or part == "":
            continue
        is_protected = bool(COMBINED_PATTERN.fullmatch(part))
        result.append((part, is_protected))
    return result


def _number_to_words(number_str: str, lang: str) -> str:
    """
    Converts a number to full spoken words. Handles decimals by speaking
    the whole part as a full number, then a 'point' word, then each
    decimal digit spoken individually - e.g. '0.5' -> 'zero point five'.
    """
    if "." in number_str:
        whole_part, frac_part = number_str.split(".", 1)
        whole_words = _number_to_words(whole_part or "0", lang)
        point_word = DECIMAL_POINT_WORD.get(lang, "point")
        digits = DIGIT_WORDS.get(lang)
        if digits:
            frac_words = " ".join(digits[int(d)] for d in frac_part if d.isdigit())
        else:
            frac_words = frac_part
        return f"{whole_words} {point_word} {frac_words}"

    code = LANG_CODE.get(lang)
    if not code:
        return number_str
    try:
        return num_to_word(int(number_str), lang=code)
    except Exception:
        return number_str


def resolve_protected_term(term: str, target_lang: str) -> str:
    lang = target_lang.lower()
    lower_term = term.lower()

    if lower_term in GLOSSARY:
        preferred = GLOSSARY[lower_term].get(lang)
        return preferred if preferred else term

    # Degrees Celsius / Fahrenheit / plain degrees
    match = re.match(r"^(\d+(?:\.\d+)?)\s?degrees?\s?celsius$", term, re.IGNORECASE)
    if match:
        spoken_number = _number_to_words(match.group(1), lang)
        unit_name = UNIT_FULL_NAME["degreescelsius"].get(lang, "degrees celsius")
        return f"{spoken_number} {unit_name}"

    match = re.match(r"^(\d+(?:\.\d+)?)\s?degrees?$", term, re.IGNORECASE)
    if match:
        spoken_number = _number_to_words(match.group(1), lang)
        unit_name = UNIT_FULL_NAME["degrees"].get(lang, "degrees")
        return f"{spoken_number} {unit_name}"

    # Number + unit, e.g. "67NM", "25 Nm", "0.5mm"
    match = re.match(r"^(\d+(?:\.\d+)?)\s?([A-Za-z]+)$", term)
    if match:
        number, unit = match.group(1), match.group(2).lower()
        if unit in UNIT_FULL_NAME:
            spoken_number = _number_to_words(number, lang)
            full_name = UNIT_FULL_NAME[unit].get(lang, unit)
            return f"{spoken_number} {full_name}"

    # Bolt size, e.g. "M8", "M10"
    match = re.match(r"^[Mm](\d+)$", term)
    if match:
        number = match.group(1)
        letter_word = LETTER_WORDS.get(lang, {}).get("M", "M")
        spoken_number = _number_to_words(number, lang)
        return f"{letter_word} {spoken_number}"

    # Generic part code, e.g. "FL-789", "ABC-123"
    match = re.match(r"^([A-Za-z]+)-(\d+)$", term)
    if match:
        letters, number = match.group(1), match.group(2)
        letter_map = LETTER_WORDS.get(lang, {})
        spoken_letters = " ".join(letter_map.get(ch.upper(), ch) for ch in letters)
        spoken_number = _number_to_words(number, lang)
        return f"{spoken_letters} {spoken_number}"

    return term


if __name__ == "__main__":
    samples = [
        "Heat the part to 60 degrees Celsius before fitting the seal.",
        "The clearance must be within 0.5mm of the specified tolerance.",
    ]
    for sample in samples:
        print(f"\nInput: {sample}")
        segments = split_protected(sample)
        for seg, is_protected in segments:
            if is_protected:
                print(f"  [PROTECTED] {seg} -> {resolve_protected_term(seg, 'hindi')}")
            else:
                print(f"  [normal] {seg}")