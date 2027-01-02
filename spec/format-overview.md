# OpenPhotobook Format Overview (`v0.6.3-draft`)

## 1. Purpose & Scope

**OpenPhotobook** defines a portable, self-contained exchange format for photobooks and interactive digital flipbooks. While primarily focused on photobooks (spreads, print dimensions, bleed, binding, and interactive flipbook overlays), optional `product_type` and `binding` metadata allow related print formats (such as calendars, booklets, card decks, and single prints) to reuse the same core model without bloating core parsers.

FlipForge is the leading product and reference implementation for OpenPhotobook. Portable book capabilities developed in FlipForge drive coordinated evolution of this core specification before or alongside their implementation; genuinely application-specific UI/runtime data remains outside the portable core.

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

### Image crop and cover panels

The optional layer `crop` object contains `x` and `y` in [-1, 1] and
`scale` in [1, 5]. Zero pan centers the source image. Positive pan moves
the image right or down, revealing the left or top of the source. At scale
1, use the largest source rectangle matching the content box aspect ratio.
Divide its dimensions by scale. Subtract each pan value multiplied by half
the remaining source extent from the centered crop origin. Use orientation-
corrected source dimensions. Layer rotation is separate from the crop.

For the symmetric cover model, the physical trim panels have widths of
page width, spine width and page width, in that order. Their coordinates
exclude outer bleed. The print profile supplies the dimensions and spine
width. Supplier-specific hinges and turn-ins require a separate print
specification. Automatic layout controls remain editor-local; the portable
layers contain the resulting geometry.

| Field | Required | Description |
| :--- | :--- | :--- |
| `spec` | Yes | Constant identifier `"openphotobook"`. |
| `spec_version` | Yes | Semantic version of the specification (e.g., `"0.6.3-draft"`). |
| `min_compatible_spec_version` | No | Lowest reader `spec_version` able to safely read this manifest. |
| `title` | Yes | Human-readable title of the book or publication. |
| `unit` | No | Measurement unit (`"mm"`, `"px"`, `"pct"`), defaults to `"mm"`. |
| `product_type` | No | Optional print format (`"photobook"`, `"calendar"`, `"booklet"`, `"card_deck"`, `"single_print"`), defaults to `"photobook"`. |
| `binding` | No | Optional binding type (`"hardcover"`, `"layflat"`, `"softcover"`, `"saddle_stitch"`, `"spiral"`, `"none"`). |
| `tags` | No | Optional array of portable classification tags. |
| `prepress_profile` | No | Separated print-shop prepress profile (`bleed_mm`, `safe_margin_mm`, `gutter_mm`, spine/paper-bulk, `color_space`, `icc_profile_name`, optional relative `icc_profile_rel_path`, `rendering_intent`, `pdf_standard`, `min_dpi`, `split_cover_inner`) with two-track versioning (`schema_version` + `min_compatible_schema_version` and `print_spec_version` + `min_compatible_print_spec_version`). |
| `spreads` | Yes | Ordered array of FlipForge-compatible spreads, each with its native background and layer structure. |
| `book` | No | Portable book identity and metadata such as stable ID, reading direction, page numbering, book audio, reusable `design_style` tokens, and an optional printed `spine_panorama`. `title` remains the root title. |
| `print_profile` | No | Page dimensions and binding profile used by the authoring application; distinct from the optional print-shop `prepress_profile`. |
| `assets` | No | Portable inventory of included media with package-relative paths and reusable metadata, including optional audio duration/RMS/peak measurements and level status. |
| `fonts` | No | Optional font assets with package-relative font and licence paths, a SHA-256 digest, family, weight, style and attribution metadata. |

Asset `media_kind` accepts `photo`, `video`, `audio`, `pdf`, `stl` and `other`. PDF and STL identify document and 3D model assets respectively. Older FlipForge exports used `other` for these files; FlipForge restores their kind from the filename extension on import. Older readers may reject the new values. The format does not define a general downgrade procedure.

Each `assets[].id` is a book-scoped reference key used by layer `asset_id` fields. It identifies that asset only within the manifest; readers must not interpret it as an account, owner or globally identifying user ID. Preserve the ID and all references during a round trip.
| `flipbook` | No | Optional interactive web/offline flipbook settings (`enabled`, `allow_download`, `allow_print`). |
| `rights` | No | Book-level visibility and permission declarations. Role semantics are defined by the spec; member identities, PINs, and service credentials remain server-side. |
| `integrity` | No | SHA-256 digest and scope for deterministic package content verification. |
| `extensions` | No | Namespaced data for genuinely vendor-specific or runtime-only features. Portable book behavior belongs in core. |

