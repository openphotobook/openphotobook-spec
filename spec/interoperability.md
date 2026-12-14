# Interoperability status and format alignment

Status: v0.4.0-draft alignment in progress, 2026-12-14; cross-repository compatibility is not yet a release guarantee.

## Relationship and evolution direction

OpenPhotobook and FlipForge are separate repositories with independently versioned releases. FlipForge is the leading product and reference implementation; its portable book model defines the concrete requirements that OpenPhotobook standardizes. OpenPhotobook is the common contract FlipForge uses internally and makes available to every compatible implementation. Shared book fields must not live only in FlipForge extensions or be translated to a second private book model.

For the v0.72.2 alignment, FlipForge is the source of truth for portable photobook capabilities and field semantics. OpenPhotobook core, schema, examples, validator and documentation are being reshaped to match the agreed FlipForge model. FlipForge then uses that exact schema directly in memory and in local project JSON. An `.opb` package carries the same manifest and its referenced files; package integrity is a first-class core field. Application-only runtime data remains outside the manifest.

This alignment is an intentional breaking format change for FlipForge's previous private project JSON. The old structure is not read, converted or migrated. Implementations must reject it with a clear unsupported-format error and leave the file untouched. This project-specific decision supersedes general compatibility guidance for this release. Do not claim cross-implementation interoperability until the shared fixtures and validators pass in both repositories.

The shared core includes book content, print data, assets, rights declarations and integrity metadata. Account identities, PIN verifiers, publication sessions and online interaction records remain service-side. No digital signatures are added. An embedded digest detects mismatches only when compared with a trusted expected digest; it does not authenticate the publisher or prevent a recipient from editing a copied file.

## FlipForge reference alignment

FlipForge is the leading product and reference implementation for reusable photobook capabilities. Its portable behavior is coordinated into OpenPhotobook core before or alongside the FlipForge implementation. The v0.72.2 contract work maps FlipForge's book metadata, print profile, media inventory, spreads, layers, backgrounds, audio and access/integrity declarations into one versioned OPB core. `extensions.*` remains for genuinely vendor-specific or runtime-only data.
