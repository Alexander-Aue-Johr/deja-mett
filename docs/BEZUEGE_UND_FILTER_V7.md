# Kontrollierte Bezüge und wissenschaftliche Abfragen

## Zweck und aktueller Vertrag

Der gemeinsame Begriffskatalog bereitet die vorhandenen Fakten für reproduzierbare Abfragen und einen späteren relationalen Export vor. Dieser Stand erzeugt noch keine relationale Datenbank. Der bestehende Dateiname dieses Dokuments bleibt als Linkziel erhalten; beschrieben wird der aktuelle **Bezugsvertrag Version 2**.

Eine ursprüngliche `subject.id` identifiziert den erfassten Bezug. Sie ist nicht automatisch die Kennung eines über alle Quellen hinweg identischen Begriffs. `subject.label`, Fakt-ID, Anwendbarkeit, Modalität, Regeln und Belege bleiben erhalten. `subject.normalized` ordnet die belegten Bedeutungsbestandteile zusätzlich stabilen, rollenspezifischen Begriffen zu.

Die vier Klassifikationstaxonomien behalten ihren eigenen Vertrag. Ein Suchbegriff wie `action:fertilise` ist keine CAPRI-, JRC-, CSP- oder Eurostat-Klasse. Ein taxonomischer Oberbegriff ist auch kein Maßnahmen-Parent.

## Ein Katalog mit getrennten Rollen

Die Definitionen liegen in [subject_vocabulary.py](../tools/subject_vocabulary.py). Dessen Ausgabe unter `data/vocabularies.json#/subject_model` wird beim Build auf Gleichheit geprüft. Alle Begriffe haben `id`, `role`, deutschen `label`, `definition`, `scope_note`, `aliases`, `hidden_aliases` und `parents`.

| Rolle | Bedeutung | Beispiel |
|---|---|---|
| `topic` | Breites Thema der Aussage | `fertilisation` – Düngung |
| `action` | Konkret benannte Tätigkeit | `fertilise` – Düngen |
| `object` | Gegenstand, auf den sich die Aussage bezieht | `grass_strip` – Grünstreifen |
| `property` | Beurteilte oder gemessene Eigenschaft | `share` – Anteil |
| `reference` | Bezugspunkt einer Messung | `bank_top` – Böschungsoberkante |
| `material` | Eingesetzter oder geregelter Stoff | `mineral_fertiliser` – Mineraldünger |
| `method` | Verfahren oder Ausführungsweise | `spot_treatment` – Einzelpflanzenbehandlung |
| `event` | Zeitlicher Anknüpfungspunkt | `first_mowing` – Erster Schnitt |
| `basis` | Bezugsgröße eines Werts oder einer Aussage | `main_fodder_area` – Hauptfutterfläche |

Die Kombination aus Rolle und Kennung ist eindeutig. Gleichnamige Texte in verschiedenen Rollen werden nicht zusammengelegt. Ereignisse und Bezugsgrößen werden aus den schon vorhandenen `temporal`- beziehungsweise `scope`-Feldern in den Suchindex aufgelöst. Es gibt keine zweite Pflege unter `normalized.event` oder `normalized.basis`.

`aliases` enthält bedeutungsgleiche Suchnamen. `hidden_aliases` dient ausdrücklich hinterlegten Schreibweisen, beispielsweise einer belegten Schreibvariante. Die Auflösung erfolgt innerhalb der Rolle und nur bei eindeutigem Treffer. Eine ähnliche Zeichenfolge oder ein unscharfer Treffer setzt keine ID automatisch. Die Begriffssuche bietet Kandidaten an; erst die Auswahl setzt eine Suchbedingung.

Oberbegriffe in `parents` sind fachliche Beziehungen, keine Synonyme. Beispielsweise sind organische Düngemittel, Wirtschaftsdünger und Geflügelmist nicht austauschbar. Die konkrete Auswahl sucht nach der gespeicherten Rolle; aus Materialherkunft wird keine Tierhaltung abgeleitet. Neue Synonyme brauchen eine Bedeutungsprüfung, nicht nur ähnliche Schreibweise.

