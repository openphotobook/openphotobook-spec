"""Compare reviewed schema files without executing code from another repository."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("canonical", type=Path)
    parser.add_argument("implementation", type=Path)
    args = parser.parse_args()
    left = json.loads(args.canonical.read_text(encoding="utf-8"))
    right = json.loads(args.implementation.read_text(encoding="utf-8"))
    if left != right:
        print("Schema mismatch. Compare the pinned revisions before updating either contract.")
        return 1
    print("Schemas match as parsed JSON.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
