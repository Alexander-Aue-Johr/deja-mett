# PDF-Quellen, Arbeitsfassungen und Viewer

| Pfad | Aufgabe |
| --- | --- |
| `sources/pdf/` | Vollständiger Dokumentbestand für Verarbeitung und LLM-Exporte. Kleine Arbeitsfassungen, sonst unveränderte PDFs. |
| `sources/pdf-viewer/` | Optionale hochwertige Viewer-Dateien mit identischen Dateinamen. |
| `source_archive/` | Referenzoriginale, die nicht die bevorzugte Viewer-Darstellung sind, sowie vorhandene Herkunftsbelege. |
| `web/pdf/` | Generierte Dashboard-Dateien; nicht bearbeiten oder als Patchquelle verwenden. |

`python -m tools.build_catalog --verify-pdfs` prüft die Quellen und erzeugt die
Viewer-Dateien sowie Katalog und SQL-Projektion. `start.py` führt dies ebenfalls
aus. Der statische Export baut vor dem Kopieren. Bestehende öffentliche PDF-URLs,
Dokument-IDs und Quellenmarkierungen bleiben erhalten.

Pro Dokument wird die vorhandene deklarierte Viewer-Fassung bevorzugt. Fehlt
sie, wird die kleine Quelle verwendet, auch wenn zuvor eine hochwertige Datei
in `web/pdf/` lag. Eine vorhandene fehlerhafte Viewer-Datei führt zum Fehler,
nicht zu einem stillen Rückfall. Fehlende kleine Quellen werden niemals durch
den generierten Cache ersetzt. `--check --verify-pdfs` prüft ohne PDF-Ausgabe.

## Identität und Herkunft

`data/documents.json` enthält `pdf_files.source` und gegebenenfalls
`pdf_files.viewer`: SHA-256, Bytezahl und Art (`original`, `compressed` oder
`text_reconstruction`). Die kanonische Dokumentprüfsumme bezeichnet die kleine
Quelle. `viewer.compatible_with` bindet eine geprüfte Viewer-Fassung an genau
diese kleine Quellenprüfsumme. Eine Änderung der kleinen Quelle verlangt eine
erneute Kompatibilitätsprüfung.

Im generierten Katalog bezeichnet `pdf_variant` die tatsächlich ausgelieferte
Variante; dessen `sha256` ist deren Prüfsumme. Der JSON-Inspektor zeigt weiterhin
die unveränderten kanonischen Registerbytes. Die Lade-URL verwendet die aktive
Prüfsumme gegen veraltete Browsercaches.

Eine technische Aufbereitung ist keine neue Förderfassung. Original-URLs und
die bisherigen `audit`-/`provenance`-Angaben bleiben Herkunftsangaben der
Originalkopie, nicht Downloadadressen der komprimierten Datei.

Die rekonstruierten SEPL-V2-/V4-Fassungen liegen in `sources/pdf/` und werden
auch im Viewer verwendet. Sie sind durchsuchbar und scharf. Die rasterisierten
Originale bleiben im Archiv und werden nicht allein wegen ihrer Größe bevorzugt.
Das vorhandene Feld `representation` bewahrt ihre Aufbereitungsgeschichte.
Archive dürfen in LLM-Exporten fehlen; vorhandene Archive werden weiter geprüft.

## Eingebundene Sparfassungen

BMEL GAP 2023, BW FAKT Saatgut 2026, BW Kennarten 2025 und HE HALM2 Nistkästen
verwenden kleine Quellen und die bisherigen Originale als hochwertige Viewer.
Die Saatgutkarte bleibt im konservativen Rasterstand; die experimentelle
Vektorkartenfassung wurde nicht übernommen.