## Zuordnung, Quellenprüfung und Suchbarkeit

`subject.normalized.version` und die Version des Begriffskatalogs sind `2`. Die Maßnahmen- und Taxonomieversionen ändern sich dadurch nicht.

| Feld | Aussage |
|---|---|
| `status: decomposed` | Mindestens eine konkrete Rolle ist erfasst. |
| `status: grouped` | Der Bezug ist bislang thematisch eingeordnet. |
| `status: verbatim` | Der Originaltext bleibt ohne belastbare thematische Einordnung erhalten. |
| `mapping_status: mapped` | Die bezeichneten Kernrollen konnten zugeordnet werden. Das ist keine vollständige Formalisierung der Auflage. |
| `mapping_status: partial` | Nur ein Teil der Bedeutung ist kontrolliert zugeordnet. |
| `mapping_status: unresolved` | Eine belastbare kontrollierte Zuordnung fehlt. |

Diese Angaben sind weder eine Quellenprüfung noch eine menschliche Freigabe. `requirements[].review`, `structured.status`, faktbezogene Extraktionsangaben und Klassifikationsprüfstände bleiben eigenständig. Das automatische Erzeugen oder Validieren eines Profils setzt keinen dieser Prüfstände auf menschlich geprüft.

Der gemeinsame Suchindex verwendet zusätzlich dieselbe fachliche Zulässigkeitsprüfung wie die klassifikationsbezogene Faktensuche. Ungeprüfte ältere Muster-Aktionsfakten und ausdrücklich bekannte Fehlinterpretationen werden nicht durch ihre neue Begriffs-ID zu Suchbelegen. Sie bleiben in der Detailansicht mit dem Ausschlussgrund erreichbar. Der Index ist ein Suchschutz, keine rechtliche Entscheidung über einen Betrieb.

**Nicht gefunden** bedeutet nur: Im vorhandenen, für die Suche verwendbaren strukturierten Bestand wurde kein passender Fakt gefunden. Es beweist nicht, dass eine Vorschrift in der Quelle fehlt. Die Abdeckungsansicht nennt deshalb auch teilweise zugeordnete Fakten, Ausschlüsse und Auflagen ohne strukturierte Fakten.

## Eine maßgebliche Ausnahme am Fakt

Ausnahmen werden ausschließlich in `fact.exceptions` gepflegt. Die frühere zusätzliche Liste `subject.normalized.exceptions` ist im V2-Vertrag unzulässig. Jede dokumentierte Inline-Ausnahme behält ihre lokale ID, Formulierung und Quellenreferenzen und erhält einen typisierten Begriff:

```json
{
  "subject": {
    "id": "grunstreifen_dungen_ausser_kalkung",
    "label": "Grünstreifen düngen, außer Kalkung",
    "normalized": {
      "version": "2",
      "status": "decomposed",
      "mapping_status": "mapped",
      "topic": "fertilisation",
      "action": "fertilise",
      "object": "grass_strip"
    }
  },
  "modality": "prohibition",
  "exception_status": "documented",
  "exceptions": [{
    "id": "liming",
    "label": "Kalkung",
    "concept": {"role": "action", "id": "lime"},
    "applies_to": ["grunstreifen_dungen_ausser_kalkung"]
  }]
}
```

Dieses gekürzte Beispiel lässt IDs und Belege des vollständigen Faktums weg. Ein tatsächlicher Datensatz benötigt seinen vollständigen Quellenbeleg. Die Hauptaussage ist ein Düngeverbot; Kalkung ist die daran gebundene Ausnahme. Sie wird nicht als ebenfalls verbotene Tätigkeit behandelt und nicht ohne ihre Bedingungen zu einer allgemeinen Erlaubnis erklärt.

`concept.role` unterscheidet `action`, `material` und `method`. `applies_to` bindet eine Ausnahme innerhalb eines zusammengesetzten Bezugs an die betroffenen Subjektteile. `condition_fact_ids` und `rule_ids` verweisen bei vorhandener formaler Regel auf die tatsächlich gespeicherten Bedingungen und Regeln derselben Auflage. Die Mengen, Fristen und Regelbäume werden nicht kopiert.

