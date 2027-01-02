# Work-order specification v1.4

This guidance applies to FlipForge and OpenPhotobook release work orders. The current explicit user instruction takes precedence. A work order authorizes the scoped implementation and local pack commit; merging, tagging, publishing and remote pushes require separate authorization. Application and specification versions, repositories, licences and quality gates are independent.

## Release planning and pack lifecycle

- Before writing work orders, identify the release scope, relevant existing plans and code, dependencies and unresolved decisions. Do not invent features, release commitments, owners or dates. Keep earlier data, unrelated changes and already established requirements intact.
- Split each release into consecutively numbered `Pack N` work orders sized for one focused chat. Consider scope, complexity, dependencies and verification effort, not a fixed token count. Each pack has a coherent, independently assessable outcome, observable acceptance criteria and its own Definition of Done. State necessary dependencies in Tasks. Reassess and split further if discovery shows a pack is too large; retain traceability and avoid silently renumbering completed work.
- Maintain a release index that points to active and completed packs and records their actual status. A reported implementation or completed plan is not evidence that the pack's checks passed. Do not mark the release complete while required pack or release checks remain open.
- When every other pack acceptance criterion and required check has passed, move only that completed pack to `.done/<release>/Pack-N.md` beside its release plan, preserving the full order and relevant evidence. Extract a single pack from a multi-pack file without moving unfinished packs. Update the release index and affected links; include the move and index updates in the local pack commit. Complete the archive move and final Git report as closeout steps. Failed or unrun required checks leave the pack active. Never overwrite an existing archive record; preserve historical archives and traceability.

## Documentation commits

- Include release-owned roadmap files, pack archives, indexes, open checks, changelog and release evidence in the same local commit as the work they describe. For standalone planning or release documentation tasks, create a scoped local documentation commit when the requested work is complete. Do not leave these files for a later cleanup.
- At task start, record the working tree and index state. Before committing, inspect staged, unstaged and untracked changes, including renames and deletions. Stage only changes owned by the task, using explicit paths or selected hunks. Preserve unrelated changes and existing staged content.
- Verify the staged scope and run `git diff --check` and `git diff --cached --check`. Commit the task-owned changes after the applicable checks pass, then report the commit and remaining status. If ownership cannot be separated safely, leave the affected changes untouched and report the paths.
- This local commit procedure applies to both repositories. It does not authorize merges, tags or pushes.

## Work-order authoring

- Write in English, with no introductory text, explicit reference to this format, `AGENTS.md` or internal documentation. Title each order `Work Order: Release v0.X.Y — Pack N (<Pack Title>)`. Use the actual target project version and branch; Context contains only branch and relevant hard boundaries.
- Tasks specify the expected behavior and observable results, including applicable failure, fallback, migration, compatibility, security and data-preservation requirements. Add focused behavioral tests, dependencies and affected version, changelog or documentation updates where appropriate. Separate proposed behavior from verified current behavior.
- Investigate reported bugs before choosing a fix: reproduce where possible, trace the real path and measure relevant stages. Record evidence and uncertainty; do not assume the cause or claim a performance improvement without measurement. For progressive loading, preserve security and save correctness while clearly identifying which operations are ready.
- Apply local-first behavior and clean fallbacks where relevant. Keep OpenPhotobook portable and free of internal paths, secrets and user/order/billing data. Do not assert cross-implementation interoperability without evidence.
- Insert the affected repository's required gates into each pack's DoD, using the working directories below. Add appropriate cross-repository, UI/desktop, web, worker, visual, security, performance and interoperability checks. An unrun or failed required check is not a pass and prevents claiming completion.
- Protect unrelated existing changes and never clean or commit them without authorization. Commit only the pack's work after its required checks succeed; report the commit and final status, including pre-existing changes. Do not push without explicit authorization.

## Standard template

