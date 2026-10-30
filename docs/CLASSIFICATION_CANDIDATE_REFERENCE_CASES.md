# Referenzfälle für die Klassifikationskandidatensuche

Stand: 30.10.2026. Das Prüfset liegt in
`tests/fixtures/classification_candidate_cases.json`. Es wurde vor dem Betrachten
von Modellresultaten ausgewählt. Bestehende Klassifikationsassertions wurden
weder als Referenzurteil gelesen noch in erwartete Suchtexte übernommen.
Die Auswahl hängt ausschließlich vom gelieferten Projektstand ab.

## Umfang und Bedeutung

Das Set enthält **24 Suchfälle für 21 verschiedene Zielobjekte**: 23 Faktsuchen
und eine Suche nach einem noch unstrukturierten Anforderungstext. Derselbe Fakt
wird in drei Fällen zusätzlich in einem anderen System abgefragt. Keine
Zielobjekt-ID kommt sowohl in Entwicklung als auch in Holdout vor.

| Teilmenge | Fälle | Positive Fälle mit zugänglicher Primärreferenz | Ohne eindeutigen Zielcode | Separater Zusatzfall |
| --- | ---: | ---: | ---: | ---: |
| Entwicklung | 12 | 9 | 3 | 0 |
| Holdout | 12 | 10 | 1 | 1 |
| Gesamt | 24 | 19 | 4 | 1 |

Die 19 positiven Hauptfälle verteilen sich auf JRC (15) und CAPRI (4).
Insgesamt werden JRC in 17, CAPRI in 5, Eurostat in 1 und JRC-CSP in 1 Fall
abgefragt. Die kanonischen Modalitäten sind Pflicht (7), Verbot (5), Bedingung
(5), Erlaubnis (2), Ausnahme (2), Definition (1) und Zahlungsfolge (1); ein
Anforderungstext hat keine strukturierte Modalität. Wiederholungen desselben
Fakts in einem anderen System sind hierbei mitgezählt.

Ein akzeptierter Zielcode bedeutet **fachlich begründeter Kandidat zur Prüfung**.
Er bestätigt weder eine kanonische Zuordnung noch eine positive Praxispflicht.
`candidate_detail_only` bezeichnet besonders Fälle, in denen nur ein
modalitätsgebundener, rollenbezogener oder thematischer Detailbezug begründet
ist. Bei D05 bleibt beispielsweise die Festmist-Ausbringung eine Ausnahme;
die Originaldefinition von F421 beschreibt ausdrücklich eine angeforderte
Ausbringung. Diese Abweichung muss der prüfende LLM berücksichtigen, ohne den
Themenkandidaten vorab zu entfernen.

## Quellenprüfung

Die folgenden **vorhandenen Original-PDFs** wurden direkt mit PyMuPDF gelesen.
Die tatsächlichen SHA-256-Werte und Seitenzahlen stimmen mit dem gelieferten
Dokumentregister überein. Alle Seitenangaben sind physische PDF-Seiten.
Es wurden keine PDFs kopiert oder zusätzliche Quellendownloads angelegt.

| Originaldatei unter `sources/pdf/` | Gelesene relevante Seiten | Verwendung |
| --- | --- | --- |
| `doc-supp-he-halm2-richtlinie-2025.pdf` | 17–19 | D.1-Fördergegenstand, Festmistausnahme, Boden-/Wasserregeln, jährliche Nutzungsalternativen und Teilflächenausnahme |
| `doc-supp-sh-vns-rastplaetze-2026.pdf` | 1 | Duldung freilebender Zugvögel und Mähweide-Zeitgrenze |
| `doc-supp-sh-vns-wertgruenland-2026.pdf` | 2 | Verbot der Entwässerungsintensivierung |
| `doc-supp-sh-vns-rl-halligprogramm-2026.pdf` | 9 | Antragsfrist als administrativer Negativ-/Abgrenzungsfall |
| `doc-supp-bw-ga-2026.pdf` | 70 | Milchkühe aktiver Milcherzeuger, Sommerweideprämie G1.1 |
| `doc-th-kulap-2022-erstfassung-2023.pdf` | 14, 16, 18, 19 | Rotmilanschutz, Mahd-Biotopgrünland, Hüteschafhaltung und Ganzjahresbeweidung; Erstfassung, keine spätere Änderung unterstellt |
| `doc-supp-csp-methodology.pdf` | 18–19, 24, 28, 31, 46–48, 52–53, 55–57, 62–63 | Originaldefinitionen und notwendige Abgrenzungen der JRC-Klassen sowie Kontext der Extra-Labels |