## 5. Layers, Styling & Attribution Metadata

`book.design_style` carries portable reusable typography and appearance tokens. It is optional; when absent, readers use their documented local defaults. It does not replace rendered layer geometry or per-layer styling. Free-text prompts, manga generation presets, character sheets and prompt/reference IDs are editor/runtime data and are not exported by default. Spread auto-layout controls are also editor-only: export the resulting layer geometry so rendered appearance survives without the generation controls. Existing spread `edge_fade_*` and `deckle_edge_*` settings define portable appearance and default to no fade and no deckle edge.

`book.spine_panorama` may point to a relative `image_path` and carries the physical scale, crop origin, book height, spine width, bleed and vertical alignment needed to render the printed spine. It stores the completed panorama image and current-book print placement, not local image IDs, hashes, source book titles or predecessor-chain editor state. The image is included in the package inventory. Readers can print the same current spine; continuing an editor-only multi-book chain is not guaranteed.

Photo palette and tags are portable optional metadata (empty by default). Precise `geo` data is privacy-sensitive: an application must omit it unless the user explicitly chooses a portable purpose. FlipForge's default export omits it and reports the omission; an import may retain it locally.

Supported core layer types:
- `image` — Raster or vector visual asset referenced via stable `asset_id` from the root `assets` inventory, optional crop viewport (`crop`), optional styling blocks (`mask`, `frame`, `edge_fade`, `pattern_overlay`), `tags`, and optional license/attribution metadata (`license_id`, `requires_attribution`, `attribution_text`, `source_url`).
- `text` — Text frame with `text`, optional `font_family`, `font_size`, `color`, and `align`.
- `shape` — Vector shape primitive (`rect`, `circle`, `line`, `polygon`) with optional `pattern_overlay` and `frame`.
- `audio` / `video` — Multimedia clip referenced via stable `asset_id` from the root `assets` inventory for interactive flipbooks (with optional static poster frame for print).
- `hotspot` — Interactive region (`url`, `page_target`, `lightbox`, `media_trigger`) with optional percentage bounds.

### Portable font references

`fonts` identifies font files included in a package. Each record carries a relative `path`, SHA-256 digest, family, weight and licence file reference; optional metadata can identify the font version, style, reserved font name and copyright notice. Text layers may declare `font_weight`, `font_style` and `fallback_font_family`. Font installation and licence acceptance remain application responsibilities. Older readers may ignore or reject these fields; the format does not promise font installation across applications.

## 6. Book Rights, Integrity & Data Isolation

OpenPhotobook v0.4 defines four roles: **Owner** (including administrator), **Editor** (including publisher), **Viewer**, and scoped **Guest**. Owner manages membership, visibility, access codes, and book lifecycle. Editor edits content/assets, exports the editable OPB, and publishes revisions, but cannot change member roles or transfer ownership. Viewer reads the complete book subject to the book-level policy. Guest receives only the scopes attached to its revocable link, such as view, comment, like, or upload. There is no separate Moderator role.

Role assignments and service identities are not embedded in a portable OPB. The hosting service maps authenticated identities and scoped links to these core roles and enforces the ACL on every request. PIN values and credentials stay outside the package. Local authoring and print output do not require a sharing policy. Comments, likes, and other viewer activity are service records, not book content, and do not change the package digest.

The `integrity` digest uses `sha-256` and `opb-package-v1`. Hash `b"opb-package-v1\n" + JCS(manifest without the entire integrity object) + b"\n" + JCS(inventory)`, where JCS is RFC 8785. The inventory is an array sorted by case-sensitive Unicode code-point order of normalized relative path; each record contains `path`, byte `size`, and lowercase SHA-256 of that file. It includes every package file except the root manifest itself. ZIP timestamps, compression, ordering, and other container metadata are excluded. Rights declarations are included. A verifier can detect accidental or partial modification; because the embedded digest and rights are editable together, it does not prove publisher identity or prevent editing/copying. A separately trusted local or server revision digest is authoritative for update decisions. Digital signatures are not part of this version. See [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html).

## 7. Two-Track Versioning, Prepress Separation & Data Isolation

