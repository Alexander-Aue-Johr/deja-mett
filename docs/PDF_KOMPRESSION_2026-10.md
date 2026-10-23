# PDF-Kompressionsprüfung – 23. Oktober 2026

## Umfang und Verfahren

Im zur Aufgabe bereitgestellten SCE-Export wurden **168 PDFs** auf Dateigröße,
Seitenzahl, extrahierbaren Text, eingebettete Bilder, deren Pixelmaße und
Bildbelegung untersucht. Dazu gehören vier bereits als kompakte Quelle und
hochwertiger Viewer getrennte Dokumente. Für neue Änderungen wurden
PyMuPDF 1.26.7 und ein bildorientierter Rekodierungslauf verwendet:
JPEG-Qualitäten etwa 28–38, bei hochauflösenden Bildern Herunterskalierung
auf etwa 120–135 dpi; reine bitonale Bilder blieben von der Rekodierung ausgenommen.
PDF-Texte wurden **nicht** mit OCR neu erzeugt oder durch Ganzseitenbilder ersetzt.

| Quelle in `sources/pdf/` | Alt (Bytes) | Neu (Bytes) | Einsparung (Bytes) | Seiten |
| --- | ---: | ---: | ---: | ---: |
| `doc-supp-rp-auk-allgemein-2026-09.pdf` | 6.591.724 | 2.153.448 | 4.438.276 | 36 |
| `doc-supp-ni-lbeg-geoberichte19-2020.pdf` | 10.845.794 | 7.126.134 | 3.719.660 | 386 |
| `doc-supp-he-ga-2026.pdf` | 6.055.528 | 3.242.978 | 2.812.550 | 107 |
| `doc-supp-bw-ga-2026.pdf` | 3.855.161 | 2.604.180 | 1.250.981 | 104 |
| `doc-supp-bb-agrarfoerderantrag-2026.pdf` | 2.212.790 | 1.564.649 | 648.141 | 120 |
| **Gesamt** | **29.560.997** | **16.691.389** | **12.869.608** | **753** |

Die bisherigen Originalbytes sind jeweils unter `sources/pdf-viewer/` mit
identischem Dateinamen hinterlegt. Alle fünf Einträge in `data/documents.json`
erhalten neue Quell-Prüfsummen, Viewer-Prüfsummen, Byteangaben,
Darstellungsarten und `compatible_with`-Verknüpfungen. Die ursprünglichen
fachlichen Versionen, Dokument-IDs und Referenz-URLs bleiben unverändert.

## Validierung

Für alle fünf veränderten Quellen wurden auf **jeder Seite** geprüft:

- identische Anzahl und Geometrie der Seiten sowie gleiche Rotation;
- **bytegenau gleicher extrahierter Text** und identische Wortlisten;
- identische Wortkoordinaten (größte gemessene Abweichung 0 pt);
- gleiche Anzahl von Links und PDF-Anmerkungen.

Die Bilddarstellung wurde stichprobenartig auf RP-Seiten 16 und 33,
NI-Seite 41, HE-Seite 6, BW-Seite 2 und BB-Seite 8 gerendert und visuell verglichen.
Die wesentlichen Bildinhalte bleiben erkennbar, Detailkontrast,
Schrift auf Fotos/Diagrammen und feine Linien können schlechter sein.
Dies ist keine fachliche Neuvalidierung aller Diagramme. Die getrennten
Originale sind für die definitive Auswertung von Bilddetails maßgeblich.

## Eingebetteter Rastertext und auffällige Bilder

Die Rekonstruktion von Rastertext war für die historische SEPL-Version 2.0
(1.978 Rastertext-Einbindungen) und Version 4.0 (1.649 Einbindungen)
bereits erfolgt und war hier nicht erneut erforderlich.

Weitere **Prüfkandidaten** (nicht mit bestätigter Rastertext-Redundanz
verwechseln):

- `doc-supp-ni-lbeg-geoberichte19-2020.pdf`: zahlreiche Seiten mit bildbasierten
  Flussdiagrammen und Beschriftungen, insbesondere physische Seiten
  9, 17, 21–33, 39–56, 61–83; durchsuchbarer Seitenhaupttext teils fast fehlend.
- `doc-supp-rp-auk-allgemein-2026-09.pdf`: bildbasierte Folien, Fotos und
  Screenshots, besonders physische Seiten 16, 18, 21 und 31–34;
  Hauptfolientext und Tabellenbilder sind nicht gleichzusetzen.
- `doc-supp-nw-vns-help-2023.pdf`: u. a. Seite 16 mit großer bildbasierter
  Illustration neben wenig nativen Text.
- `tools/taxonomy_sources/eurostat_animals/ifs-2020.pdf`: Karten und
  Abbildungen z. B. auf Seiten 96, 109, 141, 174 und 180.

Die visuelle/strukturelle Untersuchung liefert **keinen belastbaren Nachweis**,
dass eine dieser eingebetteten Rasterdarstellungen den bereits vorhandenen
nativen Text wie in SEPL dupliziert. Die rasterisierten Schaubilder enthalten
teils eigenständige Beschriftungen; blindes Entfernen würde Inhalte vernichten.
Eine echte Textrekonstruktion wäre daher ein gesondertes, seitenweises
Projekt mit exakter Rückprüfung von Diagrammen, Tabellen und Textpositionen.

## Weitere Einsparmöglichkeiten – bewusst nicht umgesetzt

- **Eurostat IFS 2020** (`tools/taxonomy_sources/eurostat_animals/ifs-2020.pdf`):
  15.841.165 Bytes; ein Kompressionstest ergab 7.906.385 Bytes. Das
  `download-metadata.json` pinnt jedoch das offizielle Original inklusive SHA-256.
  Es existiert dafür derzeit **keine** dokumentierte Viewer-/Archiv-Ableitungsregel.
  Ohne getrenntes Original und aktualisierte Derivatmetadaten wäre eine
  direkte Überschreibung der Reproduzierbarkeit abträglich. Original unverändert.
- **NW VNS Hilfe 2023**: in einer Bildkompressionsprobe ging die exakte
  Textgleichheit auf Seite 1 verloren. Keine Änderung übernommen.
- **MV Antragspräsentation 2026**: geringe Ersparnis (0,29 MB) und
  Text-/Koordinatenabweichung auf Seite 1. Keine Änderung übernommen.
- **SEPL V2/V4**: die schon rekonstruierten, gut durchsuchbaren Arbeitsfassungen
  nicht erneut verlustbehaftet konvertieren.
- **Viewer-Originale**: nicht erneut komprimieren; sie sind der visuelle
  Referenzbestand.

## SCE-Konfiguration

Die aktuelle Beispiel-Anfrage enthielt noch **vier** bereits vorhandene
Viewer-Originale. Damit weitere Routine-SCE-Anfragen ausschließlich kompakte
Quellen enthalten, muss der Nutzer die vorhandenen SCE-Auswahlregeln prüfen
und `sources/pdf-viewer/**`, `source_archive/**` und `web/pdf/**` explizit
vom Export ausschließen. Die `export-ignore`-Einträge in `.gitattributes`
betreffen `git archive`, **nicht automatisch den SCE**.

Commit-Vorschlag: perf(pdf): compact five large source PDFs, keep viewer originals
