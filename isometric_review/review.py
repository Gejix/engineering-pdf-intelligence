"""Compare printed schedule values with versioned, user-controlled limits."""
import csv
from dataclasses import asdict, dataclass, fields
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pymupdf

from .extract import DRAWING_ID, KEY, extract
from .model import FamilyModel, closest_key

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples" / "isometrics"
BASELINE = ROOT / "baselines" / "B01.csv"
COLUMNS = ("drawing", "family", "key", "characteristic", "unit",
           "target_mm", "minus_mm", "plus_mm")


def normalise(text):
    return " ".join(text.casefold().split())


@dataclass(frozen=True)
class Limit:
    family: str
    label: str
    target: Decimal
    lower: Decimal
    upper: Decimal

    def requires_callout(self, key):
        """Which issue A readings must also occur in the drawing area?"""
        if self.family in {"Pipe", "HVAC"}:
            return self.label.startswith("P") and " to P" in self.label
        return key in {
            "Valve": {"D01", "D02", "D03", "D04", "D05"},
            "Pump": {"D01", "D02", "D04", "D06"},
            "Separator": {"D01", "D02", "D03", "D04"},
        }[self.family]


def read_baseline(path):
    schedule = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError("Expected CSV columns " + ", ".join(COLUMNS))
        for line, row in enumerate(reader, 2):
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError(f"Incomplete or extra fields on baseline line {line}")
            drawing, key, family = row["drawing"], row["key"], row["family"]
            if not DRAWING_ID.fullmatch(drawing) or not KEY.fullmatch(key) or row["unit"] != "mm":
                raise ValueError(f"Invalid ID, key or unit on baseline line {line}")
            limits = schedule.setdefault(drawing, {})
            if key in limits:
                raise ValueError(f"Duplicate baseline row {drawing} {key}")
            if (family not in {"Pipe", "Valve", "Pump", "HVAC", "Separator"}
                    or any(ref.family != family for ref in limits.values())):
                raise ValueError(f"Inconsistent or unknown family for {drawing}")
            try:
                numbers = [Decimal(row[col]) for col in COLUMNS[-3:]]
            except InvalidOperation as exc:
                raise ValueError(f"Invalid number on baseline line {line}") from exc
            if any(not x.is_finite() or x < 0 for x in numbers):
                raise ValueError(f"Expected finite non-negative inputs on baseline line {line}")
            target, minus, plus = numbers
            limits[key] = Limit(family, row["characteristic"], target, target - minus, target + plus)
    if not schedule:
        raise ValueError("The baseline is empty")
    return schedule


@dataclass
class Measurement:
    drawing: str
    key: str
    characteristic: str
    observed_mm: Decimal | None
    target_mm: Decimal
    lower_mm: Decimal
    upper_mm: Decimal
    delta_mm: Decimal | None
    status: str
    reason: str
    callout_mm: str
    printed_label: str
    suggested_key: str
    file: str
    page: int


@dataclass
class Summary:
    drawing: str
    status: str
    checks: int = 0
    flags: int = 0
    reviews: int = 0
    family: str = ""
    predicted_family: str = ""
    notes: str = ""
    file: str = ""
    page: int | None = None


