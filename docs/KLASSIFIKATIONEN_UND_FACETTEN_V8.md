# Klassifikationen und gemeinsame Kontextfacetten

## Verbindlicher Datenbestand und Quellenumfang

Alle Klassifikationszuordnungen stehen in
[`data/classification_assertions.json`](../data/classification_assertions.json).
Eine Assertion verbindet **eine Klasse mit einer belegten Aussage** und ihrem
fachlichen Kontext. Die Maßnahmen-Dateien enthalten keine parallel gepflegten
`classifications` oder `classification_hints`. Die strukturierten Fakten,
Regelbäume und Auflagentexte bleiben in
[`data/requirements.json`](../data/requirements.json) maßgeblich.

Der Zuordnungsindex hat `schema_version: "2.0.0"` und
`context_model_version: "1.0.0"`. Das gemeinsame Modell gilt für alle vier
Systeme. Es ersetzt das ausschließlich tierbezogene `animal_context`; alte
Such-URLs werden beim Lesen auf die gemeinsamen Facetten normalisiert.
Katalogschema, Anwendungsversion, Maßnahmenfassung und Taxonomiestand sind davon
unabhängig. Der bestehende Dateiname dieser Dokumentation bleibt für Links erhalten.

Das Quellenverzeichnis umfasst **18 Maßnahmen-Original-PDFs mit 306 physischen
Seiten**. Der aktuelle Quellenzugang und die tatsächlich gelesenen beziehungsweise
visuell geprüften Seiten stehen in
[`data/classification_review.json`](../data/classification_review.json).
Gespeicherte Zitate, Textzeilen und Markierungen ermöglichen eine strukturierte
Beleg- und Plausibilitätsprüfung; eine vollständige Originalprüfung erfordert
zusätzlich die passende PDF-Fassung einschließlich unmarkierter Absätze,
Tabellenköpfe, Fußnoten und Seitenlayouts. Frühere PDF-Prüfmetadaten werden durch
einen neuen Katalogbau nicht bestätigt. Der erzeugte Abdeckungsstand hält
Quellenlektüre, Modellprüfung und offene Fragen getrennt.

## Vier getrennte Taxonomien

| Oberfläche | `scheme` | Vollständige Klassen-ID, Beispiel |
| --- | --- | --- |
| CAPRI – Modellkategorien | `capri` | `capri:landuse_aggregate:GRAS` |
| JRC – Landwirtschaftliche Praktiken | `jrc` | `jrc:G24` |
| JRC-CSP – Flächen- und Tierkategorien | `jrc_csp` | `jrc-csp:GRAS` |
| Eurostat – Tierkategorien | `eurostat_animals` | `eurostat:animals:A2000` |

Vollständige IDs bewahren den Namensraum. Gleiche Kurzzeichen verbinden weder
Klassenbedeutungen noch Hierarchien. Die offiziellen Codes und ihre fixierten
Quellen bleiben erhalten; Suchaliase begründen keine Zuordnung. Eine Hierarchie
wird nur aus ausdrücklich gespeicherten Taxonomiebeziehungen gelesen.

Die JRC-CSP-Liste enthält die 14 unveränderten Codes `ARAB`, `GRAS`, `ORCH`,
`VINE`, `OLIV`, `OPRM`, `HORT`, `DCOW`, `OCAT`, `OANI`, `SHGT`, `PIGS`, `HENS`
und `OPOU`. Ihre mitgelieferte Quelle ist
[`docs/sources/jrc_csp.json`](sources/jrc_csp.json); Vokabular und Herkunft stehen
in [`data/vocabularies.json`](../data/vocabularies.json). Der breite Alias GV/RGV
wird nicht auf alle möglicherweise enthaltenen Tierkategorien aufgelöst.
Eurostat verwendet die fixierte Codeliste ANIMALS 7.0; ihre Abgrenzungen stehen
unter [Eurostat-Quellen](sources/EUROSTAT_ANIMALS_QUELLEN.md).

