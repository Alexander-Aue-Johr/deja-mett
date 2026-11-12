# Auflagentexte für die fachliche Sichtung eingrenzen

`tools/review_requirements.py` liest den aktuellen kanonischen Bestand und liefert
**Verdachtsfälle mit Belegen**, keine automatische Fachentscheidung. Es schreibt
keine Dateien, korrigiert oder trennt keine Auflagen und verändert keine Reviews.
Der Browserkatalog, Git-Historie, Viewer-Assets, Netzwerk und LLM-Zugang werden
nicht benötigt. Python 3.10+ genügt; lokale PDF-Extraktion verwendet optional das
bereits für Quellenarbeit verwendete PyMuPDF (`pymupdf`, mit `fitz` als Kompatibilit?tsfallback).

## Aufruf

Aus dem Projektverzeichnis:

```sh
# Zehn priorisierte Prüfpakete, einschließlich lokaler PDF-Nachbarzeilen:
python -B -m tools.review_requirements > review.json

# Gesamten Bestand zählen und Schwellen ansehen, ohne PDFs zu extrahieren:
python -B -m tools.review_requirements --limit 0 > review-summary.json

# Kurze menschliche Übersicht für Hessen:
python -B -m tools.review_requirements --region HE --format text

# Auflage auch dann vollständig vorlegen, wenn kein Verdachtssignal besteht:
python -B -m tools.review_requirements --requirement req-he-e-1-plot-change-2026

# Eine vorhandene Maßnahmenfassung, einschließlich ihrer tatsächlichen Links:
python -B -m tools.review_requirements --measure he-2023-halm2-d-1-2026

# Nur Endüberschriften, nächste Seite der nach ID sortierten Kandidaten:
python -B -m tools.review_requirements --kind trailing_heading --sort id --offset 10 --limit 10

# Quellenanker und Verfügbarkeit behalten, PDF-Extraktion ausdrücklich auslassen:
python -B -m tools.review_requirements --no-pdf-context --limit 5
```

`--requirement`, `--measure`, `--region` und `--kind` sind wiederholbar: innerhalb
einer Option ODER, zwischen Optionen UND. Maßnahmen- und Regionsfilter müssen
auf **dieselbe tatsächlich verknüpfte Maßnahme** passen. `region_ids` berücksichtigt
gemeinsame Länderprogramme. Bei einer gemeinsamen Auflage zeigt das Paket weiter
alle tatsächlichen Maßnahmenzuordnungen, nicht nur den gewählten Ausschnitt.
`--root` wählt ein anderes Projektverzeichnis; `--sort` erlaubt `priority`,
`length` und `id`. `--limit` liegt zwischen 0 und 200, Standard 10; `--offset`
ermöglicht reproduzierbare Seiten. Ohne Auswahl wird der ganze aktive Bestand
gescannt, aber nur die begrenzte Zahl vollständiger Pakete ausgegeben.

JSON steht auf stdout, eine kurze Übersicht auf stderr. `--format text` zeigt
bei jedem Treffer den vollständigen Auflagentext ohne Kürzung.
Unbekannte IDs, ungültige Optionen, unlesbare Kerndaten und
doppelte IDs führen zu Exit 2. Verdachtsfälle und ausdrücklich berichtete
Quellenlücken führen zu Exit 0: Das bedeutet **Scan abgeschlossen**, keine fachliche
Freigabe und keine Garantie vollständiger Quellen. `-B` unterdrückt Python-Bytecode-
Caches. Der direkte Aufruf `python -B tools/review_requirements.py` funktioniert
ebenfalls.

## Auswahl und Priorisierung

Die Kalibrierung erfolgt bei jedem Lauf auf dem **gesamten aktiven Bestand vor
Filtern**. `source_context` wird über `role` oder `kind` erkannt und separat
beschrieben; ausgemusterte Datensätze werden nicht zur Kalibrierung benutzt.
Reviewstatus, strukturierter Erfassungsstatus und Abdeckungsnotiz bleiben erhalten;
ein früheres `reviewed_structured` unterdrückt keinen neuen Textgrenzenhinweis.

