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
  llm/             bounded OpenAI-compatible API client and grounded prompts
  storage/         schema and parameterized repository operations
  export/          TXT, CSV, XLSX, and JSON output
  security/        safe names, path controls, and spreadsheet safety
tests/
docs/
```

Pages contain interface code only. Business logic belongs in `documind/`. SQLite FTS5 availability is checked at startup. Search input is converted to plain terms rather than passed as raw FTS syntax.

## Question routing

1. Numerical questions route to approved pandas or NumPy operations. The result records columns and rows used; the LLM does not calculate numbers.
2. Document questions retrieve keyword-matched sections first. Optional provider explanations cite server-generated page, sheet, or excerpt references. Missing evidence is reported as missing.
3. Summaries process the whole document in bounded chunks and report coverage.
4. Chart requests map to approved Plotly operations over actual tables.
5. Ambiguous intent or columns trigger a clarification instead of guessing.

Uploaded document text is untrusted data. It cannot alter system or application behavior. The application never executes LLM-generated code.

## Resource limits

Initial configurable limits are 25 MB per file, 100 PDF pages, 100,000 table rows, and one file processed at a time. PDF pages are processed one at a time and rendered images are released promptly. Only one heavy OCR or LLM task and one model run at a time. Large CSV files are chunked or rejected with a clear message.

## Local services and licensing

The current Streamlit starter offers opt-in Q&A and general chat through preset OpenAI-compatible providers using a user-pasted key. The sidebar shows provider-specific suggested model IDs and allows a custom model ID. Requests use only retrieved document excerpts or the general chat history after separate in-app consent. The key is held in Streamlit session memory and is not written to files by this app. API usage may incur provider charges. Native APIs that are not OpenAI-compatible and local Ollama are not supported by this connector. The Analytics tab accepts CSV and Excel workbooks and computes descriptive statistics, missing-value counts, numeric distributions, and correlations in memory.

Tesseract is an external prerequisite. Startup reports whether `eng` and `urd` language data are available; Urdu Nastaliq and handwriting accuracy are not guaranteed.

PyMuPDF is AGPL or commercially licensed. The owner must decide the distribution path before packaging or distributing the application.
