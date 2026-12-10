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
- **Schlanker Kern & `extensions`:** Neue domänen- oder herstellerspezifische Felder gehören in `extensions.<namespace>` statt in den Pflichtkern; unbekannte Namespaces müssen bei Round-Trips erhalten bleiben.
- **Portabilität & Sicherheit:** Nur relative POSIX-Pfade (`assets/...`); kein `..`-Traversal, keine Windows-/Unix-Laufwerkspfade, keine Secrets, Tokens, PINs oder Versand-/Billing-Daten (`ADR-025`).
- **Dual-Lizenzierung wahren:** `spec/`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` = `CC BY 4.0`; `schemas/`, `examples/`, `tools/` = `Apache-2.0`.
- **Ehrliche Evidenz:** Keine Kompatibilitätsbehauptungen ohne reale Validator- und Testausgabe.