Quantile verwenden nearest rank: sortierter Wert an `ceil(p × n) − 1`. Im
[Probelauf vom 30.10.2026](audits/requirement-text-review-2026-10-30.md) liegt p95
für die 5.785 normalen Auflagen bei 1.211 Unicode-Zeichen, 160 Worttokens und
sechs heuristischen Sätzen. **Striktes Überschreiten** mindestens eines Wertes
erzeugt einen Längenhinweis. p99 wird als zusätzliche Einordnung ausgegeben.
Die Grenze beschreibt den langen Rand des Bestands; sie behauptet keine maximal
zulässige Auflagenlänge.

| Signalfamilie | Konkrete Auslöser und Grenzen |
| --- | --- |
| `length` | Zeichen, Worttokens und heuristische Sätze zählen zusammen als **ein** Signal. Expliziter Quellenkontext erhält daraus keinen Verdacht. |
| `structure` | Mehrere Listenmarker, abschnittsartige Nummern nach Textgrenzen, kurze nominale Folgeüberschrift am Ende. Eine führende Überschrift wird nicht allein beanstandet. |
| `ending` | Offener Verweis, Bindewort/Artikel/Präposition am Ende oder ungeschlossene Klammer. Ein fehlender Schlusspunkt allein genügt nicht. |
| `subjects` | Mindestens drei bereits normalisierte Fachthemen mit getrennten gültigen Faktspannen. Keine neue Wortklassifikation; kann auch Voraussetzungen und Nachweise derselben Auflage betreffen. |
| `source_boundary` | Ein vollständiges gespeichertes Segment passt eindeutig in seine Quellenläufe und endet innerhalb derselben Quellzeile vor weiterem Text. Die Fortsetzung darf nicht unmittelbar vollständig im nächsten gespeicherten Segment stehen. |

Abkürzungen, Daten, Dezimalzahlen und Rechtsverweise werden bei der
**Satzschätzung** geschützt; sie ist kein linguistischer Parser. Worttokens
halten Bindestrich-, Schrägstrich- und Apostrophverbindungen zusammen. Textspannen
sind Unicode-Codepoint-Offsets `[start,end)` im unveränderten Text. Zeilenumbrüche
werden gemessen, entscheiden aber nie allein. Die zwölf Wörter für einen kurzen
nominalen Überschriftenrest und die drei Themen für einen unterstützenden
Themenwechsel sind im Code begründete Formheuristiken, keine Fachgrenzwerte.

Kandidat wird ein direkter Textgrenzenhinweis, ein Längenausreißer oder die
Kombination mindestens zweier unabhängiger Familien. Einzelne Listen- oder
Themenhinweise genügen nicht. Bei explizitem Quellenkontext werden auch diese
beiden schwachen Struktur-/Themenhinweise unterdrückt; konkrete Endgrenzen
bleiben prüfbar.

| Priorität | Bedeutung |
| --- | --- |
| P1 | Gespeicherte Quelllauf-Fortsetzung, direkter Grenzhinweis mit weiterer Familie oder mindestens drei Familien: zuerst ansehen. |
| P2 | Einzelner direkter Grenzhinweis oder zwei unterstützende Familien. |
| P3 | Nur statistische Länge: zusammenhängende Auflage ausdrücklich möglich. |

Priorität ist eine **Arbeitsreihenfolge, keine Fehlerwahrscheinlichkeit**. Bei
Gleichstand folgen Quelllauf-Fortsetzung, Zahl unabhängiger Familien, Textlänge
und schließlich stabile ID. Jeder Auslöser nennt eigene Messwerte oder konkrete
Textspannen. Die Summen je Verdachtsart überlappen; eine Anforderung kann mehrere
Arten auslösen.

## Inhalt eines Prüfpakets

`review_packets[]` enthält die unveränderte Anforderung einschließlich
`structured.facts`, aller `structured.rules`, Ausnahmen, Belegspannen, Review,
Erfassungsstatus und Abdeckungsnotiz. `object_ref` nennt ID, kanonischen Dateipfad
und JSON-Pointer im konkreten Snapshot. SHA-256 des Eingabestands und die
Kalibrierung stehen einmal auf Berichtsebene. Es werden keine Laufzeitstempel
oder zufälligen IDs erzeugt.

Die Pakete ergänzen:

- Maßnahmen-/Variantenfassungen, tatsächliche Links, direkte/gemeinsame/geerbte
  Zuordnungen und belegte unmittelbare Basisrelationen. Quellenparent und
  Maßnahmenparent bleiben verschieden.
