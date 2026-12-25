"""Compares Arabic-aware search with exact-word search. Run: python -m eval.run"""
import json
from pathlib import Path

from docqa.index import Index
from docqa.loaders import load
from docqa.text import arabic_tokens, plain_tokens

ROOT = Path(__file__).parent.parent


def score(tokenize, sample: str = "student-handbook.pdf") -> dict:
    index = Index(load(sample, (ROOT / "samples" / sample).read_bytes()), tokenize)
    first = top3 = 0
    misses = []
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    for item in questions:
        pages = [hit.page for hit in index.search(item["question"])]
        first += pages[:1] == [item["page"]]
        top3 += item["page"] in pages
        if pages[:1] != [item["page"]]:
            misses.append((item["question"], item["page"], pages))
    return {"questions": len(questions), "first": first, "top3": top3, "misses": misses}


if __name__ == "__main__":
    for name, tokenize in (("Exact words", plain_tokens), ("Arabic-aware", arabic_tokens)):
        r = score(tokenize)
        print(f"{name}: first result {r['first']}/{r['questions']}, top three {r['top3']}/{r['questions']}")
        for question, page, got in r["misses"]:
            print(f"  missed: {question} expected page {page}, got {got}")
