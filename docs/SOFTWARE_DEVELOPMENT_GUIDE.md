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
5. Commit only when authorized and checks pass. A local commit and a local merge are separate steps; merge, tag, push and publication require their own authorization. Do not equate release plans with completed or verified behavior.
6. After an authorized local merge to `main`, obtain explicit authorization for the push, then push the reviewed commit to `origin`. Record the pushed commit SHA.
7. Inspect GitHub Actions for that exact SHA and wait for every required job to finish successfully. A pending run, failed job or successful run for another SHA leaves the closeout open.
8. Fetch `origin` and compare `git rev-parse main` with `git rev-parse origin/main`. Report the GitHub sync complete only when both values are identical.
9. Keep deployment separate from commit, merge and push. It needs its own explicit authorization and verification of the deployed target and live result.
