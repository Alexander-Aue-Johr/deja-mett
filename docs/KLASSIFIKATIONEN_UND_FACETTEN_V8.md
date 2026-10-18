# Klassifikationen und Facetten in V8

## Ziel und Grundentscheidung

Ein Klassifikationscode soll den fachlichen Bezug einer Maßnahme oder einer ihrer Auflagen auffindbar machen. Die Modalität und die konkreten Bedingungen der Aussage bleiben dabei erhalten. Eine untersagte Nachsaat kann dadurch unter dem Nachsaatcode erscheinen, ohne als verpflichtende Nachsaat ausgegeben zu werden.

V8 ergänzt dafür die bestehenden Hauptzuordnungen um einen separaten, beleggebundenen Zuordnungsindex. Die strukturierten Fakten und Regeln bleiben in [`data/requirements.json`](../data/requirements.json) die maßgebliche Quelle. Der neue Index unter [`data/classification_assertions.json`](../data/classification_assertions.json) verweist darauf und enthält nur die zusätzlich erforderlichen Klassifikations- und Suchbezüge.

## Die drei Systeme

| Name in der Oberfläche | Gespeichertes `scheme` | Beispiel einer vollständigen Klassen-ID |
| --- | --- | --- |
| **CAPRI – Modellkategorien** | `capri` | `capri:landuse_aggregate:GRAS` |
| **JRC – Landwirtschaftliche Praktiken** | `jrc` | `jrc:G24` |
| **JRC-CSP – Flächen- und Tierkategorien** | `jrc_csp` | `jrc-csp:GRAS` |

Die vollständigen IDs erhalten den Namensraum. In Auswahlfeldern, Gruppenüberschriften und der CSV erscheinen die kurzen Codes wie `GRAS` oder `G24`. CAPRI und JRC-CSP bleiben trotz teilweise gleicher Kurzzeichen eigenständige Systeme.

Die 14 importierten JRC-CSP-Codes sind `ARAB`, `GRAS`, `ORCH`, `VINE`, `OLIV`, `OPRM`, `HORT`, `DCOW`, `OCAT`, `OANI`, `SHGT`, `PIGS`, `HENS` und `OPOU`. Die unveränderte beigefügte Datei ist unter [`docs/sources/jrc_csp.json`](sources/jrc_csp.json) enthalten. Das aufbereitete Vokabular und seine Metadaten stehen unter `jrc_csp` und `jrc_csp_metadata` in [`data/vocabularies.json`](../data/vocabularies.json).

Die Quellenangaben der Liste nennen die Datei *CSPs Farm practices*, Version 3 vom 23.09.2025, mit dem Arbeitsblatt *GAMS format* sowie die methodischen Abschnitte des Berichts JRC133862. Downloadseite, Bericht, Herkunftsdatei und Prüfsumme bleiben gespeichert. Die ursprünglichen Aliase werden ebenfalls bewahrt, gelten aber nicht als automatische fachliche Zuordnungsregeln. Insbesondere rechtfertigt der breite Alias GV/RGV keine pauschale Zuordnung aller darin möglichen Tierkategorien.

Die bisherigen JRC-Codes bleiben unverändert. `G24` und `G2X` werden als offizielle Codes in die bisher verwendete Teilmenge aufgenommen. Bedeutung, Verfahren oder einzelne Tätigkeiten bilden zusätzliche Facetten; dafür werden keine neuen JRC-Unterklassen erfunden.

## Hauptzuordnung und Auflagenbezug

Die `classifications` einer Maßnahmenfassung bleiben die bisherigen Hauptzuordnungen mit Status, Begründung, Klassencodes und Quellen. JRC-CSP ergänzt einen eigenen Eintrag in derselben Struktur. Die neuen Belegzuordnungen werden separat gespeichert:

- `practice_reference` kennzeichnet einen JRC-Praxisbezug in einer konkreten Aussage.
- `category_assignment` kennzeichnet einen Bezug zu einer CAPRI- oder JRC-CSP-Kategorie.

