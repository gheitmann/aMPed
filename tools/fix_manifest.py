"""Repairs the upscale manifest after the ESRGAN batch: entries that claim
"esrgan" but were never rewritten (old mtime) are set back to lanczos."""
from __future__ import annotations

import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
MANIFEST = os.path.join(ROOT, "report", "asset-upscale.json")
CUTOFF = time.time() - 3 * 3600


def main() -> None:
    data = json.load(open(MANIFEST, encoding="utf-8"))
    fixed = 0
    for rel, entry in data.items():
        if entry.get("how") != "esrgan":
            continue
        path = os.path.join(SKIN, rel)
        if os.path.exists(path) and os.path.getmtime(path) < CUTOFF:
            entry["how"] = "lanczos"
            fixed += 1
    json.dump(data, open(MANIFEST, "w", encoding="utf-8"), indent=1)
    kinds = {}
    for entry in data.values():
        kinds[entry.get("how")] = kinds.get(entry.get("how"), 0) + 1
    print(f"{fixed} Einträge korrigiert, Verteilung: {kinds}")


if __name__ == "__main__":
    main()