Die JRC-Tabellen auf S.46, 47, 56 und 57 wurden zusätzlich gerendert und visuell
kontrolliert, ebenso HALM S.18 und Thüringen S.16. Das sichert insbesondere
Spaltenzuordnung und Seitenfortsetzung bei G221 und G223. Die anderen genannten
Stellen wurden als Original-PDF-Text mit ihrem umgebenden Abschnitt gelesen.
Die im Fixture gespeicherten Auflagenzitate stammen aus den kanonischen
Annotationen; ihre Aussagen wurden mit diesen Originalseiten verglichen.
Annotationen allein sind kein unabhängiger Beweis.

Für CAPRI wurden die tatsächlichen HTML-Tabellenzeilen aus
`tools/taxonomy_sources/capri_evidence/annex_code_lists.html.txt` gelesen:
REGIO-Zeilen, SPEL-Aktivitäten, Supply-Aktivitäten und Landnutzungsaggregate.
Das zugehörige Manifest dokumentiert die Original-URL, Stand 07.11.2022 und
Abruf vom 19.10.2026. Die Codes und Tabellenrollen bleiben getrennt.
Die ausgewählten CAPRI-Zeilen enthalten überwiegend **nur Originalbezeichnungen**,
keine ausführlichen Definitionen. Entsprechend steht im Fixture
`definition_status: official_label_only`; eine Definition wurde nicht ergänzt.

Der Eurostat-Negativfall wurde gegen die **Original-SDMX-Datei**
`tools/taxonomy_sources/eurostat_animals/animals.sdmx.xml`,
ESTAT:ANIMALS(7.0), geprüft. Die englische Gesamtbeschreibung schließt nicht
 domestizierte Tiere aus, sofern sie nicht in Gefangenschaft gehalten oder
aufgezogen werden. Der nicht exportierte IFS-2020-Vollbericht wurde nicht
benötigt und nicht als geprüft bezeichnet.

Für **H09/JRC-CSP** ist nur die vom Institut bereitgestellte Codeliste
`docs/sources/jrc_csp_institut_v10_4.json` vorhanden. Sie nennt SHGT als
„Sheep and goats“ und verweist auf die XLSX-Version 3 vom 23.09.2025.
Die Original-XLSX wurde nicht mitgeliefert und nicht geprüft. Der vorhandene
JRC-Bericht S.63 erklärt Tier-Extra-Labels, bestätigt aber nicht den konkreten
SHGT-Code dieser späteren Datei. H09 trägt deshalb
`primary_reference_verified: false` und bleibt außerhalb der Hauptkennzahl.

Ausgeführte Prüfoperationen waren `pymupdf.open(...).get_text()`,
`get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25))`, visuelle Kontrolle der sechs
PNG-Seiten, SHA-256-Berechnung mit `hashlib.sha256(...).hexdigest()` und
Abgleich mit `data/documents.json`. Zusätzlich wurden die kurzen JRC-Zitate
im Fixture mit dem Text der angegebenen Originalseiten verglichen
(Unicode-/Leerraumnormalisierung). Alle 20 unterschiedlichen referenzierten
JRC-Klassen und die Klassifikations-Einleitung wurden dort gefunden.
Die Bilder und Prüfhilfen sind temporäre Arbeitsmittel, keine Patchbestandteile.

## Festgelegte Fälle

