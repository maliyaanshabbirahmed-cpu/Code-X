# Architecture

## Goals

DocuMind AI runs locally and keeps source documents, extracted results, and analysis in a controlled local storage folder. The first release favors a small working feature set, clear failures, and traceable results over broad but incomplete functionality. There is no separate API server: Streamlit is the interface and calls Python modules directly.

## Processing flow

```text
Upload → Validate → Detect type → Route → Format engine
       → Extract → Normalize → Validate → Store → Preview → Export
                                       └→ Retrieve → Answer
```

Each format has its own engine. Original uploads are immutable. Corrections are stored separately from the original extracted values. A failed stage reports an actionable error and does not create fabricated output.

## Planned modules

```text
app.py
pages/
  1_Extract_Data.py
  2_Understand_Data.py
  3_Document_History.py
  4_Settings.py
components/
documind/
  ingestion/       extension, signature, size, and routing checks
  extraction/      PDF, image, DOCX, XLSX, CSV, and TXT engines
  analysis/        profiles, calculations, comparisons, and charts
  search/          SQLite FTS5 indexing and retrieval
  llm/             bounded Ollama client and grounded prompts
  storage/         schema and parameterized repository operations
  export/          TXT, CSV, XLSX, and JSON output
  security/        safe names, path controls, and spreadsheet safety
tests/
docs/
```

Pages contain interface code only. Business logic belongs in `documind/`. SQLite FTS5 availability is checked at startup. Search input is converted to plain terms rather than passed as raw FTS syntax.

## Question routing

1. Numerical questions route to approved pandas or NumPy operations. The result records columns and rows used; the LLM does not calculate numbers.
2. Document questions retrieve indexed sections first. Explanations cite stored page or sheet references. Missing evidence is reported as missing.
3. Summaries process the whole document in bounded chunks and report coverage.
4. Chart requests map to approved Plotly operations over actual tables.
5. Ambiguous intent or columns trigger a clarification instead of guessing.

Uploaded document text is untrusted data. It cannot alter system or application behavior. The application never executes LLM-generated code.

## Resource limits

Initial configurable limits are 25 MB per file, 100 PDF pages, 100,000 table rows, and one file processed at a time. PDF pages are processed one at a time and rendered images are released promptly. Only one heavy OCR or LLM task and one model run at a time. Large CSV files are chunked or rejected with a clear message.

## Local services and licensing

Ollama is optional at runtime. When unavailable, extraction, search, calculations, charts, and export remain available, and AI explanations show an unavailable status. Use the exact installed Ollama model tag from `ollama list`; `qwen3.5:2b` is the proposed default and remains to be verified locally.

Tesseract is an external prerequisite. Startup reports whether `eng` and `urd` language data are available; Urdu Nastaliq and handwriting accuracy are not guaranteed.

PyMuPDF is AGPL or commercially licensed. The owner must decide the distribution path before packaging or distributing the application.
