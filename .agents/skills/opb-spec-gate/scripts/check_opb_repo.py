from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FORBIDDEN_KEYS = {"shipping_address", "billing_address", "payment_intent", "iban", "credit_card", "pin", "session_token"}
DRIVE_RE = re.compile(r'["\'][A-Za-z]:\\\\|["\']/Users/|["\']/home/')


def main() -> int:
    issues: list[str] = []
    for folder in ("schemas", "examples"):
        base = ROOT / folder
        if not base.exists():
            continue
        for jf in sorted(base.rglob("*.json")):
            raw = jf.read_text(encoding="utf-8")
            if DRIVE_RE.search(raw):
                issues.append(f"{jf.relative_to(ROOT)}: Lokaler OS-Pfad gefunden")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                issues.append(f"{jf.relative_to(ROOT)}: Ungültiges JSON ({exc})")
                continue
            if isinstance(data, dict):
                leaked = FORBIDDEN_KEYS & set(data.keys())
                if leaked:
                    issues.append(f"{jf.relative_to(ROOT)}: Verbotene Keys ({sorted(leaked)})")

    if not (ROOT / "LICENSES" / "CC-BY-4.0.txt").exists() and not (ROOT / "LICENSE").exists():
        issues.append("Lizenzdateien (LICENSE / LICENSES/) fehlen")

    if issues:
        for i in issues:
            print(f"FAIL: {i}")
        return 1

    print("[OK] OpenPhotobook-spec Portabilitaets-, ADR-025- und Lizenz-Checks bestanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())