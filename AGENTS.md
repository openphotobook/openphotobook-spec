# OpenPhotobook: developer and agent rules

Scope: this repository defines the open, portable OpenPhotobook specification, schema, examples and reference tooling. FlipForge is a separate application, the leading product and reference implementation for the OpenPhotobook contract. Its release version is independent, while portable book capabilities co-evolve with the specification.

## Read by task

- Work orders: `docs/WORK_ORDER_SPEC.md`.
- Architecture, portability and interoperability: `docs/ARCHITECTURE_STANDARDS.md` and `spec/interoperability.md`.
- Schema, validator, examples or tests: `docs/CODING_GUIDELINES.md` and the affected files.
- Setup, checks, release and contribution: `docs/SOFTWARE_DEVELOPMENT_GUIDE.md` and `CONTRIBUTING.md`.

## Core rules

1. Keep the universal core minimal but complete for interoperable book behavior. FlipForge is the leading product/reference implementation: every FlipForge feature that changes portable book content, structure, rights, or interactions must be assessed for a core representation and synchronized before or alongside its app implementation. Use `extensions.<namespace>` only for genuinely vendor-specific, experimental, or runtime-only data. Preserve unknown extension namespaces in supported round trips, subject to safety validation.
2. Use portable relative POSIX asset paths. Reject traversal and unsafe paths. Keep local absolute paths, secrets, proprietary internals and personal, order, address, payment and billing data out of the public format, schemas, examples and documentation.
3. Preserve existing data; specify migrations and report representation loss. Specification and application versions are independent. Same version labels and local round trips do not prove cross-implementation compatibility; consult `spec/interoperability.md` for the known FlipForge divergence.
4. Every schema change must be reflected in `spec/format-overview.md`, `examples/`, `tools/validate.py` and `CHANGELOG.md` in the same commit. Keep tests aligned. Document structural changes in the changelog; verify actual behavior and do not claim unestablished safeguards.
5. Respect the existing dual licence: prose documentation and specification CC BY 4.0; schemas, examples and tooling Apache-2.0. Do not mix proprietary application code or product logic into this repository.
6. Before committing, validate both example manifests and run `python -m unittest discover -s tests` as detailed in the development guide. Add relevant boundary and interoperability tests; report failures and unrun checks.
7. Preserve unrelated work. Follow explicit user instructions on commits, merges, tags, publication and push. Before committing, verify repository hygiene and that the configured Git author email is the GitHub noreply address `28840367+Sonnenwerk@users.noreply.github.com`; do not commit secrets, temporary files or OS caches.

Write concise English developer instructions. Inspect current source and applicable project instructions before changes; never infer that a proposed feature or control is implemented.


## Project skills & workflow (Codex, Antigravity & Superpowers)
- **Plan & test:** `writing-plans` -> `test-driven-development`
- **Spec validation gate:** `-spec-gate` (`.agents/skills/opb-spec-gate/SKILL.md`) before every commit
- **Cross-repo sync with FlipForge:** `-flipforge-sync` (`.agents/skills/opb-flipforge-sync/SKILL.md`)
