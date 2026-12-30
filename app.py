from __future__ import annotations

import hashlib
import io
import zipfile
from pathlib import Path
from uuid import uuid4

import pandas as pd
import streamlit as st

from documind.llm.grounded_qa import answer_general_chat


st.set_page_config(page_title="Open Code Chat", page_icon="✦", layout="wide")
st.markdown(
    """<style>
    .block-container { max-width: 1120px; padding-top: 2.2rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] { border-right: 1px solid rgba(128,128,128,.18); }
    [data-testid="stChatMessage"] { border: 1px solid rgba(128,128,128,.16); border-radius: 16px; padding: .7rem 1rem; }
    div.stButton > button { border-radius: 10px; }
    </style>""",
    unsafe_allow_html=True,
)


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".xlsm", ".csv", ".txt"}
PROVIDER_URLS = {
    "OpenAI": "",
    "Groq": "https://api.groq.com/openai/v1",
    "OpenRouter": "https://openrouter.ai/api/v1",
    "Together AI": "https://api.together.ai/v1",
    "DeepSeek": "https://api.deepseek.com",
}
MODEL_SUGGESTIONS = {
    "OpenAI": [
        ("Fast and lower cost", "gpt-6-luna"),
        ("Balanced", "gpt-6.2-sol"),
        ("Advanced reasoning", "gpt-6.3-astra"),
    ],
    "Groq": [
        ("Fast", "llama-3.1-8b-instant"),
        ("More capable", "llama-3.3-70b-versatile"),
    ],
    "OpenRouter": [("Automatic model selection", "openrouter/auto")],
    "Together AI": [("Fast general purpose", "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast")],
    "DeepSeek": [
        ("Fast general purpose", "deepseek-flash"),
        ("Advanced reasoning", "deepseek-v4-pro"),
    ],
}


def extract_bytes(name: str, raw: bytes) -> tuple[str, str | None]:
    """Extract searchable text from one supported in-memory file."""
    suffix = Path(name).suffix.lower()
    try:
        if suffix == ".txt":
            return raw.decode("utf-8-sig", errors="replace"), None
        if suffix == ".csv":
            frame = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", nrows=100_000)
            return frame.to_csv(index=False), None
        if suffix in {".xlsx", ".xlsm"}:
            workbook = pd.read_excel(io.BytesIO(raw), sheet_name=None, nrows=100_000)
            text = "\n\n".join(
                f"Sheet: {sheet}\n{frame.to_csv(index=False)}" for sheet, frame in workbook.items()
            )
            return text, None
        if suffix == ".pdf":
            import fitz

            pages = []
            with fitz.open(stream=raw, filetype="pdf") as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    pages.append(f"[Page {page_number}]\n{page.get_text()}")
            return "\n\n".join(pages), None
        if suffix == ".docx":
            from docx import Document

            document = Document(io.BytesIO(raw))
            paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
            tables = []
            for index, table in enumerate(document.tables, start=1):
                rows = [[cell.text for cell in row.cells] for row in table.rows]
                if rows:
                    tables.append(f"Table {index}:\n" + "\n".join(" | ".join(row) for row in rows))
            return "\n\n".join([*paragraphs, *tables]), None
    except Exception as exc:
        return "", f"Could not read {name}: {exc}"
    return "", f"Unsupported file type: {suffix or '(no extension)'}"


def unpack_upload(upload) -> tuple[list[tuple[str, bytes]], str | None]:
    """Return one file or supported files in a ZIP archive, without writing to disk."""
    name = upload.name
    raw = upload.getvalue()
    if Path(name).suffix.lower() != ".zip":
        return [(name, raw)], None
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = [item for item in archive.infolist() if not item.is_dir()]
            if len(members) > 100:
                return [], f"{name} contains too many files (maximum 100)."
            total_size = sum(item.file_size for item in members)
            if total_size > 200_000_000:
                return [], f"{name} expands beyond the 200 MB limit."
            contents = []
            for item in members:
                member_name = item.filename.replace("\\", "/").split("/")[-1]
                if Path(member_name).suffix.lower() in SUPPORTED_EXTENSIONS:
                    contents.append((member_name, archive.read(item)))
            if not contents:
                return [], f"No supported files were found in {name}."
            return contents, None
    except (zipfile.BadZipFile, OSError) as exc:
        return [], f"Could not open {name}: {exc}"


if "chat_sessions" not in st.session_state:
    first_id = uuid4().hex
    st.session_state.chat_sessions = {
        first_id: {"title": "New chat", "messages": [], "documents": {}}
    }
    st.session_state.active_chat_id = first_id