## Kanonische Aussage und bestehende Referenzen

| Feld der Assertion | Aufgabe |
| --- | --- |
| `id`, `scheme`, `class_id` | Stabile Aussage-ID, System und tatsächlich geprüfte Klasse oder offener Bezug ohne Klasse |
| `relation` | `practice_reference` für JRC, `category_assignment` für CAPRI/JRC-CSP, `animal_reference` für Eurostat |
| `measure_ids` | Ausdrücklich zugeordnete Maßnahmenfassungen; zusätzliche belegte Vererbung entsteht beim Build |
| `requirement_id`, `fact_id` | Vorhandene Auflage und primärer Fakt, soweit die Aussage dort gespeichert ist |
| `facet_fact_ids` | Weitere ausdrücklich mit demselben Fakt verknüpfte Fakten |
| `rule_context` | Vorhandene Regel-ID mit Zweig, Negation und Alternativenbezug |
| `facet_terms` | Belegte Suchbegriffe in festen Rollen: Tätigkeit, Verfahren, Tierart, Gegenstand, Ausnahme |
| `source_refs` | Tatsächliche Annotationen derselben Aussage mit Dokument, physischer Seite und Textbeleg |
| `context` | Gemeinsame unabhängige Kontext- und Prüfdimensionen |
| `rationale`, `status` | Fachliche Begründung und redaktioneller Zuordnungsstatus; kein Ersatz für die getrennten Reviewfelder |

Ein Titel, ein Fördergegenstand oder eine Prämienzeile braucht keinen künstlichen
Fakt. Die Assertion muss dann auf die entsprechenden Quellenverweise der
Maßnahme zeigen und ihre Bedeutung in `context.meaning` ausdrücklich nennen.
Ein Absatz mit mehreren Aussagen wird nicht allein wegen gemeinsamer
`requirement_id` zu einem einzigen Belegbündel.

Die Zahlen, Einheiten, Fristen und Regelbäume werden nicht im Kontext wiederholt.
`facet_fact_ids` dürfen nur aus dem gespeicherten sachlichen Zusammenhang stammen,
etwa einer Frist zur Tätigkeit oder einer Bedingung in derselben Regel.
Gemeinsames Auftreten irgendwo in einer Maßnahme genügt nicht.

## Gemeinsames Kontextmodell

### Herkunft und Anwendbarkeit

Die Herkunft gehört zur **Aussage für eine bestimmte Maßnahmenfassung**.
Sie wird beim Build aus `requirement_applicability`, tatsächlichen
Maßnahmenbeziehungen und Quellenverweisen berechnet. Sie steht nicht als
redundante Vererbungsangabe an jeder kanonischen Assertion.

| Abgeleitete Herkunft `origin` | Fachliche Bedeutung |
| --- | --- |
| `measure` | Eigene Auflage, Titel, Fördergegenstand oder andere tatsächlich maßnahmeneigene Angabe |
| `direct_parent` | Aussage der unmittelbar übergeordneten Basismaßnahme, mit anwendbarer Auflagenverknüpfung |
| `ancestor` | Aussage eines weiter entfernten Maßnahmen-Vorfahren mit nachvollziehbarer Vererbungskette |
| `shared_rule` | Allgemeine oder gemeinsame Vorschrift beziehungsweise übergeordneter Quellenabschnitt |
| `linked_source` | Eigenständiger Beleg aus einer verknüpften Anlage oder Definition |
| `unresolved` | Herkunft oder erforderliche Verknüpfung nicht hinreichend geklärt |

Ein `source_parent` in einer alten Auflagenzuordnung bezeichnet eine
Quellenüberschrift. Daraus entsteht `shared_rule`, kein direkter
**Maßnahmen-Parent**. Für Letzteren werden eine konkrete `parent_measure_id`,
dieselbe tatsächlich verknüpfte Auflage und eine dokumentierte gerichtete
Beziehung `requires`, `extends` oder `modifies` benötigt. Der Build kontrolliert
Förderperiode und Dokumentfassung. Bloße Kombinierbarkeit, ähnliche Maßnahmencodes
und taxonomische Oberklassen begründen keine Maßnahmenvererbung.

