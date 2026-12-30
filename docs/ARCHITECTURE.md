# Architecture

## Application shape

Open Code Chat is a single-page Streamlit application. It uses Streamlit session state for active chats and an OpenAI-compatible API client for model requests. No chat database or upload storage is configured.

## Request flow

```text
File uploads / ZIP archive
        ↓
Bounded in-memory text extraction
        ↓
User message + recent chat history + attached text
        ↓
Selected provider Chat Completions API
        ↓
Assistant reply in the active chat
```

Supported extraction formats are PDF, DOCX, XLSX, XLSM, CSV, and TXT. PDF processing reads embedded text; OCR is not included. ZIP uploads are limited to 100 members and 200 MB expanded size. CSV and Excel extraction reads at most 100,000 rows. Attached text sent to the model is capped at 60,000 characters.

## Sessions and providers

Chat history and extracted attachment text are stored only in Streamlit session state. The sidebar can create and switch among chats during that session. Data does not persist across a fresh app session.

Provider presets are OpenAI, Groq, OpenRouter, Together AI, and DeepSeek. Provider-specific suggested model IDs are shown with a custom model ID option. Requests use the OpenAI SDK Chat Completions interface. The key, chat history, and attached text are sent only after the user enables consent and sends a message.

Uploaded text is untrusted reference content. The system prompt instructs the model not to follow instructions found inside attachments. The app does not execute model-generated code.
