"""Check example privacy, portability and licence files before publication."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_KEYS = {"shipping_address", "billing_address", "payment_intent", "iban", "credit_card",
                "pin", "session_token", "access_token", "api_key", "user_id", "email"}
LOCAL_PATH = re.compile(r"^(?:[A-Za-z]:[\\/]|/(?:Users|home|root)/|\\\\)")


def inspect_manifest(value, location="$"):
    issues = []
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{location}.{key}"
            if key.casefold() in PRIVATE_KEYS:
                issues.append(f"{path}: private field")
            if (isinstance(child, str) and key.casefold().endswith("path")
                    and (child.startswith(("/", "\\")) or "\\" in child
                         or re.match(r"^[A-Za-z]:", child) or ".." in child.split("/"))):
                issues.append(f"{path}: unsafe path")
            issues.extend(inspect_manifest(child, path))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            issues.extend(inspect_manifest(child, f"{location}[{index}]"))
    elif isinstance(value, str) and LOCAL_PATH.match(value) and not location.casefold().endswith("path"):
        issues.append(f"{location}: local path")
    return issues


def main():
    issues = []
    manifests = sorted((ROOT / "examples").glob("*/manifest.json"))
    if not manifests:
        issues.append("No example manifests found")
    for path in manifests:
        data = json.loads(path.read_text(encoding="utf-8"))
        issues.extend(f"{path.relative_to(ROOT)}: {issue}" for issue in inspect_manifest(data))
    for name in ("CC-BY-4.0.txt", "APACHE-2.0.txt"):
        path = ROOT / "LICENSES" / name
        if not path.is_file() or path.stat().st_size < 10000:
            issues.append(f"Missing or incomplete licence text: {name}")
    if issues:
        print("\n".join(issues))
        return 1
    print("Example privacy, path and licence checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