`origin_measure_id` und `inheritance_path` machen die Ursprungsmaßnahme und den
Pfad nachvollziehbar. Eine beim Parent allgemeine Vorschrift bleibt beim Kind
allgemein. Weitergabe wird nur entlang vorhandener, passender
Auflagenverknüpfungen abgeleitet; eine Beziehung allein verteilt keine weiteren
Aussagen. Die projektierten Eigentümer im Kontextindex sind im Browser maßgeblich.

Die unabhängige Dimension `applicability` unterscheidet `applicable`,
`conditional`, `not_applicable` und `unresolved`. Einzelfakt-Grenzen wie
`applies_to.measure_codes` werden am konkreten Maßnahmenbezug geprüft. Eine
kanonische Ergänzung `context.applicability` kann eine offene, bedingte oder
nicht anwendbare Aussage kennzeichnen; sie kann eine fehlende oder ausgeschlossene
Quellenverknüpfung nicht in eine anwendbare verwandeln. Dokumente außerhalb der
ausdrücklichen `source_documents` einer Maßnahmenfassung oder ihres
Vererbungspfads halten die Anwendbarkeit offen; eine Direktzuordnung überstimmt
diese Fassungsgrenze nicht.

Eine allgemeine Auflage kann formal für das Programm gelten und zugleich einen
bedingten Sachverhalt auf einzelnen Flächen regeln. Dann bleiben beispielsweise
`origin: shared_rule`, `scope: plot` und `applicability: conditional` getrennt.
Daraus folgt keine Behauptung über die tatsächlichen Flächen einzelner Betriebe.

### Fachliche Rolle

`context.role` bezeichnet die Funktion der Nennung innerhalb der Aussage.

| Wert | Bedeutung |
| --- | --- |
| `funding_object` | Fördergegenstand |
| `management` | Konkret geregelte Bewirtschaftung oder Tätigkeit |
| `stocking_requirement` | Besatz- oder Teilnahmevoraussetzung |
| `eligible_land_use` | Förderfähige Nutzungsart oder konkreter Nutzcode |
| `payment_variant` | Optionale Prämien- oder Zusatzvariante |
| `calculation` | Umrechnung oder Berechnung |
| `input_origin` | Herkunft eines Betriebsmittels, etwa eines Düngemittels |
| `conservation_target` | Naturschutz-Zielart oder Nutznießer |
| `definition` | Definierender Zusammenhang oder Beispiel |
| `incidental` | Beiläufige Erwähnung |
| `other` | Sonstiger oder noch ungeklärter Bezug |

Die Zuordnung der Rolle hängt vom konkreten Beleg ab. Ein Schaf im Nutzcodekatalog,
im Haltungsminimum und als Herkunft eines Misttyps hat drei verschiedene Rollen.

### Bedeutung und fachlicher Geltungsbereich

`context.meaning` wird ohne abweichende Kontextangabe aus dem primären
`fact.modality` gelesen. Zulässig sind:

| Wert | Bedeutung |
| --- | --- |
| `obligation` | Vorgeschrieben |
| `permission` | Ausdrücklich erlaubt |
| `prohibition` | Verboten |
| `condition` | Voraussetzung |
| `consequence` | Folge einer Regel |
| `exception` | Ausnahme |
| `eligibility` | Förderfähig |
| `eligibility_exclusion` | Von der Förderung ausgeschlossen |
| `description` | Beschreibend erwähnt |
| `definition` | Definierend beschrieben |
| `example` | Beispiel |
| `not_excluded` | Lediglich nicht ausgeschlossen |

