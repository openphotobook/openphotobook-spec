# Architecture standards

OpenPhotobook defines a minimal but complete interoperable core, controlled namespaced extensions, versioned schema and human-readable specification, with portable examples and reference validation. FlipForge is the leading product/reference implementation: portable book features developed there evolve the OpenPhotobook core before or alongside their FlipForge implementation. The specification remains vendor-neutral and independently versioned. Keep concerns separate: prose in `spec/`, machine-readable contract in `schemas/`, examples in `examples/`, validator in `tools/`, tests in `tests/`.

## Format and data boundaries

Use universal core concepts for shared portable book behavior, including behavior first introduced by FlipForge; vendor-specific, experimental and app-runtime data belongs in `extensions.<namespace>`. Preserve unknown extensions in supported transformations without silent loss, subject to explicit safety validation. Use relative POSIX asset paths and reject absolute paths, traversal and unsafe inputs. Do not embed local paths, secrets, proprietary state, or user, address, order, payment or billing data. Preserve existing data and document unsupported representations and migration behavior.

## Interoperability and evolution

Read `spec/interoperability.md` before cross-repository changes: FlipForge is the leading reference implementation, but it and this repository have documented incompatible manifest structures despite a shared draft label. Resolve that mismatch before adding release features. Do not claim compatibility based on a schema version or local round trip. Define version and migration behavior, test official examples and application exports across repositories, unknown extensions, media and invalid paths where relevant. Claims of independent compatibility require a real independent implementation and evidence. Schema validation alone does not establish archive safety, asset existence, rendering fidelity or privacy.

## Security and evidence

For changed trust boundaries, identify inputs, enforcement points, threats and residual risks; test accepted and rejected paths. Keep actual behavior, proposed controls and verified claims distinct. Treat imported manifests, archives and assets as untrusted; do not claim protections the current tooling does not implement.
