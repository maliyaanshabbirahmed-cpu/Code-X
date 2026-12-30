# User guide

## Current status

This repository contains the initial architecture and setup plan. The application interface and processing workflows have not been built yet, so there is no app command at this stage.

## Planned workflow

1. Install Python 3.13 x64, Tesseract with English and Urdu trained data, and Ollama separately.
2. Create a virtual environment and install `requirements-dev.txt` from the repository root.
3. Upload a supported document in Extract Data, review extracted content and warnings, and correct fields where needed.
4. Select the document in Understand My Data to ask questions, calculate values, or build charts.
5. Export the processed result in TXT, CSV, XLSX, or JSON.

The setup and interface steps above are planned; they become usable after the corresponding implementation phases are completed and verified.

## Limitations to document in the app

OCR quality depends on image quality and language data. Urdu Nastaliq and handwriting may be inaccurate. DOCX page numbers are not reliably available. Formula cells without cached values, encrypted or damaged PDFs, merged cells, encoding errors, and multi-column layouts may need user review.