Die vollständigen Fakten-/Anforderungs-IDs, Annotationen, Quellenfingerabdrücke,
Originalbelege, Definitionsevidenz und Prüffragen stehen im JSON-Fixture.
Die folgende Übersicht verwendet dessen stabile Fall-IDs.

| Fall | Thema | Akzeptierte Suchziele | Entscheidende Grenze |
| --- | --- | --- | --- |
| D01 | HALM jährliche Mahd als Nutzungsalternative | JRC G21 | ODER-Zweig; Zeitfenster innerhalb einer Pflicht ist nicht bloß G221 |
| D02 | Rastplätze: Mahd ab 21.06. zulässig | JRC G221 | Erlaubnis/Zeitbeschränkung, keine aus dem Satz ableitbare Mindestmahdpflicht |
| D03 | HALM neue Entwässerung verboten | JRC W172 | Bestand darf unterhalten werden; nicht W171 |
| D04 | HALM Unterhaltung vorhandener Einrichtungen erlaubt | JRC W173 als Detail | Erlaubnis, keine Unterhaltungspflicht |
| D05 | HALM Festmist als Ausnahme | JRC F421 als Detail | Keine Ausbringungspflicht; nicht Gülle/F422 |
| D06 | Huf-/Klauentiere als Mistquelle | Kein eindeutiger CAPRI-Tiercode | Herkunft des Betriebsmittels belegt keine Tierhaltung |
| D07 | Duldung rastender Wildvögel | JRC Z18 | Keine Nest-/Nistkastenanlage aus Duldung ableiten |
| D08 | Dieselben freilebenden Vögel | Kein bestätigter Eurostat-Tiercode | Wildtiere außerhalb des beschriebenen Haltungs-/Gefangenschaftskontexts |
| D09 | HALM Beregnungsverzicht | JRC W141 | Vollverzicht statt bloßer Mengenbegrenzung W142 |
| D10 | HALM Dauergrünland | CAPRI REGIO GRAS; Landnutzungsaggregat GRAS | Gleichnamiges Supply-GRAS bedeutet „Graze and grazing“ |
| D11 | FAKT Milchkühe aktiver Milcherzeuger | CAPRI REGIO DCOW; Supply DCOW; SPEL MILK | REGIO MILK bezeichnet Milch als Produkt |
| D12 | Halligprogramm: Antragsfrist | Kein eindeutiger JRC-Praxiscode | Verwaltungsdatum ist kein Mahdtermin |
| H01 | Thüringen: Erstnutzung durch Mahd | JRC G21 | Mahdpflicht bleibt trotz benachbarter Ruhezeit bestehen |
| H02 | Thüringen: maximal zwei Schnitte | JRC G222 | Obergrenze auf optionalem 20-Prozent-Mahdanteil |
| H03 | Thüringen: mindestens zehn Prozent Schonfläche | JRC G223 | Teilfläche; G23 setzt ganze Parzelle voraus |
| H04 | Wertgrünland: Entwässerung nicht intensivieren | JRC W172 | Kein belegter vollständiger Unterhaltungsstopp |
| H05 | Thüringen: Pflanzenschutzverzicht | JRC P21X | UNB-Ausnahme erhalten; räumliche/zeitliche Reichweite prüfen |
| H06 | Thüringen: Luzerne, Klee oder Kleegras | JRC R121 | Kulturwahl, keine aus der Alternative ableitbare Fruchtfolge |
| H07 | Thüringen: wendende Bodenbearbeitung verboten | JRC G25 | Grünland-Umbruchverbot, nicht ackerbauliche Direktsaat/S12 |
| H08 | Thüringen: Schafe/Ziegen als realer Betriebsbestand | CAPRI REGIO SHGO | Keine unbelegte Mast-/Milchspezialisierung |
| H09 | Derselbe Betriebsbestand | JRC-CSP SHGT, nur Zusatzfall | Original-XLSX fehlt; keine Hauptkennzahl |
| H10 | Thüringen: 200-Euro-Prämie | Kein eindeutiger JRC-Praxiscode | Zahlungsfolge, nicht selbst eine Praxis |
| H11 | Unstrukturierter Fördergegenstand Rotmilanschutz | JRC Z18 als Thema | Naturschutzziel belegt noch keine konkrete Bewirtschaftungspflicht |
| H12 | Thüringen: Nettoackerland bei Kleegras | CAPRI REGIO ARAB; Landnutzungsaggregat ARAB | „Gras“ im Kulturnamen macht die Fläche nicht zu Dauergrünland |

