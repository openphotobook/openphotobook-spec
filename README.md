# OpenPhotobook Specification (`v0.1.0-draft`)

Open specification, JSON schema, sample packages, and reference tooling for portable photobooks and interactive flipbooks.

## Status & Versioning

- **Current draft:** `v0.1.0-draft` (work in progress, subject to change prior to `v1.0.0`).
- **Release cadence:** Co-versioned alongside FlipForge releases until stabilizing for `v1.0.0`.

## Design Principles: Core Simplicity vs. Extensibility

OpenPhotobook follows a strict separation between a **minimal, stable core** and **controlled extensions**:

- **Focused Core:** Core structures cover project metadata, version identifiers, pages/spreads, dimensions and bleed, core visual/layout layers, and portable relative asset paths.
- **Controlled Extensions (`extensions`):** Domain-specific, interactive, or vendor-specific details (such as specialized print settings, interactive flipbook behaviors, or custom studio metadata) live in `extensions` namespaces rather than bloating the core specification.
- **Forward & Backward Compatibility:** Readers and converters should handle unknown `extensions` gracefully without breaking on optional or future fields, while keeping core data portable and free of local machine paths or secrets.
- **Tooling & Validation:** Specifications are paired with machine-readable schemas (`schemas/`), sample packages (`examples/`), and validation/conversion helpers (`tools/`) so implementations can verify compliance objectively.

## Repository Layout

- `spec/` — Human-readable format specification (`format-overview.md`).
- `schemas/` — Machine-readable JSON Schema (`openphotobook.schema.json`).
- `examples/` — Portable sample packages (`examples/minimal-book/`).
- `tools/` — Reference schema validator and converter interface (`validate.py`).
- `LICENSES/` — Full texts for dual licensing (`CC-BY-4.0.txt` and `APACHE-2.0.txt`).

## Quick Validation

```bash
python tools/validate.py examples/minimal-book/manifest.json
```

## Licensing

- **Specification & Documentation** (`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `spec/`): **CC BY 4.0** (`LICENSES/CC-BY-4.0.txt`).
- **Schemas, Examples & Tools** (`schemas/`, `examples/`, `tools/`): **Apache-2.0** (`LICENSES/APACHE-2.0.txt`).

## Contact

- Maintainership & inquiries: `openphotobook@flipforge.de`
