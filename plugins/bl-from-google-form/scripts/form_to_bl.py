#!/usr/bin/env python3
"""Convert one Google Form response into B/L data for make_bl.py, and check it.

Usage:
    python3 form_to_bl.py response.json bl.json [--bl-no BL123]

response.json is one responses-sheet row as {"Question title": "answer", ...}.
Prints a list of problems (errors block issuing, warnings need a look).
Exit code 1 if there are errors.
"""
import json
import re
import sys
from datetime import datetime

F = {  # form question titles (must match google-form/CreateBLForm.gs)
    "direction": "Direction",
    "reference": "Booking / reference no.",
    "consol": "Consol ref",
    "master_bl": "Master B/L no.",
    "bl_no": "House B/L no. (leave blank to auto-assign)",
    "shipper": "Shipper (name and address)",
    "consignee": "Consignee (name and address)",
    "notify": "Notify party (name and address)",
    "agent": "Delivery agent at destination",
    "vessel": "Vessel name",
    "voyage": "Voyage no.",
    "pre_carriage": "Pre-carriage by",
    "receipt": "Place of receipt",
    "pol": "Port of loading",
    "pod": "Port of discharge",
    "delivery": "Place of delivery",
    "final_dest": "Final destination",
    "sob": "Shipped on board date",
    "incoterm": "Incoterm",
    "freight": "Freight terms",
    "marks": "Marks and numbers",
    "summary": "Cargo summary",
    "total_pkgs": "Total packages",
    "containers": "Containers",
    "goods": "Description of goods",
    "hs": "HS code(s)",
    "dg": "Dangerous goods (IMO class, UN no., flashpoint)",
    "invoice": "Invoice no(s).",
    "net": "Net weight (kg)",
    "gross": "Gross weight (kg)",
    "cbm": "Volume (m3)",
    "note": "Special note (printed in bold)",
    "peb": "PEB no. and date",
    "npe": "NPE no. and date",
    "issue_place": "Place of issue",
    "issue_date": "Date of issue",
    "originals": "Number of originals",
    "remarks": "Remarks",
}

SIZE_MAP = {"20": "20'DV", "20GP": "20'DV", "20DV": "20'DV", "20DC": "20'DV",
            "40": "40'DV", "40GP": "40'DV", "40DV": "40'DV", "40DC": "40'DV",
            "40HC": "40'HC", "40HQ": "40'HC", "45HC": "45'HC", "20RF": "20'RF",
            "40RF": "40'RH", "40RH": "40'RH", "20OT": "20'OT", "40OT": "40'OT",
            "20FR": "20'FR", "40FR": "40'FR"}


def iso6346_ok(c):
    if not re.fullmatch(r"[A-Z]{4}\d{7}", c):
        return False
    vals, n = {}, 10
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if n % 11 == 0:
            n += 1
        vals[ch] = n
        n += 1
    s = sum((vals[ch] if ch.isalpha() else int(ch)) * 2 ** i for i, ch in enumerate(c[:10]))
    return s % 11 % 10 == int(c[10])


def num(s):
    try:
        return float(str(s).replace(",", "").strip())
    except ValueError:
        return None


def fmt_date(s, style):
    s = str(s or "").strip()
    for f in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%d-%b-%y", "%d-%b-%Y"):
        try:
            d = datetime.strptime(s, f)
            return d.strftime(style)
        except ValueError:
            pass
    return s


def lines(s):
    return [l.strip() for l in str(s or "").strip().splitlines()]


