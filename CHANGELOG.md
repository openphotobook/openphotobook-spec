# Changelog

All notable changes to the OpenPhotobook specification, JSON schema, sample packages, and reference tooling are documented in this file.

## [0.7.0-draft]

### Added
- Explicit `pdf` and `stl` asset media kinds. Legacy FlipForge `other` records can be identified by filename extension on import.
- Optional spread and layer automation protection, with inherited spread protection.

### Changed
- Define and validate normalized image crop coordinates and scale.
- Document symmetric cover panel geometry and the boundary between portable
  layer positions and editor-local automatic layout controls.

## [0.6.0-draft]

### Added
- Versioned semantic HTML text, caption references, reading order and media accessibility.
- Typed interaction actions and the bounded Web Annotation target profile.
- Dublin Core descriptive metadata and a pinned local JSON-LD context.

### Changed
- Validate safe text, target references, media paths and supported versions.
- No general migration is specified. Existing older readers may omit new fields and must report losses.

## [0.5.1-draft] - 2026-12-18

### Fixed
- Accept nullable optional layer paths and validate nested frame and overlay asset paths.

### Changed
- Document FlipForge-led development and optional backward compatibility until FlipForge 1.0. Private cross-repository checks run in FlipForge CI.

## [0.4.0-draft] - 2026-12-14

### Changed
- Version the coordinated FlipForge-native core schema, examples, rights, and package-integrity contract as OpenPhotobook 0.4.0-draft.
- Keep application runtime, account identities, local paths, and online interactions outside portable book content.

## [0.5.0-draft] - 2026-12-15

### Added
- Core `book.design_style` tokens and a portable printed spine-panorama image placement.

### Changed
- Move editor-only auto-layout controls, free-text prompts, manga presets, character sheets, precise geolocation and spine-chain metadata out of the portable manifest by default. Preserve rendered layer geometry and the printed spine image; applications must make export omissions explicit.
- Define asset IDs as book-scoped reference keys, not account or globally identifying IDs.
- Bump the independently versioned schema and minimum compatible specification version to 0.5.0-draft.

### Changed
- Replace the former page wrapper with FlipForge-native ordered spreads and layer geometry; align the OPB and vendored schema contracts.
- Define Owner, Editor, Viewer, and scoped Guest roles, book-level permission semantics, and the deterministic SHA-256 package digest scope. Exclude signatures and publisher-authenticity claims.
- Set the independent OPB draft version to 0.4.0. The prior private FlipForge JSON is rejected; no reader or migration path is provided.
- Require JSON Schema validation; fail if the required dependency is unavailable.

## [0.3.0-draft] - 2026-12-14

### Added
- Core `book`, `print_profile`, and `assets` fields for portable FlipForge reference behavior.
- Core `rights` and `integrity` fields, including service-side role mapping and the package digest contract.
- FlipForge-native spread/layer fields, core rights, and package integrity; this draft intentionally breaks the prior private project JSON.
- Portable audio asset metadata (`audio_path`, duration, RMS, peak, and level status) so audio library facts survive manifest/package round trips.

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
