# Test plan

No tests have been implemented or run in Phase 1. This document defines the verification needed as features are added. A feature is not complete until its relevant checks pass.

| Area | Planned verification |
|---|---|
| Parsers | Unit tests for every supported format, references, malformed files, and clear failures |
| Storage | Schema, foreign keys, parameterized queries, FTS5 startup check, deletion and cleanup |
| Numerical analysis | Compare totals, averages, extrema, missing-value handling, comparisons, and trends with independent calculations |
| Search and AI | Retrieve the correct section; verify stored references; refuse unsupported claims; cover all chunks in summaries |
| Export | Generate and reopen TXT, CSV, XLSX, and JSON; verify UTF-8/BOM, corrections, references, and formula-injection protection |
| Security | Oversized, malformed, renamed, path traversal, hostile document text, and spreadsheet payload samples |
| Failure paths | Ollama unavailable, OCR language missing, FTS5 missing, and database errors |
| Integration | Upload through extraction, correction, storage, analysis, and export |
| Performance | Measure time and peak memory on the target 8 GB machine; verify one-heavy-task limits |
| OCR | English and Urdu known-text samples, including Urdu Nastaliq; report accuracy limits |

Before reporting a completed phase, record exact commands, results, versions, and hardware. Do not use mock data as real extraction output.