```markdown
# Work Order: Release v0.X.Y — Pack N (<Pack Title>)

## Context
- **Branch:** `<branch-name>`
- **Boundaries:** <Applicable hard boundaries, including portability and data separation.>

## Tasks
1. <Implement concrete behavior and observable acceptance criteria.>
2. <Cover relevant errors, fallbacks, compatibility, data safety and migration.>
3. <Add focused tests and update version, changelog or documentation where applicable.>
4. <State pack dependencies where applicable.>

## Token-Efficient Coding & Architecture
- Identify the affected entry points, responsibilities, data flows and reusable building blocks before editing. Search and read selectively, while inspecting enough context and call sites for a safe change.
- Respect architecture boundaries; reuse suitable components, hooks, schemas, services and helpers. Add an abstraction only for a clear responsibility or meaningful duplication.
- Prefer readable, concise code and a focused diff. Avoid unnecessary dependencies, duplication, dead code, debug remnants and unrelated refactoring. Do not sacrifice clarity, error handling or tests for fewer lines.
- Provide a concise **Token & Code Efficiency Summary** with: (1) code map: entry points, responsibilities and data flow; (2) reuse and design: reused building blocks and rationale for new abstractions; (3) scope and efficiency: changed paths, targeted reading/search, duplication avoided and trade-offs; (4) verification: actual commands and results, unrun checks and risks; (5) Git: commit and final status, including pre-existing changes. Do not claim token savings, compatibility, visual fidelity or performance without evidence.

## Definition of Done (DoD) — Pack N
- [ ] All pack tasks and acceptance criteria are complete without partial stubs.
- [ ] Existing data and unrelated changes are preserved. Compatibility and recovery requirements are met; explicitly requested breaking changes include migration and recovery guidance.
- [ ] <Insert applicable repository quality gates, working directories and relevant additional checks.> Record actual outcomes; failed or unrun required checks prevent full completion.
- [ ] The Token & Code Efficiency Summary provides concrete evidence and actual check results.
- [ ] Once all other DoD items pass, move this completed pack to `.done/<release>/Pack-N.md`, update the release index and links, and create the local pack commit including that move. Report its identifier and `git status -s`; preserve and exclude unrelated pre-existing changes. Do not push without explicit authorization.
```

## Main/origin synchronization

- Before integrating a release branch into local `main`, run `python tools/check_main_sync.py`. The command explicitly refreshes `refs/remotes/origin/main`; `git fetch origin main` alone updates `FETCH_HEAD` and must not be used as evidence that the tracking ref is current.
- The preflight stops if local `main` is behind `origin/main`. Review and integrate remote commits before continuing. Preserve local-only work; do not reset or force-update `main` to make the counts appear clean.
- After a separately authorized push, run `python tools/check_main_sync.py --require-equal`. Report local-ahead commits when a push is not authorized; do not describe `main` and `origin/main` as synchronized.
- Re-run the preflight after merge and before release closeout. Record the fetched remote SHA and ahead/behind counts.

## GitHub checks and review

- For both repositories, automatically triggered GitHub CI and Codex review are mandatory when their results can be processed automatically. Review the exact pushed commit, wait for the applicable results, assess findings, fix actionable in-scope issues, run focused local checks and repeat the authorized push and review cycle until required CI passes and actionable review findings are resolved or documented. Codex comments do not constitute a required approval. Record decisions and evidence for findings that do not require a change.
- Checks or reviews that require manual invocation or whose feedback cannot be processed automatically are advisory. Record their availability and outstanding findings. Existing required local gates and GitHub-enforced status checks still apply. A failed or pending required check prevents completion.
- Release closeout must record the check and review disposition for the integrated commit, including pending or advisory checks.
- Pushes and merges still require authorization. If a further push is outside the authorization, or an actionable finding needs a decision outside scope, report the blocker and keep the affected step open. Verify the integrated commit after merge when its checks run automatically.

## Publication and production verification

- For specification releases, verify the site build and published version history. Deploy GitHub Pages only with explicit authorization using the reviewed `main` workflow. Verify the live URLs and record the deployed commit and rollback revision. Record deferred publication as pending.
- OpenPhotobook does not deploy FlipForge Cloudflare resources. Apply FlipForge deployment checks in its own repository.

## Repository-specific gates

- **FlipForge:** From the repository root run `ruff check backend/app launcher_core.py` and `npm --prefix frontend run check`; run `pytest` in `backend/`. For UI/desktop changes also run the live pywebview smoke test. Add applicable web, worker, visual, performance and security boundary checks.
- **OpenPhotobook:** From the repository root run `python tools/validate.py examples/minimal-book/manifest.json`, `python tools/validate.py examples/prepress-styled-book/manifest.json` and `python -m unittest discover -s tests`. For relevant format changes add cross-repository compatibility, path-safety and unknown-extension checks; independent compatibility requires independent evidence.
- **Both repositories affected:** Apply each repository's rules and gates to its own changes; record commands, results, commit and final status separately for each. A local commit in one repository does not commit the other. Preserve each repository's data and unrelated work.
