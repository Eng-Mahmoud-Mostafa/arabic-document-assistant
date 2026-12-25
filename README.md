# Arabic document assistant

Upload an Arabic PDF, ask a question, and see the matching passages with their page numbers. It runs on your own computer and needs no API key.

It finds and quotes passages. It does not write new answers, so everything it shows comes from your document.

![The app answers a question about booking a study room and cites page 4](docs/screenshot.jpg)

## Why Arabic search is hard

The same word can be written many ways: with or without hamza, with diacritics, or with letters attached for "the", "and" or "his". PDFs often store Arabic in special letter shapes that ordinary search cannot match. This project repairs the text, joins related word forms, and ranks passages with BM25.

## Does it help?

| Search method | Right page first | Right page in top three |
| --- | --- | --- |
| Exact words | 19 of 24 | 21 of 24 |
| Arabic-aware | 23 of 24 | 23 of 24 |

This is a small test: 24 questions about an invented eight-page student handbook, both written for this project. The word rules were adjusted once after seeing the results, so expect lower scores on new documents. Run it with `python -m eval.run`.

**Known miss:** "how many books can I borrow?" fails because Arabic plurals such as كتاب and كتب change inside the word, and the rules only handle beginnings and endings.

## Run it

Needs Python 3.10 or newer.

```
pip install -r requirements.txt
python -m uvicorn docqa.app:app
```

Open http://127.0.0.1:8000 and upload `samples/student-handbook.pdf`.

## Tests

```
pip install -r requirements-dev.txt
python -m pytest
```

## Limits

- Scanned PDFs have no text to search. They need OCR first.
- Documents stay in memory and are lost when the app stops.
- There are no user accounts, so do not put it on a public server as it is.

## Next steps

- Add meaning-based search to catch different wording
- Test with real public documents
- Write short answers from the passages, still citing pages
