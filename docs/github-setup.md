# GitHub setup

## Repository settings

The repository is public. Dependency graph, Dependabot alerts and security updates, secret scanning with push protection, private vulnerability reporting and CodeQL default setup for Python are enabled. The [initial CodeQL run](https://github.com/openphotobook/openphotobook-spec/actions/runs/50064428137) succeeded. GitHub Pages is configured to use GitHub Actions; deployment remains manual and requires the reviewed workflow on `main`.

The [Protect main ruleset](https://github.com/openphotobook/openphotobook-spec/rules/29809053) is active on the default branch. It restricts deletion and force pushes, requires pull requests and requires the `validate` check from GitHub Actions on an up-to-date branch. Required approving reviews are set to zero and the bypass list is empty. GitHub Code Quality remains disabled because it is a paid product. Codex review requires a separate access decision.

The FlipForge checkout used for the initial comparison has no configured GitHub remote. Verify the actual repository and revision before setting the comparison variables. No FlipForge repository access or credentials have been granted by this setup.

## Validation and review

CI measures Python line and branch coverage for `tools/`, including Python subprocesses launched by the tests. The report appears in the Actions log and job summary. Coverage is informational until a threshold is agreed. No external service or upload is required.

To reproduce locally, install `requirements-dev.txt`, then run `python -m coverage run -m unittest discover -s tests`, `python -m coverage combine` and `python -m coverage report` from the repository root.

Specification CI runs on pull requests and pushes to `main` once the workflow is merged. Require the `validate` job in the default branch ruleset after it has run successfully. Require pull requests and block force pushes and deletion. Set review requirements to fit the maintainer count.

Codex Code Review can be enabled in the Codex GitHub settings when available. Review the access scope before granting it. Request a review with `@codex review`. Repository guidance in `AGENTS.md` describes the review priorities. Codex findings are advisory and deterministic CI remains required.

## Cross-repository comparison

Set repository variables `OPB_FF_REPOSITORY` to the verified owner/repository and `OPB_FF_REF` to the full 40-character FlipForge commit SHA. For a private repository, configure `OPB_FF_READ_TOKEN` with read-only contents access limited to that repository. Do not expose it to pull request workflows.

The comparison runs on demand and weekly on `main` once configured. It compares parsed schema JSON at the pinned FlipForge revision and at the current default branch. Update the SHA when reviewing a new integration. A default-branch mismatch may indicate work in progress. Shared import/export fixtures still need checks in FlipForge.

### Codex and Antigravity

Both agents read the shared `AGENTS.md` guidance and can run the same local comparison. Record the two revisions and actual validation results in the pull request. The GitHub workflow provides a reproducible check independent of the agent used. Codex review can be requested separately; Antigravity review is performed in its own session when needed. Neither review is automatically scheduled by this workflow.

## Pages publication

Public images live under `assets/brand/`, `assets/social/` and `assets/website/`. Add approved image paths to `assets/public-assets.json` to publish them at current and versioned URLs. See `assets/README.md` for review guidance. GitHub profile and social preview uploads remain separate.

The Pages workflow builds a preview by default. The repository Pages source is configured as GitHub Actions. Protect the `github-pages` environment and run the workflow on `main` with `publish` enabled after reviewing the artifact. Verify access policy first. The workflow never changes visibility.

The generated site contains only the allowlisted specification artifacts. `published-versions.json` lists the published version tags to retain. The Pages workflow fetches full history and builds older versions from their tagged source files. Tags must be ancestors of the checked-out revision and their README version must match the tag. The current version is built from the reviewed checkout. Before publishing a new draft, create its reviewed tag, add it to the list, and verify both old and new URLs in the preview. Use `python tools/build_site.py --output site-preview --include-history` with a full Git checkout for a local preview. Roll back by redeploying the previous reviewed revision and verify the public URLs.
