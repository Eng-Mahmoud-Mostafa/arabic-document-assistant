from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from docqa.app import app
from docqa.index import Index, split_pages
from docqa.loaders import UnreadableDocument, load
from docqa.text import arabic_tokens, normalize, plain_tokens, stem
from eval.run import score

SAMPLES = Path(__file__).parent.parent / "samples"
client = TestClient(app)


def test_spelling_variants_fold_together():
    assert normalize("الإِسْعَافـــات") == normalize("الاسعافات")


def test_pdf_letter_forms_are_repaired():
    assert normalize("ﻣﻜﺘﺒﺔ") == normalize("مكتبة")


def test_stem_joins_related_words_and_keeps_short_ones():
    assert stem(normalize("والمكتبات")) == stem(normalize("مكتبة"))
    assert stem("من") == "من"


def test_passages_never_cross_pages():
    assert {p.page for p in split_pages(["واحد. اثنان.", "ثلاثة."])} == {1, 2}


def test_no_match_returns_nothing():
    assert Index(["تفتح المكتبة صباحا."]).search("طائرة") == []


def test_empty_index_is_safe():
    assert Index([""]).search("مكتبة") == []


@pytest.mark.parametrize("name,data", [("a.pdf", b"not a pdf"), ("a.exe", b"x"), ("a.txt", b"\xff\xfe\xff"), ("a.txt", b"  ")])
def test_bad_files_are_rejected(name, data):
    with pytest.raises(UnreadableDocument):
        load(name, data)


def test_arabic_search_beats_exact_words():
    arabic, exact = score(arabic_tokens), score(plain_tokens)
    assert arabic["first"] > exact["first"]
    assert arabic["first"] / arabic["questions"] >= 0.9


def test_upload_then_ask():
    with open(SAMPLES / "student-handbook.pdf", "rb") as f:
        doc = client.post("/api/documents", files={"file": ("handbook.pdf", f)}).json()
    assert doc["pages"] == 8
    r = client.post("/api/ask", json={"document": doc["document"], "question": "متى تغلق المكتبة؟"})
    assert r.json()["passages"][0]["page"] == 4


def test_api_errors_are_clear():
    assert client.post("/api/documents", files={"file": ("a.pdf", b"junk")}).status_code == 400
    assert client.post("/api/ask", json={"document": "missing", "question": "مكتبة"}).status_code == 404
    assert client.post("/api/ask", json={"document": "x", "question": ""}).status_code == 422