`consequence` und `definition` erhalten wiederkehrende, bereits typisierte
Regelfolgen und Begriffsbestimmungen. Sie sind keine positiven Bewirtschaftungs-
oder Haltungsnachweise. `not_excluded` wird nur für einen ausdrücklich belegten
entsprechenden Quellenzusammenhang verwendet. Ein fehlendes Verbot wird weder zu
diesem Beleg noch zu `permission` umgedeutet.

`context.scope` unterscheidet `measure` (gesamte Maßnahme), `branch`
(Betriebszweig), `plot` (Einzelfläche), `variant` (bestimmte Variante),
`land_use` (einzelne Nutzungsart oder Nutzcode), `option` (Zusatzoption),
`general` (allgemeiner Regelungsbereich) und `unknown`. Eine Anlage ist eine
Herkunft und kein zusätzlicher räumlicher Geltungsbereich.

### Position, Bedingungen und Nutzcodes

Die projektierten `position` und `positions` unterscheiden `requirement`, `fact`,
`alternative`, `condition` und `exception`. Sie verwenden den primären Fakt und
dessen `rule_context`. Eine präzisierende `context.position` ist für einen
belegten Teilzusammenhang zulässig, der im vorhandenen Regelbaum noch nicht
vollständig repräsentiert ist. `conditional` kennzeichnet zusätzlich einen
belegten bedingten Zusammenhang. Begründung und Originalverweise bleiben nötig;
ein neuer Regelbaum wird dafür nicht im Kontext angelegt.

Ein mathematisches `any` in einer Zahlungs- oder Ausnahmeregel ist nicht
automatisch eine fachliche Bewirtschaftungsalternative. Eine ausdrücklich
geprüfte andere `context.position` unterdrückt diese automatische Deutung;
sämtliche AST-Vorkommen bleiben in `rule_context` erhalten. Ein ausdrücklich
geprüftes `conditional: false` wird ebenfalls berücksichtigt. Ein Beispiel ist
F26 mit jährlicher Vollmahd, für das die Mahdaussetzung anderer EA-Stufen
ausgeschlossen ist.

`land_use_codes` wird beim Build aus den **Quellen derselben Assertion und ihrer
Fakten** erzeugt. Ausdrücklich genannte `NC`-/Nutzcode-Tokens sind so strukturiert
auffindbar. Bereiche bleiben Bereiche, etwa `441–443`. Das Suchtoken behauptet
keine positive Klassenzuordnung für jede Option einer Liste; die Fundstelle zeigt
die konkrete Zeile beziehungsweise Liste. Ein allgemeines Label „Nutzungsart“
ersetzt den belegten Code nicht.

### Evidenz, Abbildungsqualität und Prüfung

| Dimension | Kontrollierte Werte |
| --- | --- |
| `evidence_kind` | `explicit_mention`, `verified_synonym`, `justified_inference`, `linked_context`, `uncertain_mapping` |
| `mapping_status` | `exact`, `qualified`, `unmapped`, `open` |
| `review.source` | `unreviewed`, `retained_excerpt`, `pdf_text`, `pdf_text_and_layout`, `missing`, `unreadable` |
| `review.taxonomy` | `unreviewed`, `machine_reviewed`, `human_reviewed`, `open` |
| `review.human` | `not_reviewed`, `approved`, `rejected` |

Ausdrückliche Nennung, geprüftes Synonym, begründete Ableitung, verknüpfter Kontext
und unsichere Abbildung sind verschiedene Evidenzarten. `exact` benennt die
geprüfte taxonomische Passung des Belegs; es behauptet keine ausdrückliche Nennung
des Klassifikationscodes im Förder-PDF. `qualified` bewahrt eine erklärte
Bedeutungsgrenze. `unmapped` erfordert `class_id: null`. `open` darf einen
Kandidaten oder `null` enthalten. Für `qualified`, `unmapped` und `open` ist
`qualification` erforderlich.

