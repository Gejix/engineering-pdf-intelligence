# Sample PDFs

All 26 files are fictional. The two examples use different layouts. Keeping the drawings in their own directory lets the original notebook read only the four change records.

## Isometric drawings

[Browse all 22 drawings and their results](isometrics/README.md) · [Open the combined PDF](../examples/isometrics/Cairnwell_Isometrics.pdf) · [Run the dimensional review](../isometric_drawing_review.ipynb)

| Try this example | What to look for |
| --- | --- |
| [Globe valve](isometrics/CW47-VAL-002.pdf) | D02 measures 322 mm, 10 mm above the permitted maximum. |
| [Horizontal separator](isometrics/CW47-SEP-001.pdf) | D06 places nozzle N2 14 mm beyond the upper limit. |
| [Pump](isometrics/CW47-PUM-001.pdf) | All nine interface and mounting checks pass. |
| [Pipework](isometrics/CW47-PIP-009.pdf) | D02 and D03 sit exactly on opposite limits. Both pass. |
| [Extract air duct](isometrics/CW47-HVA-002.pdf) | D05 is 450 mm wide. The minimum is 497 mm. |

## Change records

[Open the extraction notebook](../engineering_pdf_extraction.ipynb) · [Read the register](../engineering_register.csv)

| Source | Result | Reason |
| --- | --- | --- |
| [change_001.pdf](change_001.pdf) | REVIEW | Shares DEMO-001 with the fourth record |
| [change_002.pdf](change_002.pdf) | PASS | Complete record and unique reference |
| [change_003.pdf](change_003.pdf) | REVIEW | Missing discipline |
| [change_004.pdf](change_004.pdf) | REVIEW | Shares DEMO-001 with the first record |
