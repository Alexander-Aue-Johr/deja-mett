# Sachsen: FRL AUK/2023 – dokumentierter Datenstand 21.10.2026

## Ergebnis und abgegrenzter Umfang

Sachsen erweitert Deja METT um **44 tatsächlich veröffentlichte Maßnahmencodes**, **43 amtliche Original-PDFs mit insgesamt 84 Seiten** und den dazugehörigen Quellen- und Prüfkontext. Die Auswahl beruht auf der gut abgegrenzten amtlichen Dokumentation: Ein eigenständiger Steckbrief je Maßnahme beziehungsweise eng zusammengehöriger Variantengruppe, allgemeine Verpflichtungen, die veröffentlichte Prämienübersicht, die geltende Richtlinienfassung und eine ergänzende Kombinationentabelle. Dadurch war der gesamte hier dokumentierte Programmsatz handhabbar.

Enthalten sind 18 AL-Maßnahmen, 18 GL-Maßnahmen, sieben GLB-Maßnahmen und der jährliche Erschwernisausgleich EA_PSM. GL 1a und GL 1b sowie GLB 1a–1d und GLB 2a–2c sind echte amtliche Codes. Die unterschiedlichen Nutzungsvarianten innerhalb von GL 4a, GL 4b oder GL 5d sind als Bedingungen und Alternativen innerhalb der Maßnahme erfasst. Es wurden dafür keine zusätzlichen Maßnahmen erfunden.

Der Datenstand deckt den dargestellten Maßnahmenkatalog ab. Er ist kein vollständiger Arten-, Sorten-, Saatgut- oder Flächenkulissenkatalog und kein automatischer Bewilligungsrechner. Die 34-seitige Richtlinie wurde im Originaltext gelesen; ihre einschlägigen Verpflichtungen und Verfahrensregeln wurden selektiv in die Maßnahmen übernommen. Nicht jede organisatorische Passage der Richtlinie ist als eigenes Datenobjekt modelliert.

## Primärquellen und Fassungsbezug

