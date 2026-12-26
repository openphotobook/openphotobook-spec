# GitHub setup

## Repository settings

The repository is public. Dependency graph, Dependabot alerts and security updates, secret scanning with push protection, private vulnerability reporting and CodeQL default setup for Python are enabled. The [initial CodeQL run](https://github.com/openphotobook/openphotobook-spec/actions/runs/50064428137) succeeded. GitHub Pages is configured to use GitHub Actions; deployment remains manual and requires the reviewed workflow on `main`.

The [Protect main ruleset](https://github.com/openphotobook/openphotobook-spec/rules/29809053) is active on the default branch. It restricts deletion and force pushes, requires pull requests and requires the `validate` check from GitHub Actions on an up-to-date branch. Required approving reviews are set to zero and the bypass list is empty. GitHub Code Quality remains disabled because it is a paid product. Codex review requires a separate access decision.

FlipForge is private. The public specification repository does not require access to FlipForge or its credentials.

## Validation and review

CI measures Python line and branch coverage for `tools/`, including Python subprocesses launched by the tests. The report appears in the Actions log and job summary. Coverage is informational until a threshold is agreed. No external service or upload is required.

To reproduce locally, install `requirements-dev.txt`, then run `python -m coverage run -m unittest discover -s tests`, `python -m coverage combine` and `python -m coverage report` from the repository root.

Specification CI runs on pull requests and pushes to `main` once the workflow is merged. Require the `validate` job in the default branch ruleset after it has run successfully. Require pull requests and block force pushes and deletion. Set review requirements to fit the maintainer count.

Codex Code Review can be enabled in the Codex GitHub settings when available. Review the access scope before granting it. Request a review with `@codex review`. Repository guidance in `AGENTS.md` describes the review priorities. Codex findings are advisory and deterministic CI remains required.

## Cross-repository comparison

FlipForge leads portable book behavior. Until FlipForge 1.0, backward compatibility and migrations are optional.

The private FlipForge repository checks the pinned public OpenPhotobook schema, examples and validator in CI. A weekly read-only check reports new public OPB tags or schema drift. The public repository requires no private token. Update the reviewed OPB pin in FlipForge after synchronizing and publishing the specification.

### Codex and Antigravity

Both agents use AGENTS.md and the same local validators. Record the revisions and actual validation results when coordinating changes. Agent reviews remain optional and separate from deterministic CI.

## Pages publication

Public images live under `assets/brand/`, `assets/social/` and `assets/website/`. Add approved image paths to `assets/public-assets.json` to publish them at current and versioned URLs. See `assets/README.md` for review guidance. GitHub profile and social preview uploads remain separate.

The Pages workflow builds a preview by default. The repository Pages source is configured as GitHub Actions. Protect the `github-pages` environment and run the workflow on `main` with `publish` enabled after reviewing the artifact. Verify access policy first. The workflow never changes visibility.

The generated site contains only the allowlisted specification artifacts. `published-versions.json` lists the published version tags to retain. The Pages workflow fetches full history and builds older versions from their tagged source files. Tags must be ancestors of the checked-out revision and their README version must match the tag. The current version is built from the reviewed checkout. Before publishing a new draft, create its reviewed tag, add it to the list, and verify both old and new URLs in the preview. Use `python tools/build_site.py --output site-preview --include-history` with a full Git checkout for a local preview. Roll back by redeploying the previous reviewed revision and verify the public URLs.

## Workflow security and quality

The `workflow-security` workflow audits GitHub Actions with zizmor on pull requests, pushes to main and weekly. Findings appear in the job log and annotations. The action runs without an Advanced Security upload.

The OpenSSF Scorecard workflow runs on main pushes, branch protection changes and weekly. It publishes the public repository's security score to the Scorecard API and uploads SARIF to GitHub code scanning. Review findings in Security and quality. Scorecard runs on the default branch.

### SonarQube Cloud setup

The SonarQube workflow is inactive until the GitHub organization is bound to SonarQube Cloud. An organization owner must sign in to [SonarQube Cloud](https://sonarcloud.io/login), install the SonarQube Cloud GitHub App for `openphotobook/openphotobook-spec` only and import the project. Disable automatic analysis when using the CI-based analysis below.

Set the repository Actions variables `SONAR_ORGANIZATION` and `SONAR_PROJECT_KEY` to the values shown by SonarQube Cloud. Add the analysis token as the Actions secret `SONAR_TOKEN`, then set the variable `SONAR_ENABLED` to `true`. Keep the token out of Git and chat. The workflow collects Python coverage and waits for the quality gate. Fork pull requests skip the credentialed analysis; the normal validation and zizmor checks still run.

After a successful run, review the SonarQube quality gate and consider adding its check to the main ruleset. Enable required checks only after observing their actual names and availability on pull requests.