Die Codesuche und der CSV-Export verwenden die Vereinigung der gültigen Bezüge und der Hauptzuordnungen. Zusätzliche Klassifikationsfacetten können nur von einem Belegbündel erfüllt werden, das diese Eigenschaften tatsächlich enthält. Eine bloße Hauptzuordnung ohne verknüpfte Einzelaussage erzeugt keine erfundenen Modalitäten, Methoden, Zahlen oder Termine.

Die Detailansicht führt Hauptzuordnungen und facettierte Bezüge getrennt auf. Ein aufgeklappter Bezug zeigt die konkrete Aussage, ihre Eigenschaften und ihre Fundstellen. Bei einer verknüpften Auflage bleibt erkennbar, ob diese zur Maßnahme selbst, zu ihrem unmittelbaren Parent oder zu einer anderen vorhandenen Geltungsbereichsgruppe gehört. PDF-, JSON- und Auflagenverweise führen zum jeweiligen Originaldatensatz. Die neue Zuordnung ändert keinen bestehenden Auflagenreiter und erzeugt keine zusätzliche Vererbung.

## Ein Beispiel aus dem Bestand: Nachsaatverbot

Die Auflage `req-73059b7e71ea2cd7` enthält den Beleg „Verzicht auf Nachsaat und Pflegeumbruch“. Der zugehörige Nachsaatfakt speichert bereits `modality: "prohibition"` und `operator: "prohibited"`.

Der folgende gekürzte Eintrag aus dem neuen Index verweist auf diesen Fakt:

```json
{
  "id": "cla-2839112821b8d4b4",
  "scheme": "jrc",
  "class_id": "jrc:G24",
  "relation": "practice_reference",
  "measure_ids": [
    "nw-2023-vns-5121",
    "nw-2023-vns-5122",
    "nw-2023-vns-5123",
    "nw-2023-vns-5124"
  ],
  "requirement_id": "req-73059b7e71ea2cd7",
  "fact_id": "fact-6811783ca9da4e75",
  "facet_fact_ids": [],
  "facet_terms": {
    "action": [
      { "id": "action:resow", "label": "Nachsäen" }
    ]
  },
  "rule_context": [],
  "source_refs": ["fact-a-6cf15a48396cc4d0"],
  "status": "proposed"
}
```

Der Eintrag wiederholt die Modalität nicht. Die Filterengine liest sie aus dem referenzierten Fakt. Die Auswahl **JRC → G24 → Bedeutung der Aussage: Verbot** findet damit den belegten Zusammenhang. Ohne weitere Einschränkungen ergeben sich im aktuellen Katalog **19 Maßnahmenfassungen**; zusätzliche Länder-, Perioden-, Prämien- oder Bedingungsfilter können diese Auswahl weiter verkleinern.

Manche dieser Belege enthalten zusätzlich einen ausdrücklich hinterlegten ganzjährigen Zeitbezug. Ein Nachsaatverfahren, das nicht in den strukturierten Belegen steht, wird nicht ergänzt. Die verfügbaren Unterfilter können deshalb schmaler ausfallen als die theoretisch denkbaren Eigenschaften einer Praxis.

## Ein Belegbündel und feste Rollen

Ein Belegbündel besteht aus dem primären `fact_id` und gegebenenfalls seinen `facet_fact_ids`. Weitere Fakten kommen nur über einen ausdrücklich gespeicherten sachlichen Zusammenhang hinzu: etwa eine Frist, die eine Tätigkeit referenziert, eine explizite Wirkungsbeziehung oder eine zeitliche Voraussetzung im zugehörigen Regelbaum. Dass zwei Angaben im selben Absatz oder in derselben Maßnahme vorkommen, genügt nicht.

Die Rollen im Index haben feste Aufgaben:

