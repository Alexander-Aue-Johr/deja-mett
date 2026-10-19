# Prüfbericht: Eurostat – Tierkategorien

Stand der Quellen- und Kontextprüfung: **19. Oktober 2026**. Geprüft wurde der tatsächlich vorliegende Projektbestand, einschließlich seiner bereits vorhandenen Änderungen. Dieser Bericht beschreibt die zusätzliche Tierklassifikation; bestehende CAPRI-, JRC- und JRC-CSP-Entscheidungen sind davon getrennt.

## Ergebnis der fachlichen Erfassung

Der Bestand enthält **458 Maßnahmen-Datensätze und 18 Maßnahmen-PDFs mit zusammen 306 physischen Seiten**. Alle 306 Seiten wurden vollständig als seitenweise Textausgabe gelesen. **49 Seiten** wurden zusätzlich am gerenderten Original geprüft, insbesondere mehrspaltige Merkblätter, Kombinationstabellen, Umrechnungstabellen und Fußnoten. Die Prüfsummen aller 18 Originale entsprechen weiterhin den in [documents.json](../data/documents.json) gespeicherten SHA256-Werten. Die PDFs wurden nicht verändert.

Die Erweiterung ergänzt **261 beleggebundene Tier-Assertions** in [classification_assertions.json](../data/classification_assertions.json). Sie verwenden unmittelbar **17 verschiedene offizielle Eurostat-Codes**. Die vollständige importierte Codeliste enthält **213 Codes**; fehlende Maßnahmenzuordnungen bedeuten für die übrigen Klassen einen Trefferstand von null und kein Entfernen aus der Codeliste.

Von den Tier-Assertions sind 111 exakt abgebildet, 11 ausdrücklich qualifiziert, 138 ohne passende Klassen-ID erhalten und eine wegen einer erst im Einzelfall festzulegenden Tiergruppe offen. Die Zahl der Assertions ist keine Maßnahmenzahl: Eine Maßnahme kann mehrere Aussagen enthalten, und eine gemeinsame Aussage kann für mehrere ausdrücklich anwendbare Maßnahmen gelten. Alle neuen Assertions tragen den Prüfstatus `machine_reviewed`. **Es liegt keine menschliche fachliche Freigabe vor.**

Die 3.809 vorhandenen Assertions der anderen Klassifikationen wurden beim additiven Merge inhaltlich unverändert erhalten. Es kamen nur zwei neue Quellenannotationen hinzu: die beiden physischen Vorkommen derselben Feldhamster-Abschnittsüberschrift in NRW. Die übrigen Tierbelege verwenden vorhandene Annotationen. Der Bestand enthält damit 11.850 Annotationen; die zwei neuen Überschriftsbelege werden gemeinsam wiederverwendet und enthalten keine Maßnahmen-Ownerlisten.

## PDF-Abdeckung

Die Seitennummern in diesem Bericht sind physische PDF-Seiten, beginnend mit 1. Zusätzliche Eurostat-Definitionsquellen und Asset-Unterlagen gehören nicht zu den 18 Maßnahmen-PDFs dieser Zählung.

| Originaldatei | Dokument | Seiten vollständig gelesen | Zusätzlich visuell geprüfte Seiten |
| --- | --- | ---: | --- |
| BY23_27.pdf | doc-01 | 98 | 53–58, 64–65, 75, 79, 82–84, 89, 93–96 |
| BY_07_14v2.pdf | doc-02 | 14 | 6, 8, 11–14 |
| BY_14_20.pdf | doc-03 | 44 | 28, 43–44 |
| BY_14_20_v3.pdf | doc-04 | 48 | 28–30, 32, 37–41, 44, 47 |
| NW_AUM_2015_Konsolidiert_Anlage_1.pdf | doc-05 | 1 | 1 |
| NW_AUM_2015_Konsolidiert_Anlage_2.pdf | doc-06 | 1 | 1 |
| NW_AUM_2015_Konsolidiert_Anlage_3.pdf | doc-07 | 1 | — |
| NW_AUM_2015_Konsolidiert_Anlage_4.pdf | doc-08 | 4 | — |
| NW_AUM_2015_Konsolidiert_Anlage_5.pdf | doc-09 | 1 | — |
| NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf | doc-10 | 25 | — |
| NW_AUM_2023_2027_Anlage_1.pdf | doc-11 | 1 | — |
| NW_AUM_2023_2027_Anlage_2.pdf | doc-12 | 1 | — |
| NW_AUM_2023_2027_Anlage_3.pdf | doc-13 | 4 | — |
| NW_AUM_2023_2027_Anlage_4_Kombinationen.pdf | doc-14 | 1 | — |
| NW_AUM_2023_2027_Stand_2025-04-24.pdf | doc-15 | 22 | 8, 13 |
| Anlage_1_Massnahmen.pdf | doc-16 | 13 | 3–5, 7–9, 13 |
| Anlage_2_Kombinationen.pdf | doc-17 | 1 | — |
| NW_VNS_2023_2027_Stand_2022-12-12.pdf | doc-18 | 26 | — |
| **Gesamt** | **18 PDFs** | **306** | **49** |

