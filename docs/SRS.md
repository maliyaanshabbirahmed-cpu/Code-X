# Software requirements

## Purpose

Open Code Chat is a Streamlit chatbot with optional text context from user-uploaded files and session-scoped access to previous conversations.

## Chat interface

- Provide one chatbot interface, without the prior document-search, analytics, tables, or extracted-text workspaces.
- Allow starting a new chat and selecting previous chats in the active app session.
- Allow chat messages without any uploaded file.
- Allow multiple file uploads or a ZIP archive containing supported files.
- Extract selectable text from PDF, DOCX, XLSX, XLSM, CSV, and TXT and include bounded context in API requests.
- Treat uploaded text as untrusted reference data. Never execute uploaded content or model-generated code.

## API providers and models

- Provide OpenAI, Groq, OpenRouter, Together AI, and DeepSeek presets through OpenAI-compatible Chat Completions requests.
- Show provider-specific suggested model IDs and allow a custom model ID.
- Require an API key and explicit consent before sending chat history and attached file text to the selected provider.
- Display actionable provider errors when requests fail.

## Security and privacy

- Read uploads in memory. Do not persist uploaded file content, chat history, or API keys.
- Limit ZIP archives to 100 files and 200 MB of expanded contents.
- Keep chat context bounded and indicate supported file types and scanned-PDF OCR limitation.
- Explain that the selected API provider receives messages and attached extracted text, and may charge for API use.

## Nonfunctional requirements

Use bounded API timeouts. Keep the interface responsive on the Streamlit hosted runtime. Report parsing and provider failures with user-facing detail.
