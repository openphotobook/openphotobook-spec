# Coding guidelines and quality gates

- Inspect existing schemas, validator helpers and tests before changes. Keep code readable, cohesive and typed where useful; reuse existing logic without speculative abstractions, unnecessary dependencies, duplication or unrelated refactoring.
- Keep format rules, validation and application-specific behavior distinct. Fail clearly on invalid or unsupported input; do not silently discard data or weaken path and privacy boundaries.
- Synchronize affected schema, specification, examples, validator, tests and changelog. Add behavior-focused tests for valid, invalid and boundary cases, migrations and unknown extensions as relevant; do not test only implementation details.
- Run both example validations and the unittest suite described in the development guide. Record exact commands and actual outcomes. Add cross-repository checks where format behavior changes and report unavailable checks and remaining risks.
- Keep secrets, personal data and local machine paths out of tracked artifacts and logs. Preserve existing licences and unrelated work.
- Follow `WORK_ORDER_SPEC.md` for release pack execution and evidence-based architecture and efficiency reports. Concision must not compromise clarity, tests or safety.
