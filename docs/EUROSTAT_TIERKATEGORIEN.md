# Eurostat – Tierkategorien

Diese vierte Klassifikation erschließt **belegte Tiernennungen in konkreten
Förderkontexten**. Sie ergänzt die bestehenden CAPRI-, JRC- und
JRC-CSP-Zuordnungen. Deren Entscheidungen, die Maßnahmenfassungen und die
Original-PDFs bleiben erhalten. Die bisherigen Suchkennungen wie `sheep`,
`mother_sheep`, `cattle`, `fish` und `bee` bleiben Teil des vorhandenen
Faktenmodells; sie sind keine Eurostat-Codes.

## Den Tierfilter verwenden

1. In **Maßnahmen** oder **Kombinationen** den Filterbereich öffnen. Unter
   **Eurostat – Tierkategorien** lassen sich mehrere Klassen auswählen. Die
   Suche berücksichtigt unveränderte Codes, deutsche und englische Labels
   sowie geprüfte Suchaliase. Auch Klassen mit null Treffern bleiben erreichbar.
2. **Tierbezug** wählt die gewünschte Suchsicht: **Tierhaltung &
   Bewirtschaftung**, **Weitere fachliche Bezüge** oder **Alle Nennungen**.
   Diese Auswahl funktioniert auch ohne ausgewählte Einzelklasse. Ein erneuter
   Klick auf die aktive Suchsicht hebt sie auf. Ohne Klasse, Suchsicht oder
   Tierfacette besteht keine zusätzliche Einschränkung.
3. **Mit belegten Unterklassen** erweitert eine Oberklassensuche entlang
   belegter `subclass_of`-Beziehungen. **Nur direkte Klassenzuordnung** verlangt
   genau die gespeicherte Klasse. Dieser Schalter betrifft ausschließlich die
   taxonomische Suchlogik; die Suchsicht betrifft die Rolle der Aussage.
4. **Weitere Tierfilter** grenzt Bedeutung, Rolle, Geltungsbereich, Herkunft
   der Auflage, Evidenz, Abbildungsqualität, Prüfstatus und Bedingungen ein.
   Mengen, Zeitangaben und Berechnungsbasen erscheinen, soweit die referenzierten
   vorhandenen Fakten passende unterschiedliche Werte liefern. Gespeicherte,
   inzwischen nicht verfügbare Filter bleiben sichtbar und entfernbar.
5. **PDF** öffnet die Tiernennung mit ihrem notwendigen Kontext. **JSON**
   öffnet die wirklich gespeicherte Assertion. **Kontext im JSON** zeigt deren
   `animal_context`-Feld. **Hierarchie** öffnet den gemeinsamen Tieratlas.

Mehrere Klassen gelten als **ODER**. Mehrere Werte derselben Facette gelten
ebenfalls als **ODER**; verschiedene Facetten gelten als **UND innerhalb
derselben Assertion**. Die allgemeinen Filter werden zusätzlich nach ihrer
bisherigen Logik angewendet. Die URL bewahrt die gesamte neue Auswahl,
einschließlich mehrerer Klassen, Suchsicht und direkter Zuordnung.

Beispiel: `A4100` + **Verboten** findet nur Aussagen, die sowohl die Schafklasse
als auch diese Bedeutung tragen. Eine Schaf-Erlaubnis und ein Rinderverbot in
derselben Maßnahme reichen dafür nicht. Mehrere Belege zählen eine
Maßnahmenfassung nur einmal. Maßnahmenliste, beide Matrixachsen, Regelliste
und CSV verwenden denselben gefilterten Maßnahmenbestand. Die Regelliste
zeigt daraus die tatsächlich dokumentierten Beziehungen; fehlende Beziehungen
werden nicht erfunden.

Der CSV bleibt eine kurze Tabelle mit einer zusätzlichen Spalte
**Eurostat – Tierkategorien**. Sie enthält die zugeordneten amtlichen Codes,
keine verschachtelten Facetten, keine langen Belegtexte und keine erfundenen
Codes für Abdeckungslücken. Die Spalte beschreibt den Datensatz; die
Filterauswahl bestimmt, welche Maßnahmenzeilen exportiert werden.