`retained_excerpt` bedeutet Prüfung des gespeicherten Quellenauszugs, keine neue
Original-PDF-Prüfung. Für `pdf_text` und `pdf_text_and_layout` kontrolliert die
Integritätsprüfung zusätzlich den aktuellen Dokumentprüfstand und die
abgedeckten physischen Seiten. Eine maschinell geprüfte taxonomische Passung ist
keine menschliche Freigabe. Menschliche Prüfung oder Freigabe erfordert die
Identität der tatsächlich prüfenden Person in `human_reviewer`; alte
redaktionelle Werte wie `mapped-verified` reichen dafür nicht aus.

## Sichtbare Maßnahmenlabels

Die Voreinstellung **Prägende Zuordnungen** verlangt gleichzeitig passende
Herkunft und fachlich prägende Bedeutung. Angezeigt werden belegte
Fördergegenstände, verbindliche Bewirtschaftung, konkrete Besatzanforderungen
und ausdrücklich geregelte Bewirtschaftungsalternativen aus der Maßnahme selbst
oder ihrem anwendbaren direkten Parent. Eine prägende Flächennutzung kann auf
Einzelflächen geregelt sein. Eine als eigene Maßnahme dargestellte Zusatzleistung
wird aus ihrer eigenen Perspektive beurteilt.

Gemeinsame Vorschriften, weitere Vorfahren, bloße Nutzcode-Optionen, optionale
Prämienvarianten, Berechnungen, Betriebsmittelherkunft, Beispiele, bloße
Nichtausschlüsse sowie offene Zuordnungen gehören nicht zur Standardauswahl.
Naturschutzbezüge bleiben als solche bezeichnet und erscheinen nicht als
unmarkierte Tierhaltung.

Ein Verbot einer positiven Tierkategorie wird als Verbot erhalten und nicht als
positives Standardlabel ausgegeben. Bei JRC kann ein Verzicht dagegen die
Klassendefinition erfüllen. Die konkrete Prüfung erfolgt in
[`tools/classification_context.py`](../tools/classification_context.py) anhand
expliziter Klassen-IDs und ihrer dokumentierten Bedeutung. Diese Liste ist eine
Darstellungsregel nach der Quellen- und Passungsprüfung; sie erzeugt kein Mapping.
So kann Düngeverzicht eine passende Verzichtsklasse charakterisieren, während
ein Nachsaatverbot unter `jrc:G24` ein gekennzeichneter Detailbezug bleibt.

Das Popover **Klassifikationslabels** bietet unabhängige Mehrfachauswahl für
Systeme, Herkunft und die Gruppen prägende Zuordnungen, Nutzungsarten/Nutzcodes,
optionale Varianten, Berechnungen, Betriebsmittelherkunft, Naturschutz, weitere
Regeln/Erwähnungen sowie offene Zuordnungen. **Prägende Zuordnungen** und
**Zurücksetzen** stellen die Voreinstellung wieder her. Individuelle Auswahl
bleibt bis zu einer bewussten Änderung lokal unter
`deja-mett.classification-labels` gespeichert.

Die Klasse erscheint einmal, wenn mindestens eine vollständige Aussage zur
Darstellungsauswahl passt. Unter den passenden Belegen hat die eigene Maßnahme
Vorrang vor dem direkten Parent und weiteren Herkünften. PDF-, JSON- und
Taxonomieaktionen verwenden genau diesen ausgewählten Beleg. Herkunft,
Alternative, Verbot und sonstige Einschränkung bleiben sichtbar beziehungsweise
im Tooltip nachvollziehbar. Die vollständigen Aussagen bleiben in den Details.

## Suche, URL, Matrix und CSV

Die Labelauswahl ist **Darstellung**, die Klassifikationssuche verändert die
**Maßnahmenmenge**. Beide Zustände werden getrennt gespeichert. Das Umschalten
der Labels ändert keine Trefferzahl, Filter-URL, Matrixachse oder CSV-Auswahl.

