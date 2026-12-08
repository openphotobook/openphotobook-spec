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
| `spec_version` | Yes | Semantic version of the specification (e.g., `"0.2.0-draft"`). |
| `min_compatible_spec_version` | No | Lowest reader `spec_version` able to safely read this manifest. |
| `title` | Yes | Human-readable title of the book or publication. |
| `unit` | No | Measurement unit (`"mm"`, `"px"`, `"pct"`), defaults to `"mm"`. |
| `product_type` | No | Optional print format (`"photobook"`, `"calendar"`, `"booklet"`, `"card_deck"`, `"single_print"`), defaults to `"photobook"`. |
| `binding` | No | Optional binding type (`"hardcover"`, `"layflat"`, `"softcover"`, `"saddle_stitch"`, `"spiral"`, `"none"`). |
| `tags` | No | Optional array of portable classification tags. |
| `prepress_profile` | No | Separated print-shop prepress profile (`bleed_mm`, `safe_margin_mm`, `gutter_mm`, spine/paper-bulk, `color_space`, `icc_profile_name`, optional relative `icc_profile_rel_path`, `rendering_intent`, `pdf_standard`, `min_dpi`, `split_cover_inner`) with two-track versioning (`schema_version` + `min_compatible_schema_version` and `print_spec_version` + `min_compatible_print_spec_version`). |
| `pages` | Yes | Ordered array of pages or spreads with dimensions, bleed, background, and layers. |
| `flipbook` | No | Optional interactive web/offline flipbook settings (`enabled`, `allow_download`, `allow_print`). |
| `extensions` | No | Namespaced object for vendor- or domain-specific metadata (e.g., `extensions.flipforge`). |

## 5. Layers, Styling & Attribution Metadata

Supported core layer types:
- `image` — Raster or vector visual asset referenced via `asset_path`, optional crop viewport (`crop`), optional styling blocks (`mask`, `frame`, `edge_fade`, `pattern_overlay`), `tags`, and optional license/attribution metadata (`license_id`, `requires_attribution`, `attribution_text`, `source_url`).
- `text` — Text frame with `text`, optional `font_family`, `font_size`, `color`, and `align`.
- `shape` — Vector shape primitive (`rect`, `circle`, `line`, `polygon`) with optional `pattern_overlay` and `frame`.
- `audio` / `video` — Multimedia clip referenced via `asset_path` for interactive flipbooks (with optional static poster frame for print).
- `hotspot` — Interactive region (`url`, `page_target`, `lightbox`, `media_trigger`) with optional percentage bounds.

## 6. Two-Track Versioning, Prepress Separation & Data Isolation

- **Format vs. Prepress Separation:** Book/card trim dimensions remain in pages/product definitions, while print-shop production rules (`prepress_profile`) carry bleed, safe margins, gutter, spine/paper-bulk parameters, color space/ICC references, rendering intent, PDF/X standard, min-DPI, and split-cover rules.
- **Two-Track Versioning:** Structure/interface changes (`spec_version` / `schema_version` + `min_compatible_*`) evolve independently of print-shop spec revisions (`print_spec_version` + `min_compatible_print_spec_version`).
- **Strict Data Isolation:** Shipping addresses, billing/payment records, account PII, credentials, and local OS filesystem paths MUST NEVER appear in manifests or prepress profiles.
- Unknown keys inside `extensions.<namespace>` MUST be preserved during round-trip conversions and ignored by readers that do not implement that namespace.
- Core objects prohibit arbitrary undeclared top-level keys (`additionalProperties: false` in `openphotobook.schema.json`) to prevent typos and schema drift.
