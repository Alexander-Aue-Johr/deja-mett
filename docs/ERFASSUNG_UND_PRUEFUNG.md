> Historischer Erfassungsbericht. Der aktuelle Prüfstand dieser Ausgabe steht in [DATENPRUEFUNG_V4.md](DATENPRUEFUNG_V4.md).

> **Ergänzung Version 3:** Der aktuelle Stand ist in AENDERUNGEN_V3.md (Git-Historie), [PRUEFSTATUS_V3.md](PRUEFSTATUS_V3.md) und QA_REVIEW_V3.json (Git-Historie) beschrieben. Der folgende Bericht dokumentiert die ursprüngliche Erfassung und die V2-Überarbeitung. Die zusätzliche V3-Einzelprüfung aller 1.191 zuvor faktfreien Absätze und die danach reparierten Quellenkontexte sind gesondert protokolliert.

# Erfassungsstand, Quellenabdeckung und Prüfung

Stand der überarbeiteten Projektlieferung, Version 2.0.0: 7. Oktober 2026.

Der Deja METT erschließt die bereitgestellte PDF-Auswahl aus Bayern und Nordrhein-Westfalen mit strukturierten Maßnahmenfassungen, Auflagen, Prämien, Beziehungen und Verweisen auf die Originalstellen. Die Daten sind technisch auf Konsistenz geprüft. **Diese strukturelle Prüfung ist keine vollständige fachliche Einzelprüfung aller Auslegungen, Klassifikationen und Förderbedingungen.**

## Überarbeitung der Quellen und Auflagen

| Kennzahl | Ausgangsstand | Version 2 |
| --- | ---: | ---: |
| Zusammenhängend abgelegte Auflagen | 2.011 Einträge, teilweise künstlich getrennt | 1.949 Einträge nach 39 geprüften Zusammenführungen |
| Auflagen mit Mengen- oder Zeitfacetten | 365 | 584 |
| Suchfacetten | 551 | 1.251 |
| Strukturierte Fakten | noch keine gesonderte Faktenebene | 1.625 in 758 Auflagen |
| Explizite logische Regeln | noch keine gesonderte Regelebene | 43 |

Die 62 entfallenen Auflagen-IDs sind fortgesetzte Fragmente. Ihre Inhalte sind in den erhaltenen Absätzen und in `source_fragments` nachvollziehbar; sie wurden nicht inhaltlich gelöscht. Fünf zuvor ausgelassene Originalzeilen sind ergänzt. Der gemeldete EA-Absatz von Seite 37 in doc-04 bleibt einschließlich „Altgrasstreifen/-flächen“, zwei von fünf Verpflichtungsjahren und der 20-Prozent-Regel zusammen. Reparaturaudit (Git-Historie)

Die 5.912 Grundannotation-IDs enthalten 12.524 eng am tatsächlichen Text ausgerichtete Rechtecke. Ihre gesamte markierte Rechtecksfläche ist gegenüber der vorherigen Geometrie um 45,54 Prozent kleiner; das ist eine Geometriekennzahl und keine inhaltliche Abdeckungsquote. B51, der EA-Absatz sowie die Codezeilen G/D32 und G/D33 wurden auf gerenderten Originalseiten visuell kontrolliert. Die mitgelieferten Vergleichsbilder liegen in docs/qa (Git-Historie).

1.303 der 1.625 Fakten haben sicher zugeordnete eigene PDF-Zeilenanker. Für 322 Fakten bleibt die belegte übergeordnete Quellenstelle erhalten, weil der automatische Abgleich keine ausreichend sichere feinere Position ergibt. Daraus entstehen insgesamt 7.227 Annotation-IDs mit 14.901 Rechtecken. Identische Rechtecke werden im Viewer nur einmal gezeichnet; zugehörige Fakten, Quellen und Maßnahmen bleiben gemeinsam abrufbar. Faktenanker-Audit (Git-Historie)

