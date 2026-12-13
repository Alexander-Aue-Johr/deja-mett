# BB/BE KULAP 2014 – unabhängige Zweitprüfung der Fassung vom 14.09.2020

**Ergebnis: zwei bestätigte Befundkomplexe korrigiert.** Sie betreffen die Anwendbarkeit von acht bestehenden Anforderungen: sieben betriebliche Öko-Regeln sowie die allgemeine Kombinations-Antragspflicht für G2. Der Patch ergänzt 29 Maßnahmenverknüpfungen und präzisiert die sachliche Reichweite von drei Fakten. Die 14 Maßnahmen, 414 Anforderungen/Kontexte, 703 Fakten, 42 Regeln, 43 Zahlpositionen, 576 Beziehungen, 53 Klassifikationsvorschläge und 1.593 Quellenanker bleiben als Bestand erhalten.

**Tatsächliches Prüfdatum: 13.12.2026 (Europe/Berlin).** Der Dateiname trägt auftragsgemäß 2026-12-12. Die Ersterfassungsberichte mit 2026-12-11 im Namen wurden laut Auftrag tatsächlich am 12.12.2026 geprüft. Die Zweitprüfung ist keine menschliche oder behördliche Abnahme.

## 1. Quelle, Vorgehen und Reichweite

Original: `sources/pdf/doc-supp-bb-kulap-2014-fassung-2020.pdf`, Dokument-ID `doc-supp-bb-kulap-2014-fassung-2020`. 24 physische Seiten, 284.714 Bytes, SHA-256 `fa9d0bd4539e6a0f3eeb976c5945f6e8148d46339fc7b6bf30b7cc4c8c691263`. Vollständiger Titelanfang, Seitenfolge und Ende einschließlich vier Anlagen sind vorhanden; keine Umnummerierung, Beschneidung oder Ersetzung. Fassung und Inkrafttreten: 14.09.2020; Geltungsende: 31.12.2023; Förderperiode: 2014. PDF-Erstellungs-/Änderungsdaten sind keine Richtlinienfassung. Die Quelle gilt gemeinsam für Brandenburg und Berlin; Teil F entfällt. Es wird keine heutige Antragsöffnung oder Förderzusage abgeleitet.

Alle 24 Originalseiten wurden vor der Detailprüfung der kanonischen Datensätze gelesen. Drei getrennte Fachprüfungen deckten B/C, D/E sowie G und Anlage 4 ab. Die allgemeinen Regeln und Anlagen 2–3 wurden zusätzlich zentral geprüft. Die Matrix wurde zweimal unabhängig aus dem Original erschlossen und vollständig in vergrößerten Ausschnitten visuell gelesen. Frühere Vollprüfungsbehauptungen oder Tests wurden nicht als Quellenbeweise übernommen. Ein festes Fehlerziel gab es nicht.

Anschließend wurden Quelle→Daten auf wesentliche Auslassungen und Daten→Quelle auf unbelegte Aussagen geprüft. Die Prüfung umfasst direkte Maßnahmenlisten, Applicability-Zuordnungen und faktinterne Bedingungen. Zweck, Definition, Erlaubnis, Pflicht, Verbot, Ausnahme und Rechtsfolge bleiben getrennt. Bestehende IDs und die gemeinsame Länderzuordnung `region_ids=["BB","BE"]` bleiben erhalten.

Der vollständige maschinenlesbare Nachweis steht in `BB_KULAP_2020_ZWEITPRUEFUNG_2026-12-12.json`: eindeutiges Requirement-Ledger mit allen Fakt-/Regel-IDs und Seiten, 43 Zahlungsprüfungen, 53 Primärdefinitionsprüfungen, 576 Relationsprüfungen, jede der 1.064 Matrixzellen und alle 1.593 Anker. Dieser Bericht erläutert die Entscheidungen und enthält zusätzlich ein kompaktes Requirement-Verzeichnis. Die Zahlen wurden aus eindeutigen IDs berechnet.

| Prüfgegenstand | Vorher | Nachher |
|---|---:|---:|
| Gemeinsame Maßnahmen | 14 | 14 |
| Anforderungen / Quellenkontexte | 414 | 414 |
| Fakten | 703 | 703 |
| Regeln | 42 | 42 |
| Zahlpositionen | 43 | 43 |
| Bindungsbezogene Beziehungen | 576 | 576 |
| JRC-/CAPRI-Vorschläge | 53 | 53 |
| Quellenanker | 1593 | 1593 |
| Applicability-Gruppen | 4 | 4 |

## 2. Bestätigte Korrekturen

### BB2020-ZP-01 – betriebliche Öko-Regeln waren zu eng zugeordnet

Die Förderung ökologischer Anbauverfahren wird in II B1.2 auf den gesamten Betrieb bezogen. Einzelne Nachbarregeln begrenzt das Original ausdrücklich auf Teilmaßnahmen: II B1.3.2b auf B1.2a, Buchstabe d auf B1.2b und Buchstabe e auf B1.2d/e. Diese Einschränkungen stehen bei den sieben hier betroffenen Absätzen nicht. Ihre Voraussetzungen sind betriebliche Ackerflächen, tatsächlich durchgeführte Aussaat, die konkrete Futterflächenkonstellation oder vorhandenes Dauergrünland.

Der Ausgangsbestand verknüpfte sechs dieser Requirements ausschließlich mit B1a und die jährliche DGL-Nutzung ausschließlich mit B1b. Damit fehlten sie bei anderen B-Förderanlässen, obwohl der sachliche Tatbestand im Betrieb vorliegen kann. Die Quelle liefert keinen tragfähigen Grund, den Teilmaßnahmenverweis eines Nachbarbuchstabens auf sie zu übertragen. Diese Abgrenzung wurde nach dem ersten Befund nochmals durch einen zweiten Fachprüfer und zentral am Original gegengeprüft.

Korrigiert sind die direkten Requirement-Listen und die bestehenden Applicability-Einträge auf B1a–e. Sie werden als gemeinsame B-Regeln in der bestehenden Gruppe geführt. Acker-/Aussaat-/Restflächenbedingungen und die eng begrenzten Ausnahmen bleiben maßgeblich. Beim Nachfrucht-Fact ist der Acker-/Anbaukontext ausdrücklich ergänzt; die zwei DGL-Nutzungs-Facts erhalten die Bedingung, dass im Betrieb DGL vorhanden ist. Die ausdrücklich engeren Nachbarregeln bleiben enger.

| Requirement-Suffix¹ | Abschnitt / physische Seite | Vorher | Korrigierter sachlicher Bezug |
|---|---|---|---|
| `b-legume-share` | II B1.3.2c, S. 6 | B1a | Gemeinsame B-Regel nach II B1.3.2c: mindestens 10 % Leguminosen/Leguminosengemenge auf der Betriebsackerfläche, sofern diese mehr als 10 ha umfasst. Die Befreiung bis einschließlich 10 ha bleibt erhalten. |
| `b-legume-successor` | II B1.3.2c, Folgeabsatz, S. 6 | B1a | Gemeinsame B-Regel nach II B1.3.2c ausschließlich nach Ende des Leguminosen-/Gemengeanbaus auf Acker im Antragsjahr, bei Luzerne nach drei- bis fünfjährigem Anbau. Abtragende Winterkultur oder Winterzwischenfrucht bleiben alternative Nachfolgen. |
| `b-legume-seed-composition` | II B1.5c, S. 7 | B1a | Gemeinsame B-Regel nach II B1.5c bei tatsächlicher Aussaat von Leguminosengemengen: Gewichtsanteile an der Aussaatmenge nach Korngröße; Saatgutbelege, Rückstellproben oder andere geeignete Belege. Eigenerklärungen reichen nicht. |
| `b-forage-diversification-exception` | II B1.5d, erste zwei Sätze, S. 7 | B1a | Gemeinsame B-Regel nach II B1.5d bei mehr als 75 % Gras/Grünfutterpflanzen und/oder Leguminosen auf der Ackerfläche, vorbehaltlich der Befreiung nach B1.5e. Jährlicher Nachweis von 0,5 RGV/ha dieser Flächen zusammen mit DGL; Diversifizierungsausnahme für diese Flächen. Quelle nennt hier nicht 'mindestens' oder 'mittlerer'. |
| `b-forage-remainder` | II B1.5d, letzter Satz, S. 7 | B1a | Gemeinsame B-Regel ausschließlich innerhalb der Konstellation II B1.5d: übersteigt die Restackerfläche 10 ha, sind dort die Diversifizierungsanforderungen einzuhalten. Die ausdrücklich auf B1.2a begrenzten Nachbarregeln werden dadurch nicht allgemein übertragen. |
| `b-forage-small-holding` | II B1.5e, S. 7 | B1a | Gemeinsame B-Ausnahme nach II B1.5e bei höchstens 10 ha Betriebsackerfläche, ausschließlich von Prüfung und Viehbesatznachweis nach II B1.5d. Der gesonderte B1b-Mindestbesatz nach II B1.3.2d bleibt erhalten. |
| `b-grassland-annual-use` | II B1.5f, S. 7 | B1b | Gemeinsame B-Regel nach II B1.5f für vorhandenes Dauergrünland des Betriebs: im Verpflichtungszeitraum mindestens einmal jährlich bis 15. Oktober durch Beweidung und/oder Mahd mit Beräumung nutzen. Die Bedingung begründet keine Anlage von DGL oder Mahd-/Weidepflicht auf anderen Flächennutzungen. |

¹ Alle Requirement-IDs beginnen mit `req-bb-kulap-2020-`; im JSON stehen sie ungekürzt.

**Originalwortlaut und genaue betroffene IDs:** Die folgenden Zitate folgen den vorhandenen PDF-Wortläufen mit zusammengeführten Zeilen; PDF-Zeilenendtrennungen können erhalten sein. Die Anker wurden erneut mit den Originalpositionen verglichen.

**`req-bb-kulap-2020-b-legume-share` – physische S. 6:**

> Auf mindestens 10 % der Ackerfläche müssen Leguminosen und / oder Leguminosengemenge angebaut werden. Betriebe mit kleiner gleich 10 ha Ackerfläche sind davon befreit.

Fakten: `fac-bb-kulap-2020-b-legume-share`, `fac-bb-kulap-2020-b-legume-small-holding`.
Regeln: `rule-bb-kulap-2020-b-legume-small-holding`.

**`req-bb-kulap-2020-b-legume-successor` – physische S. 6:**

> Nach Beendigung des Anbaus von Leguminosen und / oder Leguminosengemengen im Antragsjahr (bei Luzerne nach drei- bis fünfjährigem Anbau) ist eine abtragende Winterkultur oder Winterzwischenfrucht anzubauen.

Fakten: `fac-bb-kulap-2020-b-legume-successor`.
Regeln: keine.

**`req-bb-kulap-2020-b-legume-seed-composition` – physische S. 7:**

> Bei der Aussaat von Leguminosengemengen muss der Gewichtsanteil bei großkörnigen Leguminosen mindestens 60 % und bei kleinkörnigen Leguminosen mindestens 20 % an der Aussaatmenge betragen. Die Anteile müssen anhand von Saatgutbelegen, Rückstellproben u. a. nachgewiesen werden (Eigenerklärungen sind nicht ausreichend).

Fakten: `fac-bb-kulap-2020-b-legume-seed-large`, `fac-bb-kulap-2020-b-legume-seed-small`, `fac-bb-kulap-2020-b-legume-seed-proof`.
Regeln: keine.

**`req-bb-kulap-2020-b-forage-diversification-exception` – physische S. 7:**

> Werden auf mehr als 75 % der Ackerfläche Arten der Hauptkultur „Gras oder andere Grünfutterpflanzen“ und / oder „Le- guminosen“ angebaut, muss für diese Flächen zusammen mit dem Dauergrünland ein jährlicher Viehbesatz von 0,5 RGV je ha nachgewiesen werden. Diese Flächen unterliegen dann nicht der Anbaudiversifizierung.

Fakten: `fac-bb-kulap-2020-b-forage-share-threshold`, `fac-bb-kulap-2020-b-forage-stocking`, `fac-bb-kulap-2020-b-forage-diversification-exempt`.
Regeln: `rule-bb-kulap-2020-b-forage-stocking-condition`, `rule-bb-kulap-2020-b-forage-exemption-condition`.

**`req-bb-kulap-2020-b-forage-remainder` – physische S. 7:**