**W171** ist als Verwechslungsalternative ausdrücklich enthalten. Ein positiver
Bestandsfall mit belegtem vollständigem Entwässerungsverzicht **einschließlich
Aufgabe der Unterhaltung** wurde für diese Auswahl nicht gefunden. Ein solcher
Fall wurde nicht konstruiert. Damit prüft das Set die Unterscheidung W172/W171,
aber keinen positiven Recall für W171.

## Auswertung und Grenzen

Für positive, primärgeprüfte Fälle ist Recall@k der Anteil der aufgelisteten
akzeptierten Klassen, die tatsächlich unter den ersten k **retrievalbasierten**
Treffern des jeweiligen Systems erscheinen. Der Mittelwert über die Fälle
gewichtet jeden Fall gleich. Zusätzlich ist die Trefferquote („mindestens ein
akzeptierter Kandidat unter den ersten k“) sinnvoll; sie ist nicht mit dem
Mehrklassen-Recall gleichzusetzen. Die CAPRI-Fälle mit mehreren Tabellenrollen
machen diesen Unterschied sichtbar. Entwicklungs- und Holdout-Werte sowie
Systeme und Nenner sollen getrennt ausgewiesen werden.

Bestandsassertions und eingeblendete Nachbarn zählen nicht als Sucherfolg.
Die vier Fälle ohne eindeutigen Zielcode bleiben außerhalb des Recall-Nenners.
Sie sind **keine kalibrierten Tests einer automatischen Abstention**: Eine
Ähnlichkeitssuche darf bei D06 z. B. weiterhin generische Dünger- oder thematisch
ähnliche Tierklassen anbieten. Die Prüfung muss die Rolle als Mistquelle
berücksichtigen und darf eine Tierhaltung verwerfen oder unentschieden lassen.
Auch ein hoher Score darf eine solche Entscheidung nicht ersetzen.

Das Set ist gezielt klein und anspruchsvoll, keine Zufallsstichprobe. Es
übergewichtet Grünland und die angefragten Modalitätsgrenzen. Die positiven
Bezüge wurden nicht erschöpfend für jede denkbare Ober-/Nachbarklasse annotiert.
Die Auswahl enthält konkrete Ankerklassen, nicht den Beweis, dass jede andere
Klasse falsch wäre. Aufteilung nach Fällen und überwiegend nach Quellen verhindert
keine thematische Ähnlichkeit zwischen Entwicklung und Holdout; es ist kein
vollständiger Länder- oder Dokument-Split. Aus Kennzahlen lässt sich daher keine
allgemeine fachliche Klassifikationsgenauigkeit ableiten.

Der Auswahl-/Zielcodebestand wurde vor Modellresultaten eingefroren. Eine
anschließende reine Großschreibkorrektur eines JRC-Zitats änderte keine Fall-ID,
Aufteilung, Query, Zielklasse oder fachliche Beurteilung. SHA-256 der finalen
Referenzdatei zu diesem Zeitpunkt:
`b1714a0b0b1aace5380b8075595aa716fbb842c061c748c14ea9025af2cd80c0`.
Modellqualität und Parameterentscheidungen werden im separaten
Evaluationsbericht dokumentiert; dieses Dokument behauptet keine Modellmessung.

## Separate Prüfung der JRC-Definitionsgewinnung

Nach dem Einfrieren der Referenzfälle wurde die generische Gewinnung vollständiger
JRC-Tabellenzellen unabhängig kontrolliert. Dabei wurden keine Retrievalergebnisse,
Modellscores oder Holdout-Messungen betrachtet; das Prüfset blieb unverändert.