Der lokale Vergleich bestätigt Seitengeometrie, normalisierten auslesbaren Text
und bestehende Textmarkierungen ohne neue Abweichungen. Das ist keine Garantie
identischer Bildinformation: Besonders Kennartenfotos und Nistkastendetails sind
stark reduziert. Captions und Tabellen bleiben lesbar; feine visuelle Merkmale
müssen am hochwertigen Original geprüft werden. Diese Einschränkung steht auch
im Dokumentregister und bei Verwendung einer komprimierten Viewer-Arbeitsfassung.

## Neue Varianten hinzufügen

1. Kleine Datei unter dem bestehenden Dokumentdateinamen nach `sources/pdf/`.
2. Optional hochwertige Datei desselben fachlichen Stands nach `sources/pdf-viewer/`.
3. Originalidentität, Seitenzahl, Seitengrößen, Rotation, Textpositionen und
   bestehende Markierungen vergleichen. Tabellen, Karten und fachlich relevante
   Bilder zusätzlich visuell prüfen. Gleiche Dateinamen reichen als Beleg nicht.
4. Prüfsummen/Bytezahlen/Art und erst nach erfolgreichem Vergleich
   `compatible_with` im Register aktualisieren. Für eigene neu rekonstruierte
   Texte die gesonderte Aufbereitungsprovenienz erhalten.
5. Build, Quellen- und Viewer-Tests ausführen. Klassifikationen und Rechtsfassungen
   ändern sich nicht allein durch einen technischen PDF-Tausch.

Der Downloader lädt amtliche Originalbytes bei vorhandener kleiner Ableitung
nach `sources/pdf-viewer/`; er überschreibt die kleine Quelle nicht. Für Dokumente
ohne Ableitung lädt er nach `sources/pdf/`. Er erzeugt keine Kompression selbst.

## SCE und Auslieferung

Im SCE-Projektfilter ausschließen:

```text
sources/pdf-viewer/**
source_archive/**
web/pdf/**
```

`sources/pdf/**` und sämtliche Register-/Builddateien einschließen. `git archive`
berücksichtigt die entsprechenden `export-ignore`-Regeln. Externe SCE-Werkzeuge
müssen separat konfiguriert werden; diese Git-Regel konfiguriert keinen Connector.
Bei fachlicher Bildprüfung die konkrete hochwertige Quelle zusätzlich beifügen.

Ein LLM-Patch darf fehlende Viewer-/Archivdateien nicht als Löschauftrag behandeln
und keine generierten `web/pdf/`-Dateien zurückliefern. Neue PDFs gehören mit
Metadaten nach `sources/pdf/`. Build-Ausgaben sind lokal erneut zu erzeugen.

Für eine statische Veröffentlichung ist hingegen das **gebaute** `web/`
einschließlich `web/pdf/` nötig. Der Browser erhält keine Quellenordner oder
privaten Prüfberichte. Die systemd-/VS-Code-Startbefehle bleiben unverändert.

## Weitere Kompressionen vom 23.10.2026

Nach einer technischen Bestandsaufnahme von 168 eingebundenen PDFs wurden fünf
weitere Dokumente in kompakte LLM-Arbeitsfassungen und unveränderte hochwertige
Viewer-Originale aufgeteilt: RP GAP-SP AUK allgemein, NI GeoBerichte 19,
HE Gemeinsamer Antrag 2026, BW Gemeinsamer Antrag 2026 und BB/BE Agrarförderantrag 2026.
Zusammen sind die fünf PDFs unter `sources/pdf/` 12.869.608 Bytes kleiner.
Die Ausgangsdateien liegen byteidentisch unter `sources/pdf-viewer/`.
Text, Textkoordinaten, Seitenzahlen und Seitengeometrien wurden mit PyMuPDF
vollständig abgeglichen. Die Bilddetails dürfen ausdrücklich von den Originalen
abweichen. Fundstellen mit kleinteiligen Beschriftungen weiterhin im Viewer prüfen.
Die Einzelbefunde, Prüfgrenzen und weiteren Kandidaten stehen in
[PDF-Kompressionsprüfung 2026-10](PDF_KOMPRESSION_2026-10.md).
