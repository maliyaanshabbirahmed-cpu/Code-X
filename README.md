# Code X · DocuMind AI

DocuMind AI is a Streamlit app for extracting and exploring information in documents. The first runnable version supports text-searchable PDFs, DOCX, XLSX, CSV, and TXT files. It shows extracted text, previews tables, summarizes numeric columns, and finds keyword-matched excerpts with source labels.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

The app entry point is `app.py`; dependencies are in the root `requirements.txt`. In Streamlit Community Cloud, create a new app and select this repository, the `main` branch, and `app.py`.

## Current limits

- PDF support reads embedded text; scanned pages need OCR and will not yield text yet.
- Evidence search ranks matching excerpts. It does not create AI answers.
- Uploads are read in memory for the current app session and are not saved by this code.
- The local-first storage, OCR, grounded answer, correction, and export workflows in `docs/` remain planned work.

## Privacy and safety

Do not commit personal documents, generated databases, `.env` files, or secrets. Uploaded files are untrusted input; this app parses supported formats and does not execute them. A public deployment means anyone with its URL can use the app and submit files for processing in the hosted runtime.

## Project documents

- [Architecture](docs/ARCHITECTURE.md)
- [Data model](docs/DATA_MODEL.md)
- [Requirements](docs/SRS.md)
- [Test plan](docs/TEST_PLAN.md)
- [User guide](docs/USER_GUIDE.md)