Die fachliche Suche bietet dieselben Kontextdimensionen für alle vier Systeme.
Zusätzlich können belegte Tätigkeit, Verfahren, Gegenstand, Tierart, Menge,
Termin oder Häufigkeit aus dem referenzierten Faktbündel gesucht werden.
Mehrere Werte eines Feldes gelten als ODER, verschiedene Felder desselben
Systems müssen gemeinsam von **derselben Assertion** erfüllt sein. Eine
ausdrückliche Schaf-Erlaubnis und ein anderes Rinderverbot ergeben keinen Treffer
für „Schaf und Verbot“. Verschiedene Systeme dürfen von verschiedenen passenden
Aussagen derselben Maßnahme erfüllt werden.

Offene Kandidaten können über den Abbildungsstatus ausdrücklich gesucht werden;
sie sind keine bestätigten Codezuordnungen. Nicht anwendbare Aussagen erfordern
eine entsprechende ausdrückliche Suchauswahl. Die vorhandenen Mengen-/Termin-
und UND/ODER-Bedingungen bleiben verfügbar. Optionen berücksichtigen die übrigen
Filter; gespeicherte Werte ohne aktuelle Treffer bleiben entfernbar. Alte
Tierkontext-URL-Werte werden in den gemeinsamen Vertrag übersetzt.

Die CSV enthält je Maßnahmenfassung eine Zeile mit ID, Titel, Bundesland,
Förderperiode, Code, Programm, Dokumentfassung und vier getrennten Codespalten.
Die Codeübersicht stammt aus dem aktuellen belegten Aussagenbestand; es wird
keine zweite kanonische Hauptzuordnung hinzugenommen. Sie ist unabhängig von der
Sichtbarkeit der Labels. Vier zusätzliche Kontext-/Belegspalten erläutern
die Aussagen je System mit deutscher Rollen-, Bedeutungs- und Herkunftsangabe
sowie konkreten Quellenreferenzen. So bleibt ein ausdrücklich verbotener
Tierbezug auch im Export als Verbot erkennbar. Offene Kandidaten und nicht anwendbare
Zuordnungen werden nicht als reguläre Codes exportiert. Exportiert wird die
vollständige gefilterte Maßnahmenmenge vor der Seitennavigation.
Sehr lange Kontextzellen werden ohne abgeschnittene Belege auf klar benannte
Fortsetzungsspalten verteilt; die Maßnahmenfassung behält genau eine CSV-Zeile.

## Build, Validierung und Pflege

| Datei oder erzeugtes Feld | Zuständigkeit |
| --- | --- |
| `data/classification_assertions.json` | Einziger kanonischer Bestand der Klassifikationsaussagen mit `context` |
| `data/requirement_applicability.json` | Tatsächliche Zuordnung eigener, geerbter und gemeinsamer Auflagen |
| `data/classification_review.json` | Aktueller Quellenzugang, benannte Grenzen und offene Fälle |
| `tools/classification_context.py` | Gemeinsames Modell, Herleitung der Herkunft, Nutzcodes und Labelpolitik |
| `tools/validate_classification_assertions.py` | Aussage-, Fakt-, Regel- und Quellenintegrität |
| `tools/validate_classification_review.py` | Prüfung des Quellenstands und Erzeugung der Abdeckung |
| `schema/catalog.schema.json` | Kontrollierte Werte und gemeinsamer Strukturvertrag |
| `classification_context_index.by_measure[measure_id][assertion_id]` | Erzeugter Kontext pro Maßnahmenfassung mit Vererbungspfad und Darstellungspolitik |
| `classification_context_index.fact_terms[assertion_id]` | Sparsam erzeugte, fehlende Tätigkeitsfacetten aus dem eigenen Hauptfakt |
| `measure.classifications` im Browserkatalog | Erzeugte kompatible Klassenübersicht mit Belegauswahl; keine Bearbeitungsquelle |
| `classification_coverage` | Erzeugte Abdeckung jeder Maßnahmenfassung und jedes tatsächlich referenzierten Dokuments |
| `web/js/classification-context.js` | Gemeinsame deutsche Facetten und Darstellung der Kontexte |
| `web/js/classification-labels.js` | Gespeicherte Labelauswahl, Deduplizierung und Auswahl des passenden Belegs |
| `web/js/classification-model.js` | Aussagegebundene Suche, Optionen und gemeinsame Filterlogik |

