# B/L from Google Form plugin

Prepares SHUFS house bills of lading from Google Form shipping instructions, on the SHUFS *Combined Transport Document Bill of Lading* stationery (US Letter).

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

## Printing
- **Final (pre-printed stationery):** `make_bl.py bl.json B.pdf` prints the data only, inside the boxes of the SHUFS stationery (US Letter, 8.5 × 11 in).
- **Draft / email:** `make_bl.py bl.json B-draft.pdf --background` prints the data over the stationery image (`assets/shufs_stationery.jpg`).

Alignment test (first time, or after changing printer):
1. Print the data-only PDF on **plain Letter paper** at **100% / Actual size** (not "Fit to page").
2. Hold it over a blank stationery sheet against the light and check the text sits inside the boxes.
3. If it is off, measure how many mm and print again with `--offset-x` / `--offset-y` (+ moves right / down), e.g. `--offset-x 2 --offset-y -1.5`.

## Scripts
```
python3 scripts/form_to_bl.py samples/form_response_export.json bl.json --bl-no SJKT0001
python3 scripts/make_bl.py bl.json SJKT0001.pdf                     # data only, for SHUFS stationery
python3 scripts/make_bl.py bl.json SJKT0001-draft.pdf --background  # on the stationery image, to email
python3 scripts/make_bl.py bl.json X.pdf --layout seasky            # old SEA SKY format (US Legal)
```
`samples/201-00343309-26.json` reproduces a SHUFS B/L; `samples/BCN0305382.json` reproduces the SEA SKY B/L.
Requires Python 3 and `reportlab`. Uses Carlito/Calibri if installed, otherwise Helvetica.
