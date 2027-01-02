# Interoperability status and format alignment

Status: compatibility is limited to the recorded cross-repository fixtures and checks; it is not a general interoperability guarantee.

## Relationship and evolution direction

OpenPhotobook and FlipForge are separate repositories with independently versioned releases. FlipForge is the leading product and reference implementation; its portable book model defines the concrete requirements that OpenPhotobook standardizes. OpenPhotobook is the common contract FlipForge uses internally and makes available to every compatible implementation. Shared book fields must not live only in FlipForge extensions or be translated to a second private book model.

For the v0.72.2 alignment, FlipForge is the source of truth for portable photobook capabilities and field semantics. OpenPhotobook core, schema, examples, validator and documentation were reshaped to match the agreed FlipForge model. FlipForge uses the exact schema in memory and local project JSON. An `.opb` package carries the same manifest and its referenced files; package integrity is a first-class core field. v0.72.7 adds portable design tokens and the rendered spine-panorama input. Auto-layout controls, generator prompts, manga presets, character sheets, precise geolocation and spine-chain editor metadata are kept in FlipForge's local runtime sidecar and omitted from export by default. Export responses identify omitted fields; completed layer geometry and the printed panorama image remain portable.

This alignment is an intentional breaking format change for FlipForge's previous private project JSON. The old structure is not read, converted or migrated. Implementations must reject it with a clear unsupported-format error and leave the file untouched. This concerns the former private FlipForge project JSON, not OpenPhotobook manifests. FlipForge migrates supported legacy OpenPhotobook fields into its local runtime sidecar and exports portable values; local values that have no core representation remain preserved and are reported on export. Do not claim cross-implementation interoperability until the shared fixtures and validators pass in both repositories.

The shared core includes book content, print data, assets, rights declarations and integrity metadata. Account identities, PIN verifiers, publication sessions and online interaction records remain service-side. No digital signatures are added. An embedded digest detects mismatches only when compared with a trusted expected digest; it does not authenticate the publisher or prevent a recipient from editing a copied file.

## FlipForge reference alignment

FlipForge is the leading product and reference implementation for reusable photobook capabilities. Its portable behavior is implemented and tested in FlipForge first, then coordinated into OpenPhotobook core. Until FlipForge 1.0, support for older OPB versions and migrations is optional. Existing migrations may remain without creating a general backward-compatibility guarantee. The v0.72.2 contract work maps FlipForge's book metadata, print profile, media inventory, spreads, layers, backgrounds, audio and access/integrity declarations into one versioned OPB core. `extensions.*` remains for genuinely vendor-specific or runtime-only data. The v0.72.7 fixture checks portable design-style and printed-spine fields in both repositories; it does not establish compatibility with independent readers.


## v0.6.0-draft

The FlipForge-led contract adds semantic text, image captions, reading order,
media accessibility, typed actions, Web Annotation targets and descriptive
Dublin Core metadata. Shared schemas and synthetic fixtures are checked in
both repositories. The local profile rejects unsafe content and unresolved
references. Legacy plain text remains plain text when no document is supplied.
Converting fractional geometry to integer Media Fragments can lose precision.
Public review and independent implementation verification remain pending.

## v0.6.2-draft

This candidate adds PDF and STL media kinds, optional automation protection,
and a bounded crop contract with symmetric cover geometry. Older readers may
reject new media kinds or ignore protection. The stricter crop schema rejects
previously unconstrained values. Manual editing remains possible.

The local FlipForge reference candidate was checked against this schema.
The parsed schemas match. Reference tests cover PDF/STL package round trips,
crop values and geometry, and preservation of spread and layer protection.
Protected spreads inherit protection for all layers. Readers that ignore the
optional protection fields cannot enforce them. The tested mapping does not
establish compatibility with independent readers.

## v0.6.3-draft

This draft adds portable font references at the manifest root and optional weight, style and fallback-family metadata on text layers. The font asset record includes a package-relative font path, SHA-256 digest, family, weight and licence-file path. Applications must apply their own font and licence checks; older readers may ignore or reject these fields. The release claim is limited to the published schema and its validators. The historical example books are not used as v0.6.3 import or round-trip evidence.