Der Katalogbau löst zunächst Beziehungen auf, erzeugt den Kontextindex samt
kompatibler Klassenübersichten, dann Quellenrückverweise und schließlich die
Dokument-/Maßnahmenabdeckung. Die Validierung berechnet die Projektionen erneut
und erkennt abweichende oder veraltete Zuordnungen. Für Vererbung werden keine
umfangreichen Listen in den kanonischen Bestand geschrieben.
Aktuelle Annotations-, Auflagen- und Klassifikationsstatistiken werden ebenfalls
beim Build aus dem tatsächlichen Bestand berechnet. Kanonische
`measure_ids`-Mitgliedschaften und zusätzlich erzeugte Vererbungseinträge bleiben
getrennte Zählgrößen; aus `metadata.json` wurden die entsprechenden Doppelwerte
entfernt.

Der erzeugte Kontextindex verwendet die **Projektionsversion 1.1.0**.
Fehlende Tätigkeitsfacetten stammen ausschließlich aus dem jeweiligen Hauptfakt
vom Typ `action` und werden mit dem vorhandenen Helfer `fact_terms` gebildet.
Ausdrücklich gepflegte `facet_terms` haben Vorrang. Dadurch ist beispielsweise
ein belegtes Mulchverbot unter „Mulchen“ auffindbar, ohne es zu Mahd umzudeuten.
Die Begriffe werden einmal je Aussage erzeugt; Tierarten, Ausnahmen, Klassen
und Quellen werden dabei nicht ergänzt. Der kanonische Kontext bleibt Version
1.0.0. Als nicht anwendbar projizierte Aussagen bleiben in den Details und in
einer ausdrücklich entsprechend eingeschränkten Suche erreichbar.

`classification_coverage` erfasst alle vorhandenen Maßnahmenfassungen und
Dokumente, ihre tatsächlich verwendeten Referenzen und die belegte Prüfart.
Eine vollständige Referenzabdeckung ist keine vollständige PDF-Prüfung. Der
aktuelle Prüfstand ist ein einzelner veränderbarer Bestand. Frühere Entscheidungen
bleiben in Git; es werden keine Vorher-/Nachher-Archive oder `*_history`-Felder
angelegt. Ein normaler Build führt keine neue Quellenlektüre und keine
menschliche Freigabe aus.

Im vollständigen Projekt mit seinen Originaldateien:

```sh
python -m tools.build_catalog --check --verify-pdfs
python -m tools.build_catalog --verify-pdfs
python -m unittest discover -s tests
npm test
```

`--check` verändert den Browserkatalog nicht. Fehlende Original-PDFs werden bereits
bei der normalen Integritätsprüfung gemeldet; `--verify-pdfs` kontrolliert
zusätzlich ihre SHA-256-Prüfsummen. Fehlende Originale blockieren einen regulären vollständigen Build. Modell- und
Referenztests ersetzen die Prüfung tatsächlich verfügbarer Originalquellen nicht.

Dauerhafte Tests behandeln Herkunft und anwendbare Vererbung, eingeschränkte
gemeinsame Auflagen, Nutzcodes, Alternativen/Bedingungen/Ausnahmen, Tieroberbegriffe,
aussagegebundene Facetten, Deduplizierung, Quellenaktionen, unabhängige
Darstellungseinstellungen und aktuelle Maßnahmen-/Quellenabdeckung. Browsertests
ergänzen diese Modellprüfungen; ihr Ergebnis gilt nur für den tatsächlich
geprüften Ablauf und die verfügbaren Quellen.