| Feld | Aufgabe |
| --- | --- |
| `scheme`, `class_id` | System und offizielle Kategorie beziehungsweise Praxis |
| `relation` | Art des Klassifikationsbezugs |
| `measure_ids` | Die konkreten Maßnahmenfassungen, für die der Bezug gilt |
| `requirement_id`, `fact_id` | Kanonische Auflage und primäre Einzelaussage |
| `facet_fact_ids` | Ausdrücklich mit dieser Aussage verknüpfte weitere Fakten |
| `facet_terms` | Kurze zusätzliche Suchbegriffe für Tätigkeit, Verfahren, Tierart, Gegenstand und Ausnahme |
| `rule_context` | Referenz auf vorhandene Regeln und die Position des Fakts darin |
| `source_refs` | Die zugehörigen PDF-Fundstellen |
| `status`, `rationale` | Prüfstand und fachliche Begründung der Zuordnung |

Die Begriffs-IDs tragen ihre Rolle bereits im Präfix: beispielsweise `action:resow` für eine Tätigkeit oder `species:goat` für eine Tierart. Das Schema erlaubt diese Präfixe nur in den entsprechenden Feldern. Ein Tätigkeitsbegriff kann damit nicht versehentlich in das Tierartfeld geschrieben werden. Die feste Struktur verhindert solche Rollenverwechslungen; die fachliche Richtigkeit eines zugelassenen Begriffs bleibt zusätzlich eine Frage der Belegprüfung.

`facet_terms` enthält keine Kopien von Grenzwerten oder Datumsintervallen. Zahlen, Einheiten, Vergleiche, Zeitbezüge und Häufigkeiten kommen aus den referenzierten Originalfakten. Auch die vollständigen WENN/DANN-, UND-, ODER-, Negations- und Ausnahmestrukturen bleiben in den bestehenden logischen Ausdrucksbäumen der Auflagen gespeichert.

`rule_context` nennt die Regel-ID und die Position im Regelbaum, etwa Voraussetzung, Folge oder Ausnahme. Eine Aussage im Bedingungszweig wird dadurch als Voraussetzung dargestellt. Bei einer Negation oder einem gemischten Zusammenhang bleibt ihre Bindung an die Regel sichtbar. Zeit- und Mengenpflichten haben eigene Bezeichnungen wie **Verbindliche Zeitvorgabe** beziehungsweise **Verbindliche Mengen- oder Häufigkeitsvorgabe**; daraus entsteht keine pauschale Pflicht zu jeder erwähnten Tätigkeit.

Die Filtereigenschaften werden aus diesem Modell für die Anzeige abgeleitet. Der bestehende JSON-Knopf zeigt die tatsächlich gespeicherte Zuordnung im Index. Von dort lassen sich die referenzierten Fakten und Regeln nachvollziehen; der Auflagenlink führt direkt zum ursprünglichen Fakt in der Detailansicht.

## Dynamische Auswahlfelder

Maßnahmenübersicht und Kombinationsseite verwenden denselben Klassifikationsfilter. Nach Auswahl eines Codes können die folgenden Felder erscheinen:

| Facette | Herkunft der angebotenen Werte |
| --- | --- |
| Bedeutung der Aussage | Modalität des Fakts unter Berücksichtigung seines Regelzusammenhangs |
| Konkrete Tätigkeit | Belegte Tätigkeitsbegriffe, etwa Nachsäen, Mähen oder Beweiden |
| Verfahren | Ausdrücklich belegte Verfahren, etwa ein konkret genanntes Mähwerk |
| Tierart | Konkret belegte Tierarten und relevante Untergruppen |
| Gegenstand / Fläche | Der tatsächlich zugehörige Gegenstand oder Flächentyp |
| Zeitraum / Termin | Gespeicherte Zeitangaben des Belegbündels |
| Menge / Grenzwert | Gespeicherte quantitative Bedingungen mit Vergleich und Einheit |
| Häufigkeit | Gespeicherte Häufigkeiten und Wiederholungen |
| Ausnahme | Belegte Ausnahmehandlungen oder Ausnahmen im Regelzusammenhang |
| Regelzusammenhang | Die ausdrücklich gespeicherte Rolle in einer Regel oder Alternative |

