# Contributing to OpenPhotobook

Thank you for your interest in OpenPhotobook!

## Core Principles

1. **Keep the Core Minimal and Complete:** Core properties solve portable photobook/flipbook use cases. FlipForge is the leading product/reference implementation; assess each feature that changes portable book behavior for core standardization and synchronize the schema before or alongside the FlipForge implementation.
2. **Use `extensions` for Specialization:** Only genuinely vendor-specific, experimental, or runtime-only data belongs under `extensions.<namespace>` (for example `extensions.flipforge`).
3. **Strict Portability:** Never commit absolute local drive paths (`C:\...`, `W:\...`, `/Users/...`), API keys, tokens, or personal user data into schemas, documentation, or sample packages.
4. **Schema + Example Sync:** Every schema change in `schemas/openphotobook.schema.json` must update `spec/format-overview.md`, `CHANGELOG.md`, and validate both example manifests using the commands in the README. Run `python -m unittest discover -s tests`; schema validation requires the declared dependency.

## Licensing of Contributions

- Documentation and specification text contributions are licensed under **CC BY 4.0**.
- Schema, sample package, and tooling contributions are licensed under **Apache-2.0**.