Regelausnahmen werden beim Katalogbau zusätzlich aus den vorhandenen `unless`- beziehungsweise Ausnahmezweigen abgeleitet. Sie gelten nur für den ausdrücklich verknüpften Hauptfakt. Eine durch `rule_ids` bereits mit derselben Inline-Ausnahme verbundene Aussage wird im Index zusammengeführt. Ein daneben erwähnter Stoff oder eine benachbarte Tätigkeit wird nicht zur Ausnahme jeder Aussage des Absatzes.

`exception_status: documented`, `reviewed_none` und ein fehlender beziehungsweise ungeprüfter Ausnahmestand bleiben verschieden. Aus einer leeren Liste folgt weder ein geprüftes Fehlen von Ausnahmen noch ein Kalkungsverbot.

## Werte, Zeit und Regelzusammenhang

Operator, Wert, Einheit und Wiederholung bleiben am Fakt. Prozentwerte benötigen ihren konkreten Nenner: Ackerfläche, beantragte Fläche, Feldstück oder Baumreihenabstand sind unterschiedliche Bezüge. `scope.numerator` bewahrt den Zähler; `scope.denominator` beziehungsweise `scope.area_basis` die passende Bezugsgröße. Ein unbekannter Gewichts- oder Samenanzahlbezug wird nicht ergänzt.

Die überprüften Prozentfälle zeigen beispielsweise:

- Eine 70-%-Angabe bei A33 betrifft **Fahrgassenbreite / Baumreihenabstand**, keinen Anteil der Betriebsfläche.
- Die zwei 5-%-Angaben der Winterbegrünung A32 beziehen sich auf die gesamte Ackerfläche beziehungsweise bei entsprechender Beantragung auf die gesamte Dauerkulturfläche. Der zweite Fall hat einen eigenen Mengenfakt und eine gebundene Bedingung.
- Flächenausweitungsgrenzen beziehen sich auf die beantragte Fläche; Inselanteile im Teich auf die geförderte Fläche.

Die bestehenden Regeln behalten `all`, `any`, `not`, `if`, `unless` und ihre Quellenbelege. Regelpositionen im Index nennen Regel-ID, Zweig, JSON-Pfad, Negation und Alternativstellung. Eine Alternative bleibt eine Alternative; eine Bedingung wird nicht als tatsächliche Betriebseigenschaft ausgegeben.

Eine zeitliche Einschränkung wird für eine Tätigkeit nur dann übernommen, wenn eine ausdrückliche semantische Verknüpfung vorliegt. Bloß derselbe Absatz genügt nicht. Ein vorhandener Zeitverweis kann auch einen Mengenfakt einschränken; dann heißt die abgeleitete Relation `time_constrains_fact`, nicht `time_constrains_action`.

Abstände, Messhöhen, Mittelwerte und Fristen bleiben unterscheidbar. Ein Messbereich von 20 m um ein Gewässer ist keine 20-%-Neigung. Die bisherigen validierten `qualifiers` für Messbereich und Messhöhe sowie `aggregation` bleiben erhalten.

## Abgeleiteter Index statt zweiter Datenbestand

[tools/fact_search.py](../tools/fact_search.py) erzeugt `fact_search_index` ausschließlich beim Katalogaufbau. Er darf nicht in `data/metadata.json` gepflegt werden. Die Projektion enthält:

- einen Eintrag je aktivem Paar `(requirement_id, fact_id)` mit Suchbarkeit, Zuordnungsstand, Ereignis-/Basisbegriffen und Regelpositionen;
- gebundene Ausnahmereferenzen und explizite semantische Verbindungen;
- aktuelle Abdeckungszahlen nach Thema sowie Auflagen ohne Fakten und getrennte Ausnahmestände.