Nur belegte Felder und Werte werden angeboten. Die Optionen berücksichtigen die übrigen Klassifikationssysteme, die bisherigen Filter und die anderen gewählten Facetten. Die eigene Auswahl eines Felds wird für dessen Optionsliste ausgespart, damit ein Wechsel möglich bleibt. Alle ausgewählten Facetten desselben Codes müssen gemeinsam in einem Belegbündel vorkommen. Die Auswahl verschiedener Klassifikationssysteme wird mit UND verknüpft; deren Bezüge dürfen aus unterschiedlichen passenden Aussagen derselben Maßnahme stammen.

Die bisherigen frei eingebbaren Mengen- und Datumsfilter bleiben parallel verfügbar. Dort lässt sich beispielsweise prüfen, ob eine eingegebene Tierzahl eine Mindestzahl erfüllt. Die neuen Mengen- und Zeitfacetten wählen hingegen konkrete vorhandene Angaben aus. Beide Filterarten dürfen gemeinsam verwendet werden.

Die bestehenden Bedingungszeilen behalten ihre **UND/ODER**-Logik: UND hat Vorrang, ODER verbindet die sichtbaren Gruppen, und eine leere Bedingung schränkt nichts ein. Die neuen Klassifikationsfilter gelten zusätzlich für die gesamte so ermittelte Treffergruppe.

Ein Codewechsel setzt ausschließlich die Facetten dieses Systems zurück. Die URL speichert die Klassenauswahl und die normalisierten Facetten. Eine gespeicherte Auswahl ohne gegenwärtigen Treffer bleibt ausdrücklich sichtbar und kann entfernt werden. Auf der Kombinationsseite werden beide Matrixachsen und die Regelliste durch dieselbe Maßnahmenauswahl begrenzt.

## Grenzen der fachlichen Zuordnung

Die zusätzlichen Zuordnungen sind **Vorschläge**. Die bisherigen Prüfstände einzelner Auflagen werden durch eine Klassifikationsanreicherung nicht hochgestuft. Ungeprüfte ältere Aktionsfakten aus allgemeinen Erkennungsmustern erhalten ohne eine konkrete Prüfung des Tätigkeitsbezugs keine neue facettierte Praxisbehauptung.

Allgemeine Antragsteller-, Sanktions- und Baseline-Texte werden nicht zu einer spezifischen Tätigkeit der Maßnahme umgedeutet. Bei einer Tiernennung ohne quantitative Verpflichtung wird keine Mindestzahl erfunden. Generische Rinder werden nicht ohne weiteren Beleg in Milchkühe und sonstige Rinder aufgeteilt. Verfahrensfacetten verwenden konkrete belegte Begriffe; ein Verweis wie „Anlage 3“ ist kein Verfahren.

Für **OPOU** sind derzeit keine Maßnahmen und keine Geflügelarten zugeordnet. Die vollständige CSP-Codeliste enthält den Code trotzdem. Die Erwähnung von Geflügelmist oder einer abstrakten Großvieheinheit belegt keine entsprechende Geflügelhaltung.

Auch beim Beispiel **G2X und Walzen** bleibt der fachliche Geltungsbereich maßgeblich: Die vorhandenen Walzen-Fakten betreffen Acker-Zwischenfrüchte oder Leguminosen. Sie werden deshalb nicht allein aufgrund des Wortes „Walzen“ einer Grünlandpraxis zugeordnet. Die dynamischen Felder bilden den belegten Bestand ab, keine Wunschliste möglicher Eigenschaften.

## CSV: kurze Übersicht der Treffer

Der Export enthält **ID, Titel, Bundesland, Förderperiode, Maßnahmencode, Programm, Dokumentfassung** und jeweils eine Codespalte für die drei exakt benannten Systeme. Pro Maßnahmen-ID wird eine Zeile ausgegeben; mehrere Codes stehen kommagetrennt in ihrer Systemspalte.

Die Codes entsprechen der Vereinigung aus Hauptzuordnungen und gültigen Belegzuordnungen. Ein Praxiscode in der CSV kann deshalb auch aus einem Verbot stammen. Die CSV enthält ausdrücklich keine Modalität, keine weiteren Facetten und keine langen Auflagentexte. Für die fachliche Bedeutung bleibt die Detailansicht mit ihren Quellen zuständig.

