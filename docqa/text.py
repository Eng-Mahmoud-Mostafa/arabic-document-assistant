"""Arabic text clean-up, tokenising and light stemming."""
from __future__ import annotations

import re
import unicodedata

_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")  # diacritics, tatweel
_WORD = re.compile(r"[^\W_]+", re.UNICODE)
_LETTERS = str.maketrans("أإآٱىؤئة", "اااايويه")
_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")
_SUFFIXES = ("هما", "تها", "تهم", "ته", "ات", "ان", "ون", "ين", "ها", "هم", "يه", "ه", "ي")

STOPWORDS = frozenset("""
في من علي الي عن مع هل ما ماذا متي كم كيف اين اي هو هي هذا هذه ذلك تلك التي الذي ان او ثم قد لا لم لن
كل بعد قبل عند يتم يكون تكون كان كانت بين حتي اذا يمكن يجب على و
the a an of to in is are and or for on at by with what when where how which who does do can
""".split())


def normalize(text: str) -> str:
    """Fold spelling variants. NFKC also repairs presentation-form letters found in PDFs."""
    text = _MARKS.sub("", unicodedata.normalize("NFKC", text))
    return text.translate(_LETTERS).lower()


def stem(word: str) -> str:
    """Strip common affixes, always leaving at least three letters."""
    if len(word) > 4 and word[0] == "و" and not word.startswith("وال"):
        word = word[1:]
    for prefix in _PREFIXES:
        if word.startswith(prefix) and len(word) - len(prefix) >= 3:
            word = word[len(prefix):]
            break
    for suffix in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break
    return word


def plain_tokens(text: str) -> list[str]:
    """Baseline used by the evaluation: exact words, with PDF letter forms repaired."""
    return _WORD.findall(unicodedata.normalize("NFKC", text).lower())


def arabic_tokens(text: str) -> list[str]:
    return [stem(w) for w in _WORD.findall(normalize(text)) if w not in STOPWORDS]
