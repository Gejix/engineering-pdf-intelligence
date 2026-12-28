"""Review CW-47 isometrics against the supplied dimensional baseline."""
import argparse
from collections import Counter
from pathlib import Path

from .review import BASELINE, SAMPLES, review, write_reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=SAMPLES,
                        help="A PDF or a folder of PDFs (default: samples/isometrics)")
    parser.add_argument("--baseline", type=Path, default=BASELINE, help="Control schedule CSV")
    parser.add_argument("--out", type=Path, default=Path("reports"), help="Output directory")
    parser.add_argument("--subset", action="store_true", help="Allow absent sheets in a partial issue")
    parser.add_argument("--strict", action="store_true", help="Also exit with code 1 on measured flags")
    args = parser.parse_args()
    try:
        summaries, measurements = review(args.source, args.baseline, subset=args.subset)
        write_reports(args.out, summaries, measurements)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    for title, rows in [("Sheets / issues", summaries), ("Dimensions", measurements)]:
        counts = Counter(row.status for row in rows)
        print(title, len(rows), " | ".join(f"{key} {counts[key]}" for key in ("PASS", "FLAG", "REVIEW")))
    for row in measurements:
        if row.status != "PASS":
            print(row.drawing, row.key, row.status, row.characteristic, "—", row.reason)
    for sheet in summaries:
        if sheet.notes:
            print(sheet.drawing or sheet.file, sheet.status, sheet.notes)
    print("Reports written to", args.out)
    if any(row.status == "REVIEW" for row in summaries):
        return 2
    if args.strict and any(row.status == "FLAG" for row in summaries):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
