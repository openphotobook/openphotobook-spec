# Software development guide

OpenPhotobook is a separate specification repository. Consult `README.md`, `CONTRIBUTING.md`, `spec/format-overview.md` and `spec/interoperability.md` for current behavior, contribution rules and compatibility limits. Specification versions are independent of application releases.

## Setup and required checks

From the repository root, install the declared dependency with `python -m pip install -r requirements.txt` in an appropriate environment, then run:

```text
python tools/validate.py examples/minimal-book/manifest.json
python tools/validate.py examples/prepress-styled-book/manifest.json
python -m unittest discover -s tests
```

Record exact commands and outcomes. Run additional targeted tests for affected format, path, compatibility, security and cross-repository behavior; do not substitute local validation for independent interoperability evidence. Example asset references are illustrative and the validator does not establish asset existence or rendering.

## Change and release workflow

1. Inspect the current working tree, relevant contracts and tests; preserve unrelated changes.
2. Describe observable behavior, compatibility, data preservation, failure and migration expectations.
3. Make focused changes and synchronize affected schema, specification, examples, validator, tests and changelog. Respect the repository's existing dual licences.
4. Run required and relevant checks and report results, unrun checks and residual risks. Verify portability and repository hygiene; inspect configured Git author before committing.
5. Commit only when authorized and checks pass. Merge, tag, push and publication require separate authorization. Do not equate release plans with completed or verified behavior.
