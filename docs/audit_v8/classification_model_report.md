# V8: Quellengebundene Klassifikationen und Facetten

Stand: 08.10.2026. Dieser Bericht beschreibt die additive Datenanreicherung von V7. Die Original-PDFs und die vorhandenen Auflagentexte, Fakten, Regeln und Quellverweise wurden dabei nicht verändert.

## Ergebnis

Die drei Systeme bleiben eigenständig:

| Oberfläche | Internes `scheme` | Beispiel-ID | Umfang der Codeliste |
| --- | --- | --- | ---: |
| CAPRI – Modellkategorien | `capri` | `capri:landuse_aggregate:GRAS` | 14 bestehende Begriffe |
| JRC – Landwirtschaftliche Praktiken | `jrc` | `jrc:G24` | 55 bestehende Begriffe, ergänzt um G24 und G2X |
| JRC-CSP – Flächen- und Tierkategorien | `jrc_csp` | `jrc-csp:GRAS` | 14 importierte Begriffe |

Die neue Datei `data/classification_assertions.json` enthält **3.473 Klassifikationsbezüge**: 1.360 für CAPRI, 914 für JRC und 1.199 für JRC-CSP. Darunter sind 3.464 faktgebundene Verweise auf **1.320 verschiedene bestehende Fakten**. Die Verweise bilden 6.191 Verknüpfungen zu 341 Maßnahmen. Mehrere Verweise können denselben Fakt unter verschiedenen Klassifikationssystemen erschließen; sie sind keine zusätzlichen Auflagen.

Die angehängte Codeliste liegt unverändert unter [`docs/sources/jrc_csp.json`](../sources/jrc_csp.json). Ihre SHA-256-Prüfsumme ist `46833123716992863f5a11f2f256a40f396c1d2b63c4ce2c45c6e1c92758fb63`. Die vollständigen Quellenmetadaten sind auch unter `vocabularies.jrc_csp_metadata` hinterlegt. Deutsche und englische Bezeichnungen sowie die ursprünglichen Suchaliasnamen bleiben erhalten.

## Hauptklassifikation und Auflagenbezug

Die vorhandenen `measure.classifications` benennen hauptsächlich belegte Förderpraktiken oder landwirtschaftliche Anwendungsbereiche. Ihre bisherigen CAPRI- und JRC-Einträge bleiben unverändert. Jede Maßnahme erhält zusätzlich einen JRC-CSP-Eintrag mit Quellen und Begründung; bei fehlender Grundlage bleibt `class_ids` leer und der Status lautet `unresolved`.

Der neue Verweistyp `practice_reference` erschließt dagegen den Gegenstand einer konkreten Auflage. Ein Verbot der Grünlandnachsaat verweist damit auf `jrc:G24`, ohne die Maßnahme als verpflichtende Nachsaat zu klassifizieren. Der Hauptfakt liefert weiterhin `modality: prohibition` und `operator: prohibited`.

Die Unterscheidung ist auch für Einschränkungs-Codes wie Herbizidverzicht wichtig. Eine Erlaubnis zum Herbizideinsatz wird nicht allein wegen des Wortes „Herbizid“ einer Unterklasse „Verzicht auf Herbizide“ zugeordnet. Die neuen Verweise bleiben fachlich begründete Vorschläge und behaupten nicht, der jeweilige Klassifikationscode sei im Förder-PDF abgedruckt.

### Beispiel: ganzjähriges Nachsaatverbot

Der vorhandene Fakt `fact-53d6d8a6b8ff9317` in `req-6528d7b9e3b3d06a` benennt „Nachsäen“ als Verbot und enthält den Zeitbezug „ganzjährig“. Die zusätzliche Assertion ist, gekürzt:

```json
{
  "scheme": "jrc",
  "class_id": "jrc:G24",
  "relation": "practice_reference",
  "requirement_id": "req-6528d7b9e3b3d06a",
  "fact_id": "fact-53d6d8a6b8ff9317",
  "measure_ids": [
    "nw-2023-vns-5132",
    "nw-2023-vns-5134",
    "nw-2023-vns-5136",
    "nw-2023-vns-5142",
    "nw-2023-vns-5144",
    "nw-2023-vns-5146"
  ],
  "facet_fact_ids": [],
  "facet_terms": {
    "action": [{ "id": "action:resow", "label": "Nachsäen" }]
  },
  "rule_context": [],
  "status": "proposed"
}
```

