from __future__ import annotations

import io
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from documind.llm.grounded_qa import answer_from_evidence, answer_general_chat, retrieve_evidence


st.set_page_config(page_title="DocuMind AI", page_icon="📄", layout="wide")


def extract_upload(upload) -> tuple[str, dict[str, pd.DataFrame], str | None]:
    """Read supported files in memory and return text, tables, and an error."""
    name = upload.name
    suffix = Path(name).suffix.lower()
    raw = upload.getvalue()
    tables: dict[str, pd.DataFrame] = {}
    try:
        if suffix == ".txt":
            return raw.decode("utf-8-sig", errors="replace"), tables, None
        if suffix == ".csv":
            frame = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", nrows=100_000)
            tables[name] = frame
            return frame.to_csv(index=False), tables, None
        if suffix in {".xlsx", ".xlsm"}:
            workbook = pd.read_excel(io.BytesIO(raw), sheet_name=None, nrows=100_000)
            for sheet, frame in workbook.items():
                tables[f"{name} · {sheet}"] = frame
            text = "\n\n".join(f"Sheet: {sheet}\n{frame.to_csv(index=False)}" for sheet, frame in workbook.items())
            return text, tables, None
        if suffix == ".pdf":
            import fitz

            pages = []
            with fitz.open(stream=raw, filetype="pdf") as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    pages.append(f"[Page {page_number}]\n{page.get_text()}")
            return "\n\n".join(pages), tables, None
        if suffix == ".docx":
            from docx import Document

            document = Document(io.BytesIO(raw))
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            table_sections = []
            for index, table in enumerate(document.tables, start=1):
                rows = [[cell.text for cell in row.cells] for row in table.rows]
                if rows:
                    header, *body = rows
                    tables[f"{name} · Table {index}"] = pd.DataFrame(body, columns=header)
                    table_sections.append(
                        f"Table {index}:\n" + "\n".join(" | ".join(row) for row in rows)
                    )
            return "\n\n".join([*paragraphs, *table_sections]), tables, None
    except Exception as exc:  # Keep one malformed upload from blocking the rest.
        return "", {}, f"Could not read {name}: {exc}"
    return "", {}, f"Unsupported file type: {suffix or '(no extension)'}"


def find_evidence(text: str, question: str, limit: int = 6) -> list[tuple[int, str]]:
    terms = [word.lower() for word in re.findall(r"[\w'-]+", question) if len(word) > 2]
    chunks = re.split(r"(?<=[.!?])\s+|\n+", text)
    ranked = []
    for index, chunk in enumerate(chunks):
        clean = " ".join(chunk.split())
        if not clean:
            continue
        score = sum(clean.lower().count(term) for term in terms)
        if score:
            ranked.append((score, index + 1, clean))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return [(line, content) for _, line, content in ranked[:limit]]


st.title("📄 DocuMind AI")
st.caption("One workspace for document search, AI chat, and data analysis.")
with st.container(border=True):
    st.markdown("**Choose a workspace**")
    guide_columns = st.columns(3)
    guide_columns[0].markdown("**Documents**  \nFind evidence, ask grounded questions, and inspect extracted text.")
    guide_columns[1].markdown("**Chatbot**  \nChat with an API model even when no file is uploaded.")
    guide_columns[2].markdown("**Analytics**  \nUpload CSV or Excel data for statistics and charts.")