Die 13 Maßnahmen-Seiten in doc-16 sind nach Prüfung des vollständig normalisierten Seitentextes auch in doc-18, Seiten 13–25, enthalten. Beide Quellenfassungen wurden gelesen und bleiben als getrennte physische Belege erreichbar; die doppelte Überlieferung erzeugt keine doppelten Maßnahmen-Treffer.

Der kompakte, maschinenlesbare Prüfstand steht in [animal_review.json](../data/animal_review.json). Er bindet die Seitenprüfung an den jeweiligen Dokument-Hash und nennt für jeden der 458 Datensätze genau eine Kontext-Prüfgruppe. Ausführliche temporäre Such- und Leseausgaben sind keine zweite kanonische Datenbasis.

### Maßnahmenkontexte und begrenzte Quellenfassungen

**368 reguläre Maßnahmenkontexte** wurden im bereitgestellten Umfang geprüft. Weitere **90 Kontexte** wurden als `reviewed_available_context_only` geprüft: fünf geplante Platzhalter, zehn externe Programmreferenzen, 74 Editionsreferenzen und ein allgemeiner Programmgruppen-Datensatz. Deren vorhandene Titel, Tabellen oder Teilfassungen sind gelesen; vollständige eigene Detailregelungen liegen dafür im Projekt nicht vor. Aus anderen Ausgaben werden keine fehlenden Tierarten, Besatzwerte oder Bewirtschaftungsregeln ergänzt.

Die Tier-Erfassungszustände lassen sich aus Assertions und Kontextprüfung ableiten:

| Abgeleiteter Zustand | Maßnahmen |
| --- | ---: |
| Mindestens eine abgebildete Klasse und zusätzlich eine nicht abbildbare/offene Nennung | 240 |
| Abgebildete Klassen, ohne zusätzliche nicht abbildbare Nennung | 123 |
| Ausschließlich nicht abbildbare oder offene Tiernennungen | 9 |
| Im bereitgestellten Kontext geprüft, ohne neue sachliche Tier-Assertion | 86 |
| **Gesamt** | **458** |

Diese Zählung verwendet **alle fachlichen Nennungen**, einschließlich ausdrücklich anwendbarer gemeinsamer Meldevorschriften, allgemeiner Programmziele und Ausnahmen. Sie sagt nicht, dass 372 Maßnahmen eine Tierhaltung voraussetzen. Beispielsweise ist die Pflicht, vorhandene Tiere im Viehverzeichnis anzugeben, ein administrativer Bezug unter `other`; sie verlangt keinen positiven Tierbestand. Die Suchsicht „Tierhaltung & Bewirtschaftung“ wählt andere, konkrete Rollen aus.

„Geprüft ohne neue Tier-Assertion“ bedeutet nur, dass die bereitgestellten Aussagen keinen passenden sachlichen Tierbezug ergeben. Bei einer begrenzten Editionsreferenz ersetzt dieser Befund keine Prüfung eines nicht vorhandenen vollständigen Merkblatts.

## Quellenfassung und fachliche Abbildung

Verwendet wird die offizielle maschinenlesbare Fassung **ESTAT:ANIMALS(7.0)**, nicht der ältere Eionet-Spiegel. Codes bleiben unverändert und erhalten eindeutige IDs wie `eurostat:animals:A4100`. Herkunft, Originalbezeichnungen, Übersetzungen, Definitionen und lokale Beziehungen sind in den Quellenmetadaten der Taxonomie getrennt dokumentiert. Die Anwendung und der reguläre Katalogaufbau verwenden die lokal gespeicherte Quelle.