### Welche Suchsicht bedeutet was?

| Suchsicht | Aus vorhandenen Rollen abgeleitet |
|---|---|
| Tierhaltung & Bewirtschaftung | Fördergegenstand/Tierhaltung, Bewirtschaftung/Beweidung, Besatzanforderung, Prämien- oder Zusatzvariante mit konkretem Tierbezug |
| Weitere fachliche Bezüge | Die übrigen Rollen, etwa Nutzcode, Umrechnung, Betriebsmittelherkunft, Naturschutzziel oder beiläufige Nennung |
| Alle Nennungen | Jede erfasste Tier- oder Gruppennennung, einschließlich Verboten, Ausnahmen und nicht passenden taxonomischen Abbildungen |

Diese Suchsichten sind in `data/classification_filter_policy.json` als kleine
globale Regel beschrieben. Sie werden nicht an jeder Zuordnung noch einmal
manuell gespeichert. **Alle Nennungen** ohne Klasse findet nur Datensätze mit
einer erfassten Tiernennung. Der anfängliche, ungesetzte Tierfilter schließt
auch Maßnahmen ohne Tierbezug ein.

Ein Treffer erklärt, **welche Aussage vorliegt**. Er entscheidet nicht über
die gesamte Förderfähigkeit eines Betriebs. Auch eine unmittelbar anwendbare
Auflage kann ausschließlich eine Fläche, eine Variante oder eine Ausnahme
betreffen.

## Eine Assertion statt einer zweiten Faktensammlung

Die kanonische Zuordnung steht in `data/classification_assertions.json`.
Verwendet wird die vorhandene Assertion-Architektur mit der neuen Relation
`animal_reference`. Das bestehende äußere Schema bleibt `1.0.0`; die additive
Erweiterung trägt `animal_model_version: "1.0.0"`. Ihre Quellenfassung steht
je Assertion als `taxonomy_version: "ESTAT:ANIMALS(7.0)"`.

| Feld / Bezug | Fachliche Funktion |
|---|---|
| `id`, `scheme`, `class_id` | Stabile Aussage-ID, `eurostat_animals` und eindeutige Klasse wie `eurostat:animals:A4100` |
| `taxonomy_version` | Fixierte amtliche Codelistenfassung |
| `measure_ids` | Tatsächlich betroffene Maßnahmenfassungen; gemeinsame Aussagen dürfen mehrere referenzieren |
| `requirement_id`, `fact_id` | Vorhandene Auflage und gegebenenfalls der bereits gespeicherte Hauptfakt |
| `facet_fact_ids` | Nur fachlich verbundene vorhandene Fakten, deren Werte zusätzliche Facetten liefern |
| `source_refs` | Vorhandene oder neu präzisierte PDF-Anker mit physischer Seite und Rechtecken |
| `rule_context` | Bestehende Regelvorkommen mit Alternative, Negation und Zweig; vom Validator gegen den vorhandenen Regelbaum geprüft |
| `animal_context` | Kleine tierbezogene Qualifikation: Nennung, Rolle, Bedeutung, Geltungsbereich, Evidenz, Abbildungsqualität und Prüfstatus |
| `status`, `rationale` | Vorhandener Klassifikationsstatus und nachvollziehbare Begründung |

Die Assertion kopiert keine Besatzmenge, Frist, Einheit, Umrechnung oder
Regelstruktur. `fact_id` und erlaubte `facet_fact_ids` verweisen auf die
bestehenden Fakten. Deren Werte werden erst für Suche und Anzeige gelesen.
`rule_context` bewahrt die Verknüpfung mit dem bestehenden Regelbaum; es ist
keine zweite manuell gestaltete Förderlogik. Eine vorhandene Faktmodalität
wird wiederverwendet. Ein explizites `animal_context.meaning` ist nötig, wenn
die Tiernennung eine andere Rolle innerhalb dieses Kontextes hat, etwa die
Förderfähigkeit eines Nutzcodes oder ein Beispiel in einer Berechnung.

