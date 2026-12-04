# Contributing to OpenPhotobook

Thank you for your interest in OpenPhotobook!

## Core Principles

1. **Keep the Core Minimal:** Proposals for new top-level or core layer properties must solve a broad, interoperable photobook or flipbook use case.
2. **Use `extensions` for Specialization:** Vendor-specific, experimental, or niche print features belong under `extensions.<namespace>` (for example `extensions.flipforge`).
3. **Strict Portability:** Never commit absolute local drive paths (`C:\...`, `W:\...`, `/Users/...`), API keys, tokens, or personal user data into schemas, documentation, or sample packages.
4. **Schema + Example Sync:** Every schema change in `schemas/openphotobook.schema.json` must update `spec/format-overview.md`, `CHANGELOG.md`, and pass `python tools/validate.py`.

## Licensing of Contributions

- Documentation and specification text contributions are licensed under **CC BY 4.0**.
- Schema, sample package, and tooling contributions are licensed under **Apache-2.0**.
