"""Build the offline HTML from the fitted model and fictional sample."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")



from base64 import b64encode
import gzip
import pymupdf

from isometric_review.extract import extract
from isometric_review.model import FamilyModel
from isometric_review.review import SAMPLES, review


def bundle():
    model = FamilyModel()
    vectorizer, classifier = model.vectorizer, model.model
    summaries, rows = review()
    sheets = []
    for row in summaries:
        if row.reviews or row.notes:
            raise ValueError("Resolve source ambiguities before packaging " + row.drawing)
        path = SAMPLES / row.file
        with pymupdf.open(path) as document:
            page = document[row.page - 1]
            sheet = extract(page)
            # Preserve the exact glyph outlines for zooming, including rotated text.
            preview = page.get_svg_image(text_as_path=True).encode()
        dims = [[r.key, r.characteristic, float(r.observed_mm), float(r.target_mm),
                 float(r.lower_mm), float(r.upper_mm), r.callout_mm]
                for r in rows if r.drawing == row.drawing]
        sheets.append(dict(id=row.drawing, family=row.family, desc=sheet.description,
                           dims=dims, pdf=b64encode(path.read_bytes()).decode(),
                           svg=b64encode(gzip.compress(preview, mtime=0)).decode()))
    return dict(vocab=vectorizer.vocabulary_, idf=vectorizer.idf_.tolist(),
                labels=classifier.classes_.tolist(), weights=classifier.feature_log_prob_.tolist(),
                bias=classifier.class_log_prior_.tolist(), sheets=sheets)



def build():
    # Keep data separate from executable code, including when names contain HTML.
    payload = json.dumps(bundle(), ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    page = read("web/template.html").replace("/*STYLE*/", read("web/style.css"))
    page = page.replace("/*SCRIPT*/", read("web/model.js") + "\n" + read("web/app.js"))
    page = page.replace("/*SAMPLE*/", payload.replace("<", r"\u003c"))
    target = ROOT / "docs" / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