Die neue Ebene hält Mengen, Fristen, zeitliche und räumliche Bezüge, Tätigkeiten, Modalitäten und logische Verknüpfungen fest. Nicht modellierte Textanteile und Kontextlücken sind ausdrücklich markiert. Das EA-Beispiel hat 19 Fakten und acht Regeln; zwei Regeln bleiben wegen unbekannter Ersatzfristen beziehungsweise der Einordnung von Ausnahmejahren teilweise modelliert. Extraktionsbericht (Git-Historie) · [Datenvertrag](DATENMODELL.md#11-strukturierte-fakten-und-regeln-ab-version-2)

## 1. Was der Bestand umfasst

Die Ausgangsauswahl enthält **18 PDF-Dateien mit insgesamt 306 physischen PDF-Seiten**. Darunter befinden sich zusammengesetzte Dokumente und wiederholte Anlagen. Die Seitenzahl zählt die Seiten der gelieferten Dateien einschließlich solcher Wiederholungen.

Der Erfassungsstand enthält **387 Datensätze zu Maßnahmenfassungen**, davon **382 reguläre Katalogeinträge und 5 Platzhalter**. Eine Fassung kann eine Maßnahme, eine eigenständig codierte Variante, eine Zusatzleistung, eine unentgeltliche Nebenbestimmung oder eine spätere Quellenausgabe derselben Maßnahme beschreiben. Diese Zahlen bezeichnen daher keine 387 beziehungsweise 382 voneinander unabhängigen Förderprogramme. Die technische Kennzahl `live_records` bedeutet lediglich „kein Platzhalter“; sie besagt weder, dass alle Auflagen vollständig vorliegen, noch dass die Maßnahme heute beantragt werden kann. Reguläre Einträge können als `partial` gekennzeichnet sein. Maßgeblich sind die jeweilige Ausgabe, die Erfassungshinweise und die Originalquelle. [Datenstand](../data/metadata.json)

Alle Bundesländer und auch noch unbefüllte Förderperioden sind im Katalog vorgesehen. Der vorliegende fachliche Datenbestand beschränkt sich auf die mitgelieferten Unterlagen für **BY und NW**. Eine leere Ansicht für ein anderes Bundesland oder eine andere Periode bedeutet, dass dazu noch keine Daten aufgenommen wurden. Sie ist keine Aussage über das dortige Förderangebot. [Bundesländer](../data/regions.json) · [Förderperioden](../data/periods.json)

Weitere Detailzählungen, etwa zu Beziehungen, gemeinsam verwendeten Auflagen, Annotationen und Klassifikationsvorschlägen, werden hier nicht festgeschrieben. Sie ändern sich bei der Integration und Pflege; der jeweilige Stand ist den Projektdaten zu entnehmen.

## 2. Abdeckung der gelieferten Quellen

Die Dokument-IDs sind stabile Schlüssel des Projekts. Seitenangaben beziehen sich auf die **physische PDF-Seite, beginnend mit 1**, und können von einer im Dokument gedruckten Seitenzahl abweichen. Dateinamen allein wurden nicht als Nachweis für den zeitlichen Geltungsbereich verwendet. Das [Quellenverzeichnis](../data/documents.json) enthält Originaldateinamen, Seitenmaße, Hinweise zu den Ausgaben und SHA-256-Prüfsummen.

| Quellen | Tatsächlich erschlossener Inhalt | Besonderheiten der Abdeckung |
|---|---|---|
| [doc-01 – Bayern 2023](../web/pdf/doc-01.pdf) | Richtlinie, Merkblatt, Maßnahmenübersichten sowie KULAP- und VNP-Kombinationstabellen. Maßnahmen, Grund- und Zusatzleistungen sowie ausdrücklich genannte, noch nicht ausgefüllte Fördergegenstände sind erfasst. | Die Datei verbindet die Richtlinie vom 12.09.2023, das Merkblatt vom Februar 2023 und beigefügte VNP-Tabellen für Antragstellungen 2025–2029. Sie bildet keine durchgehend einheitliche Ausgabe. |
| [doc-02 – Bayern, ältere Verpflichtungen](../web/pdf/doc-02.pdf) | Das Merkblatt vom 20.12.2011 beschreibt die Verlängerung bestehender Verpflichtungen 2007–2011 bis 2013 einschließlich der darin enthaltenen KULAP- und VNP-Regeln. | Der Dateiname `BY_07_14v2.pdf` gibt den tatsächlichen Inhalt nicht präzise wieder. Gemeinsam beschriebene Originalcode-Gruppen wie A41/A42, A43/A44 oder A46/A47 bleiben dort, wo keine eigene Aufschlüsselung vorliegt, gemeinsam geführt. Außerhalb dieser Auswahl liegende damalige Angebote werden nicht ergänzt. |
| [doc-03 – Bayern, Richtlinie und ältere Anlagen](../web/pdf/doc-03.pdf) | Richtlinie vom 23.12.2021 auf den physischen Seiten 1–42; zusätzlich eine VNP/EA-Übersicht für Verpflichtungen 2012–2016 auf Seite 43 und eine KULAP-Übersicht von 10/2017 auf Seite 44. | Die älteren Anlagen sind keine vollständigen Merkblätter zur Richtlinie 2022. Ältere Sätze werden deshalb nicht ohne gesonderten Nachweis als Prämie einer Fassung 2022 übernommen. |
| [doc-04 – Bayern, Verpflichtungsbeginn 2015](../web/pdf/doc-04.pdf) | Richtlinie vom 18.12.2014, Merkblatt vom Dezember 2014, KULAP-Kombinationsmatrix 2015–2019, Sanktionsmatrix sowie das beigefügte Merkblatt B58. | Maßnahmen und Zusatzleistungen sind mit den in dieser Ausgabe enthaltenen Prämien und Auflagen erschlossen. Unentgeltliche Nebenbestimmungen bleiben als solche erkennbar. Nur tabellarisch belegte Einträge tragen entsprechende Erfassungshinweise. |
| doc-05 bis doc-10 – NW, AUM 2014–2022 | AUM-Richtlinie von 2015, konsolidiert bis 12.11.2021, mit den Maßnahmen A–E; Anlagen zu Viehbesatz, Saatmischungen, Zwischenfruchtarten, Sanktionen und Kombinationen. | Die Periode umfasst die Übergangsjahre 2021/22. Antragsbeschränkungen ab 2020 sind Teil des Quellenstands und werden nicht durch die Katalogaufnahme aufgehoben. |
| doc-11 bis doc-15 – NW, AUM 2023–2027 | Maßnahmen A–G einschließlich der gesondert darstellbaren Stoppelbrache-Zusatzoption; Saatmischungs- und Artenanforderungen, Sanktionsanlage und Kombinationsmatrix. | Die Hauptdatei hat den Stand 24.04.2025 und trägt den Hinweis „Gültig bis: 03.03.2026“. Sie wird als Archivfassung erschlossen. |
| doc-16 bis doc-18 – NW, Vertragsnaturschutz 2023–2027 | Rahmenrichtlinien vom 12.12.2022, sämtliche in Anlage 1 enthaltenen VNS-Pakete einschließlich tabellierter Höhenlagen-, Bewirtschaftungs- und Prämienvarianten sowie Anlage 2 zu Kombinationen. | doc-16 ist zusätzlich in doc-18, Seiten 13–25, enthalten; doc-17 entspricht der Matrix auf Seite 26. Die wiederholten Quellenstellen werden verknüpft, ohne daraus weitere Maßnahmen zu erzeugen. |

Die NW-Anlagen sind im [Quellenverzeichnis](../data/documents.json) einzeln aufgeführt. Die Originaldateien liegen unter `web/pdf/` und werden für die Anzeige unverändert verwendet. Für NW 5042 sind die Varianten A/B/C/D innerhalb des Pakets an den jeweiligen Prämien ausgewiesen. Bei den Grünlandtabellen sind eigenständige Paketnummern als eigene Datensätze erhalten.

## 3. Quellenstellen und Bedeutung der Hervorhebungen

Titel, Codes, Auflagen, Prämien und Beziehungen verweisen über `source_refs` beziehungsweise feldbezogene Quellenverweise auf Annotationen. Eine Annotation enthält das Original-PDF, die physische Seite, ein oder mehrere Rechtecke und die zugeordneten Maßnahmen. Rechtecke werden in PDF-Punkten mit Ursprung links oben gespeichert. Eine mehrzeilige oder auf mehrere Seiten verteilte Aussage kann mehrere Quellenstellen haben. Gemeinsame allgemeine Auflagen können mehreren Maßnahmen zugeordnet sein. [Annotationsdaten](../data/annotations.json) · [Datenschema](../schema/catalog.schema.json)

Die Hervorhebungen sollen zwischen der ausgewählten Information, weiteren Informationen der betrachteten Maßnahme und Informationen anderer Maßnahmen unterscheiden. Belegte Kombinations- beziehungsweise Erweiterungsbeziehungen liefern dabei den fachlichen Bezug für gesonderte Farben. Abgeleitete oder ungeklärte Beziehungen sind keine bestätigten Kombinationsfreigaben.

**Eine nicht markierte PDF-Stelle bedeutet, dass dort im vorliegenden Katalog keine passende Annotation hinterlegt ist.** Sie kann noch nicht zugeordneten Inhalt, allgemeine Erläuterungen oder für das aktuelle Modell nicht erfasste Angaben enthalten. Die Darstellung erlaubt eine Sicht auf den Zuordnungsstand, aber keine verlässliche Prozentangabe zur vollständigen fachlichen Erschließung eines Dokuments.

Ein geometrisch gültiges Rechteck belegt, dass die gespeicherte Stelle auf einer existierenden Seite liegt. Es belegt allein nicht, dass die fachliche Interpretation des gesamten Absatzes, einer Ausnahme oder einer Fußnote abschließend geprüft wurde.

## 4. Bekannte inhaltliche Lücken und partielle Fassungen

Fehlende Unterlagen werden nicht durch erfundene Auflagen oder aus einer anderen Ausgabe übernommene Prämien ersetzt. Der Status `partial` kennzeichnet solche Grenzen; die maßnahmenspezifischen `quality_notes` erläutern sie.

| Bereich | Bekannte Grenze im Upload |
|---|---|
| Bayern 2023, I80/I82/I84/I86/I88, T10 und K76/K77 | Die Richtlinie verweist auf gesonderte Merkblätter, die in der bereitgestellten Datei nicht enthalten sind. Richtlinien- und Übersichtsinhalte ergeben deshalb keine vollständige Sammlung aller Detailauflagen. |
| Bayern, ältere Weinbau-, Teich- und Heckenmaßnahmen | Teilweise fehlen referenzierte Spezialmerkblätter oder Pflegekonzepte. Die vorhandene Beschreibung bleibt erhalten; die Erfassung wird als partiell kenntlich gemacht. |
| Bayern, spätere Übersichtsausgaben und Richtlinie 2022 | Manche Varianten sind nur durch eine Übersicht, eine Kombinationstabelle oder eine namentliche Erwähnung belegt. Eine frühere vollständige Beschreibung wird nicht als unverändert geltende spätere Fassung unterstellt. |
| Bayern, M12/M14/M16/M18 | Die Maßnahmenübersicht bezeichnet diese Fördergegenstände ausdrücklich als noch nicht belegt. Sie bleiben Platzhalter mit unbekannter Prämie. |
| Bayern, K24 | Der Code ist durch Kombinationstabellen belegt, ohne eine vollständige eigenständige Beschreibung im Upload. Dieser Eintrag bleibt ebenfalls Platzhalter. |
| Externe Ziele von Beziehungen | Einzelne Matrizen beziehen sich auf Programme oder Gruppen, deren vollständige Förderunterlagen nicht mitgeliefert wurden. Solche Ziele werden als externe Referenzen behandelt. Ihre Detailauflagen und Gesamtprämien werden nicht ergänzt. |

Ein ausdrücklich genannter Betrag **0** bleibt von einem **unbekannten Betrag `null`** getrennt. Das betrifft insbesondere unentgeltliche Nebenbestimmungen. Pauschale Höchstbeträge oder Einzelfallentschädigungen ersetzen keine fehlende reguläre Prämie.

In den Bayern-Tabellen genannte H-/F-Altverpflichtungen werden nicht allein aufgrund ihrer Erwähnung in einem neueren Sammeldokument zu neuen Maßnahmen der Periode 2023. Ebenso wird die Tabellenbezeichnung K75/76 nicht stillschweigend mit K77 gleichgesetzt. Maßgeblich bleiben die jeweiligen Quellenverweise und Ausgabenhinweise.

## 5. Kombinationen, Quellenkonflikte und Prämien

Die Beziehungen unterscheiden belegte Regeln (`documented`), fachlich abgeleitete Verbindungen (`inferred`) und nicht abschließend aufgelöste Fälle (`unresolved`). Ihr Geltungsbereich, etwa dieselbe Fläche oder derselbe Betrieb, gehört zur Regel. Eine räumlich oder zeitlich anders bezogene Kombination lässt sich daraus nicht ohne Weiteres ableiten. [Beziehungsdaten](../data/relations.json)

### NW: Programmgruppen und Einzelpakete

Die NW-Matrizen verwenden teilweise Gruppen wie „Vertragsnaturschutz – Grünland“ oder „Vertragsnaturschutz – Streuobst und Hecken“. Ein Bezug zu einem einzelnen enthaltenen Paket trägt deshalb gegebenenfalls `group_rule=true`. Ein gemischtes Symbol wie `+/-`, `+/0/-` oder `+/-/↑` bedeutet, dass die konkrete Variante oder das Paket entscheidend ist. Solche Felder werden nicht pauschal als erlaubt oder verboten aufgelöst.

Gruppenbezogene Zusatzleistungen sind als mögliche Erweiterungen mit ihrem Ableitungsstatus erfasst. Bei Paket 5100 ist eine geeignete ergänzende Grünlandextensivierung erforderlich. Die verknüpften Alternativen bedeuten keine Pflicht, sämtliche dargestellten Grünlandpakete gleichzeitig umzusetzen; der Alternativenzusammenhang ist durch `logic_group` bezeichnet.

| Quellenregel | Bedeutung für eine Prämienrechnung |
|---|---|
| Ausdrückliche Kumulierbarkeit ohne Verrechnung | Eine Summe kommt nur für passende, bezifferte Varianten mit vergleichbarer Bezugsgröße in Betracht. |
| Nur die höhere Prämie, beispielsweise `D` beziehungsweise `↑` | Die beiden Prämien werden nicht addiert. |
| Reduzierter Satz oder Abzug | Der konkrete Abzug und die dafür geltenden Varianten müssen feststehen. Ein bereits reduzierter Satz darf nicht nochmals um denselben Abzug gekürzt werden. |
| NW-Symbol `0` | Kombination auf derselben Fläche möglich, Prämien nicht kumulierbar; das Symbol allein legt keinen eindeutigen Zahlbetrag fest. |
| Gemischtes Symbol, nicht bezifferter Einzelfall oder fehlende Kombinationsformel | Der Gesamtbetrag bleibt ungeklärt. |

Die Prämienfilter behandeln Obergrenzen und Abzüge getrennt von eigentlichen Auszahlungsprämien. Zahlungen je Hektar, Quadratmeter, Baum, Tier, GV, RGV oder als Anteil förderfähiger Kosten behalten ihre jeweilige Grundlage. Unterschiedliche Bezugsgrößen werden nicht zu einer scheinbar einheitlichen Euro-pro-Hektar-Prämie zusammengezogen.

Die Rechnung ersetzt keine vollständige Bewilligungsberechnung. Unter anderem können Höchstbeträge, betriebliche Degression, zusätzlich erforderliche Grundmaßnahmen, konkrete Flächenumfänge und Einzelfallentscheidungen relevant bleiben. Ein Ergebnis für zwei gewählte Varianten belegt auch nicht die Zulässigkeit einer beliebigen Dreier- oder Mehrfachkombination.

### Dokumentierte Unterschiede zwischen Ausgaben

- **Bayern Q13/E:** Das Merkblatt vom Februar 2023 nennt eine Kombination, während die beigefügte VNP-Tabelle für Antragstellungen 2025–2029 auf physischer Seite 56 einen Ausschluss durch Fußnote 9 enthält. Beide Quellenstände bleiben erkennbar. [doc-01, Seite 56](../web/pdf/doc-01.pdf#page=56)
- **NW ÖR 4 × Ausgleichszahlung Umwelt Top Up:** Die AUM-Anlage zeigt `+/-`, die VNS-Anlage `+`. Die Regeln werden mit Quellenfassung erhalten und nicht durch eine unbelegte Auswahl einer vermeintlich maßgeblichen Variante vereinheitlicht. [doc-14](../web/pdf/doc-14.pdf) · [doc-17](../web/pdf/doc-17.pdf)
- **Bayern, zusammengesetzte historische Dateien:** Eine Richtlinie von 2021/2022 und ihre älteren Übersichtsanlagen können verschiedene Ausgaben beschreiben. Wiederholungen erzeugen keine neue Periode; abweichende Fassungen dürfen getrennte Einträge begründen. [doc-03](../web/pdf/doc-03.pdf)

Leere, abgedeckte oder grau hinterlegte Tabellenbereiche werden nur entsprechend der jeweiligen Quellenlegende interpretiert. Insbesondere werden die grauen Bereiche der Bayern-KULAP-Matrix auf Seite 93 nicht pauschal als ausnahmslose Verbote ausgegeben. Ein Minus zwischen einer VNP-Grundleistung wie G18/G20 und einer Zusatzleistung kann außerdem eine weitere passende Grundleistung voraussetzen; daraus folgt nicht automatisch ein Verbot jeder Mehrfachkombination.

## 6. Klassifikationen und Verbindung über Förderperioden

CAPRI- und JRC-Zuordnungen sind **fachliche Vorschläge** oder ausdrücklich offen. Die Förder-PDFs enthalten keine amtliche Zuordnung jeder Maßnahme zu diesen Klassifikationssystemen. Die Verwendung eines dokumentierten Taxonomiecodes macht seine Anwendung auf eine konkrete Maßnahme nicht zu einer Bestätigung durch eine Förderstelle oder den Taxonomieherausgeber.

CAPRI beschreibt hier landwirtschaftliche Aktivitäten beziehungsweise Landnutzungen aus ausdrücklich benannten Namensräumen. Die JRC-Klassifikation beschreibt Bewirtschaftungspraktiken. Diese unterschiedlichen Bedeutungen bleiben getrennt. Zu einer vorgeschlagenen Klasse gehören eine Begründung, der verwendete Taxonomiestand und, soweit zugeordnet, die konkrete Verpflichtung als PDF-Beleg. Ein allgemeiner Code ersetzt keine unbelegte Feinzuordnung. Bloße Ausschlusslisten, Tier-Umrechnungstabellen, Saatmischungsempfehlungen und Kombinationsverweise sind kein ausreichender Nachweis für die geförderte Hauptaktivität. [Klassifikationsvokabulare](../data/vocabularies.json)

Die Klassifikationsvorschläge beziehen sich vor allem auf belegte Hauptpraktiken und benannte Fördervarianten. Sie versprechen keine erschöpfende Klassifikation jeder Nebenauflage. Mehrere Klassen können unterschiedliche Varianten oder bei einer Umwandlung Ausgangs- und Zielnutzung beschreiben; sie bedeuten nicht zwingend eine gleichzeitige Verpflichtung zu allen genannten Aktivitäten.

`family_id` und Beziehungen wie `same_measure` oder `successor` erleichtern die Suche nach verwandten Fassungen über Förderperioden hinweg. Sie sind fachlich kuratierte beziehungsweise abgeleitete Verbindungen. Gleiche Codes allein beweisen keine Identität. Eine Nachfolgeregelung kann andere Auflagen, Zuschnitt, Varianten und Fördersätze haben. So werden die später getrennten NW-Ufer- und Erosionsschutzstreifen mit ihrer früheren gemeinsamen Regelung verbunden, ohne die Fassungen gleichzusetzen.

Für eine fachliche Freigabe sollten Klassifikationsvorschläge und Familienbeziehungen einzeln anhand ihrer positiven Verpflichtung, des tatsächlichen Geltungsbereichs und des passenden Quellenstands geprüft werden. Offene Zuordnungen können offen bleiben; ein gefülltes Klassifikationsfeld ist kein Vollständigkeitskriterium.

## 7. Bedeutung der Mengen-, Tierart- und Zeitfilter

Die Filter suchen nach **passenden einzelnen Auflagen**. Bei der älteren bayerischen Maßnahme A27 ist der gemeinsame Mindestbestand von zehn Mutterschafen beziehungsweise Mutterziegen im Jahresdurchschnitt ausdrücklich belegt. Eine Eingabe von zwölf Tieren erfüllt diese gespeicherte Mindestbedingung, eine Eingabe von neun nicht. Schaf beziehungsweise Ziege kann auch ohne Zahl gesucht werden. Die Bedingung wird nicht in „zehn Schafe und zusätzlich zehn Ziegen“ zerlegt. [doc-02, Seite 6](../web/pdf/doc-02.pdf#page=6)

Tierart, Zahl, Vergleichsoperator und Einheit müssen bei einer numerischen Suche zur selben typisierten Bedingung passen. Eine bloße Tiererwähnung ohne Zahl wird nicht in einen erfundenen Mindestbestand umgewandelt. Beispielsweise ist der Ziegeneinsatz in NW-Paket 5500 als Tierartbezug belegbar, ohne dass die Quelle eine Mindestanzahl nennt.

Flächeneinheiten wie Hektar und Quadratmeter können umgerechnet werden. Tierköpfe, GV, RGV, Bäume und Besatzdichten bleiben fachlich getrennte Größen. Jährlich wiederkehrende Termine werden kalendarisch verglichen; auch Zeitfenster über den Jahreswechsel sind berücksichtigt. Der Kontext der Bedingung bleibt entscheidend: Ein Schnittbeginn, eine Beibehaltungsfrist und ein Pflegeverbot haben unterschiedliche Bedeutungen.

Die typisierten Merkmale decken wesentliche Zahlen- und Terminauflagen ab. Nicht jede Ausnahme, jede Saatmengenangabe oder jede Verzweigung einer komplexen Förderbedingung ist als ausführbare Regel modelliert. Ein Treffer bedeutet deshalb nicht, dass sämtliche Bedingungen einer Maßnahme oder aller ihrer Varianten im konkreten Betrieb erfüllt sind. Für die Einordnung stehen der vollständiger erhaltene Auflagentext und die verknüpfte Originalstelle zur Verfügung.

## 8. Was geprüft wurde – und was noch offen ist

| Prüfung | Dokumentierter Stand | Aussagekraft |
|---|---|---|
| Original-PDFs und SHA-256-Prüfsummen | Bestanden | Die eingebundenen Originaldateien stimmen mit den im Quellenverzeichnis hinterlegten Prüfsummen überein. |
| Verweise und Katalogstruktur | Bestanden | Die geprüften Maßnahmen-, Auflagen-, Prämien-, Klassifikations- und Quellenverweise sind auflösbar; Beziehungsziele und referenzierte Varianten werden kontrolliert. |
| PDF-Seiten und Bounding Boxes | Bestanden | Die referenzierten physischen Seiten existieren; Rechtecke haben endliche Koordinaten, positive Ausdehnung und liegen innerhalb der gespeicherten Seitenmaße. |
| Automatisierte Modell-, Struktur- und UI-Zustandstests | Die mitgelieferten automatisierten Tests bestanden im dokumentierten Prüfstand. | Zusätzlich zu Tierzahl, Einheiten, Prämien und Zeitfenstern werden Quellenzusammenführung, Modalität, Maßnahmengeltung, Logikrekonstruktion ohne Quelltext, Dropdown-Kaskaden, identische Rechtecke, schnelle Quellenwechsel und die Scrollposition des PDF-Panes geprüft. |
| Tatsächlicher lokaler Start und HTTP-Auslieferung | Bestanden | `start.py` wurde als eigener Prozess gestartet; Dashboard, JavaScript-Module, CSS, Katalog und ein Original-PDF waren mit passenden Inhaltstypen über HTTP erreichbar. Dies prüft die Auslieferung, nicht das visuelle Rendering. |
| Durchgängige Browserprüfung | **Nicht abgeschlossen** | Die Verbindung zur Browsersteuerung schlug in dieser Umgebung fehl. Eine erfolgreiche Ende-zu-Ende-Prüfung der fertigen Oberfläche ist damit hier nicht nachgewiesen. |
| Vollständige unabhängige Fachprüfung | Offen | Die technische Validierung ersetzt keine vollständige Prüfung aller Originaltexte, Varianten, Ausnahmen, Klassifikationen und Quellenkonflikte durch fachkundige Prüfende. |

Die Tests liegen unter [tests/](../tests/); der Struktur-, Verweis- und PDF-Prüfer liegt in [tools/build_catalog.py](../tools/build_catalog.py). Die genauen Ergebnisse sind in PRUEFERGEBNIS.json (Git-Historie) und HTTP_SMOKE_TEST.json (Git-Historie) festgehalten. Aus dem Projektverzeichnis können die Prüfungen erneut ausgeführt werden:

```bash
npm test
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/build_catalog.py --check --verify-pdfs
```

Die Browsergrenze ist ausdrücklich Teil dieses Prüfstands. Für die fertige Oberfläche wurden hier weder erfolgreiche Prüfscreenshots noch ein durchgehend bestandener Bedienablauf dokumentiert. Insbesondere müssen das Öffnen des Original-PDFs aus einem Detail, der Sprung zur markierten Stelle, Zoom und Seitenausrichtung, die verschiedenen Hervorhebungsfarben sowie die Kombination von Filtern noch im Browser praktisch überprüft werden. Die vorliegenden Daten- und Modelltests liefern dafür eine Grundlage, aber keinen Ersatz.

Bei der weiteren Pflege haben fehlende, zur jeweiligen Ausgabe passende Spezialmerkblätter, die fachliche Prüfung offener Klassifikationen und Beziehungen sowie die nachzuholende Browserprüfung Vorrang. Neue Quellen sollten mit ihrem eigenen Stand ergänzt werden; bestehende Fassungen und ihre Belege müssen dabei nachvollziehbar bleiben.