with st.sidebar:
    st.header("Your documents")
    uploads = st.file_uploader(
        "Choose files",
        type=["pdf", "docx", "xlsx", "xlsm", "csv", "txt"],
        accept_multiple_files=True,
        help="Files are read in memory for this session. This starter does not save uploads.",
    )
    st.subheader("AI settings")
    provider_urls = {
        "OpenAI": "",
        "Groq": "https://api.groq.com/openai/v1",
        "OpenRouter": "https://openrouter.ai/api/v1",
        "Together AI": "https://api.together.ai/v1",
        "DeepSeek": "https://api.deepseek.com",
    }
    api_provider = st.selectbox(
        "API provider",
        list(provider_urls),
        help="Select a provider with an OpenAI-compatible Chat Completions API. Use its API key and model name.",
    )
    ai_api_key = st.text_input(
        "API key",
        type="password",
        help="Used only for AI requests from this active session. It is not written into the repository.",
    )
    ai_base_url = provider_urls[api_provider]
    model_suggestions = {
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
    suggestion_labels = [f"{purpose} — {model_id}" for purpose, model_id in model_suggestions[api_provider]]
    suggestion_labels.append("Enter a different model ID")
    selected_model_suggestion = st.selectbox("Suggested model", suggestion_labels, key="suggested_model")
    selected_index = suggestion_labels.index(selected_model_suggestion)
    if selected_index < len(model_suggestions[api_provider]):
        ai_model = model_suggestions[api_provider][selected_index][1]
    else:
        ai_model = st.text_input("Custom model ID", help="Use a model ID enabled for your selected API provider.")
    st.caption("Suggestions are starting points. Model access depends on your provider account.")
    ai_consent = st.checkbox(
        "I agree to send retrieved document excerpts to the selected API provider when I click Ask AI.",
        value=False,
    )
    chat_consent = st.checkbox(
        "I agree to send my chatbot messages to the selected API provider when I send them.",
        value=False,
    )
    st.caption("API usage may be billed by your selected provider. Use AI only with messages and documents you are allowed to share with that provider. The key is not saved by this app.")
    st.divider()
    st.caption("Supported now: searchable PDF text, DOCX text and tables, XLSX, CSV, and TXT. Scanned PDF OCR is not included yet.")

if not uploads:
    st.info("Upload a document to get started.")
    st.markdown("You can use the **Chatbot** tab without uploading a file. Upload a PDF with selectable text, a spreadsheet, a Word document, or a plain text file to explore documents.")

documents: dict[str, dict] = {}
for upload in uploads or []:
    text, tables, error = extract_upload(upload)
    documents[upload.name] = {"text": text, "tables": tables, "error": error}

errors = [doc["error"] for doc in documents.values() if doc["error"]]
for error in errors:
    st.warning(error)

usable = [name for name, doc in documents.items() if not doc["error"]]

tab_ask, tab_ai, tab_chat, tab_analytics, tab_tables, tab_text = st.tabs(["🔎 Find evidence", "✨ Ask AI", "💬 Chatbot", "📈 Analytics", "📊 Tables", "📃 Extracted text"])
with tab_ask:
    if not usable:
        st.info("Upload a supported file to search its text.")
    else:
        st.subheader("Find evidence in your files")
        selected = st.selectbox("Search within", ["All files", *usable])
        question = st.text_input("What are you looking for?", placeholder="e.g. invoice total, project deadline, monthly revenue")
        if question.strip():
            targets = usable if selected == "All files" else [selected]
            results = []
            for name in targets:
                for line, excerpt in find_evidence(documents[name]["text"], question):
                    results.append((name, line, excerpt))
            if results:
                st.caption(f"Found {len(results)} matching excerpt(s). Results are keyword matches, with source locations where available.")
                for name, line, excerpt in results:
                    with st.container(border=True):
                        st.markdown(f"**{name} · excerpt {line}**")
                        st.write(excerpt[:1200])
            else:
                st.info("No matching text was found. Try fewer or different keywords.")
        else:
            st.caption("This tab shows keyword matches. For a generated explanation grounded in excerpts, use Ask AI.")

with tab_ai:
    if not usable:
        st.info("Upload a supported file to use document-grounded AI Q&A. Use the Chatbot tab for chat without a file.")
    else:
        st.subheader("Ask about an uploaded document")
        st.caption("AI receives only relevant excerpts retrieved from the selected document(s). It does not use web search.")
        ai_document = st.selectbox("Documents for this question", ["All uploaded files", *usable], key="ai_document")
        if st.session_state.get("documind_qa_document") != ai_document:
            st.session_state["documind_qa_document"] = ai_document
            st.session_state["documind_qa_history"] = []
        if st.button("Clear AI conversation", key="clear_ai_conversation"):
            st.session_state["documind_qa_history"] = []
            st.rerun()
        with st.form("document_question_form", clear_on_submit=True):
            ai_question = st.text_input("Question", placeholder="What is the quarter total?")
            ask_ai = st.form_submit_button("Ask AI")
        if ask_ai:
            if not ai_question.strip():
                st.warning("Enter a question first.")
            elif not ai_api_key.strip():
                st.warning("Paste an API key in the sidebar to use AI Q&A.")
            elif not ai_consent:
                st.warning("Check the document excerpt consent box in the sidebar before asking AI.")
            else:
                ai_sources = (
                    {name: documents[name]["text"] for name in usable}
                    if ai_document == "All uploaded files"
                    else {ai_document: documents[ai_document]["text"]}
                )
                evidence = retrieve_evidence(ai_sources, ai_question)
                if not evidence:
                    st.session_state.setdefault("documind_qa_history", []).append(
                        {"question": ai_question, "answer": "I could not find this information in your uploaded document.", "sources": []}
                    )
                else:
                    try:
                        with st.spinner("Checking the retrieved excerpts..."):
                            answer, cited = answer_from_evidence(
                                api_key=ai_api_key,
                                model=ai_model,
                                question=ai_question,
                                evidence=evidence,
                                base_url=ai_base_url,
                            )
                        st.session_state.setdefault("documind_qa_history", []).append(
                            {"question": ai_question, "answer": answer, "sources": cited}
                        )
                    except Exception:
                        st.error("The AI request failed. Check the API key, model name, network connection, and API account billing, then try again.")
        for exchange in st.session_state.get("documind_qa_history", []):
            with st.chat_message("user"):
                st.write(exchange["question"])
            with st.chat_message("assistant"):
                st.write(exchange["answer"])
                if exchange["sources"]:
                    st.caption("Evidence used:")
                    for source in exchange["sources"]:
                        st.markdown(f"- **{source.source} · [{source.evidence_id}]** {source.text}")

with tab_chat:
    st.subheader("General chatbot")
    st.caption("Works with or without an uploaded file. This mode does not read your uploaded files or search the web.")
    if st.button("Clear chatbot conversation", key="clear_general_chat"):
        st.session_state["general_chat_history"] = []
        st.rerun()
    for message in st.session_state.get("general_chat_history", []):
        with st.chat_message(message["role"]):
            st.write(message["content"])
    chat_prompt = st.chat_input("Message the chatbot", key="general_chat_input")
    if chat_prompt:
        if not ai_api_key.strip():
            st.warning("Paste an API key in the sidebar to use the chatbot.")
        elif not chat_consent:
            st.warning("Check the chatbot message consent box in the sidebar before sending.")
        else:
            history = st.session_state.get("general_chat_history", [])
            request_messages = [*history, {"role": "user", "content": chat_prompt}]
            try:
                with st.spinner("Thinking..."):
                    chat_answer = answer_general_chat(
                        api_key=ai_api_key,
                        model=ai_model,
                        messages=request_messages,
                        base_url=ai_base_url,
                    )
                st.session_state["general_chat_history"] = [
                    *request_messages,
                    {"role": "assistant", "content": chat_answer},
                ]
                st.rerun()
            except Exception:
                st.error("The chatbot request failed. Check the API key, model name, network connection, and API account billing, then try again.")

with tab_analytics:
    st.subheader("Analytics and data science")
    st.caption("Upload CSV or Excel data to inspect distributions, missing values, descriptive statistics, and numeric correlations.")
    analytics_uploads = st.file_uploader(
        "Upload data files",
        type=["csv", "xlsx", "xlsm"],
        accept_multiple_files=True,
        key="analytics_file_uploader",
        help="Files are analyzed in memory for this session and are not saved by the app.",
    )
    analytics_datasets = []
    if analytics_uploads:
        for upload in analytics_uploads:
            _, extracted_tables, upload_error = extract_upload(upload)
            if upload_error:
                st.warning(upload_error)
            analytics_datasets.extend((label, frame) for label, frame in extracted_tables.items())
    if not analytics_datasets:
        st.info("Upload a CSV or Excel file to begin data analysis.")
    else:
        dataset_names = [label for label, _ in analytics_datasets]
        selected_dataset = st.selectbox("Choose a dataset or worksheet", dataset_names, key="analytics_dataset")
        frame = analytics_datasets[dataset_names.index(selected_dataset)][1]
        metric_rows, metric_columns = st.columns(2)
        metric_rows.metric("Rows", f"{len(frame):,}")
        metric_columns.metric("Columns", f"{len(frame.columns):,}")
        st.dataframe(frame, use_container_width=True, hide_index=True)

        missing = frame.isna().sum()
        missing_frame = missing[missing > 0].rename("Missing values").to_frame()
        if missing_frame.empty:
            st.success("No missing values found in this dataset.")
        else:
            st.markdown("#### Missing values")
            st.dataframe(missing_frame, use_container_width=True)

        numeric = frame.select_dtypes(include="number")
        if numeric.empty:
            st.info("This dataset has no numeric columns for statistical summaries or correlations.")
        else:
            st.markdown("#### Descriptive statistics")
            st.dataframe(numeric.describe().T, use_container_width=True)
            st.markdown("#### Numeric distributions")
            selected_numeric = st.selectbox("Column to chart", list(numeric.columns), key="analytics_numeric_column")
            values = numeric[selected_numeric].dropna()
            if not values.empty:
                bins = pd.cut(values, bins=min(20, max(1, values.nunique()))).value_counts(sort=False)
                st.bar_chart(bins)
            if len(numeric.columns) > 1:
                st.markdown("#### Correlations")
                st.dataframe(numeric.corr(), use_container_width=True)

with tab_tables:
    all_tables = [(name, label, frame) for name, doc in documents.items() for label, frame in doc["tables"].items()]
    if not all_tables:
        st.info("Upload a spreadsheet or document containing tables to inspect them here.")
    else:
        table_label = st.selectbox("Choose a table", [f"{name} — {label}" for name, label, _ in all_tables])
        _, _, frame = all_tables[[f"{name} — {label}" for name, label, _ in all_tables].index(table_label)]
        st.dataframe(frame, use_container_width=True, hide_index=True)
        numeric = frame.select_dtypes(include="number")
        if not numeric.empty:
            column = st.selectbox("Summarize numeric column", list(numeric.columns))
            values = numeric[column].dropna()
            if not values.empty:
                c1, c2, c3 = st.columns(3)
                c1.metric("Total", f"{values.sum():,.2f}")
                c2.metric("Average", f"{values.mean():,.2f}")
                c3.metric("Rows with values", f"{len(values):,}")
                st.bar_chart(numeric[[column]].dropna())

with tab_text:
    if not usable:
        st.info("Upload a supported file to inspect its extracted text.")
    else:
        source = st.selectbox("Choose a file", usable, key="text_source")
        extracted = documents[source]["text"]
        st.caption(f"{len(extracted):,} characters extracted")
        st.text_area("Extracted text", extracted[:100_000], height=480, label_visibility="collapsed")
        if len(extracted) > 100_000:
            st.caption("Preview limited to the first 100,000 characters.")