Primärquellen sind die [offizielle SDMX-Codeliste ANIMALS 7.0](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/ANIMALS/7.0), das [Eurostat-Glossar zum grazing livestock density index](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:Grazing_livestock_density_index) und das [IFS-Handbuch 2020](https://ec.europa.eu/eurostat/en/web/products-manuals-and-guidelines/-/KS-GQ-20-009). Der [Eionet-Einstieg](https://dd.eionet.europa.eu/vocabulary/eurostat/animals/view) dient dem Vergleich. Suchaliase lösen keine fachliche Gleichsetzung aus.

### Raufutterfresser und A0011

Eine ausdrückliche Raufutterfressernennung erhält A0011 nur mit einer sichtbaren Qualifikation. Eurostats Glossar nennt Rinder, Schafe, Ziegen und Equiden. Der alte NRW-Umrechnungsschlüssel enthält darüber hinaus gehaltenes Damwild und Rotwild. Die programmspezifische RGV-Gruppe ist daher nicht mit der Eurostat-Gruppe gleichzusetzen. Für die bayerischen Förderbegriffe ist eine vollständige Definitionsdeckung im mitgelieferten Zusammenhang ebenfalls nicht nachgewiesen.

Die Zuordnung bleibt auf der genannten Gruppenebene. Eine Gruppenklasse erzeugt keine ausdrückliche Schaf-, Ziegen- oder Rindernennung. Ein reiner GV-, GVE- oder RGV-Wert erzeugt überhaupt keine Artenliste. Einheiten und Bezugsflächen werden nicht umgerechnet oder vereinheitlicht.

### Merkmale spezifischer Klassen

Altersbereiche werden nur dann als spezifische Klasse abgebildet, wenn der gesamte Quellenbereich deren Definition erfüllt. Rinder unter sechs Monaten passen beispielsweise in die weitere Klasse der unter einjährigen Rinder; die engere Quellenaltersgrenze bleibt als Qualifikation erhalten. Der Bereich sechs Monate bis zwei Jahre wird nicht in eine einzelne unpassende Altersklasse gezwungen.

Die Prüfung des IFS-Handbuchs, Abschnitt 3.1.4.2.3, physische Seite 170, hat eine wichtige Präzisierung ermöglicht: A4110K enthält ausdrücklich bereits abgelammte sowie ausgemusterte Mutterschafe. Der Fachbegriff „Mutterschaf“ ist daher für diese Klasse geeignet; eine aktuelle Deckung, Trächtigkeit oder Milchproduktion wird nicht ergänzt. „Mutterziege“ wird auf A4210KB, bereits gezickelte Ziegen, abgebildet. Damit wird auch der missverständliche UND-Wortlaut der Sammelkategorie A4210K vermieden. Der gemeinsame Mindestbestand bei A27 bleibt eine gemeinsame Schaf-/Ziegen-Anforderung und wird nicht in zwei getrennte Mindestbestände umgedeutet.

„Rinder“ allein wird nicht in Milchkühe, Fleischrinder oder weitere Produktionsgruppen zerlegt. Die Begriffe „Milcherzeuger“ und „Heumilch“ liefern allein keine konkrete Tierart oder Rasse.

### Bekannte Abdeckungslücken

Die globale Beschreibung der Original-Codeliste schließt nicht domestizierte Tiere aus, soweit sie nicht in Gefangenschaft gehalten oder aufgezogen werden. Deshalb werden freilebende Wiesen- und Feldbrüter, Feldhamster, Biber, Kormorane sowie nicht als gehalten belegte Bienen und andere Wildtiere mit `class_id: null` erhalten. Wildvögel werden nicht zu landwirtschaftlichem Geflügel. Gehaltenes Dam- und Rotwild im ausdrücklich landwirtschaftlichen Umrechnungsschlüssel hat einen anderen Quellenkontext und kann mit der passenden Hirschklasse abgebildet werden.

Fische, einzelne Fischarten und Aquakulturen sind ebenfalls keine passend abbildbaren Klassen dieser Codeliste. Die Aussagen zu Karpfen, Schleien, Koikarpfen, Goldorfen, Raubfischen, Grasfischen, Fischbesatzverzicht, Abfischen und Angelverbot bleiben dennoch mit Originalbeleg, Rolle und Bedeutung gespeichert. Es wird kein erfundener Fischcode und keine sachlich unpassende Restklasse verwendet.

„Huf- und Klauentiere“ als Festmistherkunft wird als lokaler fachlicher Sammelbegriff ohne erzwungenen Eurostat-Code erhalten. Der Begriff „Fleischknochenmehl“ erlaubt ebenfalls keine Ableitung einer konkreten Tierart.

## Zuordnungs- und Facettenmodell

Die kanonische Dateneinheit ist die vorhandene Classification-Assertion mit der additiven Relation `animal_reference` und einem kleinen `animal_context`. Die eigene Modellfassung ist `animal_model_version: 1.0.0`; Maßnahmenversionen werden deswegen nicht geändert.

| Dimension | Kanonische Abbildung |
| --- | --- |
| Tierklasse und Fassung | `class_id`, `taxonomy_version`; bei einer Lücke bleibt die ID null |
| Konkreter Maßnahmenkontext | `measure_ids`, vorhandene `requirement_id`, gegebenenfalls `fact_id` |
| Rolle | Haltung, Bewirtschaftung, Besatzanforderung, Nutzungsart, Prämienvariante, Berechnung, Betriebsmittelherkunft, Naturschutzziel oder sonstiger Bezug |
| Bedeutung | Vorhandene passende Faktenmodalität; expliziter Kontextwert nur bei einer anderen Aussagefunktion, etwa Förderfähigkeit, Ausnahme oder beschreibendem Ziel |
| Geltungsbereich | Maßnahme, Betriebszweig, Fläche, Variante, Nutzungsart, Zusatzoption, gemeinsamer Abschnitt oder Anlage |
| Anwendbarkeit | Bestehende direkte, geerbte oder gemeinsame Anwendbarkeit; keine Vererbung allein aus gemeinsamer PDF oder Kombinierbarkeit |
| Evidenz | Ausdrückliche Nennung, geprüftes Fachsynonym, ausdrücklich verbundener Kontext oder unsichere Abbildung |
| Prüfergebnis | `mapping_status` getrennt von `review_status` |
| Bedingungen und Alternativen | Vorhandener `rule_context`; zusätzlich gegebenenfalls `conditional` und eine knappe belegte Qualifikation |
| Mengen, Zeiten, Einheiten | Bleiben an bestehenden Fakten; zulässige weitere Fakten werden ausschließlich über überprüfte Verbindungen referenziert |
| Quellen | Vorhandene Annotationen; nur fehlende notwendige Überschriftsbelege werden klein ergänzt |

Die neuen Tier-Assertions wurden nicht als Kopie der Mengen, Fristen oder Regeln aufgebaut. Bei wenigen alten automatischen Fakten passt die erfasste Aktion nicht zum zu klassifizierenden Satz. Beispielsweise war ein Lerchenfenster-Auszahlungssatz als Düngeraktion strukturiert und ein allgemeiner Fleischknochenmehl-Absatz mit einem Entwässerungsfakt verknüpfbar. Die Tier-Assertion referenziert dort den ursprünglichen Absatz ohne den sachfremden Fakt; die alten Fakten werden im Rahmen dieser Erweiterung nicht verändert. Auch eine Terminmeldung wird nicht als Abfischpflicht ausgegeben.

Die Suchsichten sind Regeln in [classification_filter_policy.json](../data/classification_filter_policy.json), keine weitere manuell gepflegte Wahrheit. „Tierhaltung & Bewirtschaftung“ umfasst die konkret passenden Haltungs-, Bewirtschaftungs-, Besatz- und Tierhaltungsvarianten. „Weitere fachliche Bezüge“ umfasst unter anderem Nutzcodes, Umrechnung, Düngerherkunft, Naturschutzziele und administrative Bezüge. Lerchenfenster bleiben auch bei einer Prämienregel ein Naturschutzziel. „Alle Nennungen“ umfasst beide Sichtbereiche einschließlich Verboten und Ausnahmen.

Mehrere Werte innerhalb einer Facette gelten als ODER, unterschiedliche Facetten als UND. Klasse und Facetten müssen von **derselben Assertion** getragen werden. So kann eine Schaf-Erlaubnis nicht mit einem Rinderverbot zu einem Schaf-Verbot kombiniert werden. Die taxonomische Wahl „nur direkt“ beziehungsweise „mit Unterklassen“ ist davon unabhängig.

## Fachliche Abnahmeszenarien

Die folgenden Befunde wurden am jeweiligen Quellenkontext geprüft. Die späteren technischen Tests prüfen ihre unveränderte Verarbeitung in Modell, Filtern und Oberfläche.

| Fall | Quelle | Erhaltene Aussage |
| --- | --- | --- |
| K10 | doc-01, S. 64 | A0011 als qualifizierte verbindliche Besatzanforderung; getrennt davon A4100 als förderfähige Sommerweiden-Nutzungsart. Keine allgemeine Schafhaltungspflicht. |
| B20/B21, 2015 | doc-04, S. 28 | Gruppen-Mindestbesatz und Wanderschaf-Nutzcode sind getrennte Aussagen. |
| B40, 2015 | doc-04, S. 32 | Wanderschaf-Sommerweide als Nutzungsart; kein aus B20/B21 übernommener Mindestbesatz. |
| A24 / B30 / K18 | doc-02, S. 6; doc-04, S. 30; doc-01, S. 65 | Mahd ODER Hüteschafhaltung; daneben gesonderte Beschränkung anderer Beweidung und ausdrücklich genannter Rinder. Projektgebietsausnahmen bleiben bedingt. |
| A32 | doc-02, S. 8 | Traditionelle Hüteschafhaltung ist ausdrücklich erlaubt und als Schafbezug auffindbar. |
| A27 | doc-02, S. 6 | Schafe/Ziegen als Bewirtschaftungsalternativen; gemeinsamer Muttertier-Mindestbestand mit spezifisch belegten Reproduktionsgruppen. |
| NRW-Umrechnung 2015 | doc-05, S. 1; Verweis doc-10, S. 7 | Die Tabellenarten einschließlich gehaltenem Dam- und Rotwild dienen der Berechnung bei der ausdrücklich verbundenen Maßnahme. Keine Haltungspflicht aller Arten. |
| NRW-Umrechnung VNS 2023 | doc-16, S. 13; doc-18, S. 25 | Gemeinsam referenzierte Tabelle für 13 ausdrücklich anwendbare Maßnahmen. Ziegen hier ohne die Altersgrenze der älteren NRW-Fassung. |
| P12/P22 | doc-01, S. 75/79 | Huf-/Klauentier-Festmist als Herkunft eines ausgenommenen Düngemittels; keine betriebliche Tierhaltungspflicht. |
| Geflügelmist | doc-16, S. 7–8; doc-18, S. 19–20 | Input-Verbot nur in der jeweiligen Extensivierungsstufe 1; kein Geflügelhaltungs- oder Beweidungsverbot. |
| Ökolandbau | doc-01, S. 63; doc-02, S. 5; doc-04, S. 28 | Bienen und Aquakulturen sind Ausnahmen der gesamtbetrieblichen Regel. Bienenhaltung wird nicht verlangt. |
| Blühflächen | insbesondere doc-01, S. 69–72; doc-02, S. 9; doc-04, S. 31–33 | Bienen, Nützlinge und Wildtiere als Nutznießer; keine erzwungene Nutztierklasse für freilebende Tiere. |
| Feldhamster | doc-16, S. 3–5; doc-18, S. 15–17 | Die Abschnittsüberschrift gilt für die neun benannten Hamster-Pakete. Das davor stehende Paket 5042 wird nicht hineingezogen. |
| NRW 5500 | doc-16, S. 9; doc-18, S. 21 | Ziegen als tatsächlich eingesetzte Bewirtschaftungstiere einer Zusatzleistung, nicht als geschützte Zielart. |
| G45 / R05 | doc-01, S. 84 | Fischbesatzverzicht und Angelverbot bleiben als nicht abbildbare Tiernennungen sichtbar; keine Fischproduktion unterstellt. |
| R04 / U04 | doc-01, S. 84; doc-04, S. 41 | Aussetzen des Abfischens innerhalb der Zusatzoption; kein positiver Abfischbefehl aus einem bloßen Dauerfakt. |
| B58 | doc-04, S. 47 | Karpfen-/Schleien-Besatz nach gemeinsamer Alters- und Regionsbedingung, Mischbesatz, natürliche Nahrung und Sonderjahre bleiben getrennt. Kormoranschäden sind ein Ausnahmebeispiel und kein Geflügelbestand. |
| K12 / B50 | doc-01, S. 64; doc-04, S. 34; doc-03, S. 44 | Keine Tierart oder Rasse allein aus Heumilch oder Milcherzeuger. Ein ausdrücklich benannter alternativer Raufutterfresser-Basiskontext bei B50 bleibt als solcher bedingt. |
| Trichogramma | doc-01, S. 70 | Gezüchtete, gezielt eingesetzte Nützlinge werden fachlich als Insekten außer Bienen aufgelöst; die vorhandenen Mengen und Ausbringungsalternativen bleiben an den Fakten. |
| Fehlertreffer und Namen | Mehrere allgemeine Abschnitte und Pflanzenlisten | Wirtschaft, Schafgarbe, Raufuttergemenge, Saumstreifen und Muli als Transportgerät erzeugen keine Tierart. Gesetzestitel und „Rettet die Bienen“ werden als beiläufige Namen getrennt dokumentiert. |

Beispielhafte stabile Assertion-IDs: K10-Mindestbesatz `cla-eurostat-efdc10b8b64f4a13`, K10-Wanderschaf-Nutzcode `cla-eurostat-c199c2afe5e7019f`, B40-Wanderschaf-Nutzcode `cla-eurostat-635208c3c3b39dbe` und A32-Hüteschaf-Erlaubnis `cla-eurostat-bbfe07d32cc0291a`. Die kanonische JSON-Navigation muss diese gespeicherten Objekte zeigen, keine erzeugte Maßnahmen-Sammelliste.

## Offene Kontexte und praktische Grenzen

**Historische Kamelartige:** Später beigefügte Kombinationstabellen in doc-01, Seiten 54 und 96, nennen Kamelartige bei H31/F31. Das eigene Merkblatt 2015, doc-04 Seite 39, nennt sie dort nicht. Die vorhandene Maßnahmenfassung 2015 erhält deshalb keine aus der späteren Tabelle übernommene Kamelartigen-Zuordnung. Ein editionsgleicher Nachweis bleibt offen. Die aktuellen G31/D31-Aussagen nennen Kamelartige ausdrücklich und sind davon unabhängig erfasst.

**NRW 5200:** Die konkrete Weidetierart und der Besatz werden im Einzelfall festgesetzt. Eine Art wird nicht erfunden. Der globale Umrechnungsschlüssel wird ohne entsprechenden Anwendungsnachweis nicht pauschal zusätzlich auf dieses Paket ausgedehnt.

**Nicht mitgelieferte Detailfassungen:** Die 90 begrenzten Referenz-, Gruppen- und Platzhalterkontexte bleiben entsprechend gekennzeichnet. Das Lesen sämtlicher vorhandener PDF-Seiten schließt diese externe Quellenlücke nicht.

Bekannte Abdeckungslücken der gewählten Eurostat-Codeliste sind keine ungelesenen Seiten. Die Tiernennung ist erfasst; nur die passende Eurostat-Klasse fehlt. Ein Treffer dieser Suche ist keine automatische Aussage über die gesamte Förderfähigkeit eines konkreten Betriebs.

## Technische und visuelle Abnahme

Die folgende Abnahme wurde am implementierten Projekt ausgeführt. Der [kompakte technische Bericht](qa/eurostat/browser-report.json) enthält die einzelnen Browserprüfungen, tatsächliche Assertion-IDs, Quellenrechtecke, Browserfassung und die Grenzen des Testaufbaus.

| Ausgeführte Prüfung | Ergebnis |
| --- | --- |
| Katalogaufbau mit `python -m tools.build_catalog --verify-pdfs` | Bestanden; 458 Maßnahmen, 2.408 Auflagen, 11.850 Annotationen; alle 18 PDF-Prüfsummen unverändert |
| Vollständiger Python-Lauf `python -m unittest discover -s tests` | **192 bestanden**, keine Fehler oder übersprungenen Tests; `jsonschema` war für diesen Entwicklungsprüflauf verfügbar |
| Vollständiger JavaScript-Lauf `npm test` | **344 bestanden**, keine Fehler oder übersprungenen Tests |
| Neue quellenbezogene Fachregressionen | **25 bestanden**; reale Assertions, PDF-Seiten, Fakten, ODER-/Ausnahmeregeln und Anwendbarkeiten |
| Eurostat-Quellen- und Graphprüfungen | **12 bestanden**; Originalcodes, Sprachfassungen, relationale Herkunft und erreichbare Quellenregistrierung |
| Tierfilter und Quellenaktionen im tatsächlichen Browser | **15 bestanden** |
| Integrierter Tieratlas im tatsächlichen Browser | **20 bestanden** |
| Ergänzende Browserabnahme von Prüfstand, offenen Fragen und Relationstexten | **8 bestanden** |
| JSON-Schema der neuen Tier-Assertions und des Prüfstands | Keine Fehler |

Die Browserläufe verwendeten **Chromium 155.0.8059.84**, WebGL2 und ANGLE SwiftShader. Die Testskripte bedienen die wirklichen Filter, Dialoge und Quellenaktionen der Anwendung. Die Filterabnahme vergleicht Matrixachsen, Regellisten und vollständigen CSV-Download mit denselben eindeutigen Maßnahmen-IDs. Mehrfachauswahl, Aussagebindung, direkte Zuordnung gegenüber Unterklassen, URL-Neuladen und eine tatsächlich trefferlose Klasse A6011 wurden geprüft. Die CSV bleibt bei elf kurzen Spalten.

Die K10-PDF-Aktion hat **doc-01, physische Seite 64**, tatsächlich gerendert und die zwei gespeicherten Quellenanker in **vier Rechtecken** markiert. Die JSON-Aktion öffnet die kanonische Assertion `cla-eurostat-c199c2afe5e7019f` unter `/assertions/3809`; die zusätzliche Kontextaktion führt zum gespeicherten Feld `animal_context`. Auch eine Fischverbots-Aussage mit `class_id: null` wurde über den Filter erreicht und kanonisch geöffnet.

Die Atlasabnahme prüft den Erhalt von Klasse, Diagrammvorkommen, Sprache, Informationsumfang, Maßnahmenkontext und gewähltem Beleg beim Ansichtswechsel. Die tatsächlichen lokalen GLBs für Schaf, Ziege, Schwein und Biene wurden geladen und angezeigt. Die laufenden Mixer spielen ausschließlich den benannten Clip `idle`; Angriff, Tod und Laufen werden nicht gestartet. Ausschalten von Animationen, reduzierte Bewegung, Stillmodelle, Dialogschließung, Modell-Ladefehler, fehlendes WebGL und Context Loss wurden geprüft. Fehler der Illustration lassen die fachlichen Inhalte und Quellenaktionen erreichbar.

Die ergänzende Prüfstandsabnahme hat auch die JSON-Pfade der beiden offenen Fragen und ihre PDF-Kontexte tatsächlich geöffnet: NRW 5200 in doc-16 Seite 9 sowie doc-18 Seite 21, F31 in doc-01 Seite 96. Die jeweils zwei Quellenrechtecke wurden gerendert. Eine begrenzte E22-Fassung öffnet die passende Kontextgruppe; die Methodikkarte öffnet den gesamten gespeicherten Prüfstand. Überschneidung und Zählobjekt sind für A6011 beziehungsweise A6710R mit deutschen Beziehungstexten sichtbar.

In den drei Browserläufen mit zusammen **43 bestandenen Prüfungen** traten **keine unbehandelten JavaScript-Fehler und keine externen Laufzeitanfragen** auf. Atlas- und Prüfstandslauf protokollierten außerdem keine fehlerhaften HTTP-Antworten. Kleine Fenster und Tastaturbedienung wurden tatsächlich bedient. Die 150-Prozent-Prüfung verwendet entsprechende CSS-Fenstergröße und Pixeldichte; sie ist keine Betätigung eines physischen Browser-Zoommenüs. Der Sichtbarkeitstest betätigt den realen `visibilitychange`-Handler mit kontrolliertem `document.hidden`, weil Headless-Chromium Hintergrundtabs nicht zuverlässig als verborgen meldet. Eine Hardware-, Touchgeräte- oder vollständige Browsermatrix wurde nicht durchgeführt.

### Bereits vorhandene Abweichungen des Gesamtschemas

Die zusätzlich ausgeführte vollständige Draft-2020-12-Prüfung des gesamten Katalogs ergibt **137 bereits vorhandene Abweichungen**. Ein Vergleich gegen die ursprünglichen Dateien im Export reproduziert exakt dieselben Fehlerpfade und Meldungen: 109 ältere Kontextpräfixe ohne das vom Schema noch verlangte `original_requirement_id`, 25 Präfixe ohne `relation`, zwei alte Subjektwerte als Zeichenkette statt Objekt und eine bestehende Annotation mit leerer erzeugter Ownerliste.

Diese Altbefunde wurden nicht durch Änderungen an bestehenden Auflagen oder Quellen „bereinigt“. Die neue Tierklassifikation fügt **keinen Gesamtschemafehler** hinzu; ihre Assertions, Vokabulardaten und der neue Prüfstand entsprechen den erweiterten Schemata. Die regulären Katalog-, Referenz-, Anwendbarkeits- und Erreichbarkeitsprüfungen bestehen. Die Unterscheidung zwischen erfolgreichen projektspezifischen Prüfungen und dem bekannten älteren Gesamtschema-Konflikt bleibt ausdrücklich dokumentiert.

### Reproduktion

Nach dem regulären Katalogaufbau und Start eines lokalen Servers für `web/`:

```sh
python -m tools.build_taxonomies
python -m tools.build_catalog --verify-pdfs
python -m unittest discover -s tests
npm test
node tools/check_animal_filters_browser.mjs --url http://127.0.0.1:8765 --output /tmp/animal-filter-qa
node tools/check_animal_atlas_browser.mjs --url http://127.0.0.1:8765 --output /tmp/animal-atlas-qa
```

Die Browserprüfungen benötigen Playwright und einen aktuellen Chromium-Browser. Ein ausdrücklich gewähltes Browserprogramm kann über `PLAYWRIGHT_CHROMIUM_EXECUTABLE` angegeben werden; zusätzliche Startargumente können als JSON-Liste über `ATLAS_CHROMIUM_ARGS_FILE` bereitgestellt werden. Diese Entwicklungswerkzeuge sind keine Laufzeitabhängigkeit des Dashboards. Die lokal mitgelieferte PDF.js-Fassung verwendet moderne Browser-APIs; der erste Prüfversuch mit Chromium 133 scheiterte an dessen fehlendem nativen `Uint8Array.toHex`. Die endgültige PDF-Abnahme lief mit der nativen API in Chromium 155, ohne Polyfill oder Änderung des vorhandenen PDF-Viewers.

### Tatsächliche Bildschirmaufnahmen

- [2D: Schafklasse mit K10-Nutzcodekontext](qa/eurostat/eurostat-animals-2d-k10.png)
- [3D: dieselbe Schafklasse, Modell und derselbe Belegkontext](qa/eurostat/eurostat-animals-3d-k10.png)
- [3D: räumlicher Überblick der sieben Atlasbereiche](qa/eurostat/eurostat-animals-3d-overview.png)
- [K10: gerenderte PDF-Seite und kanonische Quellenaktion](qa/eurostat/eurostat-k10-pdf-json.png)

## Erhaltung des Ausgangsstands und Änderungspaket

Die Arbeitsbasis ist der tatsächlich hochgeladene SCE-Export mit **636 Projektdateien**. Jede Originaldatei wurde gegen Größe und SHA-256 aus dem unverändert beibehaltenen `request.json` geprüft. Das mitgelieferte Git-Metadokument nennt Branch `main`, Commit `2e0bf590bfd1aefd94dd60c4d92ad72ff2dff3d0` und zum Exportzeitpunkt keine staged, unstaged, untracked oder konfliktbehafteten Änderungen. Es lag kein bearbeitbares Git-Repository vor; es wurde kein Commit, Reset, Checkout oder Push ausgeführt. Entscheidend für den Patch ist der exportierte Arbeitsstand, nicht eine rekonstruierte ältere Repositoryfassung.

Alle **458 Maßnahmen-Dateien**, `requirements.json`, `requirement_applicability.json` und `documents.json` sind byteidentisch zur Ausgangsbasis. Alle bisherigen **3.809 Assertions**, **11.848 Annotationen**, die drei alten Taxonomien einschließlich Quellen, sämtliche sechs bisherigen Vokabularbereiche und die **814 bisherigen Filterpolicy-Kategorien** sind semantisch exakt erhalten. Änderungen unter den bereits vorhandenen kanonischen Daten beschränken sich auf die fünf additiv erweiterten Klassifikations-, Taxonomie-, Vokabular-, Policy- und Annotationsdateien. `animal_review.json` kommt als kompakter Prüfstand hinzu. Maßnahmenversionen bleiben unverändert.

Die 18 Original-PDFs waren nicht als Binärdateien im SCE-Export enthalten. Sie wurden für die Quellen- und Browserprüfung aus dem vorhandenen früheren Projektarchiv wiederhergestellt und mit dem ursprünglichen Dokumentregister verifiziert. Das Änderungspaket führt sie ebenso wenig als neue Dateien mit wie wiederhergestellte bestehende UI-Bilder, CAPRI-Abbildungen oder Deploymentbeispiele.

`sce-patch.zip` wird mit dem unveränderten mitgelieferten `build_patch.py` und den Original-Baselineprüfsummen mechanisch erzeugt. Es enthält ausschließlich geänderte beziehungsweise tatsächlich neue Featuredateien, keine Löschoperation, keine zweite Vollkopie des Katalogs, keine temporären Browserprogramme und keinen ausführbaren Importhook. Die generierten Dateien unter `web/data/` entstehen wie bisher beim lokalen Katalogaufbau.
