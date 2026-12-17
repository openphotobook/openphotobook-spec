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

Codex and Antigravity use this shared guidance. For portable format changes, inspect the matching FlipForge schema and record the specification version and full FlipForge commit SHA. Coordinate schema, overview, examples, validator and changelog changes together.

Run the local validation commands above. When both checkouts are available, compare their schemas with `python tools/compare_schema.py schemas/openphotobook.schema.json <flipforge-root>/backend/app/schemas/openphotobook.schema.json`. Report the actual result and any unavailable checks in the pull request. The GitHub comparison workflow is the shared automated check once configured. Neither agent should change the other repository or grant credentials without authorization.
