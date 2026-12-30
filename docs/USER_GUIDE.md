# User guide

## Current app

Run `streamlit run app.py` after installing `requirements.txt`. Upload a searchable PDF, DOCX, XLSX, CSV, or TXT file. Use **Find evidence** to locate matching passages, **Tables** to inspect extracted tables and basic numeric summaries, and **Extracted text** to review parser output.

## General chatbot

Open **Chatbot** to have a general conversation with your selected API provider. This mode works even when no file is uploaded. Choose OpenAI, Groq, OpenRouter, Together AI, or DeepSeek in the sidebar, enter that provider's API key, then select a suggested model or choose **Enter a different model ID**. The suggestions include options for speed, cost, or stronger reasoning where available. The app sends your chat messages and recent conversation history; this mode does not read uploaded files or search the web. Clear the conversation to remove its in-app history. Provider API usage may be billed separately from ChatGPT.

## Analytics and data science

1. Open **Analytics** and upload CSV or Excel (`.xlsx` or `.xlsm`) data files.
2. Choose the dataset or worksheet to inspect its rows and columns.
3. Review missing-value counts, numeric descriptive statistics, a chart for a selected numeric column, and a numeric correlation table when multiple numeric columns are available.

Analytics processing happens in memory for the current session. The app does not save the uploaded dataset.

## Optional AI document Q&A

1. Choose an API provider in the sidebar. Paste its API key into the password-masked field and select a suggested model, or enter a model ID available to that provider.
2. Check the document excerpt consent box. This allows retrieved document excerpts to be sent to the selected provider when you submit a question.
3. Open **Ask AI**, choose one uploaded document or **All uploaded files**, enter a question, and select **Ask AI**.
4. Review the answer and displayed source excerpts. If matching evidence was not found, the app returns: “I could not find this information in your uploaded document.”

The key is not saved by the app, but it is received by the Streamlit server during the active session. Provider API usage may be billed separately from ChatGPT. Do not use AI with documents you are not allowed to send to the selected provider. This connector supports the listed OpenAI-compatible Chat Completions providers; a provider's native incompatible API is not supported.

## Limitations

- PDF extraction reads embedded text; scanned pages do not have OCR yet.
- AI evidence retrieval uses keyword matching, not semantic search. It can miss relevant passages when wording differs. It sends only the retrieved excerpts, not every byte of every upload.
- AI citations point to retrieved excerpts, pages, or sheets; review the cited text because model answers may still be incorrect.
- The SQLite storage, OCR, correction, and export workflows remain planned work.
