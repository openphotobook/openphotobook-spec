# Changelog

All notable changes to the OpenPhotobook specification, JSON schema, sample packages, and reference tooling are documented in this file.

## [0.2.0-draft] - 2026-12-08

### Added
- Separated optional `prepress_profile` definition (bleed, safe margin, gutter, spine/paper-bulk parameters, color space, ICC profile name & portable relative path, rendering intent, PDF/X standard, target/min DPI, split-cover rules) with two-track versioning (`schema_version`/`min_compatible_schema_version` and `print_spec_version`/`min_compatible_print_spec_version`).
- Optional `min_compatible_spec_version` root compatibility marker and portable `tags` metadata.
- Optional layer styling blocks: `mask`, `frame`, `edge_fade`, and `pattern_overlay`.
- Sample manifest `examples/prepress-styled-book/manifest.json` and validator checks in `tools/validate.py`.

## [0.1.0-draft] - 2026-12-01

### Added
- Initial repository structure (`spec/`, `schemas/`, `examples/`, `tools/`, `LICENSES/`).
- Dual-licensing model: **CC BY 4.0** for specification/documentation and **Apache-2.0** for schemas, examples, and tooling.
- Core JSON Schema (`schemas/openphotobook.schema.json`) supporting `product_type`, `binding`, pages/spreads, dimensions, bleed, core layer types (`image`, `text`, `shape`, `audio`, `video`, `hotspot`), attribution metadata, flipbook settings, and namespaced `extensions`.
- Format overview specification (`spec/format-overview.md`), minimal sample package (`examples/minimal-book/`), and reference validator (`tools/validate.py`).
