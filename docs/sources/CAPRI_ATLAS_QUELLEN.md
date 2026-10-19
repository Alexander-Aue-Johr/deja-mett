# CAPRI-Atlas: Quellen, Beziehungen und bewusste Abgrenzungen

Prüfstand: **19. Oktober 2026**. Diese Dokumentation betrifft die Taxonomiedarstellung. Sie verändert weder Maßnahmenzuordnungen noch Auflagen, Maßnahmenversionen oder Original-PDFs.

## 1. Ergebnis der Quellenprüfung

CAPRI lässt sich anhand der geprüften Dokumentation nicht als ein einziger Baum fachlicher Unterklassen wiedergeben. Die Quellen unterscheiden Produktionsaktivitäten, Erzeugnisse, Inputs, statistische Reihen, Landnutzungsklassen, Flächenaggregate und zweckgebundene Mengen. Derselbe Code kann in mehreren dieser Rollen auftreten. Die frühere Organisation nach Tabellen bleibt für die 2D-Ansicht erhalten; die räumliche Ansicht bekommt dafür einen **separaten, typisierten und belegten Beziehungsgraphen**.

Der Graph dieser Fassung enthält:

| Bestandteil | Anzahl | Bedeutung |
| --- | ---: | --- |
| Bestehende CAPRI-Knoten | 472 | 435 bisherige Klassen sowie vorhandene Wurzel-/Gruppenknoten; keine neuen Definitions-IDs |
| `member_of` | 243 | Ausdrücklich benannte Gruppen in Tabellen 4/5 und auflösbare Mitglieder der zweckgebundenen Mengen in Tabelle 6 |
| `component_of` | 18 | Belegte Flächenzusammensetzungen, insbesondere Abbildung 48 und LandUseARTO |
| `mapped_to` | 6 | Belegte Zuordnung einer Angebotsaktivität zu einer Landnutzung |
| `produces` | 12 | Konkrete dokumentierte Aktivitäts-/Outputbeziehungen |
| `uses` | 9 | Konkrete dokumentierte Aktivitäts-/Inputbeziehungen |
| `same_code` | 216 | Rein textuelle Kürzelgleichheit getrennter qualifizierter Definitionen; ausdrücklich keine Gleichwertigkeit |
| Mehrstellige Mappingzeilen | 49 | Vollständige Originalzeilen der Tabelle 3 mit allen vier REGIO-Spalten einschließlich Leerstellen |
| Nicht eindeutig auflösbare Tabellen-6-Mitgliedschaften | 4 | Originaltoken bleiben erhalten; es entstehen keine geratenen Endpunkte |

Es werden **keine `subclass_of`- oder `equivalent_to`-Beziehungen erfunden**. Die Typen sind im Schema vorgesehen, bleiben in dieser geprüften Fassung aber unbenutzt. Eine Flächenzusammensetzung ist keine Unterklassenbeziehung zwischen einer Aktivität und einer Fläche. Eine Gruppe zur Schätzung von Inputkoeffizienten liefert keine vollständige fachliche Klassendefinition.

## 2. Geprüfte offizielle Quellen

