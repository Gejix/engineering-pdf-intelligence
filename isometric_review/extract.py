"""Read the text layer of a CW-47 A3 landscape drawing, without OCR."""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
import re

import pymupdf


DRAWING_ID = re.compile(r"CW47-[A-Z]{3}-[0-9]{3}")
KEY = re.compile(r"D[0-9]{2}")
NUMBER = r"-?[0-9]+(?:\.[0-9]+)?"
CALLOUT = re.compile(rf"({KEY.pattern})\s+({NUMBER})")


@dataclass
class Sheet:
    drawing: str
    description: str
    labels: dict[str, str]
    readings: dict[str, Decimal | None]
    callouts: dict[str, list[Decimal]]


def extract(page):
    """Bounding boxes are PDF points from the top left, specific to issue A."""
    if (abs(page.rect.width - 1190.55) > 1 or
            abs(page.rect.height - 841.89) > 1 or page.rotation):
        raise ValueError("Expected an unrotated A3 landscape CW-47 sheet")

    words = page.get_text("words", sort=True)

    def region(x0, y0, x1, y1):
        return [word for word in words if x0 <= word[0] < x1 and y0 <= word[1] < y1]

    ids = [w[4] for w in region(838, 738, 1070, 770) if DRAWING_ID.fullmatch(w[4])]
    if len(ids) != 1:
        raise ValueError("Missing or ambiguous drawing ID in the title block")
    if [w[4] for w in region(995, 213, 1010, 232)] != ["mm"]:
        raise ValueError("Missing or unsupported schedule unit")

    # Exclude the tag, file name, discipline stamp and control schedule.
    description = " ".join(w[4] for w in
                           region(30, 40, 550, 68) + region(875, 62, 1049, 209))
    readings, labels = {}, {}
    for word in region(840, 251, 877, 442):
        y, key = word[1], word[4]
        if not KEY.fullmatch(key):
            raise ValueError("Unexpected key in the dimension schedule")
        label = region(879, y - 3, 1097, y + 3)
        labels[key] = " ".join(w[4] for w in sorted(label, key=lambda w: w[0]))
        values = [w[4] for w in region(1097, y - 3, 1160, y + 3)]
        if key in readings or len(values) != 1 or not re.fullmatch(NUMBER, values[0]):
            readings[key] = None
        else:
            readings[key] = Decimal(values[0])

    # This panel includes rotated and vertical dimension text, separate from the table.
    callouts = defaultdict(list)
    panel = page.get_text(clip=pymupdf.Rect(22, 74, 832, 615))
    for line in panel.splitlines():
        match = CALLOUT.fullmatch(line.strip())
        if match:
            callouts[match[1]].append(Decimal(match[2]))
    return Sheet(ids[0], description, labels, readings, dict(callouts))
