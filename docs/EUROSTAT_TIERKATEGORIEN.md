# Eurostat – Tierkategorien

Der Tierfilter ergänzt CAPRI, JRC und JRC-CSP um belegte Tiernennungen.
Eine Nennung kann eine Haltungspflicht, eine erlaubte Nutzung, ein Verbot
oder einen anderen Bezug beschreiben. Deshalb gehören Code und Kontext zusammen.
Alle vier Systeme verwenden denselben Kontextvertrag pro belegter Aussage;
Eurostat erhält kein gesondert gepflegtes Tierkontextmodell.

## Filtern

Die Filter stehen unter **Maßnahmen** und **Kombinationen** zur Verfügung.

1. Eine oder mehrere Tierkategorien auswählen. Die Suche findet Codes,
   deutsche und englische Bezeichnungen sowie hinterlegte Suchaliase.
2. Bei Bedarf den **Tierbezug** eingrenzen:
   **Tierhaltung & Bewirtschaftung**, **Weitere fachliche Bezüge** oder
   **Alle Nennungen**. Ein erneuter Klick hebt diese Auswahl auf.
3. Bei den Kontextfiltern beispielsweise Herkunft, Rolle, Bedeutung,
   Geltungsbereich, Regelposition, Anwendbarkeit oder Prüfstand wählen.
   Mengen und Termine stammen aus verknüpften Fakten.
4. **Mit belegten Unterklassen** erweitert die Suche entlang geprüfter
   Unterklassenbeziehungen. **Nur direkte Klassenzuordnung** verlangt den
   gespeicherten Code. Das ist unabhängig von der Auswahl des Tierbezugs.

Mehrere Klassen oder Werte desselben Feldes gelten als ODER. Verschiedene
Felder müssen innerhalb derselben belegten Aussage zusammenpassen. Eine
Schaf-Erlaubnis und ein Rinderverbot ergeben keinen Treffer für „Schaf + Verbot“.

Die URL speichert die Auswahl. Maßnahmenliste, beide Matrixachsen, Regelliste
und CSV verwenden dieselbe gefilterte Maßnahmenmenge. Die zusätzliche CSV-Spalte
enthält kurze Eurostat-Codes; Facetten und Auflagentexte werden nicht exportiert.
Ohne gesetzten Tierfilter bleiben auch Maßnahmen ohne Tiernennung sichtbar.

## Sichtbare Labels einstellen

**Klassifikationslabels** steuert unabhängig davon die Beschriftung der
Maßnahmenkarten und entsprechenden Maßnahmenlabels. Systeme, Herkunft und
fachliche Kontexte lassen sich getrennt auswählen. **Prägende Zuordnungen**
zeigt belegte Fördergegenstände, Bewirtschaftung und Besatzanforderungen aus der
Maßnahme selbst oder ihrem tatsächlich anwendbaren direkten Maßnahmen-Parent.
Eine geregelte Bewirtschaftungsalternative bleibt als **Alternative** erkennbar.
Bloße Nutzcode-Optionen, Umrechnungen, Betriebsmittelherkunft und allgemeine
Vorschriften werden nicht standardmäßig gezeigt.

Ein Rinderbeweidungsverbot wird nicht als positive Rinderhaltung ausgegeben.
Naturschutz-Zielarten tragen ihren eigenen Kontext. Derselbe Klassencode wird
bei mehreren passenden Belegen einmal angezeigt; eine eigene Aussage hat bei
der Belegauswahl Vorrang vor einem geerbten oder allgemeinen Bezug.
PDF- und JSON-Aktionen verwenden den tatsächlich ausgewählten Beleg.

Die gespeicherte Labelauswahl und **Zurücksetzen** verändern keine Filter,
Ergebniszahlen, URL-Trefferzustände, Matrixachsen oder CSV-Auswahl. Vollständige
Belege und offene Zuordnungen bleiben in den Klassifikationsdetails zugänglich.

## Die wichtigsten Unterschiede

| Quellenfall | Erfasster Zusammenhang |
| --- | --- |
| K10, B20/B21 | Raufutterfresser als Besatzanforderung; Wanderschafe getrennt als förderfähige Nutzungsart |
| B40 | Wanderschaf-Nutzungsart; kein übernommener Mindestbesatz einer Nachbarmaßnahme |
| A24/B30/K18 | Mahd oder Hüteschafhaltung als Alternative; andere Beweidungsverbote bleiben getrennt |
| A32 | Ausdrücklich erlaubte Hüteschafhaltung |
| NRW-Umrechnungstabelle | Berechnungsbezug; keine Pflicht zur Haltung aller aufgeführten Arten |
| P12/P22 | Herkunft von Festmist; keine betriebliche Tierhaltungspflicht |
| Blühflächen | Tiere als Naturschutzziel oder Nutznießer |
| Teichmaßnahmen | Fischbezug mit Abdeckungslücke, weil kein passender Eurostat-Code vorliegt |
| Heumilch | Keine konkrete Tierart allein aus Milcherzeugung abgeleitet |

Eine Gruppenklasse erzeugt keine Einzelartenzuordnungen. Spezifische Klassen
werden nur verwendet, wenn alle erforderlichen Merkmale belegt sind. Für
Raufutterfresser, Wildtiere und Fische gelten die beschriebenen
[Bedeutungsgrenzen der Codeliste](sources/EUROSTAT_ANIMALS_QUELLEN.md).

## Quellen und Atlas

**PDF** führt zur Tiernennung samt Kontext; **JSON** zur gespeicherten
Zuordnung. **Hierarchie** öffnet den Tieratlas. Seine 2D- und 3D-Ansicht
verwenden dieselben qualifizierten Klassen und belegten Beziehungen.
Sprachwahl, Auswahl und Maßnahmenkontext bleiben beim Wechsel erhalten.

