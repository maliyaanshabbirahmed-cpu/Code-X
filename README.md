# Open Code Chat

Open Code Chat is a focused chatbot. Choose an API provider and suggested model, attach files or a ZIP folder for context, and return to previous chats from the sidebar.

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

## What it supports

- Provider presets: OpenAI, Groq, OpenRouter, Together AI, and DeepSeek.
- Suggested models for each provider and a custom model ID option.
- Chat without uploads, or with text extracted from PDF, DOCX, XLSX, XLSM, CSV, and TXT.
- Multiple file attachments or a ZIP archive containing supported files.
- Previous chat selection while the current app session is active.
- Provider error details in the chat to help troubleshoot API keys, model IDs, and account access.

Scanned PDFs need OCR, which is not included. API use may be billed by the provider. Chat sessions and file text are held in the active Streamlit session and are not saved by this app.

## Privacy and safety

The API key field is password-masked and the app does not persist the key, but Streamlit Cloud receives it for the active session. Chat messages and attached file text go to the selected provider only after you enter a key, enable consent, and send a message. Do not attach content you are not allowed to share with the provider. A public deployment can be used by anyone with its URL.

## Project documents

- [Architecture](docs/ARCHITECTURE.md)
- [Data model](docs/DATA_MODEL.md)
- [Requirements](docs/SRS.md)
- [Test plan](docs/TEST_PLAN.md)
- [User guide](docs/USER_GUIDE.md)
