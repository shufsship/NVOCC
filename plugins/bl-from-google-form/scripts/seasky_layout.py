#!/usr/bin/env python3
"""Print a house B/L in the SEA SKY layout (data only, for pre-printed B/L stationery).

Usage:
    python3 make_bl.py bl.json out.pdf [--labels] [--offset-x MM] [--offset-y MM]

--labels adds light field captions and box lines, for printing on plain paper.
--offset-x / --offset-y shift all printing to line up with pre-printed stationery
(millimetres; + moves right / down). Can also be set in bl.json as "offset_mm": [x, y].
Positions are measured from the SEA SKY print format (US Legal, 612 x 1008 pt).
Description lines that do not fit on page 1 go to an attached rider page.
"""
import json
import os
import sys

from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

PAGE_W, PAGE_H = 612, 1008
SIZE = 11
LEAD = 14.5
ASCENT = 8.3  # baseline offset below glyph top for 11 pt Calibri/Carlito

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

# Column x positions and row tops (pt from top) measured from the SEA SKY format.
X_LEFT, X_DESC, X_WT, X_MID, X_REF_LBL, X_REF = 40, 196, 452, 316, 365, 452
TOP = {
    "bl_no": 35, "consol": 52, "shipper": 66, "consignee": 160, "notify": 261,
    "vessel": 302, "ports": 336, "cargo": 378, "desc_limit": 650,
    "freight": 665, "agent": 709, "remarks": 738, "issue": 791, "originals": 817,
}


def y(top):
    return PAGE_H - top - ASCENT


def lines_of(v):
    if v is None:
        return []
    out = [str(x).rstrip() for x in v] if isinstance(v, list) else str(v).rstrip().splitlines()
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def text(c, x, top, s, bold=False, size=SIZE):
    c.setFont(FONT_B if bold else FONT, size)
    c.drawString(x, y(top), str(s))


def block(c, x, top, lines, max_lines=None, bold=False):
    for i, s in enumerate(lines[:max_lines] if max_lines else lines):
        text(c, x, top + i * LEAD, s, bold)


def fit(s, width, size=SIZE):
    """Shrink font size so a single line fits the column width."""
    while size > 7 and pdfmetrics.stringWidth(s, FONT, size) > width:
        size -= 0.5
    return size


def container_desc_lines(d):
    out = []
    head = d.get("cargo_summary")
    if head:
        out += lines_of(head)
    if d.get("load_clause", True):
        out.append("Shipper loaded and count the stow:")
    total_pkgs = d.get("total_packages")
    if total_pkgs:
        out.append(f"STC {total_pkgs}")
    for i, ct in enumerate(d.get("containers", [])):
        if i:
            out.append("")
        seal = f"  SEAL: {ct['seal']}" if ct.get("seal") else ""
        out.append(("B", f"CONT. {ct['number']} ({ct.get('size_type', '')}){seal}"))
        if ct.get("packages"):
            out.append(f"{ct['packages']} STC")
        out += lines_of(ct.get("description"))
        if ct.get("dg"):
            out.append(ct["dg"])
        if ct.get("invoice"):
            out.append(f"INVOICE: {ct['invoice']}")
        if ct.get("hs_code"):
            out.append(f"HS CODE: {ct['hs_code']}")
        out += [("B", s) for s in lines_of(ct.get("bold_note"))]
    out += lines_of(d.get("description_footer"))
    # drop a leading blank
    while out and out[0] == "":
        out.pop(0)
    return out


def draw_labels(c):
    c.setStrokeColor(Color(0.6, 0.6, 0.6))
    c.setFillColor(Color(0.45, 0.45, 0.45))
    c.setLineWidth(0.5)
    cap = [
        (X_LEFT, 52, "SHIPPER"), (X_LEFT, 146, "CONSIGNEE"), (X_LEFT, 247, "NOTIFY PARTY"),
        (X_REF_LBL, 287, "VESSEL / VOYAGE"), (X_LEFT, 322, "PLACE OF RECEIPT"),
        (171, 322, "PORT OF LOADING"), (X_MID, 322, "PORT OF DISCHARGE"),
        (X_WT, 322, "PLACE OF DELIVERY"), (X_LEFT, 364, "MARKS & NUMBERS"),
        (X_DESC, 364, "NO. & KIND OF PACKAGES / DESCRIPTION OF GOODS"),
        (X_WT, 364, "WEIGHT / MEASUREMENT"), (X_MID, 695, "DELIVERY AGENT"),
        (X_REF_LBL, 777, "PLACE AND DATE OF ISSUE"), (X_LEFT, 803, "NUMBER OF ORIGINAL B/L"),
        (X_REF_LBL, 21, "B/L NO."),
    ]
    for x, top, s in cap:
        c.setFont(FONT, 6.5)
        c.drawString(x, PAGE_H - top - 5, s)
    for top in (45, 140, 241, 316, 358, 655, 690, 775):
        c.line(30, PAGE_H - top, 582, PAGE_H - top)
    c.setFillColor(Color(0, 0, 0))