> Übersteigt die restliche Ackerfläche 10 ha, müssen für die verbleibenden Flächen die Anforderungen der Anbaudiversifizierung eingehalten wer- den.

Fakten: `fac-bb-kulap-2020-b-forage-remainder`.
Regeln: keine.

**`req-bb-kulap-2020-b-forage-small-holding` – physische S. 7:**

> Die Prüfung nach II B 1.5 Buchstabe d) erfolgt nicht bei Betrieben mit kleiner gleich 10 ha Ackerfläche. Diese müssen keinen jährlichen Viehbesatz von 0,5 RGV je ha nachweisen.

Fakten: `fac-bb-kulap-2020-b-forage-small-holding`.
Regeln: keine.

**`req-bb-kulap-2020-b-grassland-annual-use` – physische S. 7:**

> Der Zuwendungsempfänger / die Zuwendungsempfängerin nutzt das Dauergrünland im Verpflichtungszeitraum mindes- tens einmal jährlich bis zum 15. Oktober durch Beweidung und / oder Mahd mit Beräumung des Mähgutes.

Fakten: `fac-bb-kulap-2020-b-grassland-annual-use`, `fac-bb-kulap-2020-b-grassland-use-frequency`.
Regeln: keine.

Wortlaut, Zahlen, Operatoren, Einheiten, Quellenanker und die drei zugehörigen Regelbäume bleiben erhalten. Die Erweiterung erzeugt keine neuen JRC-/CAPRI-Assertions. Insbesondere wird die ≤10-ha-Ausnahme aus B1.5e nicht auf den gesonderten B1b-Mindestbesatz nach B1.3.2d ausgedehnt.

### BB2020-ZP-02 – allgemeine Kombinations-Antragspflicht fehlte bei G2

Betroffen: `req-bb-kulap-2020-common-application-combinations`, Fact `fac-bb-kulap-2020-common-application-combinations`; physische S. 19, ergänzend Anlage 1 auf S. 21.

> Der Antragsteller / die Antragstellerin hat zu beachten, dass nur zulässige Kombinationen beantragt werden (Anlage 1) (Kom- binationstabelle).

Vorher war diese allgemeine Pflicht nur den 13 flächenbezogenen Maßnahmen zugeordnet. III.1.1 enthält keine G2-Ausnahme; Anlage 1 nennt zudem neun ausdrückliche Natura-FP50/G2-Ausschlüsse. Der Patch ergänzt deshalb G2 in der direkten Requirement-Liste und im bestehenden Applicability-Eintrag. Die konkrete Kombinationstabelle und sämtliche bestehenden Einzelverbote bleiben unverändert. Weiße Leerzellen werden weiterhin weder zur Freigabe noch zum Verbot.

### Änderungsumfang

| Datei | Inhalt der Änderung |
|---|---|
| `data/requirements.json` | Sieben B-Coverage-/Review-Einträge, davon drei Fakten mit präzisierter sachlicher Reichweite; Originaltexte unverändert |
| `data/requirement_applicability.json` | Sieben B-Zuweisungen und eine G2-Ergänzung |
| `data/measures/bb-2014-kulap-b1a-2020.json` bis `b1e-2020.json` | Zusammen 28 zusätzliche Verknüpfungen vorhandener Requirements |
| `data/measures/bb-2014-kulap-g2-2020.json` | Eine zusätzliche Verknüpfung der allgemeinen Kombinations-Antragspflicht |
| `docs/BB_KULAP_2020_ZWEITPRUEFUNG_2026-12-12.md` und `.json` | Neue unabhängige Prüfberichte |

## 3. Fachprüfung der übrigen Inhalte

**Allgemeine Teile I/III.** Die 0,3-ha-Grenze bleibt auf die einzelne Förderfläche bezogen; die 2-GVE-Grenze auf die betriebliche LF. Die 250-EUR-Bagatellgrenze gilt je Unternehmen, Jahr und EU-Code. Allgemeiner Empfängerkreis B–E und eigener G-Empfängerkreis bleiben getrennt. Umwandlung, Anpassung, Flächenerweiterung, Übertragung und Bodenordnung sind unterschiedliche Tatbestände. Die 15 Arbeitstage bei höherer Gewalt beginnen mit der Meldefähigkeit; die verspätete Zahlungsbeantragung wird dagegen nach Kalendertagen beurteilt. Die Quelle rechtfertigt keine pauschale Sanktionsfreiheit oder unbedingte Zahlungsgarantie.

**B/C.** Die fünf Öko-Grundbeträge und die ab Zahlungsjahr 2021 erhöhten Einführungssätze für c–e stimmen mit dem Original überein. Die höheren Sätze gelten in Verpflichtungsjahren 1–2; ein zusätzlicher Eintrittsstichtag wird nicht erfunden. Der Kontrollkostenzuschlag hat genau einen gemeinsamen Betriebsjahresdeckel von 600 EUR über alle B-Nutzungen. Die Prüfung bestätigt die Trennung von Kulturartenvielfalt und Fruchtfolge sowie die bedingten 75-%-/10-ha-/0,5-RGV-Regeln. C1a bleibt temporäre Ackernutzung als Grünland; C1b dauerhafte Umwandlung mit DGL-Status ab Beginn. Die allgemeine DGL-Definition begründet keine zusätzliche vorherige Fünfjahresnutzung.

**D1–D4/E1.** Mineralischer Stickstoff ist nicht mit sämtlichen Mineraldüngern gleichgesetzt. D2-Varianten und ihre Naturschutzbestätigungen bleiben getrennt; die Tierdichtegrenze während einer Nutzungsbeschränkung begründet keine Beweidungserlaubnis. D3 bewahrt alle fünf Pflegevarianten und die einschlägigen Flächen-/Abstimmungsbedingungen. Ein prozentualer ungemähter Anteil steht in dieser Fassung nicht ausdrücklich und wird nicht aus einem Prüfrisiko ergänzt. D4 bewahrt 10 cm unter mittlerem Gelände einschließlich Markierung und Wasserbehördenbestätigung; die bedingte Absenkung **um** 20 cm ist kein absolutes Stauziel. E1 erhält 40–100 Bäume/ha, Schnitt im ersten oder zweiten Verpflichtungsjahr, jährliche Unterwuchspflege bis 15. Juni und 6,50 EUR je gepflegtem Baum mit gesondert belegtem Jahreskontext.

**G1/G2.** Saat-/Pflanzgut, kleine Partien und Dauerkulturen als Genreserve bleiben getrennt. Die 10-ha-Sortengrenze und die 100-ha-Betriebsgrenze sind Förderobergrenzen. Die Bezugseinheit des 296-EUR-Zuschlags bleibt offen; der 400-EUR-Deckel ist keine zusätzliche Zahlung. G2 enthält acht benannte Rassen, vier Tiergruppen-Grundprämien und einen bedingten Bereitstellungszuschlag. Die Bereitschaft zur Genbankbereitstellung auf Anfrage wird nicht mit der tatsächlichen Bereitstellung für die zusätzliche Zahlung gleichgesetzt. Keine neue Alters-/Geschlechtsklasse wird aus einem Zuchtbezug abgeleitet.

**Anlagen 2–4.** Die Begriffsdefinitionen und alle fünf ausdrücklich ausgeschlossenen Nutzungen der Anlage 2 sind erhalten. Anlage 3 enthält 27 Kategorien und 44 Faktoren; RGV/GVE, Alters-/Gewichtsgrenzen und alternative Mastphasen wurden vollständig geprüft. Mutterschafe haben ihren eigenen Zeilenbeleg ohne importierte Altersgrenze. Anlage 4 bewahrt die artspezifischen Abstände, die zulässige 40-cm-Trennung anderer Selbstbefruchter und die Grenzwerte je 150-m²-Prüfstreifen. Die Anerkennung größerer Antragsflächen wird nicht zu einer unbelegten allgemeinen Flächensperre. Historische Kontakte sind Quellenkontext.

## 4. Vollständige Matrix- und Relationsprüfung

38 Zeilen × 28 Spalten ergeben 1.064 einzeln dokumentierte Zellen. Zeilen-/Spaltenbindungen und Zahlencodes wurden an der Originalgrafik gelesen. Die beiden unabhängigen Ableitungen stimmen semantisch überein. Schwarze Dreiecke sind von einem roten Eckmarker zu unterscheiden. Die Zahl 251 EUR bei D1b→D2b wurde zusätzlich vergrößert kontrolliert.

| Zellbedeutung | Anzahl | Behandlung |
|---|---:|---|
| Bezifferte Diagonale | 27 | Einzelbindungsprämie, keine Kombination |
| Leere G2-Diagonale | 1 | Offen; keine erfundene G2-Pauschale |
| Gelbe Zelle mit Betrag | 38 | Summe laut Original |
| Gelbe Leerzelle | 8 | Kombination ausgewiesen, Betrag wegen Untervarianten nicht eindeutig |
| Blaue Zelle | 24 | Ausgewiesener abgesenkter Satz |
| Schwarzes Dreieck | 21 | Beide Verpflichtungen, nur höherer Satz |
| Strich | 867 | Ausdrücklicher Ausschluss auf demselben Schlag |
| Weiße Leerzelle außerhalb Diagonale | 78 | Weder Erlaubnis noch Verbot abgeleitet |

Die 134 Matrix-Requirements mit 264 Fakten decken sämtliche entsprechenden Zellen ab; die Diagonalbeträge sind mit den bereits vorhandenen Einzelzahlungen verbunden. Alle 87 textlosen Tabellenanker stimmen in Lage und Farbkontext mit tatsächlich leeren Originalzellen überein. Dies sind acht gelbe Leerzellen, 78 weiße Leerzellen und die leere G2-Diagonale.

Die vollständige Relationsgegenprüfung ergibt genau 576 vorhandene maßnahmenübergreifende Binding-Paare: 523 Verbote und 53 Kombinationen. Die Kombinationen bestehen aus 27 Summenfällen, zwölf abgesenkten expliziten Gesamtbeträgen und 14 Fällen des höheren Satzes. Es fehlen keine erwarteten Paare; zusätzliche oder doppelte semantische Paare wurden nicht festgestellt. 86 ausdrückliche Binnenzellen derselben kanonischen Maßnahme werden über die Requirements bewahrt und erzeugen keine künstlichen Zwischenmaßnahmen-Selbstrelationen.

Im Hauptblock bestehen 13 unterschiedliche Spiegelpaare, davon zwei innerhalb derselben kanonischen Maßnahme. Die elf maßnahmenübergreifenden Strich/Leer-Asymmetrien bleiben richtungsgetreu. Beispiele sind D1→D2a und D4→G1 als ausdrückliche Striche bei leerer Gegenrichtung. Die Natura-FP50-Zeile 11/G2 bleibt leer; die übrigen neun G2-Naturazeilen sind gestrichen. Die Matrix wird nicht um später einsetzende Öko-Zuschläge ergänzt.

## 5. Klassifikationen und verbleibende Grenzen

Alle 53 Assertions wurden an den vorhandenen Primärdefinitionen einschließlich relevanter Eltern, Kinder und Geschwister geprüft. Grundlage sind die verifizierte 76-seitige JRC-Methodologie-PDF `sources/pdf/doc-supp-csp-methodology.pdf` (SHA-256 `b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35`) sowie die amtlichen CAPRI-Code-Listensnapshots mit überprüfter Manifest-Prüfsumme. Lexikalische Ähnlichkeit wurde nicht als Zuordnungsbeweis verwendet. Auch der Namensraum von CAPRI-Codes und die Gegenstände von Verboten/Erlaubnissen wurden berücksichtigt.

Es ist keine zusätzliche oder geänderte Klassifikationsassertion erforderlich. Die 53 Einträge bleiben `proposed`, ihr menschlicher Reviewstatus bleibt `not_reviewed`. Alle 14 Maßnahmen bleiben `partial`. Die vergrößerte Applicability einzelner B-Regeln führt nicht automatisch zu zusätzlichen Klassen.

