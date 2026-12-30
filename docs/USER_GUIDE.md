# User guide

## Current app

Run `streamlit run app.py` after installing `requirements.txt`. Upload a searchable PDF, DOCX, XLSX, CSV, or TXT file. Use **Find evidence** to locate matching passages, **Tables** to inspect extracted tables and basic numeric summaries, and **Extracted text** to review parser output.

## General chatbot

Open **Chatbot** to have a general conversation with the OpenAI API. This mode works even when no file is uploaded. Enter an API key and model in the sidebar and enable the chatbot consent checkbox. The app sends your chat messages and recent conversation history; this mode does not read uploaded files or search the web. Clear the conversation to remove its in-app history. API usage may be billed separately from ChatGPT.

## Optional AI document Q&A

1. Paste an OpenAI API key into the password-masked field in the sidebar and enter a model available to your account (default: `gpt-6-luna`).
2. Check the consent box. This allows retrieved document excerpts to be sent to OpenAI when you submit a question.
3. Open **Ask AI**, choose one uploaded document or **All uploaded files**, enter a question, and select **Ask AI**.
4. Review the answer and displayed source excerpts. If matching evidence was not found, the app returns: “I could not find this information in your uploaded document.”

The key is not saved by the app, but it is received by the Streamlit server during the active session. OpenAI API usage may be billed separately from ChatGPT. Do not use AI with documents you are not allowed to send to OpenAI.

## Limitations

- PDF extraction reads embedded text; scanned pages do not have OCR yet.
- AI evidence retrieval uses keyword matching, not semantic search. It can miss relevant passages when wording differs. It sends only the retrieved excerpts, not every byte of every upload.
- AI citations point to retrieved excerpts, pages, or sheets; review the cited text because model answers may still be incorrect.
- The SQLite storage, OCR, correction, and export workflows remain planned work.
