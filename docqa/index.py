"""Splits pages into passages and ranks them with BM25."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Callable

from .text import arabic_tokens

_SENTENCE = re.compile(r"(?<=[.!?؟؛])\s+")


@dataclass(frozen=True)
class Passage:
    page: int
    text: str


@dataclass(frozen=True)
class Hit:
    page: int
    text: str
    score: float


def split_pages(pages: list[str], size: int = 60) -> list[Passage]:
    """Group whole sentences into passages of about `size` words; never cross a page."""
    out: list[Passage] = []
    for number, page in enumerate(pages, 1):
        current: list[str] = []
        for sentence in _SENTENCE.split(" ".join(page.split())):
            if current and len(" ".join([*current, sentence]).split()) > size:
                out.append(Passage(number, " ".join(current)))
                current = []
            if sentence:
                current.append(sentence)
        if current:
            out.append(Passage(number, " ".join(current)))
    return out


class Index:
    def __init__(self, pages: list[str], tokenize: Callable[[str], list[str]] = arabic_tokens,
                 k1: float = 1.5, b: float = 0.75) -> None:
        self.passages = split_pages(pages)
        self._tokenize, self._k1, self._b = tokenize, k1, b
        self._counts = [Counter(tokenize(p.text)) for p in self.passages]
        self._lengths = [sum(c.values()) for c in self._counts]
        self._average = (sum(self._lengths) / len(self._lengths) if self._lengths else 0) or 1
        self._found_in = Counter(term for c in self._counts for term in c)

    def search(self, question: str, limit: int = 3) -> list[Hit]:
        """Best passages first. Empty when no meaningful word matches."""
        terms, n, hits = set(self._tokenize(question)), len(self.passages), []
        for passage, counts, length in zip(self.passages, self._counts, self._lengths):
            score = 0.0
            for term in terms & counts.keys():
                df, tf = self._found_in[term], counts[term]
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                score += idf * tf * (self._k1 + 1) / (tf + self._k1 * (1 - self._b + self._b * length / self._average))
            if score > 0:
                hits.append(Hit(passage.page, passage.text, round(score, 3)))
        return sorted(hits, key=lambda h: -h.score)[:limit]