Der Index enthält keine zweiten Mengenwerte, Fristen oder Regelbäume. Eine mehrfach verwendete Auflage zählt einen Fakt einmal. Auflagenanwendbarkeit und faktbezogene Einschränkungen werden anschließend je Maßnahme berücksichtigt. Ein gültiger Bezug in einer anderen Maßnahmenfassung macht den aktuellen Fakt nicht anwendbar.

Die vorhandenen numerischen `constraints` bleiben kompatible Filterprojektionen: `fact_id` verweist auf den maßgeblichen Fakt; `subject_model` muss dessen Profil entsprechen. Sie sind beim späteren Export keine zusätzlichen Fakten.

## Bedienung und kombinierte Suche

Die erweiterten Faktenfilter bieten Themen, Tätigkeiten, Gegenstände, Eigenschaften, Messbezüge, Materialien, Verfahren, Ereignisse, Bezugsgrößen, Zuordnungsstand und Regelposition an. Begriffsdefinitionen und Abdeckungszahlen stehen unter **Daten & Methodik → Begriffe & Abfrageabdeckung**. Originalbezüge bleiben zusätzlich auswählbar.

Innerhalb einer Suchzeile müssen die Angaben zum selben Fakt beziehungsweise zu einer ausdrücklich gebundenen Aussage passen. Eine Ausnahme für einen Mineralstoff darf nicht gemeinsam mit einem anderen Materialteil desselben zusammengesetzten Faktums als Treffer erscheinen. Ein Ereignis oder eine Zeitgrenze eines Nachbarfakts wird nicht unverbunden hinzugenommen. Die Klassifikationsfacetten verwenden denselben Index und dieselben gebundenen Ausnahmen.

Mehrere Suchzeilen werden auf Maßnahmenebene verknüpft. UND bindet stärker als ODER: `A UND B ODER C` entspricht `(A UND B) ODER C`. Leere Zeilen erzeugen keinen immer wahren Treffer. Die bestehende Suche gilt konsistent für Maßnahmenliste, Matrix und Kombinationsregelliste; URL-Zustände bewahren die ausgewählten Kennungen.

Eine Eingabe in die Begriffssuche filtert zunächst nur ihre Vorschläge. Erst die Auswahl ändert die Fachabfrage. Anzeigepräferenzen für Klassifikationslabels bleiben davon unabhängig. PDF- und JSON-Aktionen verwenden weiterhin die vorhandenen Fakt-, Regel- und Quellenreferenzen.

## Pflege und Vorbereitung des Exports

Neue oder geänderte Bezüge werden aus der tatsächlichen Aussage und ihrer Dokumentfassung zugeordnet. Eine sichere Oberbegriffszuordnung darf erhalten bleiben, während ein Detail frei formuliert oder ungeklärt bleibt. Unsichere Spezialbegriffe werden nicht passend gemacht, um eine Quote zu erhöhen.

Für einen späteren relationalen Export stehen getrennte Identitäten bereit: Maßnahmenfassungen, Auflagen, Fakten innerhalb der Auflage, Rollenbegriffe, Ausnahmen, Regeln und Quellenannotationen. Quellen sind Mehrfachbeziehungen; mehrere PDF-Belege werden nicht auf eine einzige Quelle reduziert. Der Export soll diese Referenzen übernehmen und den aktuellen Quellen- sowie Zuordnungsstand mitliefern. SQL-Tabellen und Exportdateien werden in einem eigenen Arbeitsschritt erstellt.

Die dauerhaften Prüfungen sichern Rollen, Definitionen und Alias-Eindeutigkeit, Ausnahmebindung, Quellreferenzen, Mengenbezüge, die Übereinstimmung des abgeleiteten Index sowie Filterregressionen:

```bash
python -m tools.build_catalog --check --verify-pdfs
python -m unittest discover -s tests -p 'test_*.py'
npm test
```

Ein erfolgreicher Build bestätigt den Datenvertrag und die vorhandenen Dateiprüfsummen. Er behauptet keine erneute Volllektüre aller Originalquellen und keine menschliche Freigabe. Frühere Zustände bleiben in Git; zusätzliche Datenhistorien oder Auditkopien gehören nicht zum aktuellen Modell.
