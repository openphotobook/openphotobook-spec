MY UNDERSTANDING AND MOTIVATION

## Why OpenPhotobook

Photobook tools and flipbook viewers today are largely trapped in silos. Major print platforms rely on proprietary project formats and vendor lock-in, while many flipbook tools only wrap flat, already-rendered pages without preserving layout structure, interactive elements, or source media intent. For me a well known fotobook software i used for decades had it´s flaws and shortcomings in age of AI and i wanted to make one myself. So i decided to give it a try. 

<img width="640" height="360" alt="OpenPhotoBook-GitHub-social" src="https://github.com/user-attachments/assets/b0a9a9dc-d9d4-47dd-b5f8-06853d5a979f" />


OpenPhotobook grew out of practical work on **FlipForge** ([www.flipforge.de](https://www.flipforge.de)), where keeping book projects portable, AI and at the same time local-first friendly, and usable for both print preparation and interactive flipbooks became a core requirement. 
As a year-long participant in the field of opensource (started with fish disks on Amiga), the goal is to share that foundation as an open contract so other creators, developers, and print or media workflows do not have to start from scratch or stay locked into a single tool.
Maybe one day this will be be a well know base for interchangealbe "fotobook universe" :-)

### One Shared Media Structure, Many Different Tools

OpenPhotobook is designed as a focused, media-aware structure for both static and dynamic books and publications—covering pages or spreads, layout layers, relative asset paths, print/prepress metadata, and interactive flipbook features. Different tools can build on the same core in very different ways:

<img width="2720" height="1530" alt="image" src="https://github.com/user-attachments/assets/b66489e1-c46f-4302-b65f-4f74a1b0de47" />


- **Lean print interfaces:** A minimal editor with few buttons and a focused workflow can still produce a clean, portable book package.
- **Specialized feature tools:** Another application can invest deeply in a specific capability (such as maps, genealogy, 3D/AR, manga layouts, or rich media) and keep specialized data cleanly structured via `extensions` (`extensions.<namespace>`).
- **Dedicated online & offline viewers:** A viewer can focus purely on rendering spreads, media, or interactive hotspots without rebuilding a full layout editor.
- **Rapid foundations for new ideas:** Builders exploring new book or media concepts get an immediate, structured baseline that other tools and workflows can read and build upon.

Account credentials, order histories, and shipping/billing details stay strictly separate from OpenPhotobook packages (`ADR-025`).

---

## How to Adopt & Contribute

You do not need to rewrite an entire application at once to work with OpenPhotobook:

1. **Inspect the spec, schema, and samples:** Start with [`spec/format-overview.md`](spec/format-overview.md), [`schemas/openphotobook.schema.json`](schemas/openphotobook.schema.json), and the sample packages under [`examples/`](examples/).
2. **Validate manifests early:** Run `python tools/validate.py` against sample or exported `manifest.json` files to check schema compliance and path rules (`v0.5.0-draft` is an evolving draft ahead of `v1.0.0`).
3. **Map core fields first, isolate extensions:** Map shared book, page/spread, layer, and relative asset data into the core, and place vendor-specific or experimental state inside `extensions.<namespace>` while preserving unknown namespaces during round-trips.
4. **Keep packages portable and clean:** Use relative POSIX paths (`assets/...`), avoid local machine drive paths or secrets, and keep user/order/billing data out of the book manifest.
5. **Share feedback & proposals:** Open [GitHub issues](https://github.com/openphotobook/openphotobook-spec/issues) for reproducible bugs or specification proposals, or join the discussion on the [OpenPhotobook Discord](https://discord.gg/UHc9YkBTYt) ([openphotobook@flipforge.de](mailto:openphotobook@flipforge.de) for maintainership inquiries).

TECHNICAL PART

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
- **Tooling & Validation:** Specifications are paired with machine-readable schemas (`schemas/`), sample packages ([`examples/`](examples/)), and validation/conversion helpers (`tools/`) so implementations can verify compliance objectively.

## Repository Layout

- `spec/` — Human-readable format specification (`format-overview.md`).
- `schemas/` — Machine-readable JSON Schema (`openphotobook.schema.json`).
- [`examples/`](examples/) — Portable sample packages (`examples/minimal-book/`).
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

- **Specification & Documentation** (`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `spec/`): **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)).
- **Schemas, Examples & Tools** (`schemas/`, [`examples/`](examples/), `tools/`): **Apache-2.0** ([`LICENSES/APACHE-2.0.txt`](LICENSES/APACHE-2.0.txt)).

## Contact

- Maintainership & inquiries: [openphotobook@flipforge.de](mailto:openphotobook@flipforge.de)

Validation checks the manifest schema and selected path rules. It does not check ZIP extraction, asset existence, rendering fidelity, rights or all sensitive data. Example manifests reference illustrative assets not supplied in this repository.

**Interoperability:** The OPB and vendored FlipForge schemas now use the same spread-based core contract. FlipForge native in-memory alignment and complete cross-repository validation remain in progress. See [interoperability notes](spec/interoperability.md).

## Support development

OpenPhotobook is developed alongside FlipForge. Voluntary support goes to FlipForge and does not change the specification or its licensing.

[![Buy Me a Coffee for FlipForge](assets/brand/bmc-button.svg)](https://buymeacoffee.com/flipforge)
