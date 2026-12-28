# CW-47 dimensional baseline

[B01.csv](B01.csv) is an invented control schedule for the fictional Cairnwell Process Works project. The 142 rows define design intent for the demonstration. No real manufacturer, code or client specified these tolerances.

## How to read a row

| Column | Meaning |
| --- | --- |
| drawing | Title-block identifier. The file can be renamed. |
| family | Expected Valve, Separator, Pump, Pipe or HVAC category. |
| key | Dimension reference within the drawing. The drawing and key must be unique together. |
| characteristic | Expected wording in the visible measurement schedule. |
| unit | mm throughout this example. |
| target_mm | Nominal value. |
| minus_mm | Non-negative distance below nominal allowed by the example. |
| plus_mm | Non-negative distance above nominal allowed by the example. |

The lower bound is target minus the lower allowance. The upper bound is target plus the upper allowance. Both endpoints pass. The signed deviation is the printed value minus the target. The exception report shows the distance outside the permitted interval.

| Family | Example allowances in millimetres |
| --- | --- |
| Valve | 2 face to face and 5 elsewhere |
| Separator | 3 to 8, depending on the feature |
| Pump | 3 to 5 for mounting and connections |
| Pipe | 5 per leg and 2 for insulation |
| HVAC | 8 per leg, 3 for section dimensions and 2 for lining |

## A controlled change

1. Copy B01.csv to B02.csv in this folder. Keep the same column order. Use UTF-8, commas and decimal points.
2. Find CW47-VAL-002 and D02. Change only plus_mm from 2 to 12. The new upper limit is 322 mm. Keep minus_mm at 2, so the lower limit remains 308 mm.
3. From the repository root, run `python -m isometric_review --baseline baselines/B02.csv --out reports/B02`.
4. Expect 12 passing sheets, 10 flagged sheets and 14 flagged dimensions. Compare the report with the [original exceptions](../examples/isometrics/exceptions.csv).

This exercise shows the effect of a tolerance. For real work, a control change needs its own justification and authorisation. Keep the source, revision, date and decision maker with the control record. Never widen a tolerance solely to remove a flag.

## Evidence and limitations

The [sample generator](../tools/generate.py) stores the nominal dimensions before applying deliberate changes to the printed values. It also generates a [test fixture](../tests/fixtures/expected.csv), used only by the tests. The review program reads the PDFs and the separate baseline.

The ID, unit, row labels, numbers and repeated dimension callouts are checked against a known layout. 102 values appear in both the schedule and the drawing panel. The remaining 40 are schedule-only checks. Missing expected callouts, contradictory numbers, uncertain labels and unidentified sheets go to REVIEW.

The 22 drawings and test fixture come from the same generator. Agreement on these examples establishes reproducibility only. To assess generalisation, hold out authorised drawings from a different source, obtain independent labels and measure missed departures, incorrect flags, unreadable pages and minutes per sheet. Count the time needed for manual review.
