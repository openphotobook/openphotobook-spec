# OpenPhotobook Specification — Agent & Contributor Guidelines

This repository (`openphotobook/openphotobook-spec`) defines the open, portable exchange specification, JSON Schema, sample packages, and reference validation tooling for photobooks and interactive flipbooks.

All AI agents and contributors working in this repository **must** follow these rules.

---

## 1. Repository Layout & Dual Licensing

Strict separation between prose specification and machine-readable artifacts:

* **Specification & Documentation (`CC BY 4.0`):**
  * `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `AGENTS.md`, `spec/**`
* **Schemas, Examples & Tooling (`Apache-2.0`):**
  * `schemas/openphotobook.schema.json`, `examples/**`, `tools/**`
* **License Texts:**
  * `LICENSE`, `LICENSES/CC-BY-4.0.txt`, `LICENSES/APACHE-2.0.txt`

Never mix proprietary application source code, internal UI state, or commercial product logic into this repository.

---

## 2. Core Design Principles

1. **Minimal, Interoperable Core:**
   * Keep core manifest fields focused on universal photobook and flipbook concepts: project metadata, `spec` / `spec_version`, `product_type` / `binding`, pages/spreads, dimensions and bleed, core layers (`image`, `text`, `shape`, `audio`, `video`, `hotspot`), attribution metadata, and optional `flipbook` settings.
   * Do **not** add vendor-specific flags or niche print-shop quirks as top-level properties.
2. **Controlled Extensibility (`extensions`):**
   * Place vendor-, studio-, or domain-specific metadata under `extensions.<namespace>` (e.g., `extensions.flipforge`).
   * Converters and tools must preserve unknown `extensions` namespaces during round-trip transformations without failing.
3. **Strict Portability & Privacy:**
   * All asset references (`asset_path`, `poster_path`, `cover_path`, etc.) **must** be relative POSIX paths (e.g., `assets/photo-01.jpg`).
   * **Never** commit or allow local OS drive paths (`C:\...`, `W:\...`, `/Users/...`), `../` path traversal, API keys, tokens, or personal user data in schemas, examples, or documentation.
4. **Print & Digital Symmetry:**
   * Support both physical print geometry (`mm` dimensions, `bleed`, `binding`) and interactive digital flipbook overlays (`pct` coordinates, audio/video/hotspot layers) cleanly without forcing print-only tools to implement web players (or vice versa).

---

## 3. Versioning & Synchronization Rules

* **Draft Lifecycle:** Versions remain `< 1.0.0` (starting at `v0.1.0-draft`) while evolving alongside FlipForge releases, until stabilizing at `v1.0.0`.
* **Schema & Spec Alignment:** Any change to `schemas/openphotobook.schema.json` must be reflected in `spec/format-overview.md`, `examples/`, `tools/validate.py`, and `CHANGELOG.md` in the same commit.
* **No Silent Breaking Changes:** Document every structural change clearly in `CHANGELOG.md` under the corresponding version heading.

---

## 4. Quality Gates Before Every Commit

Before committing or tagging changes in `W:\OpenPhotobook-spec`, run:

1. **Validate all sample manifests:**
   ```powershell
   python tools/validate.py examples/minimal-book/manifest.json
   ```
2. **Verify portability & hygiene:**
   * Confirm `git status -s` contains no temporary files, `.env` files, or OS caches.
   * Confirm no local drive paths or private email addresses appear in tracked files or commit metadata.
3. **Verify Git author email:**
   * Ensure commits use the configured GitHub noreply address (`28840367+Sonnenwerk@users.noreply.github.com`) to avoid `GH007` push rejections.