Exportiert wird die vollständige aktuelle Treffermenge vor der Seiteneinteilung. Ein Matrixfokus oder ausgewähltes Paar schränkt diese Menge nicht zusätzlich ein. Die Datei verwendet UTF-8 mit BOM, Semikolon als Spaltentrenner, maskierte Anführungszeichen und eine physische Zeile pro Maßnahme. Eine leere Auswahl erhält die Kopfzeile. Textwerte, die eine Tabellenkalkulation als Formel auswerten könnte, werden als Text geschützt.

## Pflege und reproduzierbare Prüfung

Die einschlägigen Dateien und Werkzeuge sind:

| Pfad | Zweck |
| --- | --- |
| [`data/requirements.json`](../data/requirements.json) | Bestehende Fakten und Regeln als unveränderte fachliche Grundlage |
| [`data/classification_assertions.json`](../data/classification_assertions.json) | Der zusätzliche Zuordnungsindex |
| [`data/vocabularies.json`](../data/vocabularies.json) | Drei Klassifikationsvokabulare und Herkunft der CSP-Liste |
| [`schema/catalog.schema.json`](../schema/catalog.schema.json) | Struktur und zulässige Rollen im integrierten Katalog |
| [`tools/enrich_classifications_v8.py`](../tools/enrich_classifications_v8.py) | Reproduzierbare V8-Anreicherung und schreibfreie Prüfung |
| [`web/js/classification-model.js`](../web/js/classification-model.js) | Ableitung der Belegfacetten, Codesuche und gemeinsame Filterlogik |
| [`web/js/csv-export.js`](../web/js/csv-export.js) | Tabellarischer Export der übergebenen Maßnahmenauswahl |

Der Browser-Katalog und `web/data/canonical/` bleiben erzeugte Lesekopien. Daten werden unter `data/` gepflegt. Beim normalen Start werden der Katalog und die JSON-Lesekopien neu aufgebaut. Das V8-Anreicherungswerkzeug ist an den geprüften Ausgangsstand gebunden; `--check` verändert keine Dateien. Nach fachlichen Datenänderungen müssen die betroffenen Belegverweise und Ableitungsregeln bewusst nachgeführt werden.

Im Projektordner lassen sich die Prüfungen mit folgenden Befehlen ausführen:

```bash
# Anreicherungsregeln, Zuordnungen und unveränderten Ausgangsbestand prüfen
python3 tools/enrich_classifications_v8.py --check

# Den kanonischen Katalog einschließlich Original-PDF-Prüfsummen validieren
python3 tools/build_catalog.py --check --verify-pdfs

# Alle Python- und JavaScript-Regressionstests
python3 -m unittest discover -s tests -p "test_*.py"
node --test tests/*.test.mjs

# Reale lokale HTTP-Startprüfung und vollständige Detail-Darstellungsprüfung
python3 tools/verify_runtime_v8.py
node tools/verify_ui_v8.mjs
```

Die beiden zusätzlichen Prüfer liegen unter [`verify_runtime_v8.py`](../tools/verify_runtime_v8.py) und [`verify_ui_v8.mjs`](../tools/verify_ui_v8.mjs). Die UI-Tests prüfen die tatsächlichen Darstellungsfunktionen, Ereignishandler und Verweise mit DOM-Fixtures; sie ersetzen keine visuelle Browserabnahme. Der Runtime-Prüfer startet den lokalen Python-Server tatsächlich.

Die aktuellen Anreicherungszahlen und ausdrücklich ausgelassenen Zuordnungen stehen im [Anreicherungsbericht](audit_v8/classification_enrichment.json). Der Prüfbericht V8 (Git-Historie) dokumentiert die Ergebnisse und ihre Grenzen. Der letzte vollständige Quellenabgleich bleibt V5 (Git-Historie); die gezielte quellentreue Bereinigung ist in V6 (Git-Historie) dokumentiert. V8 ändert weder die Original-PDFs noch die bisherigen Auflagentexte, fachlichen Werte, Regeln oder historischen Datensätze und beansprucht keine neue vollständige PDF-Prüfung.

