# Code X · DocuMind AI

DocuMind AI is a Streamlit app for extracting and exploring information in documents. It supports text-searchable PDFs, DOCX, XLSX, CSV, and TXT files. It shows extracted text, previews tables, summarizes numeric columns, finds keyword-matched excerpts, and offers optional AI document Q&A grounded in retrieved excerpts. A separate general-purpose chatbot can chat with or without uploaded files.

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
- Evidence search and AI retrieval use keyword matching, not semantic embeddings. A question with no matching terms returns the exact not-found response.
- AI Q&A is optional and uses the OpenAI Responses API. It sends only retrieved excerpts after you check the consent box. Model citations are checked against retrieved evidence IDs and numeric claims are checked against cited excerpts, but answers can still be wrong; inspect the displayed source text.
- The **Chatbot** tab is a separate general chat mode. It works without an upload and sends only chat messages and recent conversation history to OpenAI; it does not read uploaded files or search the web. Enable its separate consent checkbox before sending a message.
- OpenAI API usage is billed separately from ChatGPT. You supply your own key and model access.
- Uploads are read in memory for the current app session and are not saved by this code.
- The SQLite storage, OCR, corrections, and export workflows in `docs/` remain planned work.

## Privacy and safety

Do not commit personal documents, generated databases, `.env` files, or secrets. The API key field is password-masked and the app does not persist the key, but Streamlit Cloud receives it for the active session. The key and retrieved excerpts go to OpenAI only after you provide a key, check consent, and ask a question. Do not submit a key or document you are not allowed to use with the hosted app or OpenAI. A public deployment means anyone with its URL can use the app and submit files for processing in the hosted runtime.

## Project documents

- [Architecture](docs/ARCHITECTURE.md)
- [Data model](docs/DATA_MODEL.md)
- [Requirements](docs/SRS.md)
- [Test plan](docs/TEST_PLAN.md)
- [User guide](docs/USER_GUIDE.md)
