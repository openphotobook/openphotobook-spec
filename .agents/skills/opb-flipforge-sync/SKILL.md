---
name: opb-flipforge-sync
description: >
  Steuert die Synchronisation zwischen W:\OpenPhotobook-spec und W:\FlipForge
  (Schema-Versionierung, Feld-Mapping, Verlustberichte und Cross-Repo-Commits).
  Nutzen bei Schema-Erweiterungen, Vendoring-Updates oder Release v0.76.0.
---

# OpenPhotobook <-> FlipForge Synchronization Workflow

1. **Getrennte Repositories & Commits:**
   `W:\OpenPhotobook-spec` (offener Standard) und `W:\FlipForge` (App) bleiben strikt getrennt und erhalten jeweils eigene, saubere Commits.
2. **Bidirektionales Mapping & Verlusttransparenz:**
   Dokumentiere für jedes neue Feld Typ, Default, Abwärtskompatibilität (`min_compatible_spec_version`) und eventuelle Darstellungsverluste beim Import/Export. Bis FlipForge 1.0 sind Abwärtskompatibilität und Migrationen optional.
3. **Vendoring & Gleichheitsprüfung:**
   Wenn FlipForge ein Schema aus `W:\OpenPhotobook-spec` vendort, prüfe Byte-/Strukturgleichheit und lehne nicht unterstützte Versionen fail-closed ab.
4. **Abnahme:**
   Führe sowohl `$opb-spec-gate` in `W:\OpenPhotobook-spec` als auch `$flipforge-quality-and-perf` in `W:\FlipForge` aus, bevor du Kompatibilität meldest.
FlipForge führt bei portablen Änderungen. Erst die FF-Implementierung prüfen, anschließend OPB synchronisieren. Die private FF-CI prüft den öffentlichen, gepinnten OPB-Stand. Keine privaten FF-Zugangsdaten im öffentlichen OPB-Repository hinterlegen.
