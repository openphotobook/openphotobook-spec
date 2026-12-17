# GitHub setup

## Current account limitations

The repository is private. GitHub currently reports that rulesets will not be enforced on this organization’s private repositories without GitHub Team, and Pages requires an upgrade or a public repository. Keep visibility and billing unchanged until the maintainer decides. The workflow files can be reviewed and tested in the meantime.

The FlipForge checkout used for the initial comparison has no configured GitHub remote. Verify the actual repository and revision before setting the comparison variables. No FlipForge repository access or credentials have been granted by this setup.

## Validation and review

Specification CI runs on pull requests and pushes to `main`. Require the `validate` job in the default branch ruleset after it has run successfully. Require pull requests and block force pushes and deletion. Set review requirements to fit the maintainer count. Check available GitHub plan features before enabling protections.

Codex Code Review can be enabled in the Codex GitHub settings when available. Review the access scope for this private repository before granting it. Request a review with `@codex review`. Repository guidance in `AGENTS.md` describes the review priorities. Codex findings are advisory and deterministic CI remains required.

## Cross-repository comparison

Set repository variables `OPB_FF_REPOSITORY` to the verified owner/repository and `OPB_FF_REF` to the full 40-character FlipForge commit SHA. For a private repository, configure `OPB_FF_READ_TOKEN` with read-only contents access limited to that repository. Do not expose it to pull request workflows.

The comparison runs on demand and weekly on `main` once configured. It compares parsed schema JSON at the pinned FlipForge revision and at the current default branch. Update the SHA when reviewing a new integration. A default-branch mismatch may indicate work in progress. Shared import/export fixtures still need checks in FlipForge.

## Pages publication

The Pages workflow builds a preview by default. To publish, configure the repository Pages source as GitHub Actions, protect the `github-pages` environment, and run the workflow on `main` with `publish` enabled after reviewing the artifact. Verify repository visibility, plan support and access policy first. The workflow never changes visibility.

The generated site contains only the allowlisted specification artifacts. Before introducing a new draft, preserve previously published version directories in the deployment artifact and verify old URLs. The current builder generates the current draft only. Roll back by redeploying the previous reviewed revision and verify the public URLs.
