# OpenPhotobook contributor guidance

This repository contains the portable specification, schema, examples and reference tooling. Keep proprietary application code and private book data outside it.

## Review priorities

- Reject unsafe asset paths and keep credentials, personal data and billing information out of manifests.
- Preserve unknown extension namespaces in supported round trips. Coordinate changes to portable fields with FlipForge and document migration or loss.
- Keep schema, format overview, examples, validator and changelog consistent. Version the specification independently from applications.
- Check the application directory against evidence. Link only to verified HTTPS homepages.

## Validation

Install `requirements.txt`, then run both example validations, `python -m unittest discover -s tests` and `python tools/check_repository.py`. Build the site with `python tools/build_site.py --output site-preview` using an empty output directory. Review CI results before merging.

Preserve the dual licences. Use the configured GitHub noreply address for commits. Do not publish, change visibility or deploy without authorization.

## Codex and Antigravity

Codex and Antigravity use this shared guidance. FlipForge leads portable behavior while maintained by a single developer. Until FlipForge 1.0, backward compatibility and migration support are optional. Reject unsupported manifests safely and preserve existing files.

Implement and test portable behavior in FlipForge first, then synchronize the OPB schema, specification, examples, validator and changelog as applicable. Record mappings and loss. Keep app-specific runtime state private.

Run the local validation commands above. When both checkouts are available, compare their schemas with python tools/compare_schema.py schemas/openphotobook.schema.json <flipforge-root>/backend/app/schemas/openphotobook.schema.json. The private FF CI checks the reviewed public OPB reference and reports upstream drift. Do not grant the public repository access to private FF code or credentials. Report actual results and unavailable checks.

Before integrating any release branch into local `main`, run `python tools/check_main_sync.py`. It refreshes the `origin/main` tracking ref and stops if local `main` is behind. After an authorized push, run it with `--require-equal` to verify exact synchronization. Never treat `FETCH_HEAD` alone as a refreshed `origin/main`.

## GitHub review workflow

For GitHub CI and Codex review, follow [the release check and review rules](docs/WORK_ORDER_SPEC.md#github-checks-and-review). Automatically triggered checks with automatically processable feedback are mandatory; other reviews are advisory. Preserve required local gates and authorization boundaries.

## Documentation commits

Include task-owned roadmap and release documentation in local commits. Follow [Documentation commits](docs/WORK_ORDER_SPEC.md#documentation-commits) to preserve unrelated changes and verify the final Git status.
