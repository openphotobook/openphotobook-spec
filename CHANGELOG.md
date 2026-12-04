# Changelog

All notable changes to the OpenPhotobook specification, JSON schema, sample packages, and reference tooling are documented in this file.

## [0.1.0-draft] - 2026-12-01

### Added
- Initial repository structure (`spec/`, `schemas/`, `examples/`, `tools/`, `LICENSES/`).
- Dual-licensing model: **CC BY 4.0** for specification/documentation and **Apache-2.0** for schemas, examples, and tooling.
- Core JSON Schema (`schemas/openphotobook.schema.json`) supporting `product_type`, `binding`, pages/spreads, dimensions, bleed, core layer types (`image`, `text`, `shape`, `audio`, `video`, `hotspot`), attribution metadata, flipbook settings, and namespaced `extensions`.
- Format overview specification (`spec/format-overview.md`), minimal sample package (`examples/minimal-book/`), and reference validator (`tools/validate.py`).
