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