Die tatsächliche Anwendbarkeit wird aus `requirement_applicability.json`
übernommen. **Direkt**, **von Basismaßnahme geerbt** und **gemeinsame Auflage**
bleiben unterscheidbar. Bei einer belegten Quellenstelle ohne passende
vorhandene Einzelauflage kann die Assertion unmittelbar Quellen und
Maßnahmen referenzieren; ihre Geltung muss dabei ausdrücklich begründet sein.
Dass zwei Aussagen im selben PDF stehen, stellt keine Anwendbarkeit her.

### Getrennte Dimensionen

| Dimension | Werte des Modells |
|---|---|
| Rolle | `husbandry`, `management`, `stocking_requirement`, `eligible_land_use`, `payment_variant`, `calculation`, `input_origin`, `conservation_target`, `other`, `incidental` |
| Bedeutung | Bestehende Modalitäten `obligation`, `permission`, `prohibition`, `condition`, `consequence`, `definition`, `exception`; zusätzlich `eligibility`, `eligibility_exclusion`, `example` für eine entsprechend belegte Tierbeziehung |
| Geltungsbereich | `measure`, `branch`, `plot`, `variant`, `land_use`, `option`, `shared`, `appendix` |
| Evidenz | `explicit_mention`, `verified_synonym`, `linked_context`, `uncertain_mapping` |
| Taxonomische Abbildung | `exact`, `qualified`, `unmapped`, `open` |
| Fachlicher Prüfstatus | `unreviewed`, `machine_reviewed`, `human_reviewed` |
| Zusätzliche Bedingung | `conditional`; kurzer `qualification`-Text und Originalbeleg, wenn eine weitergehende Formalisierung nicht erforderlich oder nicht gesichert ist |

`source_basis` dokumentiert außerdem, ob der Quellenabgleich auf einem
erhaltenen Auszug, Original-PDF-Text oder Text mit geprüftem Layout beruht.
Die Evidenzart sagt, *wie* die Tierklasse aus der Quelle hergeleitet ist;
der Prüfstatus sagt, *wer beziehungsweise welcher Prüfprozess* die Aussage
bearbeitet hat. Die durchgeführte assistentengestützte Quellenprüfung erzeugt
keine menschliche Freigabe.

`qualified` erhält einen echten amtlichen Code, kennzeichnet aber eine
beschränkte Abbildung ausdrücklich. `unmapped` und `open` haben
`class_id: null` sowie eine Begründung. **Abdeckungslücken / nicht abbildbare
Nennungen** ist ein Suchangebot der Oberfläche; sein technischer Suchwert
`@unmapped` ist weder ein Eurostat-Code noch ein Taxonomieknoten.

## Fachliche Regeln anhand des Bestands

| Quellenfall | Getrennt erfasster Tierbezug |
|---|---|
| K10, BY23_27.pdf, physisch S. 64 | Raufutterfresser als Besatzanforderung; Wanderschafe als förderfähige Nutzungsart. Der Nutzcode begründet keine Schafhaltungspflicht. |
| B20/B21, BY_14_20_v3.pdf, physisch S. 28 | Mindestbesatz und Wanderschaf-Nutzungsart bleiben zwei Aussagen. |
| B40, gleiche PDF, physisch S. 32 | Wanderschaf-Nutzungsart; kein aus der Nachbarspalte übernommener Mindestbesatz. |
| A24/B30/K18 | Hüteschafhaltung als Alternative zur Mahd; weitere Beweidungsverbote und ihre Ausnahmen sind eigene Aussagen. |
| A32 | Die ausdrücklich erlaubte Hüteschafhaltung bleibt als konkrete Schaf-Bewirtschaftung auffindbar. |
| NRW-Umrechnungsschlüssel | Tier- und Altersgruppen als Berechnungsbezug ausschließlich in nachgewiesen anwendbaren Kontexten. Die Tabelle verpflichtet nicht zur Haltung aller Arten. |
| P12/P22 | Huf- und Klauentiere als Herkunft von Festmist; keine betriebliche Tierhaltungspflicht. Der Förderbegriff bleibt erhalten, soweit keine Eurostat-Klasse ihn exakt ausdrückt. |
| Ökolandbau | Bienen und Aquakulturen als Ausnahme der genannten Regel; keine pauschale Haltungsverpflichtung. |
| Blühflächen und Naturschutz | Bienen, Wiesenbrüter, Wildinsekten oder andere Zielarten mit Naturschutzrolle; bei nicht gedeckter Haltungssituation taxonomische Lücke. |
| Teichmaßnahmen | Fischbesatzverzicht, Angelverbot und weitere Fischbezüge bleiben als Nennung mit Lücke auffindbar. ANIMALS bietet dafür keinen passenden Fischcode. |
| K12/B50 Heumilch | Aus Milcherzeugung allein wird keine Rinder-, Schaf-, Ziegen- oder Rassenklasse erzeugt. |

