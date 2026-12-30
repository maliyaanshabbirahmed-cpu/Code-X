# Software requirements

## Purpose

DocuMind AI is a Windows and Streamlit application for extracting information from documents and helping users understand their own data with grounded explanations, calculations, and charts. Basic extraction and keyword search work without an API key.

## Supported formats

| Format | Required behavior |
|---|---|
| PDF | Native text first; offer OCR only for pages without usable text; preserve page references |
| JPG, JPEG, PNG | Tesseract OCR; preserve file reference and report OCR failures |
| DOCX | Extract headings, paragraphs, and tables in order |
| XLSX | Extract worksheets with sheet and column names |
| CSV | Detect encoding, delimiter, and column types; enforce row and memory limits |
| TXT | Safe decoding and line references |

## Extract Data mode

Show text, headings, paragraphs, tables, metadata, and rule-extracted date, amount, email, and phone fields with references where available. Users can preview results, inspect tables, correct values separately from originals, review warnings, and export actual processed results.

## Understand My Data mode

Support summaries, key points, document questions, averages, totals, extrema, comparisons, missing values, trends, table explanations, and charts. Route deterministic numerical requests to Python. Provide a dedicated analytics upload for CSV and Excel datasets with row/column summaries, missing-value counts, descriptive statistics, numeric distributions, and correlations. Document answers must be grounded in retrieved sections or explicitly say evidence is missing. Provide a separate general chatbot that works without an uploaded file and sends only chat messages and recent conversation history after separate consent; it must not include uploaded document content.

## Exports

Export processed results as TXT, CSV, XLSX, and JSON. Preserve Urdu using UTF-8; use a UTF-8 BOM for CSV opened in Excel. Neutralize spreadsheet formula injection. Include corrections, warnings, and source references. PDF reports are outside the MVP.

## Security and privacy

Validate file extension and signature, enforce size limits, generate safe stored names, and block path traversal. Never run uploaded files or macros. Treat uploaded text as untrusted. Do not commit documents, databases, or environment files. Optional AI document Q&A sends retrieved excerpts to the selected provider only after the user enters a key, checks document-Q&A consent, and submits a question. General chatbot sends chat messages and recent conversation history only after separate consent. Support listed OpenAI-compatible providers and show provider-specific suggested models with a custom model ID option; provider native APIs with incompatible formats are outside the current connector. The key is not written to disk by the app. API use may be billed by the provider.

## Nonfunctional requirements

Target Windows 10 x64 with 8 GB RAM. Process PDFs one page at a time, release page images, and serialize heavy work and model loading. Bound API timeouts and context. Report missing OCR languages and AI service failures clearly. Do not claim extraction or AI features work until verified against tests and real samples.