Die kleinen Tiermodelle sind Illustrationen. **Tiermodelle** blendet sie aus;
**Animationen** schaltet ihre Bewegung ab. Reduzierte Bewegung des Systems
wird berücksichtigt. Bei fehlendem WebGL bleibt die 2D-Ansicht verfügbar.
[Modelle und Lizenzen](sources/ANIMAL_ASSETS.md).

Modelle bleiben sichtbar, solange ihr Modellbereich den Bildausschnitt berührt.
Die Auswahl einer anderen Klasse und ausgeblendete Textlabels entfernen sie nicht.
Unter **Modellsichtbarkeit** lässt sich vorläufig die Mindestgröße einstellen
(Standard: 12 Pixel). Kleinere Werte zeigen beim Herauszoomen mehr Modelle und
können die Darstellung verlangsamen. **Zurücksetzen** stellt den Standard wieder
her; die Einstellung bleibt lokal im Browser gespeichert. Maximal acht
Animationen laufen gleichzeitig, weitere sichtbare Modelle bleiben statisch.
Aggregate wie
**A0020** zeigen die verfügbaren Modelle ihrer belegten Mitglieder gemeinsam.
Breite Klassen wie **A2000** und **A3000** erhalten eine beispielhafte Rinder-
beziehungsweise Schweinedarstellung; daraus entstehen keine neuen Zuordnungen.

## Datenpflege

| Datei | Zuständigkeit |
| --- | --- |
| `tools/taxonomy_sources/eurostat_animals/` | Fixierte Originalquellen, Abrufmetadaten und lokale Ergänzungen |
| `tools/taxonomy_sources/eurostat_animals_data.py` | Import und belegte Beziehungen; keine Hierarchie aus Codepräfixen |
| `data/classification_assertions.json` | Einziger Aussagenbestand aller vier Systeme mit gemeinsamem `context`, Fakten und Quellenbelegen |
| `data/classification_review.json` | Aktueller Dokumentzugang, tatsächliche Prüfart und offene Fragen |
| `data/classification_filter_policy.json` | Gemeinsame Regeln für Suchsichten und Unterklassen |

Tierzuordnungen haben `scheme: "eurostat_animals"` und
`relation: "animal_reference"`. Der gemeinsame `context` trennt Nennung, Rolle,
Bedeutung, Geltungsbereich, Evidenz, Abbildungsqualität und Prüfstatus.
`fact_id` und `facet_fact_ids` verweisen auf bestehende Fakten. Zahlen,
Fristen und Regelbäume werden dafür nicht erneut gepflegt.
Die kanonischen Maßnahmen tragen keine parallelen Klassifikationslisten.
`classification_context_index` und die kompatible Browserübersicht
`measure.classifications` werden ausschließlich aus den belegten Assertions
erzeugt. [Vollständiger gemeinsamer Vertrag](KLASSIFIKATIONEN_UND_FACETTEN_V8.md).

`class_id: null` erhält eine belegte, nicht passend abbildbare oder offene
Nennung. `@unmapped` ist ausschließlich ein Suchwert. Zusätzliche Bedingungen
können mit `conditional` und einem kurzen Qualifikator erfasst werden.
Gemeinsame und geerbte Auflagen behalten ihre belegte Anwendbarkeit. Der Build
unterscheidet eigene Aussagen, direkten Maßnahmen-Parent, weitere Vorfahren,
gemeinsame Regeln, verknüpfte Anlagen und ungeklärte Herkunft. Eine
Quellenüberschrift ist kein Maßnahmen-Parent; ähnliche Codes und gemeinsame
Förderperioden begründen keine Vererbung. Dokumentfremde Belege bleiben offen.

`context.review.source` dokumentiert die tatsächlich geprüfte Quellenbasis,
`context.review.taxonomy` die taxonomische Passung und `context.review.human`
die menschliche Freigabe. `retained_excerpt` bezeichnet einen gespeicherten
Quellenauszug, `pdf_text` beziehungsweise `pdf_text_and_layout` eine tatsächliche
Originalprüfung. Eine maschinelle Prüfung wird nicht zur menschlichen Freigabe;
menschliche Prüfwerte benötigen die tatsächlich prüfende Person in
`human_reviewer`. Die aktuelle Abdeckung je Dokument und Maßnahmenfassung
entsteht aus den tatsächlichen Quellenbeziehungen als `classification_coverage`.
Die benannten offenen Fälle stehen mit ihren Belegen in
`classification_review.json`. Frühere Bearbeitungsstände bleiben in Git;
ein separates Tierprüfarchiv wird nicht gepflegt.

## Prüfen

```sh
python -m tools.build_catalog --verify-pdfs
python -m unittest discover -s tests
npm test
```

Browserprüfungen benötigen zusätzlich Playwright und Chromium. Bei laufender
Anwendung prüft ein gemeinsamer Einstieg Filter, Quellenaktionen und Atlas:

```sh
node tools/check_animals_browser.mjs --url http://127.0.0.1:8765
```

Mit `--suite filters` oder `--suite atlas` lässt sich ein Bereich auswählen.
`--output` setzt das Ausgabeverzeichnis; standardmäßig liegen Ergebnisse unter
`docs/qa/animals/` und werden nicht versioniert. Fehlgeschlagene Prüfungen
liefern einen Fehlerstatus und Screenshots. `--help` zeigt die Optionen.
Die Browserprüfungen ergänzen die Daten- und Modelltests; ihre Ergebnisse
gelten für die tatsächlich verwendete Browser- und Grafik-Konfiguration.