Die vollständige Assertion enthält zusätzlich ID, Quellen und Begründung. Modalität, Zeitraum und Originalbeleg werden nicht nochmals als unabhängig veränderbare Werte kopiert.

## Facetten mit festgelegten Rollen

`facet_terms` unterstützt kurze Begriffe für **Tätigkeit**, **Verfahren**, **Tierart**, **Gegenstand** und **Ausnahme**. Jede Rolle besitzt einen eigenen Namensraum, etwa `action:resow`, `method:mechanical`, `species:goat` oder `object:orchard_tree`. Ein Gegenstandsbegriff im Tätigkeitsfeld wird bei der Validierung abgewiesen.

Die tatsächlichen Zahlen, Operatoren, Einheiten, Termine und Häufigkeiten stammen aus den referenzierten Fakten. Ein Abstand von 20 m wird damit nicht versehentlich zu einem Prozentgrenzwert; ein Zeitraum kann nicht durch eine frei erfundene Kopie vom Originalfakt abweichen. Der vorhandene Fact-/Subject-Aufbau bleibt maßgeblich.

Im aktuellen Index kommen 25 Tätigkeitsbegriffe, 10 Verfahren, 11 Tierbegriffe, 10 Gegenstände und zwei Ausnahmetypen vor. Der zweite Ausnahmetyp neben der konkreten Kalkung kennzeichnet eine ausdrücklich verknüpfte `unless`-Regel. Deren tatsächliche Bedingungen bleiben im bestehenden Regelbaum erhalten.

### Verknüpfte Fakten

`facet_fact_ids` verknüpft nur ausdrücklich zusammengehörige Aussagen:

- bestehende Verweise aus `temporal.related_action_ids`;
- bestehende Beziehungen aus `affects_fact_ids`;
- Zeit-, Dauer- oder Häufigkeitsbedingungen, die im Regelbaum ausdrücklich die betreffende Folgetätigkeit einschränken.

Ein anderer Fakt im selben Absatz reicht für eine Verknüpfung nicht aus. Die Mengen- oder Zeitangabe behält ihre ursprüngliche Modalität. Ein verbindlicher frühester Pflegetermin bezeichnet eine Zeitvorgabe; daraus folgt keine Verpflichtung, die Pflege tatsächlich durchzuführen.

### Bedingungen, Negationen und Alternativen

`rule_context` hält für jedes Vorkommen des Hauptfakts fest, in welchem Zweig einer bestehenden Regel es steht, ob es negiert ist und ob es Teil einer Alternative ist. Die Validierung vergleicht diese Angaben vollständig mit dem ursprünglichen Regelbaum. Eine Prämisse kann nicht durch Weglassen ihres Kontextes in eine unbedingte Tätigkeitspflicht verwandelt werden.

Der Index wertet diese Regeln nicht zu einer Förderfähigkeitsentscheidung aus. Er ermöglicht das Auffinden der betreffenden Aussagen einschließlich ihrer Bedeutung und Quellen.

## Fachliche Entscheidungen bei JRC-CSP

Die Aliaslisten der importierten Datei wurden als Quellenmetadaten übernommen. Sie werden **nicht** als automatische Zuordnungsregeln verwendet. Beispielsweise steht `GVE` in der Datei bei mehreren Tierkategorien. Eine Vieheinheit belegt jedoch keine bestimmte Tierart. Ebenso wird aus einer Erwähnung von Wald oder Agroforst keine automatische Zuordnung zu `OPRM` abgeleitet.