def convert(r, bl_no=None):
    g = lambda k: str(r.get(F[k], "") or "").strip()
    errors, warnings = [], []

    for k in ("shipper", "consignee", "vessel", "voyage", "pol", "pod", "total_pkgs",
              "containers", "goods", "gross", "cbm", "issue_place", "issue_date"):
        if not g(k):
            errors.append(f"Missing: {F[k]}")

    containers, tot_kg, tot_cbm = [], 0.0, 0.0
    for i, raw in enumerate(l for l in lines(g("containers")) if l):
        parts = [p.strip() for p in re.split(r"\s*\|\s*", raw)]
        parts += [""] * (6 - len(parts))
        no = re.sub(r"[\s-]", "", parts[0].upper())
        size = SIZE_MAP.get(re.sub(r"['\s]", "", parts[1].upper()), parts[1].upper())
        if not iso6346_ok(no):
            errors.append(f"Container {parts[0]!r}: not a valid ISO 6346 number (check digit)")
        if not parts[2]:
            warnings.append(f"Container {no}: no seal number (needed for the CEISA manifest)")
        kg, cbm = num(parts[4]), num(parts[5])
        if kg is not None:
            tot_kg += kg
        if cbm is not None:
            tot_cbm += cbm
        containers.append({"number": no, "size_type": size, "seal": parts[2],
                           "packages": parts[3], "gross_kg": parts[4], "cbm": parts[5]})
    nums = [c["number"] for c in containers]
    if len(nums) != len(set(nums)):
        errors.append("Duplicate container number")

    gross, cbm = num(g("gross")), num(g("cbm"))
    if containers and all(c["gross_kg"] for c in containers) and gross is not None \
            and abs(tot_kg - gross) > 1:
        warnings.append(f"Container gross weights add up to {tot_kg:,.3f} kg, total says {gross:,.3f} kg")
    if containers and all(c["cbm"] for c in containers) and cbm is not None and abs(tot_cbm - cbm) > 0.01:
        warnings.append(f"Container volumes add up to {tot_cbm:,.3f} m3, total says {cbm:,.3f} m3")
    net = num(g("net"))
    if net is not None and gross is not None and net > gross:
        errors.append("Net weight is more than gross weight")

    direction = g("direction")
    if direction.startswith("Export") and "INDONESIA" not in g("pol").upper():
        warnings.append("Direction is export from Indonesia but port of loading is not in Indonesia")
    if direction.startswith("Import") and "INDONESIA" not in g("pod").upper():
        warnings.append("Direction is import to Indonesia but port of discharge is not in Indonesia")
    if direction.startswith("Export") and not (g("peb") and g("npe")):
        warnings.append("Export from Indonesia without PEB/NPE: needed before the CEISA outward manifest")
    if not g("master_bl"):
        warnings.append("No master B/L no. (needed for the CEISA manifest)")

    desc_lines = [l for l in lines(g("goods")) if l]
    for c in containers:
        c["description"] = desc_lines
        if g("dg"):
            c["dg"] = g("dg").upper()
        if g("invoice"):
            c["invoice"] = g("invoice")
        if g("hs"):
            c["hs_code"] = g("hs")
    if containers and g("note"):
        containers[0]["bold_note"] = g("note").upper()

    counts = {}
    for c in containers:
        code = c["size_type"].replace("'", "").replace("DV", "")
        counts[code] = counts.get(code, 0) + 1
    word = "CONTAINER" if len(containers) == 1 else "CONTAINERS"
    summary = g("summary") or " & ".join(f"{n:02d} X {k}" for k, n in counts.items()) + f" {word} IN FCL"

    bl = {
        "bl_no": bl_no or g("bl_no") or "",
        "consol_ref": g("consol"),
        "reference_no": g("reference"),
        "master_bl": g("master_bl"),
        "direction": direction,
        "shipper": [l.upper() for l in lines(g("shipper"))],
        "consignee": [l.upper() for l in lines(g("consignee"))],
        "notify_party": [l.upper() for l in lines(g("notify"))] or ["SAME AS CONSIGNEE"],
        "delivery_agent": lines(g("agent")),
        "vessel": g("vessel").upper(),
        "voyage": g("voyage").upper(),
        "pre_carriage": g("pre_carriage").upper(),
        "place_of_receipt": g("receipt").upper(),
        "port_of_loading": g("pol").upper(),
        "port_of_discharge": g("pod").upper(),
        "place_of_delivery": (g("delivery") or g("pod")).upper(),
        "final_destination": g("final_dest").upper(),
        "marks": lines(g("marks")) or ["AS PER SHIPPING MARK"],
        "cargo_summary": summary.upper(),
        "total_packages": g("total_pkgs"),
        "containers": containers,
        "goods": desc_lines,
        "dg": g("dg").upper(),
        "hs_code": g("hs"),
        "invoice": g("invoice"),
        "special_note": g("note").upper(),
        "net_weight_kg": g("net") or None,
        "gross_weight_kg": g("gross"),
        "volume_cbm": g("cbm"),
        "shipped_on_board_date": fmt_date(g("sob"), "%d-%b-%y").upper() if g("sob") else "",
        "incoterm": g("incoterm").upper(),
        "freight_terms": g("freight") or "FREIGHT PREPAID",
        "remarks": [l.upper() for l in lines(g("remarks"))],
        "place_of_issue": g("issue_place").upper(),
        "date_of_issue": fmt_date(g("issue_date"), "%d-%b-%y"),
        "originals": g("originals") or "03( THREE)",
        "peb": g("peb"),
        "npe": g("npe"),
    }
    if not bl["bl_no"]:
        errors.append("No house B/L number: give one or let the agent assign the next number")
    return bl, errors, warnings


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        row = json.load(f)
    bl_no = sys.argv[sys.argv.index("--bl-no") + 1] if "--bl-no" in sys.argv else None
    bl, errors, warnings = convert(row, bl_no)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(bl, f, indent=2, ensure_ascii=False)
    for e in errors:
        print("ERROR:", e)
    for w in warnings:
        print("WARNING:", w)
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)
