#!/usr/bin/env python3
"""Print a SHUFS house B/L as PDF.

Usage:
    python3 make_bl.py bl.json out.pdf [--background] [--labels]
                       [--offset-x MM] [--offset-y MM] [--layout shufs|seasky]

Layouts:
  shufs   (default) SHUFS "Combined Transport Document Bill of Lading" stationery,
          US Letter 612 x 792 pt. Field boxes measured from the stationery itself.
  seasky  SEA SKY print format, US Legal (see seasky_layout.py).

Output modes (shufs layout):
  default       data only, for printing on the pre-printed SHUFS stationery.
  --background  data printed over the stationery image: a complete B/L PDF to email.
  --labels      same as --background (kept for compatibility with the seasky layout).

--offset-x / --offset-y shift all data (millimetres; + = right / down) to line up
with a particular printer. Can also be set in bl.json as "offset_mm": [x, y].
Cargo lines that do not fit in the cargo box continue on an attached rider page.
"""
import json
import os
import sys

from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(HERE, "..", "assets", "shufs_stationery.jpg")

PAGE_W, PAGE_H = 612, 792
SIZE = 8.5
LEAD = 10

FONT, FONT_B = "Helvetica", "Helvetica-Bold"
for reg, bold, name in [
    ("/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
     "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf", "Carlito"),
    ("C:/Windows/Fonts/calibri.ttf", "C:/Windows/Fonts/calibrib.ttf", "Calibri"),
]:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont(name, reg))
        pdfmetrics.registerFont(TTFont(name + "-Bold", bold))
        FONT, FONT_B = name, name + "-Bold"
        break
else:
    SIZE = 8  # Helvetica is wider than Calibri

# Boxes on the SHUFS stationery, in pt from the top-left: (x, top, width, max_lines).
# "top" is the top of the first text line (below the printed caption).
BOX = {
    "bl_no":         (437, 30, 120, 1),
    "shipper":       (35, 36, 240, 6),
    "consignee":     (35, 109, 240, 6),
    "notify":        (35, 183, 240, 6),
    "pre_carriage":  (35, 264, 115, 1),
    "receipt":       (158, 264, 120, 1),
    "vessel":        (35, 287, 115, 1),
    "pol":           (158, 287, 120, 1),
    "pod":           (35, 310, 115, 1),
    "delivery":      (158, 310, 236, 1),
    "final_dest":    (402, 310, 158, 1),
    "words":         (158, 574, 400, 1),
    "charges":       (35, 600, 114, 5),
    "prepaid":       (351, 600, 88, 5),
    "collect":       (446, 600, 112, 5),
    "payable_at":    (80, 666, 72, 1),
    "originals":     (228, 666, 116, 1),
    "issue":         (412, 666, 148, 1),
    "agent":         (35, 690, 200, 5),
    "bkg_no":        (84, 747, 150, 1),
    "sob":           (120, 757, 115, 1),
}
# Cargo table columns (x, width) and vertical extent.
COL = {"cont": (32, 70), "marks": (107, 44), "qty": (156, 62), "desc": (223, 172),
       "gross": (400, 62), "meas": (466, 94)}
CARGO_TOP, CARGO_BOTTOM = 344, 560

ONES = ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN",
        "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN",
        "EIGHTEEN", "NINETEEN"]