Verwendet werden positiv belegte vorhandene CAPRI-Anwendungsbereiche, ausdrücklich benannte Fördervarianten sowie konkrete maßnahmenbezogene Haltungs-, Besatz- und Nutzungsvorgaben. Unter anderem können Ackerland, Grünland und Rebflächen gezielt übertragen werden. Streuobst wird nur bei einem ausdrücklichen Obstbeleg zu `ORCH`. Generische Dauerkulturen werden nicht pauschal zu „anderen Dauerkulturen“ erklärt.

**351 der 458 Datensätze** erhalten mindestens eine JRC-CSP-Kategorie, **107 bleiben ohne konkrete Zuordnung**. Mehrfachzuordnungen ergeben folgende Häufigkeiten:

| Code | Maßnahmen | Belegte Kategorie |
| --- | ---: | --- |
| ARAB | 121 | Ackerland |
| GRAS | 205 | Grünland |
| ORCH | 19 | Obstbestände |
| VINE | 8 | Weinbau |
| OPRM | 2 | Konkret belegte andere Dauerkultur, hier Hopfen |
| HORT | 4 | Gartenbau |
| OCAT | 2 | Konkret belegte andere Rinder, hier Wasserbüffel |
| OANI | 20 | Konkret belegte andere Tiere, insbesondere Equiden und Fische |
| SHGT | 13 | Schafe und Ziegen |
| OLIV, DCOW, PIGS, HENS, OPOU | 0 | Codelisteneinträge vorhanden, bisher keine hinreichend konkrete Zuordnung |

Ein allgemeiner Rinderbeleg wird nicht ohne weitere Angaben in Milchkühe und andere Rinder zerlegt. „Heumilch“ oder ein Milcherzeugerstatus allein belegen ebenfalls keine konkrete Tierart. Eine Teichfläche ohne positiven Tiernutzungsbeleg genügt nicht für `OANI`.

Die Artfacetten werden zudem auf die ausgewählte Tierkategorie begrenzt. Ein gemeinsamer Beleg für Schafe, Rinder, Pferde und Wasserbüffel bietet unter `OCAT` nicht versehentlich Schafe oder Pferde als Tierart an.

## Gezielte Prüfung der gewünschten Beispiele

- **G24:** Drei vorhandene Nachsaatverbots-Fakten erschließen 19 nordrhein-westfälische Maßnahmen. Das bayerische Maßnahmekürzel G24 ist davon unabhängig. Eine Nachsaat-Ausnahme bei Blühflächen oder eine Nachsaat-Sperrzeit bei Buntbrachen wird nicht als Grünlandnachsaat übernommen. Allgemeine Sanktionstexte verteilen keine neuen Verbote auf sämtliche verknüpften Maßnahmen.
- **G2X:** 22 Fakten erschließen Grünlandbewirtschaftungsbezüge bei 48 Maßnahmen, darunter Weidepflege, Pflegeumbruch und Umwandlungsfragen. Die vorhandenen Walzen-Aktionsfakten betreffen erlaubte Bearbeitung auf Acker-Zwischenfrucht- oder Leguminosenflächen. Sie erhalten keinen Grünland-Walzen-Bezug. Die mechanische Weidepflege in NW 5170 ist mit dem bestehenden frühesten Termin verknüpft.
- **OPOU:** Der Bestand enthält bisher keine belegte Geflügelhaltung. Geflügelmist und Geflügelkot sind Stoffangaben in Düngevorschriften und erzeugen keine Geflügelartfacetten.
- **Handlung und Zeitbezug:** „Beim ersten Schnitt mulchen“ bleibt die Tätigkeit Mulchen; „Problempflanzen vor dem Schnittzeitpunkt bekämpfen“ bleibt Problempflanzenbekämpfung. Ein Pflegeschnitt am Streuobstbaum wird als Baumschnitt erschlossen. Der Wortbestandteil „Schnitt“ reicht nicht für die Tätigkeit Mähen.
- **Verfahren:** „Anlage 1“, „Anlage 2“ und „Artenliste der Anlage 2“ bleiben im alten Fakt erhalten, werden aber nicht als fachliche Verfahren übernommen. „Nicht mechanisch“ wird nicht durch eine Teilwortsuche zur Methode „Mechanisch“.

## Umgang mit unsicheren älteren Aktionsfakten