- **Format vs. Prepress Separation:** Book/card trim dimensions remain in `print_profile` and product definitions, while print-shop production rules (`prepress_profile`) carry bleed, safe margins, gutter, spine/paper-bulk parameters, color space/ICC references, rendering intent, PDF/X standard, min-DPI, and split-cover rules.
- **Two-Track Versioning:** Structure/interface changes (`spec_version` / `schema_version` + `min_compatible_*`) evolve independently of print-shop spec revisions (`print_spec_version` + `min_compatible_print_spec_version`).
- **Strict Data Isolation:** Shipping addresses, billing/payment records, account PII, credentials, and local OS filesystem paths MUST NEVER appear in manifests or prepress profiles.
- Unknown keys inside `extensions.<namespace>` MUST be preserved during round-trip conversions and ignored by readers that do not implement that namespace.
- Portable fields MUST NOT be moved into a vendor extension to avoid updating this specification. FlipForge is the leading product/reference implementation; shared behavior is coordinated into core after the FlipForge implementation is tested.
- Core objects prohibit arbitrary undeclared top-level keys (`additionalProperties: false` in `openphotobook.schema.json`) to prevent typos and schema drift.

## FlipForge core alignment

The v0.72.2 contract adopts FlipForge's portable spread and layer field names directly. A spread is the ordered editing and reading unit; its dimensions are derived from the print profile. Do not wrap spreads in synthetic page records or rename their geometry fields during import/export. The previous FlipForge private project JSON is intentionally unsupported and has no migration path. In the current draft, the reusable book style and rendered spine input are core fields; generation controls and private/editor state remain outside portable content.


## 0.6 semantic text and accessibility

Text layers may carry `text_document` with version 1 and a UTF-8 HTML fragment.
Supported elements are p, h1–h6, blockquote, ul, ol, li, figcaption, strong,
em, a and br. The only attributes are lang, dir and HTTP(S) href on a.
Readers must validate the fragment, enforce the 100,000 character and 32-level
limits, and render it without executing markup. Heading level is independent
of font size. The plain `text` field is a projection for readers without rich text.
A caption's `caption_of_layer_id` identifies a photo or image in the same spread.
Nonnegative `reading_order` precedes unspecified order, with stable layer order
for ties. Missing values retain existing geometry and layer order.

A media layer may carry `accessibility` with `alt_text`, `decorative`,
`transcript` and `caption_tracks`. Decorative media must not have alternative
text. Tracks reference relative UTF-8 WebVTT files and declare language,
kind (captions or subtitles), and an optional label. Include referenced files
in the package. Language tags support language, optional script and optional
region. The root language applies when no local language is specified.

## Actions and Web Annotation targets

A known action has a nonempty accessible label. Supported types are
`external_url` with an HTTP(S) URL without credentials, `internal_spread` with
`target_spread_id`, and `play_media` with `target_layer_id` referring to
a video or audio widget in the book. Reject dangling references. Preserve unknown
action data when safe and keep it inert. No executable book code is permitted.

An optional `annotation_target` contains a book-scoped source URN and a selector.
Sources use `urn:opb:spread:<id>` or `urn:opb:asset:<id>` for a photo asset.
Percent-encode IDs as URI components. Resolve against the current manifest.
A FragmentSelector uses integer `xywh=percent:x,y,w,h` within 0–100 with
positive dimensions. A SvgSelector contains bounded, safe geometry in
`viewBox="0 0 100 100"`; scripts, external references, styles and transforms
are forbidden. Clip geometry to the source viewport. Map source percentages
to the rendered source rectangle independently on each axis. The selector
provides hit geometry; the layer action provides the interaction and label.
When no selector exists, use the layer's percentage bounds or physical
geometry. A Web Annotation projection uses SpecificResource and the selector,
with a textual label body. It does not encode executable actions. Conversion
of fractional percentages to Media Fragments rounds edges and must report
loss; use the original exact bounds when retained. Unknown actions remain inert.

## Descriptive metadata

The root title and language map to dcterms:title and dcterms:language.
Optional `book.description_metadata` contains creators, description,
identifier, rights_statement and license_url, mapped to dcterms:creator,
dcterms:description, dcterms:identifier, dcterms:rights and dcterms:license.
Creators are supplied public attribution names. Identifiers are book-scoped
descriptive values. License URLs must be HTTP(S) without credentials. Never
populate these fields from account identities or private service records.
The local `schemas/dcterms-context.jsonld` context supports a JSON-LD projection
without a network request. This descriptive rights statement is separate
from access-control permissions.

The current URL policy requires a hostname containing a dot. Single-label hosts and IPv6 literals without a dot are rejected. URLs must use HTTP(S) without credentials.

### Automation protection

A spread or layer may contain the optional boolean `automation_protected`.
The default when absent is false. A protected spread protects all its layers,
regardless of their individual values. Layer protection covers the layer's
content, geometry and appearance. Applications should require an explicit user
action to change protection and prevent automated replacement or deletion of
protected content. Deliberate manual editing may remain available. The existing
`locked` field retains its separate manual editing meaning. These fields carry
no personal data or recognition metadata. Readers that ignore the optional
field cannot enforce this protection and should disclose the limitation.
