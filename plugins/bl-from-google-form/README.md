# B/L from Google Form plugin

Prepares SHUFS house bills of lading from Google Form shipping instructions, printed in the SEA SKY layout.

## Setup (one time)
1. Open https://script.google.com → **New project**.
2. Paste [`google-form/CreateBLForm.gs`](google-form/CreateBLForm.gs), click **Save**, choose `createBLForm`, click **Run** and approve the permissions.
3. The execution log shows three links: the **form to share** with shippers / your team, the form editor, and the **responses sheet**.

## Use
Ask Claude: "prepare the B/L for booking SJKT2612001" (or "the latest form response"). Claude:
1. reads the response from the sheet,
2. checks it (container check digits, seals, weights and volume totals, net ≤ gross, PEB/NPE for Indonesian exports, master B/L),
3. prints a labelled **draft** PDF for checking, then the stationery print after your approval,
4. offers to file the CEISA NVOCC manifest with the same data.

## Printing on your pre-printed stationery
The final B/L is the data-only PDF: it prints only the data, positioned for the SEA SKY / SHUFS pre-printed B/L (US Legal, 8.5 × 14 in).

Alignment test (first time, or after changing printer):
1. Print the data-only PDF on **plain paper** at **100% / Actual size** (not "Fit to page"), US Legal paper.
2. Hold it over a blank stationery sheet against the light and check the text sits inside the boxes.
3. If it is off, measure how many mm and print again with `--offset-x` / `--offset-y` (+ moves right / down), e.g. `--offset-x 2 --offset-y -1.5`.

## Scripts
```
python3 scripts/form_to_bl.py samples/form_response_export.json bl.json --bl-no SJKT0001
python3 scripts/make_bl.py bl.json SJKT0001.pdf            # data only, for pre-printed B/L paper
python3 scripts/make_bl.py bl.json SJKT0001-draft.pdf --labels   # with captions, for plain paper
```
`samples/BCN0305382.json` reproduces the SEA SKY B/L BCN0305382 and is the layout reference.
Requires Python 3 and `reportlab`. Uses Carlito/Calibri if installed, otherwise Helvetica.