Die jeweils konkrete Maßnahmenfassung ist maßgeblich. Gleichlautende
Kurzcodes verschiedener Jahre werden nicht zu einer gemeinsamen Regel
zusammengezogen. Zusätzliche Funde und offene Fassungsfragen stehen im
[Prüfbericht](EUROSTAT_PRUEFBERICHT.md) und im kompakten kanonischen Prüfstand
`data/animal_review.json`.

**Raufutterfresser** ist als Suchalias geprüft, jedoch keine allgemeingültige
Gleichsetzung mit A0011. Die Eurostat-Definition und die programmspezifischen
Listen können sich unterscheiden. Solche Zuordnungen werden qualifiziert;
die allgemeine Gruppennennung erzeugt keine ausdrücklich genannten
Einzelarten. Eine Oberklassensuche darf echte Unterklassen finden. Der
umgekehrte Weg von einer allgemein zugeordneten Gruppe zu einer nicht
erwähnten Einzelart ist ausgeschlossen.

Die spezifischste Klasse wird nur verwendet, wenn **alle** definierenden
Merkmale belegt sind. Alter, Geschlecht, Reproduktionsstatus, Gewicht und
Produktionszweck werden nicht ergänzt. „Mindestens zehn Mutterschafe/-ziegen“
bleibt eine gemeinsame Alternative am bestehenden Mengenfakt; es entsteht
keine Pflicht zu zehn Schafen **und** zehn Ziegen. GV, GVE, RGV, Stück und
Besatzdichten bleiben ihre jeweiligen Einheiten. Es findet keine unbelegte
Umrechnung statt.

## Vollständige Codeliste und gemeinsamer Tieratlas

Die fixierte amtliche Quelle enthält 213 Codes. Amtliche Originalbezeichnungen,
lokale Anzeigepräzisierungen, Suchaliase und fachliche Zuordnungsregeln sind
getrennte Felder. Die XML liefert keine fertige SDMX-Hierarchie. Alle ergänzten
Beziehungen besitzen deshalb einen Typ, eine konkrete Belegstelle und eine
gekennzeichnete lokale Herkunft. Näheres einschließlich Prüfsummen, bekannter
amtlicher Labelwidersprüche und Vergleich mit dem älteren Eionet-Spiegel steht
in [Eurostat-Quellen und Bedeutungsgrenzen](sources/EUROSTAT_ANIMALS_QUELLEN.md).

Nur `subclass_of` erweitert die taxonomische Unterklassensuche.
`member_of` und `component_of` zeigen Gruppenzugehörigkeiten beziehungsweise
statistische Bestandteile im Atlas; sie werden nicht stillschweigend zu
Unterklassen. `overlaps` und `reporting_unit_of` bleiben ausdrücklich andere
Beziehungen. So sind Bienen und Bienenstöcke auch bei ähnlicher Bezeichnung
verschiedene Zählobjekte. Visuelle Räume, Karten und Kamerakoordinaten liefern
keine zusätzliche fachliche Evidenz.