| Quelle | Dokumentationsstand | Verwendete Stellen |
| --- | --- | --- |
| [CAPRI Online Manual: Annex – Code lists](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists) | Seitenangabe: 07.11.2022 | Tabellen 1–9; Originalabbildung 48 |
| [CAPRI: List of activities](https://www.capri-model.org/doku.php?id=capri:concept:activities) | Seitenangabe: 02.06.2023 | Gruppen und Aktivitätsnamen; Abweichung bei HEIF/HEIR |
| [CAPRI Online Manual: The CAPRI Data Base](https://www.capri-model.org/dokuwiki_help/doku.php?id=the_capri_data_base) | Seitenangabe: 31.03.2026 | Production Activities as the core; COCO1/coco1_crops.gms, coco1_gras.gms und coco1_landuse.gms; Herd-flow-Modell, Tabelle 7 und Originalabbildung 5 |
| [Originalabbildung 48](https://www.capri-model.org/dokuwiki_help/lib/exe/fetch.php?media=figure_48.png) | Bestandteil des Annex | Räumliche Verschachtelung der Aktivitäten, Gruppen und Landnutzungsaggregate |
| [Originalabbildung 5: The cattle chain](https://www.capri-model.org/dokuwiki_help/lib/exe/fetch.php?media=figure_5.png) | Bestandteil des Datenbankkapitels | Unterscheidung von Aktivitäten und Erzeugnissen; gerichteter Ablauf über mehrere Jahre |

Die Quellen wurden über die offizielle Website abgerufen, Tabellen und Begleittext geprüft und die **Originalbilder** geöffnet. Die Bildprüfung beschränkte sich nicht auf Bildunterschriften oder automatisch extrahierten Text.

Zusätzlich visuell geprüft wurden die Originalabbildungen 3, 4, 6 und 7 des Datenbankkapitels. Sie zeigen Datenkonsolidierung, COCO2, NPK-Bilanzen beziehungsweise Ammoniakflüsse. Daraus wurden keine zusätzlichen Klassenhierarchien konstruiert: Ein Verfahrensablauf oder Stofffluss begründet keine Unterklassenkante zwischen ähnlich bezeichneten Codes.

Der aktuelle CAPRI-Download beziehungsweise dessen vollständiger GAMS-Quellcode ist nicht als implizite Grundlage des Graphen ausgegeben. Die nachprüfbare Grundlage sind die ausdrücklich benannten öffentlichen Dokumentationsstände. Die Angabe „already defined“ allein führt nicht zur Zusammenlegung von Namensräumen.

### Offline-Nachweise und Lizenz

Die Original-Snapshots und ihre SHA-256-Prüfsummen stehen unter `tools/taxonomy_sources/capri_evidence/`; `manifest.json` dokumentiert URLs, Abrufdatum, Seitenstand und Lizenz. Die offiziellen Manual-Seiten weisen **CC0 1.0** aus. Ihre unveränderten Originalabbildungen 48 und 5 werden lokal ausgeliefert.

Der Builder erzeugt `web/assets/taxonomy-sources/capri-evidence.html`. Die Seite enthält die Quellentabellen, die ausdrücklich angegebenen Mengen, ausgewählte **Originalabsätze auf Englisch**, die Original-Tabelle 7 zur Rinderkette, die beiden Originalbilder sowie getrennt gekennzeichnete deutsche Erläuterungen. Sie benötigt keine Netzverbindung. Für die allgemeine Seite „List of activities“ wurde keine ausdrückliche Lizenzangabe gefunden; ihre vollständige Seite wird nicht als HTML-Leseseite veröffentlicht. Die dort festgestellte Abweichung wird beschrieben und mit der Original-URL belegt.

## 3. OLIV: Warum die fachliche Perspektive entscheidend ist

Die folgenden Aussagen sind getrennt belegt:

1. **Angebotsaktivität:** `capri:supply_activity:OLIV` steht in Tabelle 4 unter der ausdrücklich benannten Gruppe **Oilseeds**. Dieselbe Zuordnung steht auf der offiziellen Seite „List of activities“.
2. **Schätzgruppe:** Dieselbe qualifizierte Angebotsaktivität ist Mitglied von `capri:activity_group:OILS`, weil Tabelle 6 OLIV in dieser Menge nennt. Diese Gruppe dient der Ersetzung fehlender oder negativer Inputkoeffizienten. Sie ist nicht identisch mit der gleich benannten Gruppe aus Tabelle 4.
3. **Landnutzungsbezug:** Der Absatz zu `coco1_landuse.gms` nennt ausdrücklich **OLIVGR**, das die Aktivitäten **TABO** und **OLIV** abdeckt. Deshalb gibt es gerichtete `mapped_to`-Beziehungen von diesen beiden Angebotsaktivitäten zu `capri:landuse:OLIVGR`.
4. **Flächenaggregate:** Die Originalabbildung 48 ordnet **OLIVGR** in **FRUN**, dieses in **CROP** und dieses in **UAAR** ein. Diese Verschachtelungen sind `component_of`-Beziehungen im Kontext der Flächenaggregation.
5. **Historische statistische Zuordnung:** Tabelle 3 enthält die SPEL-Aktivität OLIV mit der vollständigen REGIO-Zeile `leer | OLIV | PERM | leer`. Das sind `capri:spel_activity:OLIV`, `capri:regio_row:OLIV` und `capri:regio_row:PERM`. Die Zeile bleibt ein gemeinsamer Mappingkontext. Sie wird nicht als Baum OLIV → OLIV → PERM ausgegeben.

Die Zuordnung der Aktivität zu **Oilseeds** und ihre Flächeneinordnung über **Olive groves** erklären unterschiedliche Dimensionen desselben Produktionszusammenhangs. Das erlaubt keinen automatischen Austausch der qualifizierten Definitionen. Insbesondere bleiben das Erzeugnis `capri:database_item:OLIV`, die REGIO-Reihe OLIV und die Angebotsaktivität OLIV getrennt.

Die Erzeugnisliste enthält ebenfalls OLIV. Ihre bloße Kürzelgleichheit wird dargestellt; daraus allein wird keine zusätzliche Aktivitäts-/Outputkante erzeugt. Ebenso werden **FRUN** und **PERM** nicht stillschweigend gleichgesetzt.

## 4. GRAS: Fünf bestehende qualifizierte Definitionen

| Bestehende ID | Dokumentierte Verwendung | Im Graphen dargestellte Aussage |
| --- | --- | --- |
| `capri:regio_row:GRAS` | Permanent grassland, Tabelle 1 | Statistische Reihe; Ziel der konkreten SPEL-Zuordnung |
| `capri:spel_activity:GRAS` | Green fodder, Tabelle 3 | Quellaktivität der Originalzeile GRAS → REGIO-GRAS |
| `capri:supply_activity:GRAS` | Graze and grazing, Tabelle 4 | Mitglied der Futtererzeugungsgruppe; zusätzlich Mitglied von SETT in Tabelle 6 |
| `capri:database_item:GRAS` | Gras, Output in Tabelle 5 | Erzeugnisdefinition im Futterkontext |
| `capri:landuse_aggregate:GRAS` | Grassland, Tabelle 8 | Flächenbestandteil von UAAR in Abbildung 48 |

Das neuere Datenbankkapitel erläutert ausdrücklich **GRAS = PMEA + PPAS**, also Wiesen und Weiden im beschriebenen COCO-Kontext. Auch Abbildung 48 zeigt diese Komponenten. **PMEA/PPAS werden deshalb nicht durch den bereits vorhandenen Angebotscode GRAS ersetzt.** Die ursprüngliche Definitionssammlung enthält diese Teilcodes noch nicht als eigenständige qualifizierte Klassen; die entsprechende Quelleninformation bleibt als Erklärung am GRAS-Kontext erhalten.

Der Graph verbindet die fünf vorhandenen GRAS-Definitionen durch deutlich bezeichnete `same_code`-Hinweise, nicht durch Äquivalenz. Die konkrete Verbindung zwischen SPEL-GRAS und REGIO-GRAS ist dagegen als belegte Mappingzeile vorhanden. Die mehrfachen Vorkommen derselben Angebotsdefinition entstehen aus ihren zwei nachgewiesenen Gruppenmitgliedschaften. Eine Maßnahme mit Zuordnung zu einer dieser IDs erhält dadurch keine Zuordnung zu den übrigen IDs.

## 5. Mehrfachmitgliedschaften und Quellenauffälligkeiten

### SOWS in PIG und DENNY

Tabelle 6 nennt **SOWS** ausdrücklich sowohl in **PIG** als auch in **DENNY**. Beide Beziehungen verweisen auf `capri:supply_activity:SOWS`. Zusammen mit der Gruppe aus Tabelle 4 existieren damit drei belegte Gruppenzusammenhänge, ohne eine willkürliche Auswahl genau eines Elternknotens. Ein Renderer kann daraus mehrere Vorkommen derselben Definition erzeugen.

### Ungewöhnliche Schätzgruppen bleiben sichtbar

- **PARI** steht in Tabelle 6 tatsächlich in **OILS**. Die Mitgliedschaft erhält `evidence_status: source_anomaly` und eine Erklärung. Sie wird weder entfernt noch als Behauptung verwendet, Reis sei fachlich eine Ölsaat.
- **GRAS** steht in **SETT**. Das ist ein dokumentierter Inputkoeffizienten-Kontext, keine Gleichsetzung von Grünland und Stilllegung.
- Für **MILK, MEAT, HORSE, CHICK2 und CHICK3** nennt die Quelle Gruppennamen, aber an der betreffenden Stelle keine Mitglieder. Daraus werden keine Mitglieder ergänzt.
- **YBUL und YCOW** in YOUNG, **PORK** in DENNY sowie **OWIN** in OTHER sind in der vorhandenen Angebotsaktivitätsliste nicht eindeutig auflösbar. Sie verbleiben mit Originaltoken und Quellenstelle in `graph.unresolved`. Insbesondere werden dafür keine gleichnamigen Erzeugnisse oder historischen SPEL-Codes als stillschweigende Ersatzdefinitionen eingesetzt.

### HEIF und HEIR widersprechen sich zwischen Quellen

Der Annex, Tabelle 4, verbindet **HEIR mit Heifers fattening** und **HEIF mit Heifers raising**. Die Seite „List of activities“ und das Datenbankkapitel verwenden die umgekehrte Rollenzuordnung: **HEIF für Mast, HEIR für Aufzucht**.

Die bisherigen qualifizierten Definitionen und ihre DE/EN-Labels bleiben unverändert an den bisherigen Annex-Kontext gebunden. Beide Knoten erhalten eine sichtbare Quellenanmerkung; der Graph dokumentiert die Abweichung mit allen drei Quellen. Für HEIF/HEIR werden keine zusätzlichen körperlichen Input-/Outputbeziehungen importiert, die durch diese widersprüchliche Rollenbelegung eine fachlich falsche Identität behaupten würden.

### Weitere bewusst erhaltene Unterschiede

Tabelle 3 druckt in der Zeile MUTM **HEP**. Dieser Code wird nicht zu SHEP korrigiert. Auch der REGIO-Code **FALL** dieser Tabelle ist in Tabelle 1 nicht definiert. Beide bleiben an ihrer ursprünglichen Spaltenposition als ungeklärte Mappingteilnehmer erhalten.

Abbildung 48 verwendet **FRUI**, während Tabelle 7 **FRCT** enthält. Diese Kürzel werden nicht aus ähnlichen Beschreibungen gleichgesetzt. Die in Abbildung 48 sichtbaren Gruppen CERE/OILS werden außerdem nicht durch die gleichnamigen Input-Schätzgruppen aus Tabelle 6 ersetzt. Die dargestellten Flächenbeziehungen verweisen nur auf eindeutig identifizierbare Endpunkte des vorhandenen Definitionsbestands.

## 6. Aktivitäten, Erzeugnisse und Inputs

Das Datenbankkapitel beschreibt im Abschnitt „Production Activities as the core“ konkrete Beispiele: Weizenanbau erzeugt Weizen und Stroh und nutzt NPK-Dünger sowie Pflanzenschutz; Schweinemast erzeugt Schweinefleisch und die NPK-Bestandteile von Wirtschaftsdünger. Die entsprechenden Codes werden anhand der Aktivitäts- und Erzeugnis-/Inputlisten qualifiziert.

Für die Rinderkette wurden Abbildung 5, Begleittext und die codierte Original-Tabelle 7 gemeinsam geprüft. Dadurch sind unter anderem die Beziehungen von DCOW/SCOW zu YCAM/YCAF und ICOW, von CAMR zu YBUL/ICAM, von CAFR zu YHEI/ICAF sowie von BULF zu IBUL belegt. Der Modellkontext und gegebenenfalls die zeitliche Abfolge bleiben Quelleninformation. Die Darstellung darf daraus keine neue Unterklassenhierarchie der Tierarten machen.

Es gibt keine vollständige Vernetzung aller Tieraktivitäten mit allen Futtermitteln. Der allgemeine Hinweis auf Futterallokation belegt keine konkrete Nutzung jedes Futtermittels durch jede Aktivität.

## 7. Datenmodell und Build

Der veröffentlichte Graph steht unter `taxonomies.schemes.capri.graph`:

```text
version
definition_identity = qualified_registry_node_id
sources { source_id: { title, url, locator, source_last_modified,
                      retrieved, snapshot, sha256, local_url, ... } }
relations [ { id, type, from, to, direction, context, source_refs,
              source_locator, evidence_status, note? } ]
mappings [ { id, type, participants, row, context, source_refs,
             source_locator, unresolved_participants, ... } ]
notes [ { id, definition_ids, text, source_refs } ]
unresolved [ { id, group_id, source_code, context, reason, source_refs, ... } ]
```

`from` verweist bei Mitgliedschaft beziehungsweise Zusammensetzung vom Mitglied oder Bestandteil zur Gruppe oder zum Aggregat. `same_code` hat ausdrücklich `direction: none`. Die gerichtete Navigation eines Mappings ist eine Zuordnung von Rollen; sie behauptet keine Umkehrbarkeit und keine Reihenfolge zwischen den REGIO-Zielspalten.

Eine Tabelle-3-Zeile behält die Felder `spel_code`, `regio_columns` mit genau vier Einträgen und `description`. Die Teilnehmer führen ihre ursprüngliche Spaltennummer. So bleiben beispielsweise alle vier Ziele der Zeile HEIF zusammen; leere Zellen und ungeklärte Codes verschwinden nicht.

Das Modul `tools/taxonomy_sources/capri_graph.py` erzeugt den Graphen aus den bestehenden Definitionen und den eingefrorenen Quellen. Die Originalzeilen der Mappingtabelle werden beim Build aus dem archivierten offiziellen HTML extrahiert. Es gibt keine zweite manuell gepflegte Liste derselben Mappingdefinitionen und keinen Netzwerkaufruf beim Build.

`tools/build_taxonomies.py` integriert Graphvalidierung und Veröffentlichung der Offline-Quellen. Der Graph enthält weder räumliche Koordinaten noch Vorkommen, Fokuszustände, Kameras oder Maßnahmenzuordnungen. Diese gehören zu den getrennten Ansichtsmodellen. Die bisherigen `parent_id`-Werte bleiben für kompatible 2D-Navigation erhalten.

## 8. Dauerhafte Prüfungen

`python -m unittest tests.test_capri_graph -v` prüft dreizehn Aspekte:

- gültige qualifizierte Endpunkte, Kontexte, Quellenstellen und SHA-256-Nachweise;
- unveränderte bestehende IDs, Namensräume, Labels und Elternorganisation;
- die beiden OLIV-Gruppen und die explizite OLIVGR-Zuordnung samt Flächenpfad;
- gleichzeitige Mehrfachmitgliedschaften von SOWS und GRAS;
- sichtbare Quellenabweichungen und fehlende Auflösung historischer Token;
- unveränderte Originalspalten der mehrstelligen Mappings;
- getrennte GRAS-Identitäten ohne unterstellte Gleichwertigkeit;
- Trennung des fachlichen Graphen von Darstellungsdaten;
- deterministischen Graph- und Offline-Quellenbuild;
- Ablehnung beschädigter Endpunkte, Quellen, Mappingpositionen, semantischer Richtungen bei Homonymen und struktureller Zyklen;
- getrennte Namensräume für Taxonomiedokumente und Maßnahmen-PDF-Belege, auch bei identischem Quellenkürzel;
- unveränderte Prüfung verschachtelter Maßnahmenbelege und ausdrücklich angegebener PDF-Annotationen;
- eigene Quellen- und Endpunktprüfung auch für Graphanmerkungen und ungeklärte Mitgliedschaften.

`tools/validate_source_references.py` behandelt ausschließlich `source_refs` direkt in den vier vorgesehenen CAPRI-Graphkollektionen als Taxonomiedokumentbelege. Die Ausnahme ist an den vollständigen Wurzelpfad `taxonomies/schemes/capri/graph` gebunden. Ein beliebiges Maßnahmenfeld namens `graph` erhält dadurch keine Ausnahme. Auch die Annotationserreichbarkeit bleibt getrennt: Eine Taxonomiequelle kann keine verwaiste Maßnahmenannotation versehentlich als benutzt markieren.

Zusätzlich wurden die vorhandenen Tests für Offline-Idempotenz, vollständige DE/EN-Labels, originale Quellentexte/Namensräume und fehlende Übersetzungseinträge ausgeführt. Die SHA-256-Werte von `data/vocabularies.json` und `data/classification_filter_policy.json` waren vor und nach dem Taxonomiebau identisch.

Die vollständige Katalogprüfung mit Original-PDFs ist vom Dateiinhalt des Arbeitsarchivs abhängig. Fehlende Original-PDFs dürfen für diese Prüfung weder durch Attrappen ersetzt noch aus der Produktionsvalidierung entfernt werden.