Die Stichprobe umfasst **G21, G221, G223, W171 und W172** sowie 15 weitere,
nicht als Ziel-/Kontrastklasse im Prüfset verwendete Klassen:
**P12, F34, L14X, L17X, L19X, L22X, L42, G11, G141, W17X, D11,
E111, 012, R13X und O1X**. Die Definitionen wurden mit den Originalzellen
und gerenderten Seiten verglichen. Die Auswahl umfasst Codes am Definitionsende
(L17X, G11, W17X, D11), Titeltext nach dem Code (E111), Titel-/Codewechsel über
eine Seitengrenze (L42), wiederholten Code in derselben Zelle (P12),
Tabellenfragmentierung (G141) und längere Seitenfortsetzungen.

**Befund zu Zellgrenzen:** In diesen 20 Klassen wurden keine vermischten
Nachbarklassen, vertauschten Spalten oder abgeschnittenen Seitenfortsetzungen
festgestellt. Insbesondere enthalten G221 und G223 die Fortsetzung ihrer
Abgrenzungsregeln. Der Quellcode `012` mit führender Null bleibt unverändert.

**Bestätigter Ausgangsfehler:** Zwei der Stichproben enthielten trotz richtiger
Zellgrenzen unvollständigen Text: F34 und L19X. Die Original-PDFs zeigen einzelne
Textzeilen als eingebettete Bild-/Maskenobjekte. Sowohl PyMuPDF-Text-/Tabellenzugriff
als auch der tatsächlich ausgeführte Vergleich mit
`pdftotext -f 24 -l 24 -layout` beziehungsweise S.39 lassen diese Zeilen aus.
Eine reine Textlagenprüfung hätte den Verlust nicht erkannt.

Ein anschließender geometrischer Abgleich sämtlicher 365 gewonnenen
Klassen-Zellfolgen gegen `page.get_image_info()` ermittelte **sechs betroffene
Klassen mit insgesamt sieben Bildzeilen**. Die vier zusätzlichen Klassen
wurden ebenfalls am Originalbild gelesen:

| Klasse | Physische PDF-Seite | Zuvor fehlender sichtbarer Text |
| --- | ---: | --- |
| F34 | 24 | `·2H₂O). Gypsum is a neutral salt. It can` |
| L121 | 34 | `Creation of new field` |
| L122 | 34 | `and maintenance of field borders` |
| L19X | 39 | `consist of one or more “steps”` und `and “land blocks” (flat` |
| A2X | 50 | `to improve the animals’` |
| L1 | 62 | `in food, to reduce the farmer’s overall risk, and to increase both` |

Diese direkt abgelesenen Zeilen sind in
`tools/taxonomy_sources/jrc_candidate_image_transcripts.json` mit Original-PDF-
SHA-256, physischer Seite, Bildkoordinaten und Prüfmethode belegt. F34 wurde mit
fünffacher Rasterauflösung auf Formelpunkt und tiefgestellte Ziffer kontrolliert.
Es wurde keine fachliche Definition ergänzt oder aus Vorwissen vervollständigt.

Die Nachkontrolle des daraus generisch erzeugten lokalen Definitionsbestands
bestätigte, dass alle sieben Zeilen an den richtigen Positionen stehen und die
sechs betroffenen Definitionen den betrachteten Originalbildern entsprechen.
Der Generator behandelt die Fragmente anhand Seite/Koordinaten und stoppt bei
unaufgelösten überlappenden Bildobjekten; die Regel ist nicht auf
Evaluationsklassen zugeschnitten. Der erzeugte Vollbestand ist ein lokaler
Vorbereitungs-Cache und gehört nicht in den SCE-Patch.

Dies ist eine gezielte unabhängige Extraktionsprüfung, **keine visuelle Abnahme
aller 365 Klassen** und keine neue fachliche Bestätigung der globalen
Klassifikationsdefinitionen. Der konservative Vollständigkeitshinweis im
abgeleiteten Bestand bleibt daher erforderlich.