def render(d, out_path, labels=False):
    c = canvas.Canvas(out_path, pagesize=(PAGE_W, PAGE_H))
    ox, oy = d.get("offset_mm", [0, 0])
    c.translate(ox * 72 / 25.4, -oy * 72 / 25.4)
    c.setTitle(f"House B/L {d.get('bl_no', '')}")
    c.setAuthor(d.get("issuer", "SHUFS Shipping"))
    if labels:
        draw_labels(c)

    text(c, 480, TOP["bl_no"], d["bl_no"])
    if d.get("consol_ref"):
        text(c, X_REF_LBL, TOP["consol"], "Consol Ref")
        text(c, X_REF, TOP["consol"], d["consol_ref"])
    if d.get("reference_no"):
        text(c, X_REF_LBL, TOP["shipper"], "Reference No")
        text(c, X_REF, TOP["shipper"], d["reference_no"])

    block(c, X_LEFT, TOP["shipper"], lines_of(d["shipper"]), 5)
    block(c, X_LEFT, TOP["consignee"], lines_of(d["consignee"]), 5)
    block(c, X_LEFT, TOP["notify"], lines_of(d.get("notify_party", "SAME AS CONSIGNEE")), 3)

    vv = d["vessel"] + (f" / {d['voyage']}" if d.get("voyage") else "")
    text(c, 396, TOP["vessel"], vv)

    for x, key, w in [(X_LEFT, "place_of_receipt", 128), (171, "port_of_loading", 140),
                      (X_MID, "port_of_discharge", 132), (X_WT, "place_of_delivery", 130)]:
        s = d.get(key, "")
        if not s:
            continue
        size = fit(s, w)
        if size >= 9 or "," not in s:
            c.setFont(FONT, max(size, 7))
            c.drawString(x, y(TOP["ports"]), s)
        else:  # wrap "CITY (PORT), COUNTRY" onto two lines rather than shrinking it unreadably
            first, rest = s.rsplit(",", 1)
            for i, part in enumerate([first + ",", rest.strip()]):
                c.setFont(FONT, max(fit(part, w, 9.5), 7))
                c.drawString(x, y(TOP["ports"] + i * 11), part)

    # Marks (left column) and weights (right column)
    marks = lines_of(d.get("marks", "AS PER SHIPPING MARK"))
    marks_top = TOP["cargo"]
    block(c, X_LEFT, marks_top, marks, 11)
    wt = []
    if d.get("net_weight_kg") is not None:
        wt += [("B", "NET WT KGS:"), f"{d['net_weight_kg']}"]
    wt += [("B", "Gross WT KGS:"), f"{d['gross_weight_kg']}", ("B", "VOL:"), f"{d['volume_cbm']} M3"]
    for i, s in enumerate(wt):
        bold = isinstance(s, tuple)
        text(c, X_WT, TOP["cargo"] + i * LEAD, s[1] if bold else s, bold)

    # Description column, with rider page when it overflows
    desc = container_desc_lines(d)
    max_rows = int((TOP["desc_limit"] - TOP["cargo"]) // LEAD) + 1
    rider = []
    if len(desc) > max_rows:
        rider = desc[max_rows - 1:]
        desc = desc[:max_rows - 1] + [("B", "*** CONTINUED ON ATTACHED RIDER ***")]
    top = TOP["cargo"]
    for s in desc:
        if s == "":
            top += LEAD * 0.7  # short gap between containers, as on the SEA SKY print
            continue
        bold = isinstance(s, tuple)
        line = s[1] if bold else s
        c.setFont(FONT_B if bold else FONT, fit(line, X_WT - X_DESC - 6))
        c.drawString(X_DESC, y(top), line)
        top += LEAD

    # Shipped on board / incoterm, placed under the marks
    sob_top = max(577, marks_top + (len(marks) + 1) * LEAD)
    if d.get("shipped_on_board_date"):
        text(c, X_LEFT, sob_top, "SHIPPED ON BOARD DATE:", True)
        text(c, 56, sob_top + LEAD, d["shipped_on_board_date"])
    if d.get("incoterm"):
        text(c, X_LEFT, sob_top + 2 * LEAD, f"INCOTERM: {d['incoterm']}")

    text(c, X_LEFT, TOP["freight"], d.get("freight_terms", "FREIGHT PREPAID"))
    block(c, X_MID, TOP["agent"], lines_of(d.get("delivery_agent")), 5)
    rem = lines_of(d.get("remarks", "All the destination charges in consignee account"))
    block(c, X_LEFT, TOP["remarks"], rem, 3)
    text(c, 418, TOP["issue"], f"{d['place_of_issue']}, {d['date_of_issue']}")
    text(c, 262, TOP["originals"], d.get("originals", "03( THREE)"))

    if rider:
        c.showPage()
        c.translate(ox * 72 / 25.4, -oy * 72 / 25.4)
        if labels:
            c.setFont(FONT, 6.5)
        text(c, X_LEFT, 35, f"RIDER TO B/L NO. {d['bl_no']}", True)
        text(c, X_LEFT, 50, f"{vv}   {d.get('port_of_loading', '')} TO {d.get('port_of_discharge', '')}")
        for i, s in enumerate(rider):
            bold = isinstance(s, tuple)
            text(c, X_LEFT, 80 + i * LEAD, s[1] if bold else s, bold)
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
    render(data, sys.argv[2], labels="--labels" in sys.argv)
    print(sys.argv[2])