TENS = ["", "", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"]


def words(n):
    n = int(n)
    if n == 0:
        return "ZERO"
    out = []
    for div, name in ((1_000_000, "MILLION"), (1000, "THOUSAND"), (100, "HUNDRED")):
        if n >= div:
            out.append(f"{words(n // div)} {name}")
            n %= div
    if n >= 20:
        out.append(TENS[n // 10] + (f"-{ONES[n % 10]}" if n % 10 else ""))
    elif n:
        out.append(ONES[n])
    return " ".join(out)


def packages_in_words(total):
    """'40 Pallet(s)' -> 'FORTY (40) PALLETS ONLY'."""
    s = str(total or "").strip()
    head = s.split()[0] if s else ""
    if not head.replace(",", "").isdigit():
        return s.upper()
    n = int(head.replace(",", ""))
    unit = " ".join(s.split()[1:]).upper().replace("(S)", "S" if n != 1 else "") or "PACKAGES"
    return f"{words(n)} ({n}) {unit} ONLY"


def lines_of(v):
    if v is None:
        return []
    out = [str(x).rstrip() for x in v] if isinstance(v, list) else str(v).rstrip().splitlines()
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def wrap(s, width, font=None, size=None):
    font, size = font or FONT, size or SIZE
    words_, out, cur = str(s).split(" "), [], ""
    for w in words_:
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


class Page:
    def __init__(self, c, ox, oy):
        self.c, self.ox, self.oy = c, ox, oy

    def text(self, x, top, s, bold=False, size=None, right=False, width=None):
        size = size or SIZE
        font = FONT_B if bold else FONT
        if width:
            while size > 6.5 and pdfmetrics.stringWidth(str(s), font, size) > width:
                size -= 0.25
        self.c.setFont(font, size)
        yy = PAGE_H - top - size * 0.78 - self.oy
        if right:
            self.c.drawRightString(x + self.ox, yy, str(s))
        else:
            self.c.drawString(x + self.ox, yy, str(s))

    def box(self, key, value, bold=False):
        x, top, w, n = BOX[key]
        rows = []
        for ln in lines_of(value):
            rows += wrap(ln, w) if pdfmetrics.stringWidth(ln, FONT, SIZE) > w else [ln]
        if n == 1:
            if rows:
                self.text(x, top, " ".join(rows), bold, width=w)
            return []
        for i, r in enumerate(rows[:n]):
            self.text(x, top + i * LEAD, r, bold)
        return rows[n:]


def cargo_rows(d):
    """Build table rows: dict(col -> text) per printed line, plus bold flags."""
    rows = []

    def add(**cols):
        rows.append(cols)

    w = COL["desc"][1]
    desc = []
    if d.get("cargo_summary"):
        desc += [(s, True) for s in wrap(d["cargo_summary"], w, FONT_B)]
    if d.get("load_clause", True):
        desc.append(("SHIPPER'S LOAD, STOW AND COUNT", False))
        desc.append(("SAID TO CONTAIN:", False))
    goods = lines_of(d.get("goods"))
    if not goods:  # older bl.json: take the description from the first container
        cs = d.get("containers") or [{}]
        goods = lines_of(cs[0].get("description"))
    for g in goods:
        desc += [(s, False) for s in wrap(g, w)]
    first = (d.get("containers") or [{}])[0]
    for key, label in (("dg", ""), ("hs_code", "HS CODE: "), ("invoice", "INVOICE: ")):
        val = d.get(key) or first.get(key)
        if val:
            desc += [(s, False) for s in wrap(label + val, w)]
    for ct in d.get("containers", []):
        if ct.get("packages") and len(d.get("containers", [])) > 1:
            desc += [(s, False) for s in wrap(f"{ct['number']}: {ct['packages']}", w)]
    if d.get("incoterm"):
        desc.append((f"INCOTERM: {d['incoterm']}", False))
    for s in lines_of(d.get("special_note") or first.get("bold_note")):
        desc += [(x, True) for x in wrap(s, w, FONT_B)]
    for s in lines_of(d.get("remarks")):
        desc += [(x, False) for x in wrap(s, w)]

    cont = []
    for ct in d.get("containers", []):
        cont.append((f"{ct['number']}", True))
        cont.append((f"{ct.get('size_type', '')}" + (f" / {ct['seal']}" if ct.get("seal") else ""), False))
        cont.append(("", False))
    marks = [(s, False) for s in lines_of(d.get("marks", "AS PER SHIPPING MARK"))]
    marks = [(x, False) for m, _ in marks for x in wrap(m, COL["marks"][1])]
    qty = [(x, False) for x in wrap(str(d.get("total_packages", "")).upper(), COL["qty"][1])]
    gross = [(f"{d['gross_weight_kg']} KGS", False)] if d.get("gross_weight_kg") else []
    if d.get("net_weight_kg"):
        gross += [("", False), ("NET WT:", False), (f"{d['net_weight_kg']} KGS", False)]
    meas = [(f"{d['volume_cbm']} CBM", False)] if d.get("volume_cbm") else []

    n = max(len(desc), len(cont), len(marks), len(qty), len(gross))
    for i in range(n):
        add(**{k: v[i] for k, v in (("desc", desc), ("cont", cont), ("marks", marks),
                                    ("qty", qty), ("gross", gross), ("meas", meas)) if i < len(v)})
    while rows and not any(t for t, _ in rows[-1].values()):
        rows.pop()
    return rows


def draw_cargo(pg, rows, top, bottom):
    max_rows = int((bottom - top) // LEAD) + 1
    for i, r in enumerate(rows[:max_rows]):
        t = top + i * LEAD
        for col, (txt, bold) in r.items():
            if not txt:
                continue
            x, w = COL[col]
            if col in ("gross", "meas"):
                pg.text(x + w - 4, t, txt, bold, right=True, width=w - 4)
            else:
                pg.text(x, t, txt, bold, width=w)
    return rows[max_rows:]


def render(d, out_path, background=False):
    c = canvas.Canvas(out_path, pagesize=(PAGE_W, PAGE_H))
    c.setTitle(f"House B/L {d.get('bl_no', '')}")
    c.setAuthor("SHUFS Shipping")
    ox, oy = [v * 72 / 25.4 for v in d.get("offset_mm", [0, 0])]

    def new_page():
        if background and os.path.exists(BG):
            # placement measured from the original stationery PDF
            c.drawImage(ImageReader(BG), 0, PAGE_H - 792.75, width=613.5, height=796.5)
        return Page(c, ox, oy)

    pg = new_page()
    pg.box("bl_no", d.get("bl_no"), bold=True)
    pg.box("shipper", d.get("shipper"))
    pg.box("consignee", d.get("consignee"))
    pg.box("notify", d.get("notify_party") or "SAME AS CONSIGNEE")
    pg.box("pre_carriage", d.get("pre_carriage"))
    pg.box("receipt", d.get("place_of_receipt"))
    pg.box("vessel", " / ".join(x for x in (d.get("vessel"), d.get("voyage")) if x))
    pg.box("pol", d.get("port_of_loading"))
    pg.box("pod", d.get("port_of_discharge"))
    pg.box("delivery", d.get("place_of_delivery"))
    pg.box("final_dest", d.get("final_destination"))

    rest = draw_cargo(pg, cargo_rows(d), CARGO_TOP, CARGO_BOTTOM - LEAD)
    if rest:
        pg.text(COL["desc"][0], CARGO_BOTTOM, "*** CONTINUED ON ATTACHED RIDER ***", True)

    pg.box("words", packages_in_words(d.get("total_packages")), bold=True)
    terms = (d.get("freight_terms") or "FREIGHT PREPAID").upper()
    pg.box("charges", terms)
    pg.box("collect" if "COLLECT" in terms else "prepaid", "AS ARRANGED")
    payable = d.get("freight_payable_at") or (
        d.get("port_of_discharge") if "COLLECT" in terms else d.get("port_of_loading"))
    pg.box("payable_at", (payable or "").split(",")[0])
    pg.box("originals", d.get("originals", "03( THREE)"))
    pg.box("issue", f"{d.get('place_of_issue', '')}, {d.get('date_of_issue', '')}".strip(", "))
    pg.box("agent", d.get("delivery_agent"))
    pg.box("bkg_no", d.get("reference_no"))
    pg.box("sob", d.get("shipped_on_board_date"))

    page_no = 1
    while rest:
        c.showPage()
        page_no += 1
        pg = Page(c, ox, oy)
        pg.text(35, 36, f"RIDER PAGE {page_no - 1} TO B/L NO. {d.get('bl_no', '')}", True, size=10)
        pg.text(35, 52, " / ".join(x for x in (d.get("vessel"), d.get("voyage")) if x)
                + f"    {d.get('port_of_loading', '')} TO {d.get('port_of_discharge', '')}")
        rest = draw_cargo(pg, rest, 80, PAGE_H - 50)
    c.save()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    for flag, i in (("--offset-x", 0), ("--offset-y", 1)):
        if flag in sys.argv:
            off = list(data.get("offset_mm", [0, 0]))
            off[i] = float(sys.argv[sys.argv.index(flag) + 1])
            data["offset_mm"] = off
    layout = sys.argv[sys.argv.index("--layout") + 1] if "--layout" in sys.argv else data.get("layout", "shufs")
    if layout == "seasky":
        sys.path.insert(0, HERE)
        import seasky_layout
        seasky_layout.render(data, sys.argv[2], labels="--labels" in sys.argv)
    else:
        render(data, sys.argv[2], background="--background" in sys.argv or "--labels" in sys.argv)
    print(sys.argv[2])