def compare_sheet(sheet, limits, filename, page, model):
    """Check observed values first. Text suggestions cannot authorise a pass."""
    family = next(iter(limits.values())).family
    predicted = model.suggest(sheet.description)
    notes = []
    if predicted != family:
        notes.append("Check the drawing family")
    extra = (sheet.readings.keys() | sheet.callouts.keys()) - limits.keys()
    if extra:
        notes.append("Unscheduled keys " + ", ".join(sorted(extra)))

    rows = []
    for key, limit in limits.items():
        value = sheet.readings.get(key)
        label = sheet.labels.get(key, "")
        repeated = sheet.callouts.get(key, [])
        correction = ""
        status, reason = "PASS", "Within limits"
        if value is None:
            status, reason = "REVIEW", "Missing, duplicate or unreadable schedule value"
        elif normalise(label) != normalise(limit.label):
            names = {k: normalise(ref.label) for k, ref in limits.items()}
            correction = closest_key(normalise(label), names)
            status, reason = "REVIEW", "Printed label differs from the baseline"
        elif not repeated and limit.requires_callout(key):
            status, reason = "REVIEW", "Expected dimension callout is missing"
        elif repeated and repeated != [value]:
            status, reason = "REVIEW", "Callout conflicts with the schedule or repeats"
        elif value < limit.lower:
            status, reason = "FLAG", f"{limit.lower - value} mm below minimum"
        elif value > limit.upper:
            status, reason = "FLAG", f"{value - limit.upper} mm above maximum"

        rows.append(Measurement(
            sheet.drawing, key, limit.label, value, limit.target, limit.lower, limit.upper,
            value - limit.target if value is not None else None, status, reason,
            " | ".join(map(str, repeated)), label, correction, filename, page,
        ))

    flagged = sum(row.status == "FLAG" for row in rows)
    unresolved = sum(row.status == "REVIEW" for row in rows)
    status = "REVIEW" if notes or unresolved else ("FLAG" if flagged else "PASS")
    return Summary(sheet.drawing, status, len(rows), flagged, unresolved, family, predicted,
                   " | ".join(notes), filename, page), rows


def review(source=SAMPLES, baseline=BASELINE, *, subset=False):
    """Read one PDF or a non-recursive folder. Never use filenames as drawing IDs."""
    refs = read_baseline(baseline)
    model = FamilyModel()
    source = Path(source)
    if source.is_dir():
        paths = sorted(f for f in source.iterdir() if f.is_file() and f.suffix.lower() == ".pdf")
    else:
        paths = [source]
    summaries, measurements = [], []
    seen = {}
    for path in paths:
        try:
            with pymupdf.open(path) as document:
                if not document.is_pdf or document.needs_pass or not document.page_count:
                    raise ValueError("Expected an unencrypted, nonempty PDF")
                for number in range(1, document.page_count + 1):
                    try:
                        sheet = extract(document[number - 1])
                    except (ValueError, RuntimeError, pymupdf.FileDataError) as exc:
                        summaries.append(Summary("", "REVIEW", notes=str(exc),
                                                 file=path.name, page=number))
                        continue
                    drawing = sheet.drawing
                    if drawing not in refs:
                        summaries.append(Summary(drawing, "REVIEW", notes="No matching baseline",
                                                 file=path.name, page=number))
                        continue
                    if drawing in seen:
                        original = seen[drawing]
                        original.status = "REVIEW"
                        if "Duplicate drawing ID" not in original.notes:
                            original.notes = (original.notes + " | Duplicate drawing ID").strip(" |")
                        summaries.append(Summary(drawing, "REVIEW", notes="Duplicate drawing ID",
                                                 file=path.name, page=number))
                        continue
                    summary, rows = compare_sheet(sheet, refs[drawing], path.name, number, model)
                    seen[drawing] = summary
                    summaries.append(summary)
                    measurements.extend(rows)
        except (OSError, ValueError, RuntimeError, pymupdf.FileDataError) as exc:
            summaries.append(Summary("", "REVIEW", notes=str(exc), file=path.name))

    if not subset:
        for drawing in sorted(refs.keys() - seen.keys()):
            summaries.append(Summary(drawing, "REVIEW", notes="No readable sheet"))
    if not summaries:
        summaries.append(Summary("", "REVIEW", notes="No PDFs found"))
    return summaries, measurements


def csv_value(value):
    """Keep cell text from filenames and PDFs literal when opened in a spreadsheet."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_reports(out, summaries, measurements):
    """Write the same columns for empty and populated reports."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, kind, rows in [
        ("summary.csv", Summary, summaries),
        ("measurements.csv", Measurement, measurements),
        ("exceptions.csv", Measurement, [r for r in measurements if r.status != "PASS"]),
    ]:
        with (out / name).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=[f.name for f in fields(kind)], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: csv_value(v) for k, v in asdict(row).items()})
