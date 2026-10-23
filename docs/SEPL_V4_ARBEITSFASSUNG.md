# SEPL 4.0: durchsuchbare PDF-Arbeitsfassung

Die aktive SEPL-PDF ist seit der technischen Aufbereitung vom 22.10.2026 eine
nichtamtliche Arbeitsfassung derselben Version 4.0 (Änderungsstand 24.06.2026).
Dokument-ID, physische Seiten und Seitengeometrie bleiben erhalten. Das
unveränderte Original liegt unter `source_archive/sepl-2023-2027-v4/original.pdf`.
Es wird nicht vom Dashboard ausgeliefert.

Die Arbeitsfassung hat 3.338.270 statt 34.029.263 Bytes. Das Lieferpaket
rekonstruiert 1.649 Rastertext-Einbindungen auf 115 Seiten mit Originalschriften.
Original- und Arbeitsfassungsprüfsumme stehen getrennt im Dokumentregister;
`sha256` bezeichnet die aktive Datei. `audit` beschreibt weiterhin den Bezug
der Originalkopie. Die Verarbeitung ist keine amtliche Neubekanntmachung,
keine zusätzliche fachliche Freigabe und keine vollständige Erschließung
aller 255 Seiten. Tabellen und neu lesbare Passagen sind bei künftigen
Extraktionen weiterhin fachlich zu prüfen.

Der Viewer kennzeichnet die Datei als PDF-Arbeitsfassung und verwendet ihre
Prüfsumme im Ladepfad gegen veraltete Browsercaches. Andere Original-PDFs
behalten ihre Kennzeichnung. Der Katalogbau prüft die aktive Datei sowie
Referenzpfad und Größen; mit `--verify-pdfs` auch die Prüfsumme eines lokal
vorhandenen Originalarchivs. In SCE-Exporten darf dieses Archiv fehlen.

Die Arbeitsfassungen werden aus `sources/pdf/` nach `web/pdf/` gebaut;
sie benötigen keine zusätzliche hochwertige Viewer-Datei.
Siehe [PDF-Workflow](PDF_WORKFLOW.md).

Archiv und umfangreiche private Aufbereitungsnachweise gehören nicht in
Routine-LLM-Kontexte. Der statische Export und der Server verwenden `web/`;
`git archive` berücksichtigt `export-ignore`. Externe SCE-Dateiauswahlen sind
separat zu kontrollieren.

## Erg?nzung: historische Version 2.0

Auch Version 2.0 vom 12.06.2024 verwendet eine getrennt gekennzeichnete
Arbeitsfassung: 2.877.199 statt 15.348.473 Bytes bei unver?ndert 257 Seiten.
Das Original liegt unter `source_archive/sepl-2023-2027-v2/original.pdf`.
Das Paket ersetzt 1.978 Rastertext-Einbindungen auf insgesamt 186 bearbeiteten
Seiten; zwei Unterstreichungen wurden vektorisiert und ein leeres Bild entfernt.
Version 2.0 und Version 4.0 bleiben getrennte fachliche Fassungen.
F?r Version 2.0 liegen aktuell keine gespeicherten Quellenmarkierungen vor.
Die technische Aufbereitung erg?nzt keine Ma?nahmen oder Klassifikationen.
