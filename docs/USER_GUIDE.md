# User guide

## Current app

Run `streamlit run app.py` after installing `requirements.txt`. Upload a searchable PDF, DOCX, XLSX, CSV, or TXT file. Use **Find evidence** to locate matching passages, **Tables** to inspect extracted tables and basic numeric summaries, and **Extracted text** to review parser output.

## General chatbot

Open **Chatbot** to have a general conversation with your selected API provider. This mode works even when no file is uploaded. Choose OpenAI or **Other OpenAI-compatible API**, enter the API key and model, and for another provider enter its base URL. Providers such as Groq, OpenRouter, Together AI, and DeepSeek offer compatible endpoints. The app sends your chat messages and recent conversation history; this mode does not read uploaded files or search the web. Clear the conversation to remove its in-app history. Provider API usage may be billed separately from ChatGPT.

## Optional AI document Q&A

1. Choose an API provider in the sidebar. For another OpenAI-compatible API, enter its base URL. Paste its API key into the password-masked field and enter a model available to that provider (default: `gpt-6-luna`).
2. Check the document excerpt consent box. This allows retrieved document excerpts to be sent to the selected provider when you submit a question.
3. Open **Ask AI**, choose one uploaded document or **All uploaded files**, enter a question, and select **Ask AI**.
4. Review the answer and displayed source excerpts. If matching evidence was not found, the app returns: “I could not find this information in your uploaded document.”

The key is not saved by the app, but it is received by the Streamlit server during the active session. Provider API usage may be billed separately from ChatGPT. Do not use AI with documents you are not allowed to send to the selected provider. This connector supports OpenAI-compatible Chat Completions APIs; a provider's native incompatible API is not supported.

## Limitations

- PDF extraction reads embedded text; scanned pages do not have OCR yet.
- AI evidence retrieval uses keyword matching, not semantic search. It can miss relevant passages when wording differs. It sends only the retrieved excerpts, not every byte of every upload.
- AI citations point to retrieved excerpts, pages, or sheets; review the cited text because model answers may still be incorrect.
- The SQLite storage, OCR, correction, and export workflows remain planned work.