| Grenze | Physische Seiten | Ergebnis |
|---|---|---|
| L01: source_conflict | 9, 21 | C1b verlangt ab Verpflichtungsbeginn DGL-Hauptbodennutzung, während die Matrix die Kombination mit Ba (Öko-Acker) nennt. Die Originalpaarung bleibt; keine selbständige Umschreibung zu Bb. |
| L02: source_conflict | 11, 21 | D2g nennt im Haupttext vor dem 15. Juni, in der Matrix bis zum 15.6. Der Grenztag bleibt offen; keine Pflicht zu zwei tatsächlich ausgeführten Jahresnutzungen aus den Zeitfenstern. |
| L03: source_ambiguity | 4, 19 | I6.6 enthält die doppelte Vorjahresformulierung; III1.1 den nicht eindeutig bezogenen Ausdruck Folgejahr; III1.2 erstes Antragsjahr neben allgemeinem Beginn nach Antragstellung. Keine eigenmächtige Kalenderharmonisierung. |
| L04: missing_explicit_payment_unit | 16, 24 | 296 EUR Kleinpartienzuschlag ohne ausdrückliche Bezugseinheit; 400 EUR Betriebsjahresdeckel getrennt. Bis 1 ha/Sorte und die >1-ha-Antragskonstellation in Anlage 4 begründen keine erfundene ha×Sorte-Formel. |
| L05: source_boundary_gap | 23 | Equiden unter und über sechs Monaten sind getrennt bezeichnet; genau sechs Monate ist im Original keiner Kategorie zugewiesen. |
| L06: directional_table_ambiguity | 21 | 13 asymmetrische Hauptblockpaare, darunter zwei innerhalb derselben kanonischen Maßnahme; elf maßnahmenübergreifende Asymmetrien. Leere Gegenrichtungen bleiben offen. G2/11 ist leer, neun weitere Natura-G2-Zellen sind ausdrückliche Striche. |
| L07: external_dependency | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24 | Historische Rechtsakte, EPLR/Förderartenliste, Merkblätter, amtliche Kulissen und Nutzungscodeverzeichnisse, Bescheide, Öko-Kontrollnachweise, Naturschutz-/Wasserbestätigungen, Saatgutregelungen und Erhaltungszuchtprogramme sind eigenständige externe oder individuelle Abhängigkeiten. Keine Erfüllungsbehauptung aus der Richtlinie. |
| L08: qualified_taxonomy_mapping | 6 | JRC O1X definiert den neueren EU-Ökorahmen, die historische Richtlinie verweist auf 834/2007. Die vorhandenen Organik-Zuordnungen bleiben qualifizierte Vorschläge; alle 53 Assertions proposed und human not_reviewed. |
| L09: acceptable_partial_normalisation | 23 | Einige Mastphasen-Kurzlabels enthalten nur einen Ausschnitt. Vollständiges Evidenzzitat und Kontext halten Mastschweine einschließlich Wildschwein und die alternativen Berechnungswege fest. Keine bestätigte Fehlzuordnung, keine Addition alternativer Faktoren. |

## 6. Tatsächlich ausgeführte technische Prüfungen

Prüfungen wurden am unveränderten neuen Export ausgeführt, anschließend an den korrigierten Daten wiederholt, soweit sie von den Änderungen betroffen sind. Frühere Fehlerzahlen wurden nicht übernommen.

| Prüfung | Ausgangsstand | Abschluss | Einordnung |
|---|---|---|
| `python -B -m tools.build_catalog --check --verify-pdfs` | Exit 1, 21 Meldungen | Identische 21 Meldungen | Ausschließlich fehlende ältere Tiermodell-Manifeste/-Assets im Export; keine neuen Diagnosen |
| Vorhandenes JSON-Schema, Draft 2020-12 | 97 Fehler außerhalb des Zielbestands | Identische 97, Zielbestand 0 | Fünf doppelte HH-Quellenverweise, 92 bereits vorhandene `fact_id: null`-Schemafälle fremder Assertions |
| Vorhandene Tests | 214 Tests in 17 Modulen; 3 vorhandene Fehlschläge | 125 Tests in 10 betroffenen Modulen; dieselben 2 Fehlschläge der wiederholten Module | Keine neue Fehlermeldung; genaue Fälle im JSON |
| Bestehende relationale Projektion, echtes SQLite im Speicher | Fremdschlüssel fehlerfrei, quick_check ok | Fremdschlüssel fehlerfrei, quick_check ok | 46 Tabellen; alle 14 Maßnahmen erscheinen in BB und BE ohne Maßnahmendubletten |
| Originalanker | 1.593 Anker, 10.556 gespeicherte Wortläufe erneut am PDF | Anker/PDF unverändert | Keine Wort-/Positionsabweichung; 87 tatsächlich leere Tabellenzellen gesondert geprüft |
| Textheuristik | Profil über alle 8.084 aktiven Einträge, danach Ziel414 | 24 Treffer einzeln beurteilt | Kein belegter Text-/Vermischungsfehler; sieben B-Scopebefunde liegen außerhalb dieser Signale |

Die drei bereits vorhandenen Testfehler betreffen: (1) Reihenfolge zweier Vokabularlisten gegenüber dem Generator bei inhaltlich identischen ID-Einträgen, (2) die 92 fremden Null-`fact_id`-Schemafälle und (3) eine projektweite Testannahme zu Reviewstatus aller Dokumente. Der dritte Test wurde im abschließenden fokussierten Lauf nicht erneut ausgeführt; sein vollständiger Ausgangsbefund bleibt dokumentiert. Die passenden produktiven Validatoren liefen durch den Katalogcheck erneut. Keine fremden Daten oder Schema-/Werkzeugdefinitionen wurden dafür geändert.

Die bestehende Textheuristik trennt 6.880 Requirements und 1.204 explizite Quellenkontexte. Für die 414 Ziel-Requirements ergaben sich vier Längensignale, 16 Listensignale, drei Themensignale und ein offenes Ende. Alle 24 Treffer wurden am Original beurteilt. Das E1-Ende „und“ setzt sich im bereits vorhandenen Unterwuchs-Requirement fort; die B-Einführungsphase hat dokumentierte Quellsegmente mit getrennt erhaltenen Zahlbeträgen; D4 verbindet Nutzungspflicht und zugehörige Ausnahme. Eine Aufspaltung allein wegen Länge wurde nicht vorgenommen.

Die relationale Projektion erhält den 296-EUR-Kleinpartienzuschlag ausdrücklich mit `unit=not_specified`; der 400-EUR-Betriebsjahresdeckel bleibt eine getrennte Cap-Zeile. Es entstehen weder Nullwert noch erfundene Hektareinheit. Textgebundene Prüffingerprints wurden erneut berechnet; die Originaltexte selbst sind unverändert. Es gibt keine neuen oder geänderten Anker.

**Nicht ausgeführt:** Browser-/WebView2-Ansicht, WPF-/SCE-Desktopimport, Windows PowerShell 5.1 sowie Shell-/Clipboard-Integration. Ebenso ersetzt die Prüfung keine heutige Behörden- oder individuelle Förderentscheidung. Externe Normen, Kulissen, Anerkennungen und Zuchtprogramme wurden nicht als bereits erfüllt modelliert.

## 7. Erhaltung und Patchumfang

Der tatsächliche Diff wurde zusätzlich unabhängig gegen das Originalarchiv geprüft. Unbetroffene Datensätze in den beiden Sammeldateien und alle übrigen Originaldateien bleiben bytegleich. Geändert werden ausschließlich die acht genannten Datenpfade; hinzu kommen diese zwei Berichte. Andere Länder, BB-Fassungen 2007/2023/2024/2026, PDF-Dateien, Werkzeuge, Schema, Changelog, Git-Versionen und Tags bleiben erhalten. Es gibt keine Downloads, Löschungen, Commits, Pushes oder Veröffentlichungen.

Der Antwortpatch wird mit dem unveränderten mitgelieferten Builder und unverändertem request.json als ZIP/Deflate Level 6 erzeugt. Er enthält reviewbare Unified Diffs für vorhandene Dateien und vollständige Payloads für die zwei neuen Berichte. Generierte Kataloge, Datenbanken, Caches oder Prüfskripte werden nicht geliefert. Die Anwendung der Diffs auf die Originalbytes wird vor Auslieferung bytegenau gegen den geprüften Endstand verglichen.

## Anhang A – Seiteninventar

Alle Seitenangaben bezeichnen physische PDF-Seiten ab dem Titelblatt. Jede Seite wurde textuell und im Team auch visuell geprüft.

| Seite | Inhalt / Prüfgegenstand |
|---:|---|
| 1 | Titel BB und BE, Fassung 14.09.2020; I 1 Rechtsgrundlage/Zweck, freiwillige 5 bis 7 Jahre; kein Anspruch; B,C,D,E,G; F entfällt. |
| 2 | I 3 allgemeine Begünstigte; Öko zusätzlich Art.9; Flächen mindestens0,3ha; externe Kataster/Kulissen; Ausschlüsse, D1-spezifische170kg-Genehmigung; Doppelförderung; B–E/G1 max2GVE je betrieblicher LF. |
| 3 | Beginn1.Januar Folgejahr; mindestens5Jahre, Verlängerung bis2; Tierbestand15.Januar Folgejahr; Schlag/Bestandsdokumentation, besondere Felder Dauerkultur/Beweidung, Abschluss31.12.; Finanzierung und250EUR je EU-Code/Betrieb/Jahr; behördliche Umwandlung. |
| 4 | Umwandlung Neustart; Anpassung Restlaufzeit; Erweiterung <=20% und>=2Restjahre, sonst neu; Übergabe/Übernahme-Laufzeiten; Flurbereinigung ohne Rückforderung tatsächlich verpflichteter Zeit bei Unmöglichkeit; Änderungsfrist wortgetreu Vorjahr des vorausgehenden Jahres. |
| 5 | Externe Grundanforderungen; höhere Gewalt anteilige Zahlung zurückziehen, nicht pauschal sanktionsfrei; sechs Beispiele;15Arbeitstage ab Fähigkeit; Prüfrechte, Publizität. |
| 6 | B Zweck/Gesamtbetrieb/fünf Nutzungen, ununterbrochene Öko-Kontrollbescheinigungen; Beerntung; Diversifizierung,10%-Leguminosen, Folgewinterkultur;0,5RGV-Grünland; Pflege geschlossener Obstbestände. |
| 7 | B Pensionstiere; fünf Grundbeträge, drei Einführungssätze ab2021/Jahre1–2, Grundsätze abJahr3; ein600EUR-Kontrollkostendeckel über alle Nutzungen; Hauptfruchtanteile, Gründüngung, Saatgut,75%-Ausnahme/10ha; Nutzung15.10.; Beregnung/Melioration-Verbot. |
| 8 | B Schnittqualifikation; Bienen/Aquakulturabweichung kein Förderverstoß. C zwei Änderungen: temporäre Ackernutzung/extensives Grünland und dauerhafte Umwandlung. Externe Kulissen; C1a Streifen10–50m; Einsaat bei Beginn; keine wendende/lockernde Bearbeitung; keineN-Düngung, Beweidung erlaubt;270/1300EUR jeha/Jahr; Nutzung15.10.; PSM-Verbot. |
| 9 | C Beregnung/Melioration-Verbot; PSM-Ausnahme durch Fachbehörde bei Unangemessenheit; P/K/Mg/Kalk/Mikro bei Gehaltsklasse<C und Bodenprobe<=24Monate; C1a bleibt AL/Bestand für Verpflichtung, C1b zählt abBeginn DGL. D1 Zweck/Stickstoff-Grundbindung/Zusatzbindungen und Kulisse. |
| 10 | D1 Bearbeitung/N-Verzicht;140+50/80/85; bedingte Düngung/PSM; Nutzung, Narbenerhalt,0,3RGV; Gärreste100kgGrenze; D2 Zweck. |
| 11 | D2 Ruhe ab1.4./Nutzungstermine a–h; b/c zusätzlich a, d eigenständig; NaturaTermine nicht mitÖko; Kulissenbestätigung und Beweidungsdichte1,5GVE nur im Beschränkungszeitraum. |
| 12 | D2 Pflichten/acht Zahlungen; Nutzung15.10.; bedingtesPSMVerbot; Verschiebung bis4Wochen; Narbenerhalt/Brutplätze/Nutzungsplan; KombinationD1 führt dessenTierbesatz; Pflege idR bis30.3. |
| 13 | D3 fünf Pflegevarianten/294,142,244,92,105EUR; Bestätigung Pflegebedarf erstesVerpflichtungsjahr; Nutzungsplan und jährliche Nutzung15.10. |
| 14 | D4 Moorstau10cm unter mittlerem Gelände, festeMarkierung; Kulisse/System/Einvernehmen/Wasserbehörde;387EUR; Nutzung; N/PSM-Verbot; bedingtUM20cmAbsenkung1.6.–15.10.; bedingteMulchmahd/Anzeige. |
| 15 | E1 Streuobst40–100Bäume/ha, Schnitt Jahr1oder2, Pflege jährlich15.6.;6,50EUR/gepflegtemBaum; Qualifikation; keinEntfernen; bedingteHochstammnachpflanzung1,80m; PSM/Beregnung/Melioration-Verbot/PSM-Ausnahme. |
| 16 | G1 FördergegenständeSaat/Pflanzgut, kleinePartien, DauerkulturGenreserve; eigeneBegünstigte,25%öffentlicheBeteiligung; externeFörderarten; Besichtigung/Sortenherkunft; Bonuskeine5Jahre; Pflanzplan/Beschilderung;196/296unbestimmterBezug/500EUR;400EURJahresdeckel;10ha/Sorte100ha/BetriebFörderobergrenzen. |
| 17 | G1 AL/DK; Beratung/Koordination; Flächenminderungunverzüglich; FruchtprobeundRodungsanzeige30Tage. G2 Ziel/Zucht/Haltung; eigeneBegünstigteinklLandbewirtschafter;25%-Ausschluss; acht benannteRassen BBauchBE. |
| 18 | G2 jährlicheZuchtbuch/Programm-Bestätigung; Vatertiere;230/166/260/140EURjeGVE/Jahrund100Zusatz; Bestandsregister; dauerhafteMinderung10Kalendertage; BereitschaftGenreserve. |
| 19 | GemeinsamesAntrags/Bewilligungs/Auszahlungs/Verwendungsnachweisverfahren;31.12.Antrag,15.5.FolgejahrZahlungsantrag;1%Kalendertag/>25unzulässig; Zuständigkeiten; Bindung/Nutzungscode/Kombination; externeRechtsakte; Beginn-Formulierungen unverändert. |
| 20 | TiernachweisSachbericht; VorOrt>=5%/mindestens1; externeVV/EU; Daten/Verzeichnis; Sanktionenprüfen; Inkraft14.09.2020,Ende31.12.2023,SignaturAxelVogel. |
| 21 | Anlage1 farbige38x28Bindungsmatrix. Gelb unmarkiert additiv; blau abgesenkt; DreieckhöhererSatzbeiBeidenPflichten;Strichverboten;gelb/blauleermehrereUntermaßnahmen/nichteindeutig. WeißleerkeinepositiveAussage. B/C Beziehungen mit nichtadditiven270/1300/209/210; C1b-Ba-KonfliktgegenC-Status bewahren. |
| 22 | Anlage2 DGLDefinition>=5Jahre außerhalbFruchtfolge; C1bSonderstatusabBeginn nichtVoraus5Jahre. DK>=5Jahre/wiederkehrendeErträge inklBaumschule; Stein/Kern undBeeren/Wild; AusschlüsseNiederwaldKurzumtrieb,Miscanthus,Rohrglanzgras,forstlicheBaumschule,Weihnachtsbaum. |
| 23 | Anlage3 vollständigeTierzeilen; RGV/GVEgetrennt; Equidenexakt6Monateoffen; MutterschafkeineAltersgrenze; MastschweinAlternativeGesamt/zweistufig; MasthähnchenPhasenAlternativen. |
| 24 | Anlage4 historischeKontakte; MindestabständeRoggen250m/Gerste20m/Weizen-Dinkel-Emmer20m; sonstSelbstbefruchter40cmAlternative; FremdbefruchterexterneSaatgutVO;150m²PrüfstreifenBesatz10/2oder0/20/5und50/90. |

