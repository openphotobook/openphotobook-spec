# Changelog

All notable changes to the OpenPhotobook specification, JSON schema, sample packages, and reference tooling are documented in this file.

## [0.6.3-draft]

### Added
- Portable font asset references with package-relative font and licence paths, SHA-256 integrity, family, weight, style and attribution metadata.
- Optional text-layer font weight, font style and fallback family fields.

### Changed
- Font references are part of the portable manifest contract; applications remain responsible for validating and installing font files under their own licensing rules.

## [0.6.2-draft]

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
