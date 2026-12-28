# Engineering PDF Intelligence

[**Open the working demo ↗**](https://gejix.github.io/GeraldJuwah-Portfolio/demos/engineering-pdf-intelligence.html) · [HTML file](docs/index.html) · [More engineering tools](https://gejix.github.io/GeraldJuwah-Portfolio/#projects)

Choose one of 22 drawings, test a different tolerance and see exactly which dimensions move outside the baseline. The browser runs the classifier on text extracted from the sample PDFs. Use the Python checker below for file processing.

Check dimensions on engineering drawings and build a traceable register of change records. Both examples run locally in Python. Every result can be traced to a source PDF.

[Browse the samples](samples/README.md) · [Open all 22 drawings](examples/isometrics/Cairnwell_Isometrics.pdf) · [See the notebook results](isometric_drawing_review.ipynb) · [View the exceptions](examples/isometrics/exceptions.csv)

## How far outside tolerance is this valve?

The globe valve on [CW47-VAL-002](samples/isometrics/CW47-VAL-002.pdf) measures **322 mm** between its faces. Find D02 between P1 and P2, then check the same value in the schedule on the right.

[![CW47-VAL-002 globe valve isometric with a face-to-face dimension of 322 mm](examples/isometrics/globe-valve.png)](samples/isometrics/CW47-VAL-002.pdf)

| Dimension | Target | Permitted range | Printed value | Result |
| --- | ---: | ---: | ---: | --- |
| D02 · Valve face to face | 310 mm | 308–312 mm | 322 mm | **FLAG** · 10 mm above maximum |

The valve is 12 mm above nominal. The [control schedule](baselines/B01.csv) permits 2 mm above nominal, leaving **10 mm outside tolerance**. For a passing example, [CW47-PIP-009](samples/isometrics/CW47-PIP-009.pdf) has two measurements exactly on their limits.

## Cairnwell Process Works sample results

The fictional CW-47 project contains 22 dimensioned A3 isometrics. The checker reads **142 dimensions** and finds **15 exceptions on 11 sheets**. A sheet with several exceptions counts once in the flagged column.

| Drawing type | Sheets | Pass | Flagged | Dimensions checked | Exceptions |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Valve](samples/isometrics/README.md#valve-stations) | 5 | 3 | 2 | 30 | 3 |
| [Separator](samples/isometrics/CW47-SEP-001.pdf) | 1 | 0 | 1 | 9 | 1 |
| [Pump](samples/isometrics/CW47-PUM-001.pdf) | 1 | 1 | 0 | 9 | 0 |
| [Pipework](samples/isometrics/README.md#pipework) | 10 | 5 | 5 | 57 | 7 |
| [HVAC](samples/isometrics/README.md#hvac-ductwork) | 5 | 2 | 3 | 37 | 4 |
| **Total** | **22** | **11** | **11** | **142** | **15** |

[Drawing index](samples/isometrics/README.md) · [Sheet summary](examples/isometrics/summary.csv) · [All readings](examples/isometrics/measurements.csv) · [Adjust the baseline](baselines/README.md)

## Run the checker

Clone this repository or download and extract the ZIP. In the repository root, use a virtual environment with Python 3.12.

```bash
python -m pip install -r requirements.txt
python -m isometric_review
```

The default run reads the individual PDFs in [samples/isometrics](samples/isometrics) and writes three CSV files to `reports/`. Start with `summary.csv` for missing sheets, duplicate IDs or category issues. Use `exceptions.csv` for individual flagged or uncertain readings and `measurements.csv` for the full audit trail.

To check just the globe valve, use a separate output folder.

```bash
python -m isometric_review samples/isometrics/CW47-VAL-002.pdf --subset --out reports/valve
```

The same checker accepts a multipage PDF. Omit `--subset` for a complete issue so missing drawings are reported. A run with unreadable or unresolved inputs exits with code 2. Add `--strict` for exit code 1 on measured flags. Otherwise a completed run can return 0 with flags.

## Where machine learning helps

1. **Read the evidence.** PyMuPDF extracts the title-block ID, schedule, labels and values. It checks 102 repeated dimension callouts against their schedule entries.
2. **Suggest the family.** A TF–IDF and multinomial naïve Bayes model learns from [20 fictional descriptions](isometric_review/training.csv). It uses the drawing title and component descriptions. A separate text similarity check suggests a likely key when a label changes.
3. **Check the numbers.** The drawing ID and key select the B01 reference. Decimal arithmetic applies the explicit limits. No model can change a tolerance or silently accept a conflicting label.

**PASS** means the checked readings fall inside the inclusive limits. **FLAG** identifies an out-of-range value. **REVIEW** asks a person to resolve uncertain evidence. A sheet can require review and still contain flagged measurements.

## Explore both notebooks

```bash
python -m pip install jupyterlab
jupyter lab
```

- [Isometric drawing review](isometric_drawing_review.ipynb) walks through the valve, the complete benchmark and an editable upper tolerance. It writes a separate experimental baseline under `reports/notebook/`.
- [Engineering change records](engineering_pdf_extraction.ipynb) recreates the original four fictional records, checks references and disciplines, and writes [engineering_register.csv](engineering_register.csv). One record passes and three need review. Running this notebook replaces its four demonstration PDFs and register.

## Reproduce the sample

```bash
python -m unittest discover -v
python tools/generate.py reports/fresh-example
```

The optional generator needs a new destination folder. It creates the individual drawings, control schedule, index and test answers. The checker never reads the test answers.

## Scope

These are synthetic training examples. The isometric reader expects the supplied, unrotated CW-47 text layout. It does not interpret scans, measure geometry from pixels or check piping codes. The sample tolerances are fictional. No result authorises design, fabrication or site work. Validate against independently labelled drawings before any operational use.

The [public isometric example](https://www.pipingservice.com/pdf/ISOSample1.pdf) informed the layout. All CW-47 drawings, records and values were created for this project. No employer drawings, templates or project records are included. AI assistance was used to prepare the software, examples and documentation.

Maintained by [Gejix](https://github.com/Gejix).

## Rebuild the browser version

The browser uses the bundled fictional examples and runs inference locally. Edits last until reset or reload. The Python workflow processes files. Changes to a local dataset require rebuilding the browser example.

Use Python 3.12 and the packages in [requirements.txt](requirements.txt).

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python build_demo.py
```

Open `docs/index.html` directly. It includes the model, sample and interface. The portfolio hosts a copy of this file. See [web](web) for readable source.

For an independent check of the bundled model and its sample predictions, run `node test_browser.cjs` with Node.js 20 or newer.
