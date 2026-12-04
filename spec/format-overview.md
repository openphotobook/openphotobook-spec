# OpenPhotobook Format Overview (`v0.1.0-draft`)

## 1. Purpose & Scope

**OpenPhotobook** defines a portable, self-contained exchange format for photobooks and interactive digital flipbooks. While primarily focused on photobooks (spreads, print dimensions, bleed, binding, and interactive flipbook overlays), optional `product_type` and `binding` metadata allow related print formats (such as calendars, booklets, card decks, and single prints) to reuse the same core model without bloating core parsers.

## 2. Package Structure & Portability

An OpenPhotobook package is either a directory or a ZIP archive (`.opb` or `.zip`) containing `manifest.json` at its root and relative asset subdirectories:

```text
my-photobook/
├── manifest.json
└── assets/
    ├── photos/
    ├── graphics/
    └── media/
```

### Portability Rules
- All `asset_path` values MUST be relative POSIX-style paths (e.g., `assets/photos/cover.jpg`).
- Absolute filesystem paths (`C:\...`, `W:\...`, `/home/...`), parent traversal (`../`), and embedded secrets/tokens are strictly forbidden.

## 3. Coordinate System & Units

- Default unit is millimeters (`"unit": "mm"`), with origin `(0, 0)` at the top-left corner of the trim box.
- `bleed` specifies uniform trim bleed in the active unit (typically `3` mm for print).
- Interactive flipbook overlays MAY additionally declare normalized percentage coordinates (`x_pct`, `y_pct`, `w_pct`, `h_pct` in range `0..100`) for resolution-independent web viewers.

## 4. Core Manifest Fields

| Field | Required | Description |
| :--- | :--- | :--- |
| `spec` | Yes | Constant identifier `"openphotobook"`. |
| `spec_version` | Yes | Semantic version of the specification (e.g., `"0.1.0-draft"`). |
| `title` | Yes | Human-readable title of the book or publication. |
| `unit` | No | Measurement unit (`"mm"`, `"px"`, `"pct"`), defaults to `"mm"`. |
| `product_type` | No | Optional print profile (`"photobook"`, `"calendar"`, `"booklet"`, `"card_deck"`, `"single_print"`), defaults to `"photobook"`. |
| `binding` | No | Optional binding type (`"hardcover"`, `"layflat"`, `"softcover"`, `"saddle_stitch"`, `"spiral"`, `"none"`). |
| `pages` | Yes | Ordered array of pages or spreads with dimensions, bleed, background, and layers. |
| `flipbook` | No | Optional interactive web/offline flipbook settings (`enabled`, `allow_download`, `allow_print`). |
| `extensions` | No | Namespaced object for vendor- or domain-specific metadata (e.g., `extensions.flipforge`). |

## 5. Layers & Attribution Metadata

Supported core layer types:
- `image` — Raster or vector visual asset referenced via `asset_path`, optional crop viewport (`crop`), and optional license/attribution metadata (`license_id`, `requires_attribution`, `attribution_text`, `source_url`).
- `text` — Text frame with `text`, optional `font_family`, `font_size`, `color`, and `align`.
- `shape` — Vector shape primitive (`rect`, `circle`, `line`, `polygon`).
- `audio` / `video` — Multimedia clip referenced via `asset_path` for interactive flipbooks (with optional static poster frame for print).
- `hotspot` — Interactive region (`url`, `page_target`, `lightbox`, `media_trigger`) with optional percentage bounds.

## 6. Extensibility & Compatibility

- Unknown keys inside `extensions.<namespace>` MUST be preserved during round-trip conversions and ignored by readers that do not implement that namespace.
- Core objects prohibit arbitrary undeclared top-level keys (`additionalProperties: false` in `openphotobook.schema.json`) to prevent typos and schema drift.