Bei der Prüfung traten ältere, ungeprüfte Pattern-Aktionsfakten auf, deren Tätigkeitsbezug nicht ausreichend gesichert ist. Ein Beispiel bezeichnet eine erlaubte Schließung von Injektionsschlitzen als allgemeine Erlaubnis zur Wirtschaftsdüngerausbringung. Ein weiteres macht aus der Pflicht, Flächen mit bestehenden Ausbringungsverboten zu kennzeichnen, ein neues allgemeines Ausbringungsverbot.

Für **243 solche noch nicht einzeln geprüften Aktionsfakten** wird deshalb keine neue facettierte Klassifikationsbehauptung erzeugt. Zwei konkret am Originalbeleg geprüfte Walzen-Erlaubnisse werden beibehalten. Alle ursprünglichen Fakten bleiben in den Auflagen und bisherigen Filtern erhalten. Die Zurückstellungen mit Fakten-ID, Auflagen-ID, Grund und Quelle stehen in [`classification_enrichment.json`](classification_enrichment.json).

Zahlen- und Zeitfakten werden mit ihren bestehenden Rollen referenziert. Diese Erweiterung ist keine vollständige neue fachliche Prüfung aller 3.570 Bestandsfakten. Alle neuen Klassifikationsbezüge tragen daher den Status `proposed`.

## Validierung und Reproduzierbarkeit

Der eigenständige Python-Validator benötigt nur die Standardbibliothek. Er prüft Quellen, Klassifikationsnamen, zulässige Rollen, eindeutige IDs, Verknüpfungen, den direkten beziehungsweise unmittelbaren Eltern-Kontext der Auflage und die maßnahmenspezifische Geltung aller verwendeten Fakten. Archivierte Quellen oder Auflagen können keine aktiven Assertions tragen. Er prüft außerdem, dass ein Kategorieverweis durch die entsprechende CAPRI-/JRC-CSP-Maßnahmenzuordnung gedeckt ist.

Das JSON Schema wurde um den dritten Klassifikationsnamen und strikte Assertion-/Facettenobjekte ergänzt. Ein zusätzlicher Test mit einer externen JSON-Schema-Bibliothek wird nur ausgeführt, wenn die optionale Entwicklungsabhängigkeit vorhanden ist. Hier war sie nicht installiert; die übrigen **20 neuen Datentests bestanden**. Der produktive Standardbibliotheks-Validator prüfte den vollständigen Datenbestand ohne Fehler.

Die Migration ist reproduzierbar und beschränkt sich absichtlich auf den geprüften V7-Ausgangsstand. Für neue fachliche Daten wird der Katalog normal gepflegt und validiert; dieses historische Release-Skript darf nicht ungeprüft auf einen veränderten Quellenbestand angewandt werden.

```sh
python3 tools/enrich_classifications_v8.py --check
python3 -m unittest tests.test_classification_assertions_v8 -v
python3 tools/build_catalog.py --check --verify-pdfs
```

Das Ausgangsmanifest [`classification_baseline_v7.json`](classification_baseline_v7.json) belegt die unveränderten Anforderungen, Annotationen, Geltungszuordnungen, Relationen und Dokumentmetadaten sowie sämtliche früheren Klassifikationsobjekte. Es gibt keine neuen Schwellenwerte, überschriebene Quellen, zusätzlichen JRC-Untercodes oder neu erfassten PDF-Text.

## Quellen der Codelisten

Die JRC-CSP-Datei nennt die [CSP-Farm-practices-Daten, Version 3 vom 23.09.2025, Tabellenblatt „GAMS format“](https://datam.jrc.ec.europa.eu/datam/mashup/CSP_DATA/index.html) sowie [JRC133862: A classification scheme based on farming practices](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf). Die zusätzlichen offiziellen JRC-Codes G2X und G24 wurden anhand dieses Berichts ergänzt; ihre Fundstellen sind in `vocabularies.jrc` als physische PDF-Seiten 46 beziehungsweise 48 hinterlegt. Die 55 vorherigen JRC-Einträge und die bestehende CAPRI-Liste bleiben unverändert.