**2D | 3D** verwendet dieselben Definitionen, Beziehungen und Aussagen. Sieben
stabile Räume gliedern den Tieratlas. Mehrere sichtbare Vorkommen einer Klasse
behalten dieselbe eindeutige Identität. Aktive Klasse, Sprache,
Informationsumfang und Maßnahmenkontext bleiben beim Wechsel erhalten.
Die aktive Klasse ist warm hervorgehoben; weitere Maßnahmezuordnungen tragen
emaillblaue Markierungen. Bei mehreren Belegen lässt sich die zugehörige
Aussage im Informationsbereich wählen.

Suche, Zoom, Verschieben, Bereiche und Tastaturpfade stehen auch in 2D bereit.
In 3D führen **Aktive Klasse**, **Bereich einpassen**, **Überblick** und
**Zurück** zwischen lesbarer Arbeitsansicht und Gesamtatlas. Pfeiltasten
navigieren; die Orientierungshilfe erklärt weitere Eingaben. Bei fehlendem
WebGL oder Context Loss bleibt die vollständige 2D-Ansicht nutzbar.

Vier zusammenpassende, konkret geprüfte CC0-Modelle illustrieren Schaf, Ziege,
Hausschwein und Biene. **Tiermodelle** und **Animationen** sind unabhängig
schaltbar. Reduzierte Bewegung des Betriebssystems hat Vorrang; dann bleiben
Standbilder sichtbar. Die Modelle bewegen sich am Knoten und laufen nicht
durch das Diagramm. Der gemeinsame Renderer animiert höchstens die aktive und
zwei nahe relevante Klassen, pausiert bei unsichtbarer Ansicht und lädt alles
lokal bei Bedarf. Ein fehlendes Modell beeinträchtigt weder Filter noch
Belegaktionen. [Asset- und Lizenzverzeichnis](sources/ANIMAL_ASSETS.md).

## Aufbau und Pflege

| Ebene | Dateien und Verantwortung |
|---|---|
| Amtliche Originalquellen | `tools/taxonomy_sources/eurostat_animals/`, unveränderte XML/TSV/Definitionen und Downloadmanifest |
| Kleine lokale Ergänzungen | `editorial.json`, eindeutige Beziehungen und Regeln in `eurostat_animals_data.py` |
| Kanonische Maßnahmenbezüge | `data/classification_assertions.json`, referenzierte vorhandene Fakten und Regeln, `data/annotations.json` |
| Kompakter Prüfstand | `data/animal_review.json`, Seitenabdeckung, Maßnahmenkontexte und offene Fälle |
| Generierter Katalog | `web/data/catalog.json` und JSON-Lesekopien; durch den normalen Build erzeugt |
| Darstellung | Gemeinsame Taxonomiemodule, Tieratlas-Layouts und getrenntes Illustrationsmanifest |

Quellenanker enthalten keine zurückgeschriebenen großen Owner-Listen.
Trefferzahlen, Rückverweise, Elternabschlüsse und Darstellungsinstanzen
entstehen beim Aufbau oder zur Laufzeit. Gemeinsame Quellen werden referenziert
und nicht als mehrere vollständige Quellenkopien gepflegt.

```sh
python -m tools.build_taxonomies
python -m tools.build_catalog --verify-pdfs
python -m unittest discover -s tests
npm test
```

Beide normalen Builds verwenden die mitgelieferten Quellen offline. Die
Quellenprüfsummen und die XML-/TSV-Konsistenz werden geprüft. Ein Update der
amtlichen Liste verlangt eine bewusste neue Fassung und Bedeutungsprüfung.
Die fachlichen Prüfungen verifizieren unter anderem Klassenexistenz,
Quellenreichweite, Faktzugehörigkeit, den unveränderten Regelkontext und die
Anwendbarkeit auf jede referenzierte Maßnahmenfassung. Die tatsächlich
durchgeführten Browserprüfungen und verbleibenden Grenzen stehen im
[Prüfbericht](EUROSTAT_PRUEFBERICHT.md).