## Anhang B – eindeutiges Requirement-Verzeichnis

In der folgenden Tabelle sind IDs um den festen Präfix gekürzt: Requirements `req-bb-kulap-2020-`, Fakten `fac-bb-kulap-2020-`, Regeln `rule-bb-kulap-2020-`. Jeder Eintrag kommt genau einmal vor. Die ausführliche fallbezogene Beurteilung, vollständigen IDs, Quellenanker und endgültigen Maßnahmenzuordnungen stehen im JSON unter `requirement_review`. „Erhalten“ bedeutet keine bestätigte Korrektur innerhalb der dokumentierten Quellen- und Modellgrenzen; daraus folgt keine behördliche Freigabe.

| Requirement-Suffix | Physische S. | Fakt-Suffixe | Regel-Suffixe | Ergebnis |
|---|---|---|---|
| `common-edition` | 1, 20 | `common-regions`, `common-effective-from`, `common-effective-until` | — | Erhalten |
| `common-legal-basis` | 1 | `common-legal-basis` | — | Erhalten |
| `common-voluntary` | 1 | `common-beyond-baseline` | — | Erhalten |
| `common-no-entitlement` | 1 | `common-no-entitlement` | — | Erhalten |
| `common-funding-parts` | 1 | `common-funding-parts` | — | Erhalten |
| `common-recipients` | 2 | `common-recipients` | — | Erhalten |
| `common-organic-active-farmer` | 2 | `common-organic-active-farmer` | — | Erhalten |
| `common-eligible-area` | 2 | `common-eligible-area`, `common-field-block` | — | Erhalten |
| `common-minimum-parcel` | 2 | `common-minimum-parcel` | — | Erhalten |
| `common-excluded-areas` | 2 | `common-excluded-usage-right`, `common-excluded-efa`, `common-excluded-art32`, `common-excluded-third-party`, `common-excluded-compensation`, `common-excluded-sewage` | — | Erhalten |
| `common-d1-n-derogation` | 2 | `common-d1-n-derogation` | — | Erhalten |
| `common-double-funding` | 2 | `common-double-funding`, `common-identical-compensation` | — | Erhalten |
| `common-holding-stocking` | 2 | `common-holding-stocking` | — | Erhalten |
| `common-commitment-period` | 3, 16 | `common-commitment-start`, `common-commitment-min`, `common-commitment-extension` | — | Erhalten |
| `common-annual-stock-proof` | 3 | `common-annual-stock-proof` | — | Erhalten |
| `common-records-general` | 3 | `common-records-duty`, `common-records-deadline` | — | Erhalten |
| `common-parcel-record-items` | 3 | `common-parcel-record-items` | — | Erhalten |
| `common-perennial-record-items` | 3 | `common-perennial-record-items` | — | Erhalten |
| `common-grazing-record-items` | 3 | `common-grazing-record-items` | — | Erhalten |
| `common-stock-record-items` | 3 | `common-stock-record-items` | — | Erhalten |
| `common-record-retention` | 3 | `common-electronic-records`, `common-record-retention`, `common-anbest` | — | Erhalten |
| `common-funding-form` | 3 | `common-funding-form` | — | Erhalten |
| `common-minimum-payment` | 3 | `common-minimum-payment` | — | Erhalten |
| `common-convert-commitment` | 3, 4 | `common-convert-permission`, `common-convert-environment`, `common-convert-extension`, `common-convert-restart` | `common-convert-alternatives` | Erhalten |
| `common-adapt-commitment` | 4 | `common-adapt-commitment`, `common-adapt-rest-term` | — | Erhalten |
| `common-extend-area` | 4 | `common-extend-area-share`, `common-extend-area-rest`, `common-extend-area-other-conditions`, `common-extend-area-new-term` | `common-extend-area-numeric` | Erhalten |
| `common-transfer` | 4 | `common-transfer-takeover`, `common-transfer-new-application`, `common-transfer-timing` | — | Erhalten |
| `common-land-consolidation` | 4 | `common-land-consolidation-adapt`, `common-land-consolidation-end` | — | Erhalten |
| `common-change-application` | 4 | `common-change-application` | — | Erhalten |
| `common-transfer-notification` | 4 | `common-transfer-notification` | — | Erhalten |
| `common-mandatory-baseline` | 5 | `common-mandatory-baseline` | — | Erhalten |
| `common-force-majeure` | 5 | `common-force-majeure-payment`, `common-force-majeure-examples` | — | Erhalten |
| `common-force-majeure-notice` | 5 | `common-force-majeure-notice` | — | Erhalten |
| `common-inspection-rights` | 5 | `common-inspection-rights` | — | Erhalten |
| `common-publicity` | 5 | `common-publicity` | — | Erhalten |
| `common-funding-application` | 19 | `common-funding-application` | — | Erhalten |
| `common-payment-application` | 19 | `common-payment-application-deadline`, `common-late-payment-reduction`, `common-late-payment-inadmissible` | — | Erhalten |
| `common-competent-authorities` | 19 | `common-authority-bb`, `common-authority-be`, `common-authority-cross`, `common-authority-external` | — | Erhalten |
| `common-application-codes` | 19 | `common-application-codes` | — | Erhalten |
| `common-application-combinations` | 19 | `common-application-combinations` | — | Korrigiert: BB2020-ZP-02 |
| `common-administrative-acts` | 19 | `common-administrative-acts` | — | Erhalten |
| `common-approval-procedure` | 19 | `common-approval-start`, `common-duties-from-start`, `common-approval-and-payment-notice` | — | Erhalten |
| `common-annual-disbursement` | 19 | `common-annual-disbursement` | — | Erhalten |
| `common-area-use-proof` | 19 | `common-area-use-proof` | — | Erhalten |
| `common-animal-utilisation-proof` | 19 | `common-animal-utilisation-proof` | — | Erhalten |
| `common-animal-simplified-proof` | 20 | `common-animal-simplified-proof`, `common-animal-report-content` | — | Erhalten |
| `common-control-sample` | 20 | `common-control-sample-percent`, `common-control-sample-minimum` | — | Erhalten |
| `common-procedure-law` | 20 | `common-procedure-law` | — | Erhalten |
| `common-data-publication` | 20 | `common-data-processing`, `common-beneficiary-publication` | — | Erhalten |
| `common-sanctions` | 20 | `common-sanctions` | — | Erhalten |
| `common-annex2-grassland` | 22 | `common-annex2-grassland`, `common-annex2-grassland-years` | — | Erhalten |
| `common-annex2-permanent-crops` | 22 | `common-annex2-permanent-crops`, `common-annex2-permanent-years` | — | Erhalten |
| `common-annex2-exclusions` | 22 | `common-annex2-exclusions` | — | Erhalten |
| `common-annex3-calf-under6` | 23 | `common-annex3-calf-under6-gv`, `common-annex3-calf-under6-rgv` | — | Erhalten |
| `common-annex3-cattle6-24` | 23 | `common-annex3-cattle6-24-gv`, `common-annex3-cattle6-24-rgv` | — | Erhalten |
| `common-annex3-cattle-over2` | 23 | `common-annex3-cattle-over2-gv`, `common-annex3-cattle-over2-rgv` | — | Erhalten |
| `common-annex3-equid-under6` | 23 | `common-annex3-equid-under6-gv`, `common-annex3-equid-under6-rgv` | — | Erhalten |
| `common-annex3-equid-over6` | 23 | `common-annex3-equid-over6-gv`, `common-annex3-equid-over6-rgv` | — | Erhalten |
| `common-annex3-sheep-over1` | 23 | `common-annex3-sheep-over1-gv`, `common-annex3-sheep-over1-rgv` | — | Erhalten |
| `common-annex3-ewe` | 23 | `common-annex3-ewe-gv`, `common-annex3-ewe-rgv` | — | Erhalten |
| `common-annex3-goat-over1` | 23 | `common-annex3-goat-over1-gv`, `common-annex3-goat-over1-rgv` | — | Erhalten |
| `common-annex3-fallow-deer-young` | 23 | `common-annex3-fallow-deer-young-gv`, `common-annex3-fallow-deer-young-rgv` | — | Erhalten |
| `common-annex3-fallow-deer-old` | 23 | `common-annex3-fallow-deer-old-gv`, `common-annex3-fallow-deer-old-rgv` | — | Erhalten |
| `common-annex3-red-deer-young` | 23 | `common-annex3-red-deer-young-gv`, `common-annex3-red-deer-young-rgv` | — | Erhalten |
| `common-annex3-red-deer-old` | 23 | `common-annex3-red-deer-old-gv`, `common-annex3-red-deer-old-rgv` | — | Erhalten |
| `common-annex3-llama` | 23 | `common-annex3-llama-gv`, `common-annex3-llama-rgv` | — | Erhalten |
| `common-annex3-mother-alpaca` | 23 | `common-annex3-mother-alpaca-gv`, `common-annex3-mother-alpaca-rgv` | — | Erhalten |
| `common-annex3-alpaca-over1` | 23 | `common-annex3-alpaca-over1-gv`, `common-annex3-alpaca-over1-rgv` | — | Erhalten |
| `common-annex3-grazing-geese` | 23 | `common-annex3-grazing-geese-gv`, `common-annex3-grazing-geese-rgv` | — | Erhalten |
| `common-annex3-piglet` | 23 | `common-annex3-piglet-gv` | — | Erhalten |
| `common-annex3-pig-whole` | 23 | `common-annex3-pig-whole-gv` | — | Erhalten |
| `common-annex3-pig20-50` | 23 | `common-annex3-pig20-50-gv` | — | Erhalten |
| `common-annex3-pig-over50` | 23 | `common-annex3-pig-over50-gv` | — | Erhalten |
| `common-annex3-breeding-pig` | 23 | `common-annex3-breeding-pig-gv` | — | Erhalten |
| `common-annex3-laying-hen` | 23 | `common-annex3-laying-hen-gv` | — | Erhalten |
| `common-annex3-other-poultry` | 23 | `common-annex3-other-poultry-gv` | — | Erhalten |
| `common-annex3-broiler35` | 23 | `common-annex3-broiler35-gv` | — | Erhalten |
| `common-annex3-broiler49` | 23 | `common-annex3-broiler49-gv` | — | Erhalten |
| `common-annex3-ratites` | 23 | `common-annex3-ratites-gv`, `common-annex3-ratites-rgv` | — | Erhalten |
| `common-annex3-ostrich-rearing` | 23 | `common-annex3-ostrich-rearing-gv` | — | Erhalten |
| `b-purpose` | 6 | — | — | Erhalten |
| `b-organic-whole-holding` | 6 | `b-organic-whole-holding`, `b-organic-introduction`, `b-organic-maintenance` | — | Erhalten |
| `b-usage-a` | 6 | `b-usage-a` | — | Erhalten |
| `b-usage-b` | 6 | `b-usage-b` | — | Erhalten |
| `b-usage-c` | 6 | `b-usage-c`, `b-usage-c-vegetables`, `b-usage-c-ornamentals` | — | Erhalten |
| `b-usage-d` | 6 | `b-usage-d`, `b-usage-d-nursery` | — | Erhalten |
| `b-usage-e` | 6 | `b-usage-e`, `b-usage-e-nursery` | — | Erhalten |
| `b-beneficiary-reference` | 6 | — | — | Erhalten |
| `b-control-continuity` | 6 | `b-control-participation`, `b-control-certificate`, `b-control-certificate-chain`, `b-control-interruption-loss` | — | Erhalten |
| `b-harvest-documentation` | 6 | `b-harvest-documentation` | — | Erhalten |
| `b-diversity-count-3` | 6 | `b-diversity-area-3`, `b-diversity-area-3-upper`, `b-diversity-count-3` | `b-diversity-count-3` | Erhalten |
| `b-diversity-count-4` | 6 | `b-diversity-area-4`, `b-diversity-count-4` | `b-diversity-count-4` | Erhalten |
| `b-legume-share` | 6 | `b-legume-share`, `b-legume-small-holding` | `b-legume-small-holding` | Korrigiert: BB2020-ZP-01 |
| `b-legume-successor` | 6 | `b-legume-successor` | — | Korrigiert: BB2020-ZP-01 |
| `b-grassland-stocking` | 6 | `b-grassland-stocking` | — | Erhalten |
| `b-fruit-productive-stands` | 6 | — | — | Erhalten |
| `b-fruit-pruning` | 6 | `b-fruit-pruning`, `b-fruit-pruning-frequency` | — | Erhalten |
| `b-fruit-removal-replacement` | 6 | `b-fruit-removal-replacement`, `b-fruit-dead-replacement` | — | Erhalten |
| `b-fruit-understorey` | 6 | `b-fruit-understorey`, `b-fruit-understorey-frequency` | — | Erhalten |
| `b-pension-livestock` | 7 | `b-pension-livestock` | — | Erhalten |
| `b-base-payment-a` | 7 | — | — | Erhalten |
| `b-base-payment-b` | 7 | — | — | Erhalten |
| `b-base-payment-c` | 7 | — | — | Erhalten |
| `b-base-payment-d` | 7 | — | — | Erhalten |
| `b-base-payment-e` | 7 | — | — | Erhalten |
| `b-introduction-phase` | 7 | `b-introduction-calendar-start`, `b-introduction-first-two-years`, `b-introduction-reduction-from-third` | — | Erhalten |
| `b-introduction-payment-c` | 7 | — | — | Erhalten |
| `b-introduction-payment-d` | 7 | — | — | Erhalten |
| `b-introduction-payment-e` | 7 | — | — | Erhalten |
| `b-control-cost-supplement` | 7 | `b-control-cost-rate`, `b-control-cost-cap` | — | Erhalten |
| `b-diversity-shares-3` | 7 | `b-diversity-shares-3-condition`, `b-diversity-3-largest-1`, `b-diversity-3-largest-2` | `b-diversity-shares-3` | Erhalten |
| `b-diversity-shares-4` | 7 | `b-diversity-shares-4-condition`, `b-diversity-4-largest-1`, `b-diversity-4-largest-2`, `b-diversity-4-largest-3` | `b-diversity-shares-4` | Erhalten |
| `b-diversity-external-guidance` | 7 | — | — | Erhalten |
| `b-green-manure-share` | 7 | `b-green-manure-share` | — | Erhalten |
| `b-legume-seed-composition` | 7 | `b-legume-seed-large`, `b-legume-seed-small`, `b-legume-seed-proof` | — | Korrigiert: BB2020-ZP-01 |
| `b-forage-diversification-exception` | 7 | `b-forage-share-threshold`, `b-forage-stocking`, `b-forage-diversification-exempt` | `b-forage-stocking-condition`, `b-forage-exemption-condition` | Korrigiert: BB2020-ZP-01 |
| `b-forage-remainder` | 7 | `b-forage-remainder` | — | Korrigiert: BB2020-ZP-01 |
| `b-forage-small-holding` | 7 | `b-forage-small-holding` | — | Korrigiert: BB2020-ZP-01 |
| `b-grassland-annual-use` | 7 | `b-grassland-annual-use`, `b-grassland-use-frequency` | — | Korrigiert: BB2020-ZP-01 |
| `b-grassland-prohibited-operations` | 7 | `b-grassland-no-sprinkling`, `b-grassland-no-melioration` | — | Erhalten |
| `b-pruning-qualification` | 8 | `b-pruning-qualification` | — | Erhalten |
| `b-bees-aquaculture-exception` | 8 | `b-bees-aquaculture-exception` | — | Erhalten |
| `c-purpose` | 8 | — | — | Erhalten |
| `c-subject-a` | 8 | `c-subject-a` | — | Erhalten |
| `c-subject-b` | 8 | `c-subject-b` | — | Erhalten |
| `c-beneficiary-reference` | 8 | — | — | Erhalten |
| `c-eligible-designation` | 8 | `c-eligible-designation-a`, `c-eligible-designation-b` | — | Erhalten |
| `c-strip-width` | 8 | `c-strip-width` | — | Erhalten |
| `c-initial-grass-establishment` | 8 | `c-initial-grass-establishment` | — | Erhalten |
| `c-tillage-ban` | 8 | `c-no-inversion-tillage`, `c-no-loosening-tillage` | — | Erhalten |
| `c-nitrogen-ban-grazing-permission` | 8 | `c-nitrogen-ban`, `c-grazing-permitted` | — | Erhalten |
| `c-payment-a` | 8 | — | — | Erhalten |
| `c-payment-b` | 8 | — | — | Erhalten |
| `c-annual-use` | 8 | `c-annual-use`, `c-annual-use-frequency` | — | Erhalten |
| `c-prohibited-operations` | 8, 9 | `c-no-plant-protection`, `c-no-sprinkling`, `c-no-melioration`, `c-plant-protection-exception` | — | Erhalten |
| `c-non-nitrogen-mineral-permission` | 9 | `c-non-nitrogen-mineral-permission`, `c-soil-below-class-c`, `c-soil-result-age`, `c-soil-result-submission` | `c-non-nitrogen-mineral-necessary-conditions` | Erhalten |
| `c-arable-status-retention` | 9 | `c-arable-grass-retention`, `c-arable-status` | — | Erhalten |
| `c-permanent-grassland-status` | 9 | `c-permanent-grassland-status` | — | Erhalten |
| `d-d1-purpose` | 9 | — | — | Erhalten |
| `d-d1-subject` | 9 | `d-d1-subject-land` | — | Erhalten |
| `d-d1-addon-structure` | 9 | — | — | Erhalten |
| `d-d1-binding-a` | 9 | `d-d1-binding-a-selected`, `d-d1-binding-a-no-fertiliser`, `d-d1-binding-a-grazing-permitted` | `d-d1-binding-a-binding` | Erhalten |
| `d-d1-binding-b` | 9 | `d-d1-binding-b-selected`, `d-d1-binding-b-grazing`, `d-d1-binding-b-sheep`, `d-d1-binding-b-goats` | `d-d1-binding-b-binding` | Erhalten |
| `d-d1-binding-c` | 9 | `d-d1-binding-c-selected`, `d-d1-binding-c-no-fertiliser`, `d-d1-binding-c-grazing`, `d-d1-binding-c-sheep`, `d-d1-binding-c-goats` | `d-d1-binding-c-binding` | Erhalten |
| `d-d1-binding-combination` | 9 | `d-d1-binding-combination-alternatives` | — | Erhalten |
| `d-d1-moor-bindings` | 9 | `d-d1-moor-bindings-area`, `d-d1-moor-bindings-allowed` | `d-d1-moor-bindings-moor-scope` | Erhalten |
| `d-d1-eligible-area` | 9 | `d-d1-eligible-area-eligible` | — | Erhalten |
| `d-d1-area-confirmation` | 9 | `d-d1-area-confirmation-submit` | — | Erhalten |
| `d-d1-tillage` | 10 | `d-d1-tillage-inversion`, `d-d1-tillage-loosening` | — | Erhalten |
| `d-d1-mineral-n` | 10 | `d-d1-mineral-n-ban` | — | Erhalten |
| `d-d1-other-minerals` | 10 | `d-d1-other-minerals-soil-class`, `d-d1-other-minerals-allowed`, `d-d1-other-minerals-age`, `d-d1-other-minerals-proof` | `d-d1-other-minerals-permission-condition` | Erhalten |
| `d-d1-annual-use` | 10 | `d-d1-annual-use-graze`, `d-d1-annual-use-mow`, `d-d1-annual-use-remove`, `d-d1-annual-use-frequency`, `d-d1-annual-use-deadline` | `d-d1-annual-use-use-options` | Erhalten |
| `d-d1-pesticides` | 10 | `d-d1-pesticides-ban`, `d-d1-pesticides-approval`, `d-d1-pesticides-unreasonable` | `d-d1-pesticides-exception` | Erhalten |
| `d-d1-irrigation` | 10 | `d-d1-irrigation-ban` | — | Erhalten |
| `d-d1-melioration` | 10 | `d-d1-melioration-ban` | — | Erhalten |
| `d-d1-sward` | 10 | `d-d1-sward-preserve` | — | Erhalten |
| `d-d1-stocking` | 10 | `d-d1-stocking-minimum` | — | Erhalten |
| `d-d1-d2-combination` | 10 | `d-d1-d2-combination-conditional-combination` | — | Erhalten |
| `d-d1-plan` | 10 | `d-d1-plan-need`, `d-d1-plan-plan`, `d-d1-plan-proof` | `d-d1-plan-plan-condition` | Erhalten |
| `d-d1-digestate-allowance` | 10 | `d-d1-digestate-allowance-limit`, `d-d1-digestate-allowance-allowed` | `d-d1-digestate-allowance-limit-condition` | Erhalten |
| `d-d1-digestate-ban` | 10 | `d-d1-digestate-ban-ban` | — | Erhalten |
| `d-d2-purpose` | 10 | — | — | Erhalten |
| `d-d2-rest-period` | 11 | `d-d2-rest-period-care`, `d-d2-rest-period-resow`, `d-d2-rest-period-fertilise`, `d-d2-rest-period-graze`, `d-d2-rest-period-mow`, `d-d2-rest-period-start`, `d-d2-rest-period-duration`, `d-d2-rest-period-land` | — | Erhalten |
| `d-d2-date-a` | 11 | `d-d2-date-a-date` | — | Erhalten |
| `d-d2-date-b` | 11 | `d-d2-date-b-date` | — | Erhalten |
| `d-d2-date-c` | 11 | `d-d2-date-c-date` | — | Erhalten |
| `d-d2-date-d` | 11 | `d-d2-date-d-from`, `d-d2-date-d-to`, `d-d2-date-d-restrictions`, `d-d2-date-d-outside-allowed` | — | Erhalten |
| `d-d2-internal-combination` | 11 | `d-d2-internal-combination-a-options`, `d-d2-internal-combination-d-ban` | — | Erhalten |
| `d-d2-natura-e` | 11 | `d-d2-natura-e-date` | — | Erhalten |
| `d-d2-natura-f` | 11 | `d-d2-natura-f-date` | — | Erhalten |
| `d-d2-natura-h` | 11 | `d-d2-natura-h-date` | — | Erhalten |
| `d-d2-natura-g` | 11 | `d-d2-natura-g-early`, `d-d2-natura-g-late` | — | Erhalten |
| `d-d2-natura-context` | 11 | `d-d2-natura-context-natura` | — | Erhalten |
| `d-d2-natura-organic-ban` | 11 | `d-d2-natura-organic-ban-ban` | — | Erhalten |
| `d-d2-eligible-area` | 11 | `d-d2-eligible-area-eligible` | — | Erhalten |
| `d-d2-area-confirmation` | 11 | `d-d2-area-confirmation-submit` | — | Erhalten |
| `d-d2-stocking` | 11 | `d-d2-stocking-maximum` | — | Erhalten |
| `d-d2-tillage` | 12 | `d-d2-tillage-inversion`, `d-d2-tillage-loosening` | — | Erhalten |
| `d-d2-minimum-rest` | 12 | `d-d2-minimum-rest-duration` | — | Erhalten |
| `d-d2-regional-terms` | 12 | `d-d2-regional-terms-observe` | — | Erhalten |
| `d-d2-annual-use` | 12 | `d-d2-annual-use-graze`, `d-d2-annual-use-mow`, `d-d2-annual-use-remove`, `d-d2-annual-use-frequency`, `d-d2-annual-use-deadline` | `d-d2-annual-use-use-options` | Erhalten |
| `d-d2-pesticides` | 12 | `d-d2-pesticides-ban`, `d-d2-pesticides-approval`, `d-d2-pesticides-unreasonable` | `d-d2-pesticides-exception` | Erhalten |
| `d-d2-irrigation` | 12 | `d-d2-irrigation-ban` | — | Erhalten |
| `d-d2-melioration` | 12 | `d-d2-melioration-ban` | — | Erhalten |
| `d-d2-date-shift` | 12 | `d-d2-date-shift-need`, `d-d2-date-shift-maximum`, `d-d2-date-shift-notice` | `d-d2-date-shift-need-condition` | Erhalten |
| `d-d2-sward` | 12 | `d-d2-sward-preserve` | — | Erhalten |
| `d-d2-nests` | 12 | `d-d2-nests-avoid` | — | Erhalten |
| `d-d2-plan` | 12 | `d-d2-plan-plan`, `d-d2-plan-confirm` | — | Erhalten |
| `d-d2-d1-combination` | 12 | `d-d2-d1-combination-combined`, `d-d2-d1-combination-d1-stocking` | `d-d2-d1-combination-stocking-condition` | Erhalten |
| `d-d2-care-date` | 12 | `d-d2-care-date-date` | — | Erhalten |
| `d-d3-purpose` | 13 | — | — | Erhalten |
| `d-d3-subject` | 13 | `d-d3-subject-habitats` | — | Erhalten |
| `d-d3-care-need` | 13 | `d-d3-care-need-confirmed` | — | Erhalten |
| `d-d3-variant-a` | 13 | `d-d3-variant-a-selected`, `d-d3-variant-a-graze`, `d-d3-variant-a-first-species`, `d-d3-variant-a-second-species` | `d-d3-variant-a-species` | Erhalten |
| `d-d3-variant-b` | 13 | `d-d3-variant-b-selected`, `d-d3-variant-b-graze`, `d-d3-variant-b-first-species`, `d-d3-variant-b-second-species` | `d-d3-variant-b-species` | Erhalten |
| `d-d3-variant-c` | 13 | `d-d3-variant-c-selected`, `d-d3-variant-c-graze`, `d-d3-variant-c-first-species`, `d-d3-variant-c-second-species` | `d-d3-variant-c-species` | Erhalten |
| `d-d3-variant-d` | 13 | `d-d3-variant-d-selected`, `d-d3-variant-d-graze`, `d-d3-variant-d-first-species`, `d-d3-variant-d-second-species` | `d-d3-variant-d-species` | Erhalten |
| `d-d3-variant-e` | 13 | `d-d3-variant-e-selected`, `d-d3-variant-e-mow`, `d-d3-variant-e-no-grazing` | `d-d3-variant-e-binding` | Erhalten |
| `d-d3-use-plan` | 13 | `d-d3-use-plan-frequency`, `d-d3-use-plan-deadline`, `d-d3-use-plan-plan`, `d-d3-use-plan-confirmation`, `d-d3-use-plan-remove` | — | Erhalten |
| `d-d4-purpose` | 14 | — | — | Erhalten |
| `d-d4-water-target` | 14 | `d-d4-water-target-level`, `d-d4-water-target-land` | — | Erhalten |
| `d-d4-fixed-mark` | 14 | `d-d4-fixed-mark-mark` | — | Erhalten |
| `d-d4-eligible-area` | 14 | `d-d4-eligible-area-eligible` | — | Erhalten |
| `d-d4-water-system` | 14 | `d-d4-water-system-system` | — | Erhalten |
| `d-d4-neighbours` | 14 | `d-d4-neighbours-agree`, `d-d4-neighbours-record` | — | Erhalten |
| `d-d4-water-plan` | 14 | `d-d4-water-plan-specify`, `d-d4-water-plan-approval` | — | Erhalten |
| `d-d4-plan-authors` | 14 | — | — | Erhalten |
| `d-d4-annual-use` | 14 | `d-d4-annual-use-graze`, `d-d4-annual-use-mow`, `d-d4-annual-use-remove`, `d-d4-annual-use-frequency`, `d-d4-annual-use-deadline`, `d-d4-annual-use-risk`, `d-d4-annual-use-mulch`, `d-d4-annual-use-notice` | `d-d4-annual-use-use-options`, `d-d4-annual-use-removal-exception`, `d-d4-annual-use-mulch-permission` | Erhalten |
| `d-d4-pesticides` | 14 | `d-d4-pesticides-ban` | — | Erhalten |
| `d-d4-nitrogen` | 14 | `d-d4-nitrogen-ban` | — | Erhalten |
| `d-d4-lowering` | 14 | `d-d4-lowering-need`, `d-d4-lowering-amount`, `d-d4-lowering-from`, `d-d4-lowering-to` | `d-d4-lowering-conditions` | Erhalten |
| `e-e1-purpose` | 15 | — | — | Erhalten |
| `e-e1-subject` | 15 | `e-e1-subject-orchard` | — | Erhalten |
| `e-e1-density` | 15 | `e-e1-density-range` | — | Erhalten |
| `e-e1-pruning` | 15 | `e-e1-pruning-prune`, `e-e1-pruning-year` | — | Erhalten |
| `e-e1-understorey` | 15 | `e-e1-understorey-mulch`, `e-e1-understorey-mow`, `e-e1-understorey-graze`, `e-e1-understorey-frequency`, `e-e1-understorey-deadline` | `e-e1-understorey-options` | Erhalten |
| `e-e1-qualification` | 15 | `e-e1-qualification-proof` | — | Erhalten |
| `e-e1-removal` | 15 | `e-e1-removal-ban` | — | Erhalten |
| `e-e1-replacement-care` | 15 | `e-e1-replacement-care-condition`, `e-e1-replacement-care-care` | `e-e1-replacement-care-condition` | Erhalten |
| `e-e1-replacement-height` | 15 | `e-e1-replacement-height-height` | — | Erhalten |
| `e-e1-pesticides` | 15 | `e-e1-pesticides-ban`, `e-e1-pesticides-approval`, `e-e1-pesticides-unreasonable` | `e-e1-pesticides-exception` | Erhalten |
| `e-e1-irrigation` | 15 | `e-e1-irrigation-ban` | — | Erhalten |
| `e-e1-melioration` | 15 | `e-e1-melioration-ban` | — | Erhalten |
| `g-g1-purpose` | 16 | — | — | Erhalten |
| `g-g1-funding-scope` | 16 | `g-g1-cultivation`, `g-g1-small-lot-object`, `g-g1-gene-reserve` | `g-g1-funding-objects` | Erhalten |
| `g-g1-beneficiaries` | 16 | `g-g1-beneficiaries` | — | Erhalten |
| `g-g1-public-share` | 16, 17 | `g-public-share-threshold`, `g-public-share-exclusion` | `g-public-share-exclusion` | Erhalten |
| `g-g1-crop-list` | 16 | `g-g1-crop-list` | — | Erhalten |
| `g-g1-inspection` | 16 | `g-g1-inspection` | — | Erhalten |
| `g-g1-origin` | 16 | `g-g1-origin` | — | Erhalten |
| `g-g1-small-lot-recognition` | 16 | `g-g1-small-lot-recognition` | — | Erhalten |
| `g-g1-small-lot-duration` | 16 | `g-g1-bonus-no-five-years`, `g-g1-bonus-no-recovery` | — | Erhalten |
| `g-g1-leaflet` | 16 | — | — | Erhalten |
| `g-g1-planting-plan` | 16 | `g-g1-planting-plan` | — | Erhalten |
| `g-g1-signage` | 16 | `g-g1-signage` | — | Erhalten |
| `g-g1-pay-annual` | 16 | — | — | Erhalten |
| `g-g1-pay-small-lot` | 16 | — | — | Erhalten |
| `g-g1-pay-perennial` | 16 | — | — | Erhalten |
| `g-g1-area-caps` | 16 | `g-g1-area-cap-variety`, `g-g1-area-cap-operation` | — | Erhalten |
| `g-g1-land-types` | 17 | `g-g1-arable-land`, `g-g1-permanent-crops` | `g-g1-land-types` | Erhalten |
| `g-g1-vern` | 17 | `g-g1-vern` | — | Erhalten |
| `g-g1-lelf-advice` | 17 | `g-g1-lelf-advice` | — | Erhalten |
| `g-g1-reduction-notice` | 17 | `g-g1-reduction-notice` | — | Erhalten |
| `g-g1-fruit-sample` | 17 | `g-g1-fruit-sample` | — | Erhalten |
| `g-g1-removal-notice` | 17 | `g-g1-removal-notice` | — | Erhalten |
| `g-g2-purpose` | 17 | — | — | Erhalten |
| `g-g2-object` | 17 | `g-g2-object` | — | Erhalten |
| `g-g2-beneficiaries` | 17 | `g-g2-beneficiaries` | — | Erhalten |
| `g-g2-breed-setting` | 17 | `g-g2-breed-setting` | — | Erhalten |
| `g-g2-breeds` | 17, 18 | `g-g2-breeds-cattle`, `g-g2-breeds-sheep`, `g-g2-breeds-pigs`, `g-g2-breeds-horses`, `g-g2-breeds-berlin` | `g-g2-breed-alternatives` | Erhalten |
| `g-g2-herdbook` | 18 | `g-g2-herdbook` | — | Erhalten |
| `g-g2-programme-proof` | 18 | `g-g2-programme-proof` | — | Erhalten |
| `g-g2-programme-conditions` | 18 | `g-g2-programme-conditions` | — | Erhalten |
| `g-g2-sires` | 18 | `g-g2-sires` | — | Erhalten |
| `g-g2-payment-basis` | 18 | `g-g2-gve-basis` | — | Erhalten |
| `g-g2-pay-cattle` | 18 | — | — | Erhalten |
| `g-g2-pay-sheep` | 18 | — | — | Erhalten |
| `g-g2-pay-pigs` | 18 | — | — | Erhalten |
| `g-g2-pay-horses` | 18 | — | — | Erhalten |
| `g-g2-pay-genetic-material` | 18 | — | — | Erhalten |
| `g-g2-register` | 18 | `g-g2-register-maintain`, `g-g2-register-provide` | — | Erhalten |
| `g-g2-utilisation-proof` | 18 | `g-g2-utilisation-proof` | — | Erhalten |
| `g-g2-reduction` | 18 | `g-g2-reduction` | — | Erhalten |
| `g-g2-bank` | 18 | `g-g2-bank` | — | Erhalten |
| `g-ann4-contact` | 24 | — | — | Erhalten |
| `g-ann4-contact-fruit` | 24 | — | — | Erhalten |
| `g-ann4-distance-area` | 24 | `g-ann4-application-gt1`, `g-ann4-compliance-min1`, `g-ann4-distance-area` | `g-ann4-area-over-one` | Erhalten |
| `g-ann4-distance-rye` | 24 | `g-ann4-distance-rye` | — | Erhalten |
| `g-ann4-distance-barley` | 24 | `g-ann4-distance-barley` | — | Erhalten |
| `g-ann4-distance-wheat` | 24 | `g-ann4-distance-wheat` | — | Erhalten |
| `g-ann4-distance-spelt` | 24 | `g-ann4-distance-spelt` | — | Erhalten |
| `g-ann4-distance-emmer` | 24 | `g-ann4-distance-emmer` | — | Erhalten |
| `g-ann4-self-pollinating` | 24 | `g-ann4-self-pollinating` | — | Erhalten |
| `g-ann4-cross-pollinating` | 24 | `g-ann4-cross-pollinating` | — | Erhalten |
| `g-ann4-other-grain` | 24 | `g-ann4-other-grain` | — | Erhalten |
| `g-ann4-ergot` | 24 | `g-ann4-ergot` | — | Erhalten |
| `g-ann4-smut` | 24 | `g-ann4-smut` | — | Erhalten |
| `g-ann4-knotweed` | 24 | `g-ann4-knotweed` | — | Erhalten |
| `g-ann4-hard-separation` | 24 | `g-ann4-hard-separation` | — | Erhalten |
| `g-ann4-wild-oat` | 24 | `g-ann4-oat-stand`, `g-ann4-wild-oat-other`, `g-ann4-wild-oat-oats` | `g-ann4-wild-oat-oats`, `g-ann4-wild-oat-other` | Erhalten |
| `matrix-legend` | 21 | `matrix-legend-yellow`, `matrix-legend-blue`, `matrix-legend-dash`, `matrix-legend-triangle`, `matrix-legend-coloured-blank` | — | Erhalten |
| `matrix-forbidden-d1` | 21 | `matrix-forbidden-d1-d1` | — | Erhalten |
| `matrix-yes-d1--d1a` | 21 | `matrix-yes-d1--d1a`, `matrix-yes-d1--d1a-amount` | — | Erhalten |
| `matrix-yes-d1--d1b` | 21 | `matrix-yes-d1--d1b`, `matrix-yes-d1--d1b-amount` | — | Erhalten |
| `matrix-yes-d1--d1c` | 21 | `matrix-yes-d1--d1c`, `matrix-yes-d1--d1c-amount` | — | Erhalten |
| `matrix-yes-d1--d2b` | 21 | `matrix-yes-d1--d2b`, `matrix-yes-d1--d2b-amount` | — | Erhalten |
| `matrix-yes-d1--d2c` | 21 | `matrix-yes-d1--d2c`, `matrix-yes-d1--d2c-amount` | — | Erhalten |
| `matrix-forbidden-d1a` | 21 | `matrix-forbidden-d1a-d1` | — | Erhalten |
| `matrix-yes-d1a--d2a` | 21 | `matrix-yes-d1a--d2a`, `matrix-yes-d1a--d2a-amount` | — | Erhalten |
| `matrix-yes-d1a--d2b` | 21 | `matrix-yes-d1a--d2b`, `matrix-yes-d1a--d2b-amount` | — | Erhalten |
| `matrix-yes-d1a--d2c` | 21 | `matrix-yes-d1a--d2c`, `matrix-yes-d1a--d2c-amount` | — | Erhalten |
| `matrix-yes-d1a--d2d` | 21 | `matrix-yes-d1a--d2d`, `matrix-yes-d1a--d2d-amount` | — | Erhalten |
| `matrix-yes-bb--d1a` | 21 | `matrix-yes-bb--d1a`, `matrix-yes-bb--d1a-amount` | — | Erhalten |
| `matrix-forbidden-d1b` | 21 | `matrix-forbidden-d1b-d1` | — | Erhalten |
| `matrix-yes-d1b--d2a` | 21 | `matrix-yes-d1b--d2a`, `matrix-yes-d1b--d2a-amount` | — | Erhalten |
| `matrix-yes-d1b--d2b` | 21 | `matrix-yes-d1b--d2b`, `matrix-yes-d1b--d2b-amount` | — | Erhalten |
| `matrix-yes-d1b--d2c` | 21 | `matrix-yes-d1b--d2c`, `matrix-yes-d1b--d2c-amount` | — | Erhalten |
| `matrix-yes-d1b--d2d` | 21 | `matrix-yes-d1b--d2d`, `matrix-yes-d1b--d2d-amount` | — | Erhalten |
| `matrix-forbidden-d1c` | 21 | `matrix-forbidden-d1c-d1` | — | Erhalten |
| `matrix-yes-d1c--d2a` | 21 | `matrix-yes-d1c--d2a`, `matrix-yes-d1c--d2a-amount` | — | Erhalten |
| `matrix-yes-d1c--d2b` | 21 | `matrix-yes-d1c--d2b`, `matrix-yes-d1c--d2b-amount` | — | Erhalten |
| `matrix-yes-d1c--d2c` | 21 | `matrix-yes-d1c--d2c`, `matrix-yes-d1c--d2c-amount` | — | Erhalten |
| `matrix-yes-d1c--d2d` | 21 | `matrix-yes-d1c--d2d`, `matrix-yes-d1c--d2d-amount` | — | Erhalten |
| `matrix-forbidden-d2a` | 21 | `matrix-forbidden-d2a-d2` | — | Erhalten |
| `matrix-yes-d2a--d2b` | 21 | `matrix-yes-d2a--d2b`, `matrix-yes-d2a--d2b-amount` | — | Erhalten |
| `matrix-yes-d2a--d2c` | 21 | `matrix-yes-d2a--d2c`, `matrix-yes-d2a--d2c-amount` | — | Erhalten |
| `matrix-forbidden-d2b` | 21 | `matrix-forbidden-d2b-d2` | — | Erhalten |
| `matrix-yes-bb--d2b` | 21 | `matrix-yes-bb--d2b`, `matrix-yes-bb--d2b-amount` | — | Erhalten |
| `matrix-forbidden-d2c` | 21 | `matrix-forbidden-d2c-d2` | — | Erhalten |
| `matrix-yes-bb--d2c` | 21 | `matrix-yes-bb--d2c`, `matrix-yes-bb--d2c-amount` | — | Erhalten |
| `matrix-forbidden-d2d` | 21 | `matrix-forbidden-d2d-d2` | — | Erhalten |
| `matrix-forbidden-d2e` | 21 | `matrix-forbidden-d2e-d2` | — | Erhalten |
| `matrix-forbidden-d2f` | 21 | `matrix-forbidden-d2f-d2` | — | Erhalten |
| `matrix-forbidden-d2g` | 21 | `matrix-forbidden-d2g-d2` | — | Erhalten |
| `matrix-forbidden-d2h` | 21 | `matrix-forbidden-d2h-d2` | — | Erhalten |
| `matrix-forbidden-d3a` | 21 | `matrix-forbidden-d3a-d3` | — | Erhalten |
| `matrix-yes-bb--d3a` | 21 | `matrix-yes-bb--d3a`, `matrix-yes-bb--d3a-amount` | — | Erhalten |
| `matrix-forbidden-d3b` | 21 | `matrix-forbidden-d3b-d3` | — | Erhalten |
| `matrix-yes-bb--d3b` | 21 | `matrix-yes-bb--d3b`, `matrix-yes-bb--d3b-amount` | — | Erhalten |
| `matrix-forbidden-d3c` | 21 | `matrix-forbidden-d3c-d3` | — | Erhalten |
| `matrix-yes-bb--d3c` | 21 | `matrix-yes-bb--d3c`, `matrix-yes-bb--d3c-amount` | — | Erhalten |
| `matrix-forbidden-d3d` | 21 | `matrix-forbidden-d3d-d3` | — | Erhalten |
| `matrix-yes-bb--d3d` | 21 | `matrix-yes-bb--d3d`, `matrix-yes-bb--d3d-amount` | — | Erhalten |
| `matrix-forbidden-d3e` | 21 | `matrix-forbidden-d3e-d3` | — | Erhalten |
| `matrix-yes-bb--d3e` | 21 | `matrix-yes-bb--d3e`, `matrix-yes-bb--d3e-amount` | — | Erhalten |
| `matrix-forbidden-d4` | 21 | `matrix-forbidden-d4-d4` | — | Erhalten |
| `matrix-forbidden-c1a` | 21 | `matrix-forbidden-c1a-c1a` | — | Erhalten |
| `matrix-yes-ba--c1a` | 21 | `matrix-yes-ba--c1a`, `matrix-yes-ba--c1a-amount` | — | Erhalten |
| `matrix-forbidden-c1b` | 21 | `matrix-forbidden-c1b-c1b` | — | Erhalten |
| `matrix-yes-ba--c1b` | 21 | `matrix-yes-ba--c1b`, `matrix-yes-ba--c1b-amount` | — | Erhalten |
| `matrix-forbidden-e1` | 21 | `matrix-forbidden-e1-e1` | — | Erhalten |
| `matrix-forbidden-g1` | 21 | `matrix-forbidden-g1-g1` | — | Erhalten |
| `matrix-yes-ba--g1` | 21 | `matrix-yes-ba--g1` | — | Erhalten |
| `matrix-yes-bc--g1` | 21 | `matrix-yes-bc--g1` | — | Erhalten |
| `matrix-yes-bd--g1` | 21 | `matrix-yes-bd--g1` | — | Erhalten |
| `matrix-yes-be--g1` | 21 | `matrix-yes-be--g1` | — | Erhalten |
| `matrix-forbidden-ba` | 21 | `matrix-forbidden-ba-b1a` | — | Erhalten |
| `matrix-forbidden-bb` | 21 | `matrix-forbidden-bb-b1b` | — | Erhalten |
| `matrix-forbidden-bc` | 21 | `matrix-forbidden-bc-b1c` | — | Erhalten |
| `matrix-forbidden-bd` | 21 | `matrix-forbidden-bd-b1d` | — | Erhalten |
| `matrix-forbidden-be` | 21 | `matrix-forbidden-be-b1e` | — | Erhalten |
| `matrix-forbidden-n2000-11` | 21 | `matrix-forbidden-n2000-11-d1`, `matrix-forbidden-n2000-11-d2`, `matrix-forbidden-n2000-11-d3`, `matrix-forbidden-n2000-11-c1a`, `matrix-forbidden-n2000-11-c1b`, `matrix-forbidden-n2000-11-e1`, `matrix-forbidden-n2000-11-g1`, `matrix-forbidden-n2000-11-b1a`, `matrix-forbidden-n2000-11-b1c`, `matrix-forbidden-n2000-11-b1d`, `matrix-forbidden-n2000-11-b1e` | — | Erhalten |
| `matrix-yes-d2e--n2000-11` | 21 | `matrix-yes-d2e--n2000-11`, `matrix-yes-d2e--n2000-11-amount` | — | Erhalten |
| `matrix-yes-d2f--n2000-11` | 21 | `matrix-yes-d2f--n2000-11`, `matrix-yes-d2f--n2000-11-amount` | — | Erhalten |
| `matrix-yes-d2g--n2000-11` | 21 | `matrix-yes-d2g--n2000-11`, `matrix-yes-d2g--n2000-11-amount` | — | Erhalten |
| `matrix-yes-d2h--n2000-11` | 21 | `matrix-yes-d2h--n2000-11`, `matrix-yes-d2h--n2000-11-amount` | — | Erhalten |
| `matrix-yes-bb--n2000-11` | 21 | `matrix-yes-bb--n2000-11`, `matrix-yes-bb--n2000-11-amount` | — | Erhalten |
| `matrix-forbidden-n2000-12` | 21 | `matrix-forbidden-n2000-12-d1`, `matrix-forbidden-n2000-12-d2`, `matrix-forbidden-n2000-12-d3`, `matrix-forbidden-n2000-12-c1a`, `matrix-forbidden-n2000-12-c1b`, `matrix-forbidden-n2000-12-e1`, `matrix-forbidden-n2000-12-g1`, `matrix-forbidden-n2000-12-g2`, `matrix-forbidden-n2000-12-b1a`, `matrix-forbidden-n2000-12-b1c`, `matrix-forbidden-n2000-12-b1d`, `matrix-forbidden-n2000-12-b1e` | — | Erhalten |
| `matrix-yes-d2e--n2000-12` | 21 | `matrix-yes-d2e--n2000-12`, `matrix-yes-d2e--n2000-12-amount` | — | Erhalten |
| `matrix-yes-d2f--n2000-12` | 21 | `matrix-yes-d2f--n2000-12`, `matrix-yes-d2f--n2000-12-amount` | — | Erhalten |
| `matrix-yes-d2g--n2000-12` | 21 | `matrix-yes-d2g--n2000-12`, `matrix-yes-d2g--n2000-12-amount` | — | Erhalten |
| `matrix-yes-d2h--n2000-12` | 21 | `matrix-yes-d2h--n2000-12`, `matrix-yes-d2h--n2000-12-amount` | — | Erhalten |
| `matrix-yes-bb--n2000-12` | 21 | `matrix-yes-bb--n2000-12`, `matrix-yes-bb--n2000-12-amount` | — | Erhalten |
| `matrix-forbidden-n2000-13` | 21 | `matrix-forbidden-n2000-13-d1`, `matrix-forbidden-n2000-13-d2`, `matrix-forbidden-n2000-13-d3`, `matrix-forbidden-n2000-13-c1a`, `matrix-forbidden-n2000-13-c1b`, `matrix-forbidden-n2000-13-e1`, `matrix-forbidden-n2000-13-g1`, `matrix-forbidden-n2000-13-g2`, `matrix-forbidden-n2000-13-b1a`, `matrix-forbidden-n2000-13-b1c`, `matrix-forbidden-n2000-13-b1d`, `matrix-forbidden-n2000-13-b1e` | — | Erhalten |
| `matrix-yes-d2e--n2000-13` | 21 | `matrix-yes-d2e--n2000-13`, `matrix-yes-d2e--n2000-13-amount` | — | Erhalten |
| `matrix-yes-d2f--n2000-13` | 21 | `matrix-yes-d2f--n2000-13`, `matrix-yes-d2f--n2000-13-amount` | — | Erhalten |
| `matrix-yes-d2g--n2000-13` | 21 | `matrix-yes-d2g--n2000-13`, `matrix-yes-d2g--n2000-13-amount` | — | Erhalten |
| `matrix-yes-d2h--n2000-13` | 21 | `matrix-yes-d2h--n2000-13`, `matrix-yes-d2h--n2000-13-amount` | — | Erhalten |
| `matrix-yes-bb--n2000-13` | 21 | `matrix-yes-bb--n2000-13`, `matrix-yes-bb--n2000-13-amount` | — | Erhalten |
| `matrix-forbidden-n2000-14` | 21 | `matrix-forbidden-n2000-14-d1`, `matrix-forbidden-n2000-14-d2`, `matrix-forbidden-n2000-14-d3`, `matrix-forbidden-n2000-14-c1a`, `matrix-forbidden-n2000-14-c1b`, `matrix-forbidden-n2000-14-e1`, `matrix-forbidden-n2000-14-g1`, `matrix-forbidden-n2000-14-g2`, `matrix-forbidden-n2000-14-b1a`, `matrix-forbidden-n2000-14-b1c`, `matrix-forbidden-n2000-14-b1d`, `matrix-forbidden-n2000-14-b1e` | — | Erhalten |
| `matrix-yes-d2e--n2000-14` | 21 | `matrix-yes-d2e--n2000-14`, `matrix-yes-d2e--n2000-14-amount` | — | Erhalten |
| `matrix-yes-d2f--n2000-14` | 21 | `matrix-yes-d2f--n2000-14`, `matrix-yes-d2f--n2000-14-amount` | — | Erhalten |
| `matrix-yes-d2g--n2000-14` | 21 | `matrix-yes-d2g--n2000-14`, `matrix-yes-d2g--n2000-14-amount` | — | Erhalten |
| `matrix-yes-d2h--n2000-14` | 21 | `matrix-yes-d2h--n2000-14`, `matrix-yes-d2h--n2000-14-amount` | — | Erhalten |
| `matrix-yes-bb--n2000-14` | 21 | `matrix-yes-bb--n2000-14`, `matrix-yes-bb--n2000-14-amount` | — | Erhalten |
| `matrix-forbidden-n2000-21` | 21 | `matrix-forbidden-n2000-21-d1`, `matrix-forbidden-n2000-21-d2`, `matrix-forbidden-n2000-21-d3`, `matrix-forbidden-n2000-21-c1a`, `matrix-forbidden-n2000-21-c1b`, `matrix-forbidden-n2000-21-e1`, `matrix-forbidden-n2000-21-g1`, `matrix-forbidden-n2000-21-g2`, `matrix-forbidden-n2000-21-b1a`, `matrix-forbidden-n2000-21-b1c`, `matrix-forbidden-n2000-21-b1d`, `matrix-forbidden-n2000-21-b1e` | — | Erhalten |
| `matrix-yes-bb--n2000-21` | 21 | `matrix-yes-bb--n2000-21`, `matrix-yes-bb--n2000-21-amount` | — | Erhalten |
| `matrix-forbidden-n2000-22` | 21 | `matrix-forbidden-n2000-22-d1`, `matrix-forbidden-n2000-22-d2`, `matrix-forbidden-n2000-22-d3`, `matrix-forbidden-n2000-22-c1a`, `matrix-forbidden-n2000-22-c1b`, `matrix-forbidden-n2000-22-e1`, `matrix-forbidden-n2000-22-g1`, `matrix-forbidden-n2000-22-g2`, `matrix-forbidden-n2000-22-b1a`, `matrix-forbidden-n2000-22-b1c`, `matrix-forbidden-n2000-22-b1d`, `matrix-forbidden-n2000-22-b1e` | — | Erhalten |
| `matrix-yes-bb--n2000-22` | 21 | `matrix-yes-bb--n2000-22`, `matrix-yes-bb--n2000-22-amount` | — | Erhalten |
| `matrix-forbidden-n2000-24` | 21 | `matrix-forbidden-n2000-24-d1`, `matrix-forbidden-n2000-24-d2`, `matrix-forbidden-n2000-24-d3`, `matrix-forbidden-n2000-24-c1a`, `matrix-forbidden-n2000-24-c1b`, `matrix-forbidden-n2000-24-e1`, `matrix-forbidden-n2000-24-g1`, `matrix-forbidden-n2000-24-g2`, `matrix-forbidden-n2000-24-b1a`, `matrix-forbidden-n2000-24-b1c`, `matrix-forbidden-n2000-24-b1d`, `matrix-forbidden-n2000-24-b1e` | — | Erhalten |
| `matrix-yes-bb--n2000-24` | 21 | `matrix-yes-bb--n2000-24`, `matrix-yes-bb--n2000-24-amount` | — | Erhalten |
| `matrix-forbidden-n2000-25` | 21 | `matrix-forbidden-n2000-25-d1`, `matrix-forbidden-n2000-25-d2`, `matrix-forbidden-n2000-25-d3`, `matrix-forbidden-n2000-25-c1a`, `matrix-forbidden-n2000-25-c1b`, `matrix-forbidden-n2000-25-e1`, `matrix-forbidden-n2000-25-g1`, `matrix-forbidden-n2000-25-g2`, `matrix-forbidden-n2000-25-b1a`, `matrix-forbidden-n2000-25-b1c`, `matrix-forbidden-n2000-25-b1d`, `matrix-forbidden-n2000-25-b1e` | — | Erhalten |
| `matrix-yes-bb--n2000-25` | 21 | `matrix-yes-bb--n2000-25`, `matrix-yes-bb--n2000-25-amount` | — | Erhalten |
| `matrix-forbidden-n2000-30-31-32` | 21 | `matrix-forbidden-n2000-30-31-32-d1`, `matrix-forbidden-n2000-30-31-32-d2`, `matrix-forbidden-n2000-30-31-32-d3`, `matrix-forbidden-n2000-30-31-32-c1a`, `matrix-forbidden-n2000-30-31-32-c1b`, `matrix-forbidden-n2000-30-31-32-e1`, `matrix-forbidden-n2000-30-31-32-g1`, `matrix-forbidden-n2000-30-31-32-g2`, `matrix-forbidden-n2000-30-31-32-b1a`, `matrix-forbidden-n2000-30-31-32-b1b`, `matrix-forbidden-n2000-30-31-32-b1c`, `matrix-forbidden-n2000-30-31-32-b1d`, `matrix-forbidden-n2000-30-31-32-b1e` | — | Erhalten |
| `matrix-forbidden-n2000-51-52-53` | 21 | `matrix-forbidden-n2000-51-52-53-d1`, `matrix-forbidden-n2000-51-52-53-d2`, `matrix-forbidden-n2000-51-52-53-d3`, `matrix-forbidden-n2000-51-52-53-c1a`, `matrix-forbidden-n2000-51-52-53-c1b`, `matrix-forbidden-n2000-51-52-53-e1`, `matrix-forbidden-n2000-51-52-53-g1`, `matrix-forbidden-n2000-51-52-53-g2`, `matrix-forbidden-n2000-51-52-53-b1b`, `matrix-forbidden-n2000-51-52-53-b1c`, `matrix-forbidden-n2000-51-52-53-b1d`, `matrix-forbidden-n2000-51-52-53-b1e` | — | Erhalten |
| `matrix-yes-ba--n2000-51-52-53` | 21 | `matrix-yes-ba--n2000-51-52-53`, `matrix-yes-ba--n2000-51-52-53-amount` | — | Erhalten |
| `matrix-open-d1` | 21 | — | — | Erhalten |
| `matrix-open-d1a` | 21 | — | — | Erhalten |
| `matrix-open-d1b` | 21 | — | — | Erhalten |
| `matrix-open-d1c` | 21 | — | — | Erhalten |
| `matrix-open-d2a` | 21 | — | — | Erhalten |
| `matrix-open-d2b` | 21 | — | — | Erhalten |
| `matrix-open-d2c` | 21 | — | — | Erhalten |
| `matrix-open-d2d` | 21 | — | — | Erhalten |
| `matrix-open-d2e` | 21 | — | — | Erhalten |
| `matrix-open-d2f` | 21 | — | — | Erhalten |
| `matrix-open-d2g` | 21 | — | — | Erhalten |
| `matrix-open-d2h` | 21 | — | — | Erhalten |
| `matrix-open-d3a` | 21 | — | — | Erhalten |
| `matrix-open-d3b` | 21 | — | — | Erhalten |
| `matrix-open-d3c` | 21 | — | — | Erhalten |
| `matrix-open-d3d` | 21 | — | — | Erhalten |
| `matrix-open-d3e` | 21 | — | — | Erhalten |
| `matrix-open-d4` | 21 | — | — | Erhalten |
| `matrix-open-c1a` | 21 | — | — | Erhalten |
| `matrix-open-c1b` | 21 | — | — | Erhalten |
| `matrix-open-e1` | 21 | — | — | Erhalten |
| `matrix-open-g1` | 21 | — | — | Erhalten |
| `matrix-open-g2` | 21 | — | — | Erhalten |
| `matrix-open-ba` | 21 | — | — | Erhalten |
| `matrix-open-bb` | 21 | — | — | Erhalten |
| `matrix-open-bc` | 21 | — | — | Erhalten |
| `matrix-open-bd` | 21 | — | — | Erhalten |
| `matrix-open-be` | 21 | — | — | Erhalten |
| `matrix-open-n2000-11` | 21 | — | — | Erhalten |
| `matrix-open-n2000-12` | 21 | — | — | Erhalten |
| `matrix-open-n2000-13` | 21 | — | — | Erhalten |
| `matrix-open-n2000-14` | 21 | — | — | Erhalten |
| `matrix-open-n2000-21` | 21 | — | — | Erhalten |
| `matrix-open-n2000-22` | 21 | — | — | Erhalten |
| `matrix-open-n2000-24` | 21 | — | — | Erhalten |
| `matrix-open-n2000-25` | 21 | — | — | Erhalten |
| `matrix-open-n2000-30-31-32` | 21 | — | — | Erhalten |
| `matrix-open-n2000-51-52-53` | 21 | — | — | Erhalten |
