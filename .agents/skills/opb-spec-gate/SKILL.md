---
name: opb-spec-gate
description: >
  Verbindliches Validierungs-, Sicherheits-, Lizenz- und Portabilitäts-Gate für
  W:\OpenPhotobook-spec (JSON-Schemas, Spezifikation, Beispielpakete, Validator).
  Immer ausführen vor jedem Commit oder Pack-Abschluss im Spec-Repository.
---

# OpenPhotobook Specification Gate

## 1. Verbindliche Prüfschritte (immer im Root W:\OpenPhotobook-spec ausführen)
1. **Alle Beispiel-Manifeste validieren:**
   `python tools/validate.py examples/minimal-book/manifest.json`
   `python tools/validate.py examples/prepress-styled-book/manifest.json`
2. **Unit-Tests & Round-Trip-/Negativ-Tests ausführen:**
   `python -m unittest discover -s tests`
3. **Automatischer Portabilitäts-, ADR-025- & Lizenz-Check:**
   `python .agents/skills/opb-spec-gate/scripts/check_opb_repo.py`

## 2. Verbindliche Standard-Regeln
- **Interoperabler Kern & `extensions`:** Keep core minimal but complete for portable book behavior. FlipForge is the leading product/reference implementation; every FlipForge feature that changes portable book content, structure, rights, or interactions is assessed for a core representation and synchronized after the FF implementation is tested. Backward compatibility is optional until FlipForge 1.0. Use `extensions.<namespace>` only for genuinely vendor-specific, experimental, or runtime-only data; preserve unknown namespaces in round trips.
- **Portabilität & Sicherheit:** Nur relative POSIX-Pfade (`assets/...`); kein `..`-Traversal, keine Windows-/Unix-Laufwerkspfade, keine Secrets, Tokens, PINs oder Versand-/Billing-Daten (`ADR-025`).
- **Dual-Lizenzierung wahren:** `spec/`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` = `CC BY 4.0`; `schemas/`, `examples/`, `tools/` = `Apache-2.0`.
- **Ehrliche Evidenz:** Keine Kompatibilitätsbehauptungen ohne reale Validator- und Testausgabe.
