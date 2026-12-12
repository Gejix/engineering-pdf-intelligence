# Engineering PDF Intelligence

A practical introduction to turning engineering change documents into a traceable, validated register using Python. The example runs locally, without a cloud AI service.

## What it does

- Generates four fictional, text-based engineering PDFs.
- Extracts reference, title and discipline while retaining the source filename.
- Flags missing or ambiguous fields, unexpected reference formats, unknown disciplines and duplicates.
- Exports a CSV register and tests the four expected outcomes.

## Run the demonstration

Clone this repository or download its ZIP archive. In a dedicated Python environment, run:

```bash
python -m pip install -r requirements.txt
python -m pip install jupyterlab
jupyter lab
```

Open [engineering_pdf_extraction.ipynb](engineering_pdf_extraction.ipynb) and run all cells. The notebook recreates the sample PDFs and CSV in its working folder, overwriting the demonstration files.

## Expected results

| File | Status | Reason |
| --- | --- | --- |
| change_001.pdf | REVIEW | Duplicate reference |
| change_002.pdf | PASS | Demonstration checks passed |
| change_003.pdf | REVIEW | Missing discipline |
| change_004.pdf | REVIEW | Duplicate reference |

One PASS, three REVIEW records. See [engineering_register.csv](engineering_register.csv).

## Scope and limitations

This is a rule-based educational demonstration, not an AI model or an engineering approval system. Scanned PDFs, complex layouts and other document schemas require additional development. Use human review and validate results before operational use; protect against spreadsheet formula injection and enforce file limits for untrusted input.

All examples are synthetic. No employer documents, templates, code or confidential data are included. AI assistance was used to prepare the demonstration and documentation.

Maintained under the Gejix account.
