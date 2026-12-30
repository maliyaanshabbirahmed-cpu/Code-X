# User guide

## Start a chat

Run `streamlit run app.py` after installing `requirements.txt`, or open the deployed app. In the sidebar, choose OpenAI, Groq, OpenRouter, Together AI, or DeepSeek. Enter your API key and pick a suggested model, or select **Enter a different model ID**. Model access depends on your provider account.

Check the consent box before sending. Chat works without attachments. To ask about files, attach supported files in the sidebar. Select multiple files or upload a ZIP archive containing a folder's files. The app reads PDF, DOCX, XLSX, XLSM, CSV, and TXT text. Scanned PDFs need OCR, which is not included.

## Return to a previous chat

Use **Previous chats** in the sidebar to switch between conversations created during the current app session. Select **New chat** to start a separate conversation. A chat keeps its attached text context while the current app session is active. Chats are not saved across a fresh app session.

## Fix an API error

Check that the key belongs to the selected provider, that the model ID is available to your account, and that API access and billing are enabled. The chat displays a short provider error for additional troubleshooting details. Model suggestions are starting points and may vary by account.

## Privacy

The API key is password-masked and is not saved by the app. When you enable consent and send a message, the selected provider receives your chat history and extracted text from files attached to that chat. Files and chat history stay in Streamlit session memory; do not attach content you are not allowed to share with the provider.