Die amtliche Einstiegsseite ist die [Förderrichtlinie Agrarumwelt- und Klimamaßnahmen – FRL AUK/2023](https://www.smul-foerderung.sachsen.de/foerderrichtlinie-agrarumwelt-und-klimamassnahmen-frl-auk-2023-11982.html). Als Rechtsquelle ist die [REVOSax-Fassung vom 15.12.2025](https://www.recht.sachsen.de/vorschrift/19912) mit ihrem [34-seitigen Original-PDF](https://www.recht.sachsen.de/vorschrift_gesamt/19912/49216.pdf) enthalten. Die [Prämienübersicht vom 07.01.2026](https://www.smul-foerderung.sachsen.de/download/Uebersicht_Zuwendungen_FRL_AUK_2023.pdf) liefert die ausdrücklich nach Verpflichtungsbeginn beziehungsweise Auszahlungsjahr abgestuften Zahlungen.

Das Datum im Fuß des Original-PDFs ist maßgeblich. Insbesondere enthalten mehrere Dateien mit `20231116` oder `2023-08-28` im Dateinamen inzwischen den Stand 13. Februar 2026. AL 1 hat den Stand 01. Oktober 2026, AL 2 und AL 4 den Stand 7. August 2026, AL 6a den Stand 8. April 2026. Die übrigen Einzeldaten stehen im Quellenverzeichnis dieses Berichts und in `documents[].provenance.edition`.

Die [ergänzende Kombinationentabelle](https://www.smul-foerderung.sachsen.de/download/2025_Uebersicht_Kombinationen_FRL_AUK-2023.pdf) hat **kein gedrucktes Standdatum**. Der Dateiname enthält 2025; sie war am 21.10.2026 auf dem amtlichen Portal verlinkt. Genau diese begrenzte Datierung steht im Datenmodell. Ein aktuelles Abrufdatum wird nicht als neue rechtsverbindliche Ausgabe ausgegeben.

### Vertrags- und Programmteile

| Programmteil | Erfasste Reichweite | Für den Datenstand wichtige zeitliche Einordnung |
|---|---|---|
| Teil A | AL und GL | Grundsätzlich fünf Jahre; Beginn 2025 vier Jahre, Beginn 2026 drei Jahre. Einzelne Auflagen früherer Fünfjahreslogik sind nicht stillschweigend umgerechnet. |
| Teil B | GLB | Bestehende Biotoppflegeverpflichtungen; grundsätzlich fünf Jahre, bei Beginn 2025 vier Jahre. **Kein Neueinstieg ab 01.01.2026.** Die sieben GLB-Codes sind daher nicht als neu beantragbare 2026-Maßnahmen dargestellt. |
| Teil C | EA_PSM | Einjähriger Erschwernisausgleich, jährlich beantragbar, ohne Teilnahmeantrag. Seine gesetzlichen Fördervoraussetzungen unterscheiden sich von den freiwilligen Teil-A-Verpflichtungen. |

Die gemeinsame Richtlinie begrenzt Verpflichtungen auf spätestens 31.12.2028. Die jährliche Auszahlungsantragsfrist 15. Mai, die grundsätzliche Teilnahmeantragsfrist 15. Dezember des Vorjahres einschließlich der ausdrücklich gedruckten Ausnahme sowie die Aufbewahrungsfristen von sechs Jahren nach Ablauf bei A/B und zehn Jahren bei C sind ihrem jeweiligen Programmteil zugeordnet. Quelle: Richtlinien-PDF, insbesondere Seiten 2, 21, 26 und 28–32.

Als **datierte Portalbeobachtung vom 21.10.2026** stehen in den Qualitätsnotizen außerdem die dortigen Hinweise: ab Antragsjahr 2027 keine Neuanträge, Flächenerweiterungen höchstens 50 % des Erstbewilligungsumfangs und keine Umwandlung in höherwertige Maßnahmen. Bei AL 2 ist zusätzlich vermerkt, dass die Nitrat-Förderkulisse nach dem Portalhinweis trotz unwirksamer Ausweisung der roten Gebiete für diese Maßnahme fortbesteht. Diese Onlinehinweise überschreiben keine gedruckten Aussagen der importierten PDFs; aus ihnen wurden keine fingierten PDF-Fakten erzeugt.

## Datenerfassung und Belege

| Bestandteil | Anzahl |
|---|---:|
| Maßnahmen | 44 |
| Anforderungen | 185 |
| Strukturierte Fakten | 931 |
| Regelbäume | 253 |
| Zahlungsobjekte einschließlich Varianten und Abzügen | 84 |
| Quellenanker mit echten Rechtecken und Textläufen | 754 |
| Original-PDFs / Dokumente | 43 |
| PDF-Seiten | 84 |
| Explizite Geltungsbereichszuordnungen | 185 |
| Beziehungen einschließlich externer Förderprogramme | 391 |
| Beleggebundene Klassifikationsvorschläge | 319 |
| Offene Kontexte | 10 |

Jede Anforderungsverknüpfung besitzt eine explizite Applicability-Zuordnung. Gemeinsame Auflagen werden auf die zutreffenden Maßnahmen angewandt; Variantenfakten wie sechs beziehungsweise acht Kennarten von GL 1a/1b haben zusätzlich einen engeren Maßnahmebezug. Textsegmente behalten den Originalwortlaut einschließlich erläuternder rechter Spalten. Die Anker wurden aus Original-PDF-Zeilen beziehungsweise bei über Spaltengrenzen laufenden Tabellenzeilen aus Original-Wortrechtecken gebildet. Es wurden keine geratenen Seitenflächen als Zitatnachweis verwendet.

Auf Maßnahmenebene steht `extraction_status: partial`. Die maßnahmenspezifischen Hauptquellen sind erfasst. Ergänzende Referenzlisten und einzelne erforderliche Vollzugsklärungen sind noch nicht vollständig erschlossen; deshalb bleibt der Erfassungsstatus partial. Der Formalisierungsgrad der einzelnen Anforderungen wird davon unabhängig ausgewiesen.

Die strukturierten Abschnitte sind bewusst mit `status: partial` und verbleibendem Originaltext gekennzeichnet. 931 Fakten bedeuten eine erhebliche fachliche Zerlegung, aber keinen Anspruch, jeden Verfahrenshinweis, jede externe Norm oder jede Einzelfallentscheidung vollständig maschinenlesbar abgebildet zu haben. Die erfassten Alternativen und Ausnahmen sind durch Fakten-IDs, Regelzweige und Quellen miteinander verbunden.

Klassifikationen nach CAPRI, JRC, JRC-CSP und Eurostat stehen auf `proposed`, mit maschinell geprüftem Quellen-/Taxonomiebezug und `human: not_reviewed`. Tierarten wurden nur aus ausdrücklichen Tierbezeichnungen abgeleitet. GVE-Angaben erzeugen keine erfundenen Rinder-, Milchkuh- oder sonstigen Tierarten. Für „Rinder“ in GL 4b sind CATT und Eurostat A2000 belegt, eine JRC-CSP-Aufteilung in Milchkühe und sonstige Rinder bleibt offen. Bei AL 14/GL 10 bezeichnet der frühere Acker-/Grünlandstatus keine heutige Landnutzungsklasse; die belegte aktuelle Aufforstung wird als Wald erfasst. Ein Umbruchverbot wird nicht zu einem Verbot jeder Bodenbearbeitung erweitert, ein reines Insektizidverbot nicht zu einem zusätzlichen Akarizidverbot.

## Fachlich wichtige Modellentscheidungen

### Nutzung, Alternativen und Ausnahmen

- Bei GL 1 besteht die jährliche Nutzung aus **Mahd mit Beräumung oder Beweidung**. Die sechs beziehungsweise acht Kennarten sind an den jeweiligen amtlichen Code gebunden.
- Die ungenutzten 10–20 % bei einschlägigen GL-Mahdmaßnahmen stehen in einer Alternative zu ÖR 1d und gelten im Mahdkontext. Ein bei Beweidung zulässiger ungenutzter Anteil bis 20 % ist separat als Möglichkeit erfasst. Bei GLB ist der freiwillig ungenutzte Anteil streng kleiner als 10 %; daraus entsteht keine allgemeine Pflicht, einen solchen Rest stehen zu lassen.
- Die erforderliche Zweitnutzung bei GL 4a/4b gehört nur zu den hierfür genannten Varianten 1 und 2. Variante 3 erbt diese Pflicht nicht. Schafe oder Ziegen sowie Rinder oder Equiden bleiben echte Oder-Alternativen; genehmigte zusätzliche Tierarten sind eigene Ausnahmefälle.
- Bei GL 5d bleiben erster Mahdtermin, Nutzungspause und zweites Mahdfenster jeweils zur selben Variante verbunden. Termine aus unterschiedlichen Varianten werden nicht miteinander kombiniert.
- GL 6 verlangt mindestens drei Nutzungen. Eine dritte Beweidung setzt eine Genehmigung und die ausdrücklich genannte Weidepflege voraus. Die Mahd- und Beräumungsfakten gelten für tatsächliche Mahddurchgänge; bei der genehmigten dritten Weidenutzung entsteht daraus keine Schnittgutabfuhrpflicht.
- Bei AL 5b ist Pflege optional. Erst wenn sie stattfindet, gelten die Alternativen Mahd, Mulchen oder Beweidung sowie ihre Flächen- und Zeitbedingungen. Ausdrücklich zulässige genehmigte Abweichungen sind Ausnahmen an den betroffenen Mengen-/Zeitfakten.
- AL 5c trennt reguläre Pflege ab dem zweiten Jahr, zulässige Reinigungsschnitte im ersten Jahr beziehungsweise nach Neuansaat und optionale Beweidung auf der zuletzt gemähten Hälfte. Das Mulchverbot bleibt erhalten.
- AL 10 verlangt AL 5b **oder** AL 5c, nicht beide. Die Kombination von AL 13 mit AL 5a/b/c im Bruttoschlag ist ausdrücklich erst **ab dem dritten Verpflichtungsjahr der Maßnahme AL 13** dokumentiert; verschiedene Verpflichtungsbeginne bleiben dadurch unterscheidbar.
- Bei AL 7 bezieht sich die Mindestgröße 0,1 ha auf den Bruttoschlag, nicht den Streifen. Streifenbreite mindestens 6 m und Flächenanteil unter 50 % behalten ihre verschiedenen Bezugsgrößen. Vergleichbar werden Zahlungsobergrenzen, Schlaggrößen und Betriebsflächenanteile bei den übrigen AL-Maßnahmen getrennt.
- EA_PSM erfasst die gesetzlichen Voraussetzungen und Einsatzverbote des § 4 Abs. 1 PflSchAnwV. Daraus wurde kein freiwilliges Totalverbot sämtlicher Pflanzenschutzmittel gemacht. Eine zugelassene Ausnahme im Antragsjahr schließt die entsprechende Fläche nach der Richtlinie aus.

Die jeweiligen Belege stehen an jedem Datenobjekt und in den verlinkten Einzelsteckbriefen des Quellenverzeichnisses.

### Zahlungen und Kombinationen

Alle Grundbeträge und ausdrücklich bezifferten Varianten sind jährlich in EUR/ha erfasst. Unterschiedliche Bezugsjahre bleiben getrennt: GL 1a/1b verwenden **Auszahlungsjahre**; AL 13, AL 14, GL 2b, GL 9 und GL 10 verwenden den **Beginn des Verpflichtungszeitraums**. Die vollständigen Zahlungsobjekte mit ihren Bedingungen stehen in den sächsischen Datensätzen unter `data/measures/`. Die folgende Tabelle ist eine Übersicht der Grund-/Variantenbeträge und ersetzt diese Bedingungen nicht.

| Code | Maßnahme | Erfasste Grund- oder Variantenbeträge, EUR/ha/Jahr |
|---|---|---|
| AL 1 | Gewässer- und bodenschonende Begrünung von Ackerflächen | 299 |
| AL 10 | Faunaschonende Mahd auf Ackerland | 131 |
| AL 11 | In situ Erhalt seltener Kulturen | 120 |
| AL 12 | Schwarzbrachestreifen am Ackerrand | 677 |
| AL 13 | Sukzessionsstreifen mit natürlicher bachbegleitender Vegetation auf Ackerland | 3336 / 4535 / 6301 |
| AL 14 | Entwicklung standortgerechter und klimaresilienter Mischwälder auf vormals als Ackerland genutzten Flächen nach Erstaufforstung | 2635 / 3659 |
| AL 15 | Überwinternde Stoppel | 100 |
| AL 2 | Verzicht auf Kulturen mit hohen N-Rückständen nach der Ernte | 69 |
| AL 3 | Umweltgerechte Produktionsverfahren des Ackerfutter- und Leguminosenanbaus | 199 / 139 |
| AL 4 | Extensivierung der Ackernutzung in Überflutungsauen | 241 |
| AL 5a | Selbstbegrünte einjährige Brache auf Ackerland | 114 |
| AL 5b | Selbstbegrünte mehrjährige Brache auf Ackerland | 490 / 48 |
| AL 5c | Mehrjährige Blühfläche auf Ackerland | 713 / 221 |
| AL 6a | Naturschutzgerechte Ackerbewirtschaftung für wildkrautreiche Äcker | 631 / 249 |
| AL 6b | Naturschutzgerechte Ackerbewirtschaftung für Vögel der Feldflur | 661 / 279 |
| AL 7 | Artenreicher Ackerrandstreifen | 686 / 304 |
| AL 8 | Kleinteilige Ackerbewirtschaftung | 122 |
| AL 9 | Insektenschonende Ackerbewirtschaftung in speziellen Gebieten | 270 |
| EA_PSM | Erschwernisausgleich von Kosten und Einkommensverlusten für Pflanzenschutzmittelverbote | 382 / 1527 |
| GL 10 | Entwicklung standortgerechter und klimaresilienter Mischwälder auf vormals als Dauergrünland genutzten Flächen nach Erstaufforstung | 958 / 1395 |
| GL 1a | Artenreiches Grünland – Ergebnisorientierte Honorierung – sechs Kennarten | 94 / 109 / 124 |
| GL 1b | Artenreiches Grünland – Ergebnisorientierte Honorierung – acht Kennarten | 123 / 138 / 153 |
| GL 2a | Angepasste Grünlandnutzung in Überflutungsauen | 364 |
| GL 2b | Neues Dauergrünland aus Ackerland vor allem in Überflutungsauen und auf Moorflächen | 4110 / 5995 |
| GL 3a | Offenlandbiotope mit partieller Pflege und einjähriger Nutzungspause auf den Teilflächen | 525 |
| GL 3b | Offenlandbiotope mit partieller Pflege und zweijähriger Nutzungspause auf den Teilflächen | 380 |
| GL 4a | Naturschutzgerechte Hütehaltung oder Beweidung mit Schafen und/oder Ziegen | 409 |
| GL 4b | Naturschutzgerechte Beweidung mit Raufutterfressern | 380 |
| GL 5a | Spezielle artenschutzgerechte Grünlandnutzung – erste Nutzung ab 01.06. | 397 |
| GL 5b | Spezielle artenschutzgerechte Grünlandnutzung – erste Nutzung ab 15.06. | 422 |
| GL 5c | Spezielle artenschutzgerechte Grünlandnutzung – erste Mahd ab 01.07. bzw. 01.08. | 482 |
| GL 5d | Spezielle artenschutzgerechte Grünlandnutzung – mindestens zwei Nutzungen pro Jahr – Nutzungspause | 534 |
| GL 5e | Spezielle artenschutzgerechte Grünlandnutzung – mindestens zwei Nutzungen pro Jahr – kurze Nutzungspause | 329 |
| GL 6 | Spezielle artenschutzgerechte Grünlandnutzung – Aushagerung | 311 |
| GL 7 | Staffelmahd auf Grünland | 64 |
| GL 8 | Faunaschonende Mahd auf Grünland | 57 |
| GL 9 | Sukzessionsstreifen mit natürlicher bachbegleitender Vegetation auf Grünland | 1145 / 1699 / 2455 |
| GLB 1a | Biotoppflegemahd mit mittlerer Erschwernis – mindestens einmal jährliche Mahd | 708 |
| GLB 1b | Biotoppflegemahd mit hoher Erschwernis – mindestens einmal jährliche Mahd | 1640 |
| GLB 1c | Biotoppflegemahd mit sehr hoher Erschwernis – mindestens einmal jährliche Mahd | 3579 |
| GLB 1d | Biotoppflegemahd mit extrem hoher Erschwernis – mindestens einmal jährliche Mahd | 6093 |
| GLB 2a | Biotoppflegemahd mit mittlerer Erschwernis – mindestens zweimal jährliche Mahd | 862 |
| GLB 2b | Biotoppflegemahd mit hoher Erschwernis – mindestens zweimal jährliche Mahd | 2334 |
| GLB 2c | Biotoppflegemahd mit sehr hoher Erschwernis – mindestens zweimal jährliche Mahd | 5399 |

Bei GL 1a sind 94/109/124 und bei GL 1b 123/138/153 EUR/ha den Auszahlungsjahren 2023–2024, 2025 und ab 2026 zugeordnet. Die Werte 3.336/4.535/6.301 für AL 13 und 1.145/1.699/2.455 für GL 9 gehören zu Verpflichtungsbeginn vor 2025, im Jahr 2025 beziehungsweise ab 2026. AL 14, GL 2b und GL 10 haben in der aktuellen Übersicht ausdrücklich bezifferte Raten für Beginn 2025 beziehungsweise ab 2026; eine fehlende 2024-Rate wurde nicht rückwirkend erfunden.

Die um 382 EUR/ha verminderten AUK-Raten von AL 6a, AL 6b und AL 7 sind bereits als 249, 279 und 304 EUR/ha gespeichert. Die Beziehung zu EA_PSM weist ausdrücklich darauf hin, dass 382 EUR/ha **nicht nochmals** von diesen reduzierten Beträgen abgezogen werden dürfen. Die Kombination bleibt wegen des qualifizierten Flächen- und Rechtsbezugs als `not_determined` berechnungsseitig offen.

Die ÖBL-Abzüge sind dort beziffert, wo die Quellen sie hergeben: 230 bei GL 3a/b, GL 4a/b und GL 5e; 162/158/98/93 bei GL 5a/b/c/d; 204 bei GL 6. Für GL 2a nennt Seite 5, Fußnote 1 der undatierten Kombinationentabelle die Nettoprämie 244 EUR/ha. Der Abzug 120 EUR/ha ist deshalb ausdrücklich als **Rechnung 364 − 244** gekennzeichnet, während der Fakt die tatsächlich gedruckten 244 EUR/ha belegt. Die Nettoprämien 235/264/384/441/107 in den weiteren Fußnoten passen zu den gespeicherten Abzügen.

Bei AL 1, AL 6a/b, GL 2b und GLB bleibt ein nicht eindeutig pauschalisierbarer Kürzungsbetrag `null`. Die ergänzende Tabelle nennt die ÖBL-Zuwendung mit 230 oder 0 EUR/ha je Nutzungscode und berücksichtigt gegebenenfalls weitere Öko-Regelungen; diese Beträge sind nicht automatisch identische AUK-Abzüge für sämtliche Fälle. GLB enthält ausdrücklich die Kürzung nach ÖBL B 2GL aus Teil B der Richtlinie. Bei einigen Brache-/Streifenfällen ist ökologische Bewirtschaftung kombinierbar, ohne dass auf diesem Flächenanteil gleichzeitig eine ÖBL-Zahlung gewährt wird; der Beziehungstext behält diese Unterscheidung.

## Offene Quellen- und Einzelfallkontexte

Zehn explizite offene Kontexte bleiben sichtbar. Sie sind Teil der Erfassung und keine stillschweigend gefüllten Datenlücken.

| Kontext | Gesicherter Stand und verbleibende Grenze |
|---|---|
| AL 4: letztes oder fünftes Jahr | Der Steckbrief vom 07.08.2026 nennt bei Brache das letzte Jahr, bei Düngung/PSM weiterhin das fünfte; die Rechtsfassung nennt jeweils das fünfte. Die Übertragung auf verkürzte Verträge erfordert eine eindeutige Vollzugsklärung. |
| AL 6a: Getreidehäufigkeit | Der Steckbrief vom 08.04.2026 nennt überwiegenden Getreideanbau bezogen auf Antragsjahre, die Rechtsfassung mindestens drei von fünf Jahren mit weiteren Alternativbedingungen. Keine erfundene Umrechnung auf drei-/vierjährige Verträge. |
| AL 6b: PflSchAnwV-Kulisse | Der Steckbriefkopf schließt die Kulisse aus, während derselbe Steckbrief und die Prämienübersicht dort 279 EUR/ha nennen und die Richtlinie die EA-Kombination vorsieht. Beide Aussagen bleiben belegt. |
| AL 14 und GL 10: möglicher Beginn 2024 | Die Steckbriefe nennen mögliche Förderung ab 2024; die aktuelle Prämienübersicht beziffert hier nur Beginn 2025 und ab 2026. Für einen Altfall wird keine Rate angenommen. Zwei separate Kontexte. |
| GL 4b: JRC-CSP-Tierklasse | Die Quelle nennt Rinder ohne Nutzungsrichtung. CAPRI CATT und Eurostat A2000 sind gesichert; die CSP-Unterteilung bleibt offen. |
| AL 5c: Saatgutmischungen | Die Auflage und ihr Referenzlistenbezug sind erfasst; die separate vollständige Saatgut-/Artenliste ist nicht als Katalog importiert. |
| AL 11: seltene Sorten | Auflagen und Verweis sind gesichert; die externe vollständige Sortenliste ist nicht atomar erfasst. |
| GL 1a und GL 1b: Kennarten | Sechs beziehungsweise acht Arten sind gesichert. Die vollständige externe Kennarten-Referenzliste ist nicht als Artenkatalog importiert. Zwei separate Kontexte. |

Weitere Einzelfallgenehmigungen, Förderkulissen und externe Vollzugshinweise bleiben im vollständigen Quellentext sichtbar. Ein fehlender Klassifikationsvorschlag ist keine negative Aussage darüber, ob eine Klasse im Einzelfall sachlich einschlägig sein kann.

Bei AL 6a/b bleibt Stoppelbeweidung optional; die Schaf-/Ziegenalternative wird erst bei tatsächlicher Durchführung verlangt. Bei GL 4a/b ist die Mineralstoffzufütterung eng begrenzt als Futterausnahme erfasst, getrennt von genehmigungspflichtiger sonstiger Zufütterung und von mineralischen Ergänzungsdüngern.

## Projektdateien und Prüfstatus

Der sächsische Datensatz erfüllt die vom Projekt vorgesehenen Katalogvalidatoren und JSON-Schema-Prüfungen. Die landesspezifische Prüfung gegen den bestehenden Katalog ergab `validation_errors: []`, `schema_errors: []` und `passed: true`.

Die 18 quellenspezifischen Regressionstests in `test_sn_auk_2026.py` bestanden. Sie prüfen unter anderem die 44 amtlichen Codes, die tatsächlichen Prämien-/Jahresbezüge, GLB-Neueinstiegssperre, GL-Variantenbäume, Mahd-/Beweidungsalternativen, GL-6-Ausnahme, AL-7-Bezugsgrößen, AL-10-Oder-Partner, Waldklassifikationen, ÖBL-/EA-Zahlungslogik, offene Quellenkonflikte, PDF-Hashes und eindeutige Fakten-/Regel-/Ausnahme-IDs. Das Bestehen eines Tests bedeutet keine menschliche oder behördliche Freigabe.

Alle 84 importierten PDF-Seiten wurden im Originaltext gelesen. Zusätzlich wurden ausgewählte komplexe Layouts visuell anhand gerenderter Seiten geprüft, insbesondere GL 1, GL 4b, AL 13, GLB 2, die Prämienübersicht und die ÖBL-Kombinationen. Das Dokumentreview ist entsprechend `pdf_text`; es wird keine vollständige visuelle oder menschliche Prüfung behauptet.

Die Erfassung ist in den regulären Projektdateien nachvollziehbar:

- `data/measures/`: die 44 sächsischen Maßnahmen mit Zahlungsobjekten, Fassungsbezug und Anforderungsverknüpfungen;
- `data/requirements.json`, `data/requirement_applicability.json` und `data/annotations.json`: Originaltext, strukturierte Fakten/Regeln, Geltungsbereiche und Quellenrechtecke;
- `data/documents.json` und `data/source_supplements.json`: Provenienz, Dokumentidentität und Maßnahmebezug der 43 Original-PDFs;
- `data/relations.json`, `data/classification_assertions.json` und `data/classification_review.json`: Kombinationen, beleggebundene Klassifikationsvorschläge, Dokumentreview und offene Kontexte;
- `tests/test_sn_auk_2026.py`: die 18 quellenspezifischen Regressionen;
- das SCE-Manifest: Original-Download-URLs, Zielpfade, SHA-256 und Bytezahlen zur reproduzierbaren Bereitstellung der PDF-Dateien unter `web/pdf/`.

Weitere Formulare sind nicht als fachlich erfasste Quellen mitgezählt.

Repräsentative stabile IDs sind `sn-2023-auk-al-1-2026`, `sn-2023-auk-al-6a-2026`, `sn-2023-auk-gl-1a-2026`, `sn-2023-auk-gl-4b-2026`, `sn-2023-auk-glb-1a-2026` und `sn-2023-auk-ea-psm-2026`. Die interne Maßnahmenversion bleibt `0.10`.

## Quellenverzeichnis der 43 importierten PDFs

Jeder Link führt zum tatsächlich abgerufenen amtlichen Original. SHA-256 und Bytezahl beschreiben die gespeicherte Datei; spätere Änderungen hinter derselben URL ändern diesen dokumentierten Stand nicht. Die vollständige Provenienz steht in `data/documents.json`; die Download- und Zielpfadangaben stehen im SCE-Manifest.

| Originaldatei / Download | Ausgabe laut Original bzw. ausdrücklich begrenzter Datierung | Seiten | Bytes | SHA-256 |
|---|---|---:|---:|---|
| [2025_Uebersicht_Kombinationen_FRL_AUK-2023.pdf](https://www.smul-foerderung.sachsen.de/download/2025_Uebersicht_Kombinationen_FRL_AUK-2023.pdf) | Kein gedrucktes Standdatum; Dateiname 2025; auf amtlichem Portal abgerufen 21.10.2026 | 5 | 420381 | `8e5c86c67af6d8cc480c21bded04dc430ad9caba4052040f541e99d286d73df9` |
| [FRL_AUK_2023_20251215.pdf](https://www.recht.sachsen.de/vorschrift_gesamt/19912/49216.pdf) | Fassung vom 15.12.2025 | 34 | 368661 | `0963e53f69c4bc56611a6c5611a8cce5ebcc95622dff97cbab95e705969ad451` |
| [Steckbrief_AL_1.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_1.pdf) | Stand 01. Oktober 2026 | 1 | 128772 | `c430126c0379d39276f633c5aa3e3584c68829449477e44c15d42cc519027a19` |
| [Steckbrief_AL_10.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_10.pdf) | Stand 13. Februar 2026 | 1 | 135658 | `dc9056a4b91048fd5e0ec12c89591d621ef48549bc1070fa7be0f0bcf6aee05a` |
| [Steckbrief_AL_11.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_11.pdf) | Stand 13. Februar 2026 | 1 | 140206 | `aeca11b86d31630165dea38d7913811e3077a8d3a44f8486e811ba620cec5c27` |
| [Steckbrief_AL_12.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_12.pdf) | Stand 13. Februar 2026 | 1 | 139714 | `496fb3cf62976b5d92c2a27124a254179548f8eef4915031bb40733b4a7b266e` |
| [Steckbrief_AL_13.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_13.pdf) | Stand 7. Januar 2026 | 1 | 143927 | `50a35304ae841754e5954c5502755f924578db7313304d3f2f668dce31fb727f` |
| [Steckbrief_AL_14.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_14.pdf) | Stand 7. Januar 2026 | 1 | 138085 | `895df3969360643fc56f6ac91f4a5d08eed94cce1ea2bcdfabbfa14e83bb2548` |
| [Steckbrief_AL_15.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_15.pdf) | Stand 13. Februar 2026 | 1 | 139017 | `a7ef2ecf5d12a4304044598015d7cbd80ae447d6bb26aaf8ed27500ed33dbe3a` |
| [Steckbrief_AL_2.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_2.pdf) | Stand 7. August 2026 | 1 | 132567 | `7805a9e61d40367632ad8d7b999e275e014d808aa0f84c9dac27766d9e85d345` |
| [Steckbrief_AL_3.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_3.pdf) | Stand 13. Februar 2026 | 1 | 138305 | `7771f639427986b5cb72141c9a9f6db2dec527ea21206488412ad17fc89cbff4` |
| [Steckbrief_AL_4.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_4.pdf) | Stand 7. August 2026 | 1 | 131162 | `8339aa08b21d87aed9d4c97f1ff4b661fa84837400747fe176e9dd11d837f477` |
| [Steckbrief_AL_5a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_5a.pdf) | Stand 13. Februar 2026 | 1 | 143128 | `786ba7f47e5148d13acba6101ded5629baf645d83f9db811eaf81d06385c96b5` |
| [Steckbrief_AL_5b_20231116.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_5b_20231116.pdf) | Stand 13. Februar 2026 | 1 | 135886 | `98c70de23a42258c5d868928de6a24bdc140a09d52ebf3757615b4b518bd5060` |
| [Steckbrief_AL_5c_20231116.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_5c_20231116.pdf) | Stand 13. Februar 2026 | 2 | 149507 | `5238b6206dc9d9da47653b12ad6cbd5cebe94656f058cbd0ace3220fa5302648` |
| [Steckbrief_AL_6a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_6a.pdf) | Stand 8. April 2026 | 1 | 139509 | `a431ecd7340825b8f975d95970f457d51d0cd81fbacd57cf786618e0e50f9061` |
| [Steckbrief_AL_6b_20231116.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_6b_20231116.pdf) | Stand 13. Februar 2026 | 1 | 143253 | `4f8094758be02b1dc315c1b3d94975eb11b574c888d36a74dfb6f4212ce6cd69` |
| [Steckbrief_AL_7_20231116.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_7_20231116.pdf) | Stand 13. Februar 2026 | 1 | 141768 | `1b98d858464f9bf4486f3980c36ee13a8207967a8f8ea9712e2451037a5cdefa` |
| [Steckbrief_AL_8.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_8.pdf) | Stand 13. Februar 2026 | 1 | 141028 | `47ba257a847233dd46a9ae7ef461382ac74ac9cafcc917bc76a03039853ab43c` |
| [Steckbrief_AL_9.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_AL_9.pdf) | Stand 13. Februar 2026 | 1 | 139861 | `b642e594b14d031c809719c6685d33665c10f7d0d28c92546744834ad6d5ad78` |
| [Steckbrief_EA_PSM.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_EA_PSM.pdf) | Stand 12. Mai 2025 | 1 | 127303 | `254b0078e751477ac5243390528a185212dc471adfb189769833af3d6fd6b05c` |
| [Steckbrief_GLB_einmalige_Mahd_2023-08-28.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GLB_einmalige_Mahd_2023-08-28.pdf) | Stand 13. Februar 2026 | 1 | 203187 | `20af2f598f10b296c491ef66d831e0ead1850857a3a47d7deb21e6ec18fb7f0a` |
| [Steckbrief_GLB_zweimalige_Mahd.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GLB_zweimalige_Mahd.pdf) | Stand 13. Februar 2026 | 1 | 202098 | `fd8e6e1c086169d2e5edf98c7c865f8e7b2b903eb80794226c5332984d1bfaed` |
| [Steckbrief_GL_1.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_1.pdf) | Stand 13. Februar 2026 | 1 | 142320 | `6ed6c62295080979d6695c3863dd2fe1d2e14c75b1ad92f796a843f095aef7ab` |
| [Steckbrief_GL_10.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_10.pdf) | Stand 7. Januar 2026 | 1 | 139000 | `ae6ff976c8571efd8b4138535fc3e194b3dc58eb3aa782a09c1d80ef93271133` |
| [Steckbrief_GL_2a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_2a.pdf) | Stand 13. Februar 2026 | 1 | 141492 | `576b99a326c6cc1f19ff92c5760e9babfaf11aba1394f49eb5d98345f4a7337d` |
| [Steckbrief_GL_2b.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_2b.pdf) | Stand 13. Februar 2026 | 1 | 145601 | `b05a202ae6f73dc22906d0a7e7eefb33bb8b694a7b3dfd804bb9102180593350` |
| [Steckbrief_GL_3a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_3a.pdf) | Stand 13. Februar 2026 | 1 | 144132 | `7a3a0340a6b9b35363974b044c32bcc00975169af73b6c518a05478e1658d4c7` |
| [Steckbrief_GL_3b.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_3b.pdf) | Stand 13. Februar 2026 | 1 | 145543 | `5bfd6ad62b948c6f578867347ece872c0551fd267ba590bc456776ec2f9babdf` |
| [Steckbrief_GL_4a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_4a.pdf) | Stand 13. Februar 2026 | 1 | 148258 | `7844e9e275675ba10218c878b8a40c89cc135e1972abd2c77912c5ca744c2bc5` |
| [Steckbrief_GL_4b.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_4b.pdf) | Stand 13. Februar 2026 | 1 | 150613 | `e94d2d7a89c75c8d63dbaac1b635d789edc32f3edc1b7e662d599310d8790f40` |
| [Steckbrief_GL_5a.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_5a.pdf) | Stand 13. Februar 2026 | 1 | 146274 | `a28c028b70613a6a4d7ae63ec028c29f4dca9c2ecffa5e154929408e1d8c4933` |
| [Steckbrief_GL_5b.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_5b.pdf) | Stand 13. Februar 2026 | 1 | 146856 | `0f0e845752bc3ee44a0d92dc7cbe08bcb063fdfa3cb142b39250923d5570493a` |
| [Steckbrief_GL_5c.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_5c.pdf) | Stand 13. Februar 2026 | 1 | 146816 | `e4f17f970bd4982631cf032c54ce66643bd8e0d406c22cb2ddafa10537546b4c` |
| [Steckbrief_GL_5d.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_5d.pdf) | Stand 13. Februar 2026 | 2 | 148938 | `a46c8e3549cfc33514d72b2c92ea840152170008e4692da2fd19bfd00ce1f30a` |
| [Steckbrief_GL_5e.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_5e.pdf) | Stand 13. Februar 2026 | 1 | 146823 | `f91473453f3472044bed3b2bed3acdfb4306f5cda7f68f73976b07d6c34cb99f` |
| [Steckbrief_GL_6.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_6.pdf) | Stand 13. Februar 2026 | 1 | 145584 | `56f61bf4a3b126d11c98249cc87deb347a92e323aed0a35d1dff168cf0171225` |
| [Steckbrief_GL_7.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_7.pdf) | Stand 13. Februar 2026 | 1 | 140186 | `03e3690c55cb853a9daf45717d85fc55a9957fd5280cb74aea801171277f2bc1` |
| [Steckbrief_GL_8.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_8.pdf) | Stand 13. Februar 2026 | 1 | 138510 | `98e98c080e7a3dd829035cc1985b505aa42cd54950fc7a6832dae5ac63ad08b6` |
| [Steckbrief_GL_9.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_GL_9.pdf) | Stand 7. Januar 2026 | 1 | 144743 | `85b0b417fba0a28ad6419e09e590229852eeaba3a4fa1a2f2e99600339e5db1e` |
| [Steckbrief_allg_Foerderverpflichtungen_AL.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_allg_Foerderverpflichtungen_AL.pdf) | Stand 12. Mai 2025 | 1 | 54638 | `dfff7004686313938f777deeeec608e08d968047b012c3723fe54bd7ac11f4bc` |
| [Steckbrief_allg_Foerderverpflichtungen_GL.pdf](https://www.smul-foerderung.sachsen.de/download/Steckbrief_allg_Foerderverpflichtungen_GL.pdf) | Stand 12. Mai 2025 | 1 | 55181 | `f6fd5a218aa5f9a3fd71e214e24b180bb80c4a510b6df1a3b5f809cca293cd70` |
| [Uebersicht_Zuwendungen_FRL_AUK_2023.pdf](https://www.smul-foerderung.sachsen.de/download/Uebersicht_Zuwendungen_FRL_AUK_2023.pdf) | Stand 07.01.2026 | 3 | 143186 | `359a4ee2594bfd2e6f88e72201c4dc84c862d9b7e68b4a59dede25b3c0dd9ea9` |

Original-PDFs insgesamt: **6.537.677 Bytes**.