with st.sidebar:
    st.markdown("## ✦ Open Code Chat")
    st.caption("Your files and conversations stay in this app session.")
    if st.button("＋  New chat", use_container_width=True):
        new_id = uuid4().hex
        st.session_state.chat_sessions[new_id] = {
            "title": "New chat", "messages": [], "documents": {}
        }
        st.session_state.active_chat_id = new_id
        st.session_state.chat_history_picker = new_id
        st.rerun()

    chat_ids = list(st.session_state.chat_sessions)
    active_id = st.session_state.active_chat_id
    if active_id not in st.session_state.chat_sessions:
        active_id = chat_ids[-1]
        st.session_state.active_chat_id = active_id
    selected_chat_id = st.selectbox(
        "Previous chats",
        chat_ids,
        index=chat_ids.index(active_id),
        format_func=lambda chat_id: st.session_state.chat_sessions[chat_id]["title"],
        key="chat_history_picker",
    )
    st.session_state.active_chat_id = selected_chat_id
    active_chat = st.session_state.chat_sessions[selected_chat_id]

    st.divider()
    st.markdown("### Attach files")
    uploads = st.file_uploader(
        "Choose files or a ZIP folder",
        type=["pdf", "docx", "xlsx", "xlsm", "csv", "txt", "zip"],
        accept_multiple_files=True,
        key=f"uploads_{selected_chat_id}",
        help="Select multiple files, or upload a ZIP archive containing supported files."
    )
    upload_errors = []
    for upload in uploads or []:
        files, unpack_error = unpack_upload(upload)
        if unpack_error:
            upload_errors.append(unpack_error)
            continue
        for filename, raw in files:
            digest = hashlib.sha256(raw).hexdigest()
            if digest in active_chat["documents"]:
                continue
            text, error = extract_bytes(filename, raw)
            if error:
                upload_errors.append(error)
            elif text.strip():
                active_chat["documents"][digest] = {"name": filename, "text": text}
            else:
                upload_errors.append(f"No readable text was found in {filename}.")
    for error in upload_errors:
        st.warning(error)
    if active_chat["documents"]:
        st.caption("Attached to this chat")
        for document in active_chat["documents"].values():
            st.markdown(f"📎 `{document['name']}`")
        if st.button("Remove attached files", use_container_width=True):
            active_chat["documents"] = {}
            st.rerun()

    st.divider()
    st.markdown("### AI provider")
    provider = st.selectbox("Provider", list(PROVIDER_URLS), key="provider")
    api_key = st.text_input("API key", type="password", help="Used for this active session; it is not saved by the app.")
    model_choices = [f"{purpose} — {model_id}" for purpose, model_id in MODEL_SUGGESTIONS[provider]]
    model_choices.append("Enter a different model ID")
    selected_model = st.selectbox("Suggested model", model_choices, key=f"models_{provider}")
    if selected_model == "Enter a different model ID":
        model = st.text_input("Custom model ID")
    else:
        model = MODEL_SUGGESTIONS[provider][model_choices.index(selected_model)][1]
    st.caption("Suggestions are starting points. Model access depends on your provider account.")
    consent = st.checkbox("I agree to send my chat and attached file text to this provider when I send a message.")
    st.caption("The provider may charge for API use. Uploaded files and chat history are held in this active app session.")


header_left, header_right = st.columns([5, 1])
with header_left:
    st.title("Open Code Chat")
    st.caption("Ask a question, attach files for context, or return to a previous chat.")
with header_right:
    st.markdown("<div style='text-align:right;padding-top:1.3rem'>✦ &nbsp; AI chat</div>", unsafe_allow_html=True)

if active_chat["documents"]:
    file_names = ", ".join(document["name"] for document in active_chat["documents"].values())
    st.info(f"Using attached context: {file_names}")

if not active_chat["messages"]:
    with st.container(border=True):
        st.markdown("### Start a conversation")
        st.write("Ask anything. Attach a file or ZIP folder if you want the chat to use your material.")
        st.caption("Supported files: PDF, DOCX, XLSX, XLSM, CSV, and TXT. Scanned PDFs need selectable text; OCR is not included.")

for message in active_chat["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Message Open Code Chat…")
if prompt:
    if not api_key.strip():
        st.warning("Add an API key in the sidebar to send a message.")
    elif not model.strip():
        st.warning("Choose a suggested model or enter a model ID.")
    elif not consent:
        st.warning("Check the consent box before sending chat and attached file text to the provider.")
    else:
        active_chat["messages"].append({"role": "user", "content": prompt})
        if active_chat["title"] == "New chat":
            active_chat["title"] = prompt[:48] + ("…" if len(prompt) > 48 else "")
        documents = {
            document["name"]: document["text"]
            for document in active_chat["documents"].values()
        }
        try:
            with st.spinner("Thinking…"):
                response = answer_general_chat(
                    api_key=api_key,
                    model=model,
                    messages=active_chat["messages"][-20:],
                    base_url=PROVIDER_URLS[provider],
                    documents=documents,
                )
            active_chat["messages"].append({"role": "assistant", "content": response})
        except Exception as exc:
            active_chat["messages"].append({
                "role": "assistant",
                "content": f"The request failed for **{provider}**. Check that the API key and model ID match your provider, then try again.\n\nProvider error: `{str(exc)[:500]}`",
            })
        st.rerun()
