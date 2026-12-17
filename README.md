# OpenPhotobook Specification (`v0.5.0-draft`)

Open specification, JSON schema, sample packages, and reference tooling for portable photobooks and interactive flipbooks.

## What is OpenPhotobook?

OpenPhotobook describes how applications can exchange book content, layouts, media references and print settings in a portable package. It separates the book from application-specific editor state and account data. The format grew out of the need to keep FlipForge books portable across tools. The specification makes that shared contract available for other implementations.

The current draft is evolving. Compatibility claims apply to the versions and fixtures actually tested. See [interoperability](spec/interoperability.md) for the scope of the evidence.

## Applications using OpenPhotobook

| Application | Role | Specification | Homepage |
|---|---|---|---|
| FlipForge | Reference implementation | 0.5.0-draft | [flipforge.de](https://www.flipforge.de) |

The maintained [application directory](applications.json) contains the same information for the specification site. Add applications with evidence of their supported version and capabilities.

## GitHub and site setup

See [GitHub setup](docs/github-setup.md) for CI, cross-repository checks, Codex review and the optional Pages deployment.

## Visual assets

Store public-ready logos, social previews and website images in [assets/](assets/README.md). List reviewed images in `assets/public-assets.json` to include them in the Pages build.

## Community

Discuss OpenPhotobook on the [OpenPhotobook Discord](https://discord.gg/UHc9YkBTYt). Use GitHub issues for reproducible bugs and specification proposals.

## Status & Versioning

- **Current draft:** `v0.5.0-draft` (work in progress, subject to change prior to `v1.0.0`).
- **Versioning:** Specification and application versions are independent.

## Design Principles: Core Simplicity vs. Extensibility

OpenPhotobook follows a strict separation between a **minimal, interoperable core** and **controlled extensions**. FlipForge is the leading product and reference implementation: features it introduces that change portable book content, structure, rights, or interactions are assessed for coordinated core standardization before or alongside their FlipForge implementation. Application-specific UI/runtime details remain outside the core.

- **Focused Core:** The core covers book metadata, version identifiers, ordered FlipForge-compatible spreads, print profiles, asset inventory, layers, rights, integrity, and portable relative asset paths.
- **Controlled Extensions (`extensions`):** Genuinely vendor-specific, experimental, or runtime-only details (such as private studio state) live in `extensions` namespaces. Shared flipbook behavior does not belong in an extension merely because FlipForge introduced it.
- **Extension Handling:** Readers preserve unknown `extensions` namespaces when supported. The v0.72.2 core contract is a breaking replacement for the prior private FlipForge project JSON; that format is rejected without migration.
- **Tooling & Validation:** Specifications are paired with machine-readable schemas (`schemas/`), sample packages (`examples/`), and validation/conversion helpers (`tools/`) so implementations can verify compliance objectively.

## Repository Layout

- `spec/` — Human-readable format specification (`format-overview.md`).
- `schemas/` — Machine-readable JSON Schema (`openphotobook.schema.json`).
- `examples/` — Portable sample packages (`examples/minimal-book/`).
- `tools/` — Reference manifest validator (`validate.py`); no converter is included.
- `assets/` — Brand, social and website images with an explicit Pages publication list.
- `LICENSES/` — Licence notices and links to canonical full texts (`CC-BY-4.0.txt` and `APACHE-2.0.txt`).

## Quick Validation

```bash
python -m pip install -r requirements.txt
python tools/validate.py examples/minimal-book/manifest.json
python tools/validate.py examples/prepress-styled-book/manifest.json
```

## Licensing

- **Specification & Documentation** (`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `spec/`): **CC BY 4.0** (`LICENSES/CC-BY-4.0.txt`).
- **Schemas, Examples & Tools** (`schemas/`, `examples/`, `tools/`): **Apache-2.0** (`LICENSES/APACHE-2.0.txt`).

## Contact

- Maintainership & inquiries: `openphotobook@flipforge.de`

Validation checks the manifest schema and selected path rules. It does not check ZIP extraction, asset existence, rendering fidelity, rights or all sensitive data. Example manifests reference illustrative assets not supplied in this repository.

**Interoperability:** The OPB and vendored FlipForge schemas now use the same spread-based core contract. FlipForge native in-memory alignment and complete cross-repository validation remain in progress. See [interoperability notes](spec/interoperability.md).