- Faktgeltung mit der produktiven Funktion `fact_applies`; `scope`, `temporal`,
  `applies_to` und die vollständigen Regeln stehen weiterhin am Originalobjekt.
- Aufgelöste Belegspannen, auch wenn eine Ausnahme ausdrücklich eine **andere
  Anforderung** referenziert. Fehlende/ungültige Spannen werden nicht erraten.
- Vorhandene Klassifikationsaussagen mit Modalität, Begründung, Klassendefinition
  und unmittelbarem Taxonomiekontext. Daraus entsteht keine zusätzliche Pflicht.
- Unveränderte Quellenanker mit Zitat, `text_runs`, physischen Seiten und
  gespeicherten Rechtecken; Dokumentfassung, Provenienz und tatsächliche
  Quellenverfügbarkeit.

PDF-Kontext wird erst **nach** Filterung, Sortierung und Begrenzung extrahiert.
Der Reader prüft die lokalen Quellenbytes gegen SHA-256, nutzt vorhandene Anker
und cached höchstens 32 Seiten. Er gibt markierte Originalzeilen sowie je zwei
Nachbarzeilen in der **PDF-Extraktionsreihenfolge** aus. Die tatsächlich
extrahierten Rechtecke werden nicht als neue Anker gespeichert. Seitenränder
bleiben getrennt, eine logische Fortsetzung über Spalten oder Seiten wird nicht
behauptet. Mehrdeutige oder unscharfe Textsuche erzeugt keine Quellenkoordinaten.

Fehlende PDFs, fehlendes PyMuPDF, falsche Prüfsummen, ungeklärte Seitengrößen,
Rotation, ungültige Markierungen und fehlender auslesbarer Text erhalten
ausdrückliche Statusmeldungen. Komprimierte oder rekonstruierte Arbeitsfassungen
werden als solche bezeichnet. Weder `web/pdf/` noch nicht exportierte
Originalarchive werden als Ersatz herangezogen. Ohne PDF-Auswertung bleiben
gespeicherte Zitate und Textläufe verfügbar; ihre Herkunft ist klar benannt.

Die fünf Entscheidungsmöglichkeiten für das prüfende LLM sind zusammenhängende
Auflage, sinnvoll trennbare Auflagen, mitgenommener Fremdtext, bewusster
Quellenkontext und ohne weitere Quelle unentscheidbar. Jedes Paket stellt eine
konkrete Prüffrage. Auch eine begründete Entscheidung **gegen** einen Fehler ist
ein brauchbares Ergebnis.

## Umfangsentscheidung und Tests

Ein allgemeiner Ausnahmen-Solver, neue automatische Klassifikationsurteile und
ein zweiter Vererbungsvalidator wurden nach Analyse verworfen. Die Gründe,
konkreten Bestandsbeispiele, bestätigten Textgrenzenbefunde, Fehlalarmfälle und
tatsächlichen Prüfresultate stehen im
[Prüfbericht](audits/requirement-text-review-2026-10-30.md). Bestehende Validatoren
und die dreistellige AST-Auswertung bleiben unverändert. Vollständige
Förderfähigkeit oder die Richtigkeit sämtlicher Daten wird nicht geprüft.

```sh
python -B -m unittest tests.test_review_requirements tests.test_requirement_text_review tests.test_requirement_review_sources -v
```

Die neuen Tests verwenden kleine eigenständige Fixtures und gezielte Beispiele
des aktuellen Bestands. Keine Git-Historie oder vorherige Browserprojektion ist
erforderlich. PDF-Tests werden bei fehlendem PyMuPDF sichtbar übersprungen;
Textfilter und gespeicherte Quellenkontexte bleiben funktionsfähig.

## VS-Code-Task fuer lange Auflagentexte

`Tasks: Run Task` -> **Deja METT: Lange Auflagentexte anzeigen** fragt die
Anzahl an (Standard: 10) und zeigt die laengsten `length_outlier`-Verdachtsfaelle
mit ihrem vollstaendigen Text im eigenen Terminal. Der Task verwendet die lokale
`.venv`; PyMuPDF ermoeglicht den Quellenkontext. Es werden keine Fachdaten oder
Embeddings geaendert. Diese Pruefung ist unabhaengig von der Vektorsuche und
benoetigt normalerweise keinen Nachtlauf. Verdachtsfaelle sind keine bestaetigten
Extraktionsfehler.
