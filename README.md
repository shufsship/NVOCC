# SHUFS NVOCC

Claude plugins for NVOCC work (house B/Ls and manifest filing), kept separate from the SHUFS WMS warehouse app.

## Plugins
- **bl-from-google-form**: prepares house B/Ls (PDF on the SHUFS B/L stationery) from Google Form shipping instructions. See [plugins/bl-from-google-form](plugins/bl-from-google-form/README.md).
- **ceisa-nvocc-manifest**: files NVOCC house B/L manifests (inward and outward) in Indonesia's CEISA 4.0 portal from B/L PDFs. See [plugins/ceisa-nvocc-manifest](plugins/ceisa-nvocc-manifest/README.md).

## Install (Claude Code)
```
/plugin marketplace add shufsship/NVOCC
/plugin install bl-from-google-form@shufs-nvocc
/plugin install ceisa-nvocc-manifest@shufs-nvocc
```
