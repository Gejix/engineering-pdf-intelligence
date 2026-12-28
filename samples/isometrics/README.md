# Cairnwell Process Works · Drawing index

Open a drawing number to see the full A3 PDF. Each file is a fictional training example. All measurements and deviations in this index use millimetres.

[All 22 sheets in one PDF](../../examples/isometrics/Cairnwell_Isometrics.pdf) · [Control schedule](../../baselines/B01.csv) · [15 flagged readings](../../examples/isometrics/exceptions.csv) · [Drawing metadata](index.csv)

**How to read the table** · In the last column, the first number is the value printed on the sheet. The range in brackets is the inclusive B01 interval. PASS covers the numbered dimensions only. Open the [review notebook](../../isometric_drawing_review.ipynb) to try changing a tolerance.

## Valve stations

| Drawing | Description | Checks | Result | Readings outside B01 |
| --- | --- | ---: | --- | --- |
| [CW47-VAL-001](CW47-VAL-001.pdf) | Gate valve station · Filter isolation | 6 | PASS | — |
| [CW47-VAL-002](CW47-VAL-002.pdf) | Globe valve station · Bypass throttling | 6 | FLAG | D02 · 322 [308–312] |
| [CW47-VAL-003](CW47-VAL-003.pdf) | Check valve station · Discharge non-return | 6 | PASS | — |
| [CW47-VAL-004](CW47-VAL-004.pdf) | Butterfly valve station · Return header | 6 | FLAG | D05 · 1284 [1315–1325]<br>D06 · 360 [340–350] |
| [CW47-VAL-005](CW47-VAL-005.pdf) | Ball valve station · Sample take-off | 6 | PASS | — |

## Horizontal separator

| Drawing | Description | Checks | Result | Readings outside B01 |
| --- | --- | ---: | --- | --- |
| [CW47-SEP-001](CW47-SEP-001.pdf) | Horizontal separator · Nozzle orientation and supports | 9 | FLAG | D06 · 3118 [3096–3104] |

## End-suction pump

| Drawing | Description | Checks | Result | Readings outside B01 |
| --- | --- | ---: | --- | --- |
| [CW47-PUM-001](CW47-PUM-001.pdf) | End-suction pump · Skid and connection layout | 9 | PASS | — |

## Pipework

| Drawing | Description | Checks | Result | Readings outside B01 |
| --- | --- | ---: | --- | --- |
| [CW47-PIP-001](CW47-PIP-001.pdf) | Filter inlet | 5 | PASS | — |
| [CW47-PIP-002](CW47-PIP-002.pdf) | Treated water return | 5 | FLAG | D02 · 2422 [2435–2445] |
| [CW47-PIP-003](CW47-PIP-003.pdf) | Backwash discharge | 5 | PASS | — |
| [CW47-PIP-004](CW47-PIP-004.pdf) | Cooling loop supply | 5 | FLAG | D01 · 1775 [1745–1755]<br>D05 · 35 [23–27] |
| [CW47-PIP-005](CW47-PIP-005.pdf) | Service water bypass | 6 | PASS | — |
| [CW47-PIP-006](CW47-PIP-006.pdf) | Washdown header | 6 | FLAG | D04 · 986 [975–985] |
| [CW47-PIP-007](CW47-PIP-007.pdf) | Drain collection | 6 | PASS | — |
| [CW47-PIP-008](CW47-PIP-008.pdf) | Chilled water flow | 6 | FLAG | D06 · 40 [48–52] |
| [CW47-PIP-009](CW47-PIP-009.pdf) | Heat recovery return | 6 | PASS | — |
| [CW47-PIP-010](CW47-PIP-010.pdf) | Water transfer | 7 | FLAG | D03 · 1398 [1415–1425]<br>D06 · 2050 [2025–2035] |

## HVAC ductwork

| Drawing | Description | Checks | Result | Readings outside B01 |
| --- | --- | ---: | --- | --- |
| [CW47-HVA-001](CW47-HVA-001.pdf) | Supply air | 7 | PASS | — |
| [CW47-HVA-002](CW47-HVA-002.pdf) | Extract air | 7 | FLAG | D05 · 450 [497–503] |
| [CW47-HVA-003](CW47-HVA-003.pdf) | Return air | 8 | FLAG | D07 · 340 [347–353] |
| [CW47-HVA-004](CW47-HVA-004.pdf) | Fresh air intake | 7 | PASS | — |
| [CW47-HVA-005](CW47-HVA-005.pdf) | Workshop exhaust | 8 | FLAG | D01 · 2528 [2492–2508]<br>D06 · 475 [447–453] |

## Reading the drawings

- P0, P1 and subsequent stations identify connection faces and theoretical centreline intersections. The coordinate strip gives easting, northing and elevation. EL means elevation and CL means centreline.
- On the valve sheets, D02 is the face-to-face length. D06 gives the vertical body or operator envelope above the centreline.
- The separator and pump use their own local datums. Pump bolt-hole pitches refer to the centres of the holes.
- Pipework leg dimensions refer to the centreline route. Insulation thickness is radial.
- HVAC sections give external width and height before the internal lining. Frame details are schematic.

The sheets are marked NTS. Use the printed dimensions. No fabrication allowances or code approval are implied.
