"""Project descriptive metadata into JSON-LD using the bundled context."""
import json
import sys
from pathlib import Path

if __package__:
    from .portable_semantics import book_jsonld
else:
    from portable_semantics import book_jsonld

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/export_jsonld.py manifest.json")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(book_jsonld(data), ensure_ascii=False, indent=2))
