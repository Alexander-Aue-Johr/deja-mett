# Prüfunterlagen für Version 4

Der lesbare Gesamtbericht steht in `../DATENPRUEFUNG_V4.md`. `page_ledger.json` enthält genau einen Eintrag je physischer PDF-Seite; `summary.json` beschreibt Prüfumfang und Grenzen. `comparison_v3_v4.json` vergleicht den aktuellen Bestand mit dem SHA-256-identifizierten hochgeladenen V3-Archiv.

Die Einzelberichte und Patchprotokolle dokumentieren fachliche Änderungen, Belege und erhaltene Vorherstände. Die unveränderten Original-PDFs liegen unter `web/pdf/`. Prüfskripte liegen unter `tools/`. Verweise auf `analysis/v4/` in den Arbeitsprotokollen bezeichnen temporäre Textextraktionen, gerenderte Seiten und isolierte Katalogkopien; diese reproduzierbaren Arbeitsdateien gehören nicht zum ZIP. Die Prüfberichte und für die Nachverfolgung erforderlichen Vorherstände sind enthalten. Die unveränderlichen V3-Prüfinventare unter `analysis/review_v3_a/` und `analysis/review_v3_b/` sind für die Regressionstests ebenfalls enthalten.

`../qa/release-v4.json` fasst die technische Prüfung zusammen; `../qa/package-check-v4.json` dokumentiert den Start aus einem frisch entpackten Projekt. Eine gelesene PDF-Seite ist nicht gleichbedeutend mit der dokumentierten Einzelprüfung jedes unveränderten Faktums. Der Prüfstatus jedes Absatzes bleibt getrennt davon erhalten.
