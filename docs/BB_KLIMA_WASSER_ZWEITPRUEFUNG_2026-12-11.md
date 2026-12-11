# BB-AUKM Klima/Wasser 2023 – unabhängige fachliche Zweitprüfung

**Prüfdatum:** 11.12.2026  
**SCE-Anfrage:** `bd264f1909504003a1a0c48de888e2c3`  
**Maßgebliche Fassung:** Richtlinie vom 24.01.2023, 21 physische PDF-Seiten  
**Ergebnis:** Berichtspatch; keine bestätigte fachliche Datenkorrektur

## 1. Ergebnis und Reichweite

Die unabhängige Zweitprüfung hat im abgegrenzten Bestand **keinen bestätigten fachlichen Datenfehler und keine wesentliche, anhand der maßgeblichen Richtlinie belegbare Auslassung** ergeben. Geprüft wurden alle 13 Maßnahmen, 207 eindeutigen Requirements, 327 Fakten, 23 Regeln, 291 Quellenanker, 13 Zahlungen, 32 Relationskanten und 17 vorgeschlagenen JRC-/CAPRI-Zuordnungen. Die 1.519 ausdrücklichen Requirement-Maßnahmen-Paare wurden einschließlich der Reichweiten einzelner Fakten und der tatsächlich erzeugten Such-/SQL-Projektion geprüft. Die Zählungen stammen aus eindeutigen IDs des gelieferten Bestands und wurden mit den Einzelprüfzeilen dieses Berichts abgeglichen. Der ausführliche Nachweis steht in der gleichnamigen JSON-Datei unter `requirements`, `measures`, `payments`, `relations`, `classifications` und `actual_projection`.

Der Patch ergänzt ausschließlich die beiden Dateien `docs/BB_KLIMA_WASSER_ZWEITPRUEFUNG_2026-12-11.md` und `.json`. Die 1.381 ursprünglich exportierten Dateien bleiben bytegleich. Fachliche Daten, Identitäten, PDF-Bytes, Quellanker, Werkzeuge, Schemas und fremde Maßnahmen werden nicht geändert. Die offenen Quellenfragen werden ausdrücklich erhalten; `extraction_status: partial`, vorgeschlagene Klassifikationen und die menschliche Kennzeichnung `not_reviewed` bleiben bestehen.

Die Aussage umfasst die historische Richtlinie und die im Export ausführbaren Daten-/Projektionspfade. **Eine native Browseroberfläche war nicht exportiert und wurde nicht ausgeführt.** Geprüft wurden der tatsächliche Python-Faktenindex, die Katalog-/relationale Projektion und eine reale SQLite-Datenbank. Insbesondere wird nicht behauptet, jede Darstellung eines isolierten Kurzlabels im Browser visuell geprüft zu haben. Externe Kulissen, historische Kombinationstabellen und Einzelfallunterlagen bleiben offen; aus dem Ergebnis folgt keine aktuelle Antragsöffnung oder individuelle Förderzusage.

Die technischen Gesamtprüfungen sind **nicht vollständig grün**: 160 von 162 vorhandenen Tests bestehen. Die 97 Schemafehler und 21 Katalogmeldungen des unveränderten Ausgangsstands werden in Abschnitt 9 konkret aufgelöst. Kein Schemafehler betrifft einen Datensatz des geprüften BB-Klima/Wasser-Bestands.

## 2. Quellen, Unabhängigkeit und Methode

### Maßgebliche Primärquelle

**[S1]** `sources/pdf/doc-supp-bb-aukm-klima-wasser-2023.pdf`, Dokument-ID `doc-supp-bb-aukm-klima-wasser-2023`; 254.616 Bytes; 21 physische Seiten. SHA-256:

`728898b5df0b5c054743c53d9902ebb6e05cba67e3114d53d59995acc135c637`

Die Fassung ist auf Titel und Unterzeichnung als **24.01.2023** erkennbar. III 2 nennt Wirkung ab 01.01.2023 und Geltung bis 31.12.2027. Das Fassungsdatum, die rückwirkende Wirksamkeit, die im Original genannte Geltungsdauer und technische PDF-Metadaten werden auseinandergehalten. Es wurden weder Biodiversität/Bodenschutz 2026 noch spätere Antragsbroschüren in die fachlichen Aussagen eingemischt. [S1, S. 1 und 19]

Für die Klassifikation wurden ergänzend die gelieferten Primärdefinitionen gelesen:

- **[T1]** `doc-supp-csp-methodology`, Angileri, Guerrero und Weiss: *A classification scheme based on farming practices*, JRC133862 (2024). Die relevanten Definitionen sowie Eltern, Kinder und Geschwister wurden direkt in der Original-PDF geprüft. Der JSON-Nachweis nennt für jede Assertion die physischen und gegebenenfalls gedruckten Seiten sowie die konkrete Definition. Es wird keine Vollprüfung sämtlicher JRC-Klassen behauptet.
- **[T2]** `tools/taxonomy_sources/capri_evidence/annex_code_lists.html.txt`: Original-HTML-Snapshot der CAPRI-Codeanhänge. Table 1 mit den REGIO-Flächenzeilen sowie die relevanten abweichenden Bedeutungen in den weiteren Tabellen wurden gelesen und lokal geparst. Lokale Aliaslabels und Suchtreffer waren keine Ersatzbelege.

Die gesamte Richtlinie wurde einschließlich allgemeiner Regeln, II A–E, Verfahren und Anhang zunächst gelesen. Vor dem Vergleich mit der Extraktion wurde eine eigene Übersicht aller 21 Seiten angelegt. Diese Übersicht wurde anschließend sprachlich aufbereitet und um die tatsächlich geprüften Daten-IDs ergänzt; sie steht in der JSON-Datei unter `source_to_data_coverage`. Frühere Erfassungsberichte, vorhandene Qualitätskennzeichen und Tests wurden nicht als Beweis der fachlichen Richtigkeit behandelt. Git-Historie war keine Voraussetzung und wurde nicht verwendet.

Danach erfolgten zwei Abgleiche: Jede vorhandene Aussage wurde auf Quellenstützung, Modalität, Zahlen, Zeitbezug, Ausnahmen und Reichweite geprüft; umgekehrt wurde jeder gelesene Quellabschnitt auf fehlende eigenständige Tatbestände untersucht. Überschriften, Zweckbegründungen, externe Rechtsverweise und wiederholte Belegstellen wurden dabei nicht automatisch als neue Bewirtschaftungsauflagen gezählt. Vier reine Zweckkontexte besitzen folgerichtig keine zusätzlichen operativen Fakten. Für jedes Requirement enthält die JSON-Datei alle geprüften Fact-/Rule-IDs, konkrete Prüfaussagen, Quellwortlaut, physische Seiten und Zuordnungsmengen.

| Prüfbereich | Eindeutige Requirements | Fakten | Regeln |
| --- | --- | --- | --- |
| Allgemeine Regelungen, Verfahren und Anhang | 104 | 175 | 13 |
| A | 15 | 21 | 1 |
| B/C | 59 | 92 | 7 |
| D/E | 29 | 39 | 2 |

Die zusätzliche A-Prüfung der allgemeinen A-Konditionalitätszeile ist ein ergänzender Gegencheck; diese ID wird in den Gesamtzahlen nur einmal im gemeinsamen Bereich gezählt. Auf diese Weise ergeben sich 207 Requirements, 327 Fakten und 23 Regeln ohne Doppelzählung.

## 3. Maßnahmen, Zahlungen und Reichweiten

Alle 13 Datensätze bleiben historisch auf Brandenburg und dieselbe Quelle bezogen. Sie besitzen die originalen Abschnitts-/Variantencodes, keine aus anderen Programmen ergänzten FP-Nummern. Je Maßnahme werden 100 gemeinsame Requirements zugeordnet; die Unterschiede der fünf GAB-/GLÖZ-Listen sind darin bereits berücksichtigt. Weitere Auflagen sind die konkret einschlägigen A–E-Regeln. Die Summen der folgenden Tabelle ergeben genau 1.519 explizite Requirement-Maßnahmen-Paare. [S1, I und II A–E; JSON `measures` und `requirements`]

| Maßnahme | Explizite Auflagenzuordnungen | Davon gemeinsam / spezifisch | Jahressatz EUR/ha | Zahlungsart |
| --- | --- | --- | --- | --- |
| A | 115 | 100 / 15 | 1600 | base |
| B1 | 118 | 100 / 18 | 65 | supplement |
| B2 | 118 | 100 / 18 | 140 | supplement |
| B3 | 118 | 100 / 18 | 174 | supplement |
| B4 | 118 | 100 / 18 | 199 | supplement |
| B5 | 118 | 100 / 18 | 48 | supplement |
| B6 | 117 | 100 / 17 | 115 | supplement |
| B7 | 118 | 100 / 18 | 350 | base |
| C1 | 117 | 100 / 17 | 344 | base |
| C2 | 115 | 100 / 15 | 179 | base |
| C3 | 117 | 100 / 17 | 261 | base |
| D | 114 | 100 / 14 | 366 | base |
| E | 116 | 100 / 16 | 241 | base |

`base` und `supplement` sind die vorhandenen Zahlungsarten. B1–B6 bleiben Zusatzförderungen mit den in II B 2 genannten externen Grundlagen; B5/B6 benötigen zusätzlich eine der Basisvarianten B1–B4. Es wurde keine Gesamtprämie aus externen Beträgen oder alternativ kombinierbaren Varianten errechnet. Jeder Jahressatz ist einzeln gegen das Original und gegen den jeweiligen Zahlungsdatensatz geprüft: A auf Seite 9, B auf Seite 12, C auf Seite 13, D auf Seite 15 und E auf Seite 16. Allgemeine Voraussetzungen, die Bagatellgrenze und besondere Auflagen bleiben erforderlich. [S1, II A 5, B 5.1–5.7, C 5.1–5.3, D 5, E 5]

### A – Umwandlung von Ackerland in Dauergrünland

Die beiden vorherigen Ackerjahre beziehen sich auf das erste Verpflichtungsjahr. Die 10–50-Meter-Grenze gehört ausschließlich zur Gewässerstreifenalternative; Erosionsstandortflächen sind der andere Zweig. Im ausgeführten Suchindex tragen die beiden Fakten `alternative=true`, im SQL-Regelbaum steht `any` mit genau zwei Kindern. Die Breite wird nicht als gemeinsame Voraussetzung beider Alternativen behandelt. [S1, II A 3.3–3.4, S. 9; JSON `actual_projection.a`]

Dauergrünlandstatus gilt ab dem ersten Verpflichtungsjahr; Narbenerhalt und die dazugehörigen Gerätebeschränkungen beginnen ab dem zweiten. Die jährliche Nutzung durch Beweidung und/oder Mahd mit Beräumung bleibt erhalten. Bei extensiver Beweidung gilt höchstens 0,7 RGV/ha als jährlicher Mittelwert der beantragten Fläche. Das allgemeine Stickstoffdüngeverbot wird nicht durch die getrennte Erlaubnis für andere mineralische Nährstoffe aufgehoben. Gehaltsklasse C ist als qualitative Nährstoffklasse modelliert, das zulässige Alter des Bodenbefunds mit höchstens 24 Monaten; ein wiederkehrendes Untersuchungsintervall wird nicht erfunden. [S1, II A 4 und 6, S. 9–10]

### B – Moorbodenschutz

Die vier ganzjährigen Mindesthöhen sind signiert als mindestens −40/−30/−20/−10 cm relativ zum mittleren Gelände erhalten. B5 nennt 01.11.–30.04. und mindestens 0 cm; B7 nennt −20 bis 0 cm sowie zeitweilige flache Überstauung bei Schilf-/Rohrkolbenanbau auf Ackerland. Stauziel, Markierung am Bauwerk und Grundwasser werden nicht gleichgesetzt. Eine ungenannte regelmäßige Wasserstandsmessung oder bestimmte Messperson wird nicht abgeleitet. [S1, II B 2.1–2.7 und 3.3–3.5, S. 11]

Die technische Reichweite wurde satzweise geprüft. Regelbarkeit, feste Markierungen, technische Abstimmung und vertragliches Einvernehmen sind in der Quelle nicht jeweils auf dieselbe Variantenliste begrenzt. Stützschwellen und öffentlich-rechtliche Zulassungen nennen ausdrücklich B1–B5/B7. B6 erhält keine fiktive Zugehörigkeit zu dieser ausdrücklichen Liste. Die Grünlandnarbe in B 6.1 gilt für Dauergrünland; die auf Acker angesiedelte B7-Paludikultur wird dadurch nicht zu Dauergrünland erklärt. Der Schaf-/Ziegenzuschlag erhält die Grenze 0,3–1,4 RGV je Hektar der beantragten Moorfläche mit Zuschlag als jährlichen Mittelwert. [S1, II B 3–4 und 6, S. 11–12]

### C – Wasserrückhalt

Die drei Flächen-/Schutzgebietstatbestände bleiben getrennt. Nur C3 besitzt die zusammengefasste Grenze von mineralischem plus organischem N bis 50 kg/ha/Jahr. Die C1-Angabe zu Weide-N und 0,7 RGV/ha wird tatsächlich nur C1 zugeordnet; ein Jahresmittel aus dem anderen B-Kontext wird nicht hinzugedichtet. PSM-Verbot und genehmigte Ausnahme gelten ausschließlich C1/C3, die einschlägigen Grünlandpflegefakten ausschließlich C1/C2. In den tatsächlich erzeugten spezifischen C-Faktzeilen wurden keine zusätzlichen Varianten gefunden. [S1, II C 2–6, S. 12–14; JSON `actual_projection.bc`]

C 4.1 enthält eine konkrete Pflicht zum Wasserrückhalt durch bauliche Anlagen oder Maßnahmen; die Richtlinie nennt für C keinen numerischen Mindestwasserstand. Kulturrestriktionen und die Bearbeitungsregel nach bestimmten Kulturen bleiben qualifiziert, ohne eine nicht enthaltene vollständige Kulturliste zu ergänzen. Der Gegensatz zwischen dem besonderen C2-Natura-Tatbestand und dem allgemeinen Ausschluss gesetzlicher Auflagen bleibt eine dokumentierte Quellenfrage. [S1, II C 3.4 und 4, S. 13]

### D und E

Bei D werden Vegetations-/Grasbestand und Hauptbodennutzung getrennt: Die Streifen bleiben in der Hauptbodennutzung Ackerland. Dünge-, PSM-, Beweidungs- und Mahdgut-Verfütterungsverbot sind vorhanden. Der Winterrest ist eine bedingte Erlaubnis bis höchstens 50 % der **betreffenden Teilfläche**, mit jährlichem Wechsel. Der SQL-Kontext erhält Erlaubnis, Obergrenze und die beiden gebundenen Mahd-Ausnahmen. Weder ein verpflichtender Winterrest noch ein obligatorisch zu mähender 50-%-Anteil wird daraus erzeugt. [S1, II D 3–6, S. 15; JSON `actual_projection.de`]

E besitzt ein eigenständiges Mineral-N-Verbot und daneben die Grenze für organisches N von einschließlich 50 kg/ha/Jahr. Die bedingte Gabe anderer mineralischer Nährstoffe bleibt davon getrennt und enthält Entzugsorientierung, Unterschreitung der Klasse C, höchstens 24 Monate altes Untersuchungsergebnis und Vorlage. Die sieben ausgeschlossenen Kulturgruppen sowie die neun ausdrücklich genannten Nutzcodes sind als Verbote erfasst; unbekannte Gruppencodes werden nicht ergänzt. Jahresernte und Verzicht auf wendende/lockernde Bearbeitung bleiben bestehen. Die zwei Kulissen stehen tatsächlich in einer ODER-Regel. [S1, II E 2–6, S. 16]

## 4. Gemeinsame Regeln und tatsächliche Projektion

Die gemeinsamen 104 Requirements erzeugen **1.300 Maßnahme/Requirement-Zeilen** und **2.223 Maßnahme/Fakt-Zeilen**. Davon sind 1.209 `applicable`, 1.001 `conditional` und 13 `not_applicable`. Diese 13 negativen Fälle sind exakt die unpassenden Hälften der A/B/C- und D/E-Empfängerregel. Alle 175 gemeinsamen Fakten sind indexierbar. Der Bericht enthält jede Zielmenge und jeden tatsächlichen Status; es wurden keine unerwarteten Zuordnungen oder verlorenen Scope-/Temporal-Attribute festgestellt. [JSON `actual_projection.general_admin_annex`]

Die fünf ausdrücklich unterschiedlichen GAB-/GLÖZ-Zeilen bleiben auf A, B1–B7, C1–C3, D bzw. E begrenzt. Dokumentationspositionen behalten das Thema `documentation`; daraus werden keine Pflichten zu Düngung, PSM-Anwendung oder Bodenbearbeitung. Zusätzliche Angaben bei Dauerkulturen und bei tatsächlicher Beweidung sowie die Weidetagebuchalternative erscheinen als bedingt. Der ursprüngliche Verweis zur Erntegutverwendung nach D 6.1 ist dokumentiert, ohne das D-Verfütterungsverbot auf alle Verfahren zu übertragen. [S1, I 4.2.2, S. 4; I 6.7, S. 7; JSON spezifische Checks `documentation_contents_not_activities`, `conditional_documentation`, `five_conditionality_scopes`]

Alle 13 allgemeinen Regelbäume wurden einzeln geprüft. Die fünf Regeln mit `necessary_condition` behalten die Richtung von genehmigter/erlaubter Handlung zu den notwendigen Voraussetzungen. Die SQL-Tabelle enthält zwar keine eigene `implication`-Spalte, erhält aber die maßgeblichen `condition`-/`then`-Äste. Eine hinreichende Genehmigung aus Teilbedingungen wird nicht konstruiert. Die 44 allgemeinen Regelknoten enthalten acht `all`- und keine `any`-Knoten; alternative Inhalte innerhalb eines gruppierten Faktenwerts bleiben als solche im Label, Wert und Quellzitat erhalten. Es wird nicht behauptet, diese Freitexte seien ein vollständiger ausführbarer Förderentscheider. [S1, I 6.1–6.8, S. 5–7; JSON `general_rule_reviews`]

Die besonders verwechslungsanfälligen Zahlen und Fristen stimmen mit ihren Originalbezügen überein:

| Gegenstand | Geprüfte Bedeutung | Quelle |
| --- | --- | --- |
| Mindestparzelle | Ausschluss unter 0,3 ha; mindestens 0,3 ha ist äquivalente positive Darstellung | I 4.1.2, S. 3 |
| Verpflichtung | Regulär fünf Jahre, mindestens fünf; Beginn 1. Januar nach dem Antragsjahr | I 4.2.1, S. 4; III 1.1, S. 17 |
| Verlängerung | Bedingt bis zu zwei Jahre bis Ende der EU-Förderperiode | I 4.2.1, S. 4 |
| Bagatellgrenze | 250 EUR je Abschnitt, Unternehmen und Jahr vor Sanktionen | I 5.5, S. 4 |
| Flächenerweiterung | Höchstens 20 % ursprünglicher Fläche und mindestens zwei Jahre Restlaufzeit, neben weiteren Bedingungen | I 6.3, S. 5 |
| Höhere Gewalt | Textform/Nachweise innerhalb 15 Arbeitstagen ab Fähigkeit des Empfängers oder Bevollmächtigten zur Anzeige | I 6.8, S. 7 |
| Schlagdokumentation | Abschluss bis 31. Dezember jedes Verpflichtungsjahres, Vorhalten für Kontrollen | I 4.2.2, S. 4 |
| Förderantrag | Vollständig/formgebunden bis 31. Dezember vor Verpflichtungsbeginn | III 1.1, S. 17 |
| Zahlungsantrag | Jährlich mit Sammelantrag im Mai der Folgejahre; jeweils geltende Fristen | III 1.1, S. 17 |
| Verspätung | 1 % je Kalendertag; Unzulässigkeit erst bei **mehr als** 25 Kalendertagen | III 1.1, S. 17 |

Bei höherer Gewalt bleiben die einzelnen Fallgruppen mit ihren Qualifikationen erhalten: unter anderem ungewöhnliche willensunabhängige Umstände, maßnahmenrelevante zerstörte Einrichtungen, erhebliche Betroffenheit und Unvorhersehbarkeit einer Enteignung bei Antragseinreichung. Die Naturereignisregel enthält die Feststellung durch den Mitgliedstaat Deutschland. Die Folgen unterscheiden Verzicht auf Sanktionen/Rückforderung, fehlende Zahlung im betroffenen Jahr und Erhalt des künftigen Anspruchs bei Fortsetzung. Externe Anerkennungsdetails werden nicht aus Modellwissen ergänzt. [S1, I 6.8, S. 7]

Beschreibende Folgen und Zuständigkeitsfälle können `applicable` tragen, obwohl ihr Tatbestand nur im qualifizierten Kurztext und Originalzitat steht. Dieser Status bezeichnet die Geltung einer Vorschrift; er stellt keinen tatsächlichen Verstoß fest. Für C2 bleiben der allgemeine Ausschlusstatbestand und `scope.unresolved` neben den speziellen C2-Fakten verfügbar. Ob ein nicht exportierter UI-Pfad ein Kurzlabel isoliert darstellt, ist außerhalb dieses geprüften Umfangs.

## 5. Beziehungen und Klassifikationen

### 32 Relationskanten, acht Alternativgruppen

Sechs Gruppen verbinden B1–B6 jeweils mit den vier externen Alternativen FP810, FP880, FP50 und ÖR4. Zwei weitere Gruppen verbinden B5 und B6 jeweils mit den vier Basisvarianten B1–B4. Das ergibt 6 × 4 + 2 × 4 = 32 Kanten. Die gemeinsame externe Voraussetzung sowie die zwei internen Basisvarianten-Regeln enthalten in der tatsächlichen Such-/SQL-Projektion `any` mit jeweils vier Alternativen. Es wird mindestens eine passende Grundlage benötigt; daraus wird weder ein UND aller vier noch eine unbelegte ausschließende XOR-Bedingung. B7 erhält keine dieser Voraussetzungen automatisch. [S1, II B 2–2.7, S. 10–11; JSON `relations`, `relation_groups` und `actual_projection.bc`]

Alle 32 IDs sind einzeln mit Quellbeleg, Ausgangsmaßnahme, Ziel und Gruppenbedeutung dokumentiert. D/E erzeugen keine zusätzlichen Relationskanten. Die C2-Natura-Beschreibung wird nicht ohne ausreichenden Beleg in eine neue FP50-Kante umgewandelt.

### 17 Vorschläge gegen Primärdefinitionen geprüft

Die neun JRC- und acht CAPRI-Assertions wurden jeweils gegen ihre Originaldefinition sowie relevante Nachbarklassen geprüft. Alle 17 bleiben **`proposed` und menschlich `not_reviewed`**. Die tatsächliche Projektion erzeugt genau 25 Maßnahme/Klassifikationszeilen, jeweils exakt für die vorhandenen `measure_ids`; es entstehen keine zusätzlichen Ziele. Die alternativen B5/B6-Kanten erzeugen bei diesen Assertions keine unzulässige Klassifikationsvererbung. L512 ist unmittelbar im gemeinsamen B-Kontext für B1–B7 belegt. [T1, T2; JSON `classifications`, `classification_projection_summary`]

| Assertion-ID | Klasse | Maßnahmen | Entscheidungsgrund |
| --- | --- | --- | --- |
| cla-bb-kw-2023-a-jrc-g27 | jrc:G27 | A | A2 fördert gerade die Umwandlung von Acker zu Grünland; die Richtung ist exakt. Keine Gleichsetzung mit Nachsaat auf vorhandenem Grünland oder dem gegengerichteten Umwandlungsverbot G26. Funding-object/definition-Kontext ist zutreffend. |
| cla-bb-kw-2023-b-jrc-l512 | jrc:L512 | B1, B2, B3, B4, B5, B6, B7 | B2 bindet die Förderung ausdrücklich an als Moorstandort ausgewiesenes Grün-/Ackerland und hohe Stauhaltung/Nutzungsbeschränkungen, B1 benennt Vermeidung von Austrocknung/weiterer Degradation. Qualifizierte Zuordnung zur Erhaltung ist bei B1–B7 vertretbar; keine Erfindung einer Renaturierungspflicht L522. B6 bleibt Zuschlag auf solcher Moorbewirtschaftung, nicht beliebige Schafhaltung. |
| cla-bb-kw-2023-b7-jrc-l53 | jrc:L53 | B7 | B2.7 fordert gezielten Schilf-/Rohrkolbenanbau bei dauerhaft flurnahen Wasserständen und zeitweiser flacher Überstauung; das ist produktive Paludikultur. Exact auf B7 beschränkt, ohne Übertragung auf B1–B6 oder zusätzliche Kulturen. |
| cla-bb-kw-2023-c-jrc-w15x | jrc:W15X | C1, C2, C3 | C4.1 ist eine konkrete Rückhaltepflicht durch Anlagen/Maßnahmen einschließlich Stauanlage/Rohrverplombung. Qualifizierte Oberklassenzuordnung W15X ist vertretbar; keine Kindklasse ist für alle C-Flächen belegt. Insbesondere fehlen notwendiger Bewässerungszweck bzw. Schutz eines bestimmten Unterliegerobjekts. Quellinterne falsche Querverweise W171–W173 im Beschreibungstext der W15X-Kinder werden nicht als Hierarchie übernommen. |
| cla-bb-kw-2023-d-jrc-w11 | jrc:W11 | D | D3.3 benennt 10–50-m-Streifen entlang von Gewässerrändern, D4.2 verbietet jeglichen PSM-Einsatz. W11 ist die räumlich passende Spezialklasse; keine betriebsweite PSM-Sperre. |
| cla-bb-kw-2023-d-jrc-w12x | jrc:W12X | D | D4.2 enthält ein umfassendes Düngungsverbot am Gewässerstreifen. Die generische Klasse W12X ist direkt belegt; Unterklassen müssen nicht als redundante Assertions vervielfacht werden. Die separate D4.3-Beweidungsuntersagung verhindert zusätzlich eine Quellenverwechslung mit erlaubter Weidenährstoffzufuhr. |
| cla-bb-kw-2023-d-jrc-w133 | jrc:W133 | D | D6.1 setzt mindestens jährliche ausschließliche Mahd mit Beräumung voraus; D6.2 lässt einen jährlich wechselnden Winterrest bis 50 % zu. Die Assertion klassifiziert den positiven Mahdfakt und bewahrt die Option im Kontext. Keine Umkehrung in eine Pflicht, den Rest zu nutzen oder immer 50 % stehen zu lassen. |
| cla-bb-kw-2023-e-jrc-p21x | jrc:P21X | E | E6.3 betrifft sämtliche Antragsflächen während des gesamten Verpflichtungszeitraums; E ist extensive Ackerbewirtschaftung in Erosions-/nährstoffsensibler Kulisse und kein D-artig abgegrenzter Gewässerpuffer. Daher P21X vertretbar/exakt für die ganze Verpflichtungsfläche. Keine betriebsweite Reichweite und keine einzelne PSM-Untergruppe unterstellt. |
| cla-bb-kw-2023-e-jrc-s13 | jrc:S13 | E | E6.2 verbietet wendende und lockernde Maßnahmen mit Pflug/Grubber/Scheibenegge auf der Verpflichtungsfläche. S13 beschreibt alle Bearbeitungsrestriktionen; Zeitpunkt/Richtung sind Beispiele, keine erschöpfende Bedingung. Die methodische Beschränkung ist deshalb als qualified vertretbar. S12 wäre enger und nicht gesichert, da weder vollständige Nichtbearbeitung zwischen Ernte und Aussaat noch Direktsaat angeordnet wird. S11 wäre ebenfalls fachlich naheliegend, aber seine zusätzliche Aufnahme ist keine zwingende Fehlerkorrektur. |
| cla-bb-kw-2023-a-capri-prior-arab | capri:regio_row:ARAB | A | Historischer Ackerstatus ist eigenständige Zugangsvoraussetzung, nicht aktuelle Nutzung nach Umwandlung. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-a-capri-current-gras | capri:regio_row:GRAS | A | DGL-Hauptbodennutzung ab Jahr 1 rechtfertigt REGIO GRAS; kein Nachweis einer speziellen Grasproduktion oder Beweidungsaktivität. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-b7-capri-arab | capri:regio_row:ARAB | B7 | Explizites Ackerland trotz nasser Paludikultur; keine unbelegte Umdeutung zu DGL/Dauerkultur. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-c1-capri-gras | capri:regio_row:GRAS | C1 | C1 verlangt DGL; Retentionszweck ändert diese Flächenkategorie nicht. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-c2-capri-gras | capri:regio_row:GRAS | C2 | C2 verlangt ebenfalls DGL; Schutzgebietsstatus erzeugt keine andere REGIO-Klasse. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-c3-capri-arab | capri:regio_row:ARAB | C3 | Nur C3 nennt Acker; keine Übertragung auf C1/C2. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-d-capri-arab | capri:regio_row:ARAB | D | Grünlandbestand auf dem Streifen ändert laut Richtlinie die Hauptbodennutzung nicht; daher ARAB, kein GRAS. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |
| cla-bb-kw-2023-e-capri-arab | capri:regio_row:ARAB | E | Fördergegenstand ist Ackerland; ausgeschlossene Kulturen begründen keine zusätzlichen positiven Kulturzuordnungen. Die tatsächliche Table-1-Definition passt zur ausdrücklichen Flächenkategorie; keine Gleichsetzung allein aus Codezeichen. |

Für die fachlich nicht trivialen Oberklassenzuordnungen wurde die Definition über die bloße Bezeichnung hinaus gelesen. C 4.1 trägt W15X durch eine operative Rückhaltepflicht; die engeren Kinder sind nicht für alle C-Flächen belegt. Die S13-Definition umfasst Bearbeitungsrestriktionen allgemein; Zeitpunkt und Hangrichtung sind Beispiele. E 6.2 passt als methodische Restriktion, während S12 vollständige Nichtbearbeitung/Direktsaat voraussetzen würde, die hier nicht ausdrücklich angeordnet wird. Bei D/W133 ist der positive Mahdfakt maßgeblich; die Winterrestoption bleibt im Kontext und wird nicht zum zu mähenden Anteil umgedeutet. [T1, die jeweiligen Originaldefinitionen und Hierarchievergleiche im JSON; S1, II C 4.1, D 6.1–6.2, E 6.2]

Bei CAPRI wurde der Namensraum `regio_row` überprüft. `ARAB` kann in einer anderen Aktivitätsgruppierung eine andere Bedeutung besitzen, und `GRAS` tritt auch als Grünfutter, Aktivität oder Erzeugnis auf. Die acht Vorschläge beruhen auf den passenden Flächenzeilen von Table 1. Acht **JRC-CSP**-Kandidaten bleiben dagegen `mapping_open`: Der Originalnachweis für die benötigten v3-Codezeichen und deren Fassung wurde nicht verfügbar gelesen. CAPRI-Zeichen und lokale Labels ersetzen ihn nicht. [T2; JSON `open_source_questions`, BB2-OQ-08]

## 6. Anhang 1: Matrix mit erhaltenen Quellengrenzen

Die Matrix auf Seite 20 und ihre Anwendungshinweise auf Seite 21 wurden direkt und visuell geprüft. Die Kopfzellen ordnen leichten Verstoß 0–II, mittleren III–IV, schweren V und schwerwiegenden VI zu. Die Kürzungen betragen für 0/I/II/III/IV/V **1/10/15/50/75/100 %**; VI enthält Rückforderung, Bewilligungsentzug und Ausschluss im Folgejahr. Die scheinbar ungewöhnliche 1-%-Kürzung bei Stufe 0 wurde nicht eigenmächtig in 0 % geändert. Die sieben Folgenfakten sind tatsächlich an die festgestellte Stufe gebunden. [S1, Anhang 1, S. 20; JSON `requirements` mit Präfix `req-bb-kw-2023-annex-`]

| Kriterium | Originalzuordnung | Erhaltene Grenze |
| --- | --- | --- |
| Ausmaß, 0 bis VI | 0–1 %, max. 0,1 ha; >1–10 %; >10–30 %; >30–50 %; >50–75 %; >75–99 %; 100 % | Keine Ergänzung für >99 bis <100 % |
| Alternative Stufe-0-Bezüge | 0,01 GVE/ha bzw. ein Baum/ein Tier | Unterschiedliche Bezugsgrößen nicht addiert |
| Schwere | 0 keine Auswirkungen; I–II kaum; III–IV Ziel eventuell gefährdet; V gefährdet; VI nicht mehr erreichbar | Verbundene Zellen nicht künstlich aufgeteilt |
| Dauer, einjährig | 0–II: 0 bis 6 M; III–IV: 6 bis 12 M; V–VI: >=12 M | Überlappungen bei 6 und 12 Monaten nicht bereinigt |
| Dauer, mehrjährig | 0–II: 1 bis 2 J; III–IV: 2 bis 3 J; V–VI: >3 J | Grenze 2 Jahre überlappend; unter einem Jahr keine Ergänzung |
| Häufigkeit | 0–II: 0; III–IV: 1; V–VI: >=2 | Nur frühere Verstöße, aktueller Fall zählt nicht mit |

Es bleibt der höchste Einzelkriterienwert maßgeblich; das Originalbeispiel 2/1/3/0 ergibt Stufe 3. Bei mehreren Verstößen gilt der höchste Kürzungssatz, im Beispiel 15 % und 50 % also 50 %. Es wird nicht summiert. Die Bewertung ist förderprogrammbezogen und betrifft die tatsächlich betroffenen Bindungen. Der Wortlaut „sehr schweren Verstößen“ auf Seite 21 bleibt neben „schwerwiegender Verstoß“ im Tabellenkopf erhalten; aus der abweichenden Wortwahl wird kein eigener Entscheidungsalgorithmus erzeugt. [S1, Anhang 1, S. 21]

## 7. Offene Quellenfragen und vertretbare Modellierung

Die folgenden Punkte sind **keine bestätigten Datenfehler**. Ihre IDs verknüpfen die betroffenen Einzelprüfungen mit Originalwortlaut und physischen Seiten im JSON.

| ID | Betroffene Aussage | Begründete Behandlung |
| --- | --- | --- |
| BB2-OQ-01 | `general-recipients` und `d-e-beneficiaries-specific`; I 3 versus D/E 3.1 | „ausschließlich Landwirte“ gegenüber „aktive Betriebsinhaber … und andere Begünstigte“: beide Aussagen erhalten, Reichweiten mechanisch getrennt, kein eigener Rechtsvorrang. S. 2, 14, 16 |
| BB2-OQ-02 | `b-support-thresholds` und `b-variant-5` | Ganzjährige Stützschwellenbedingung verweist auch auf saisonales B5. Beide Zeitbezüge bleiben getrennt. S. 11 |
| BB2-OQ-03 | `general-equivalent-legal-restrictions` und `c-statutory-restrictions-natura` | Allgemeiner Ausschluss und C2-Sondertatbestand bleiben sichtbar; tatsächliches `conditional` und `scope.unresolved` nachgewiesen. Keine rechtliche Auflösung; isolierte native UI-Darstellung ungetestet. S. 3, 13 |
| BB2-OQ-04 | Ausmaß, Schwere, Dauer, Häufigkeit und sehr schwere Verstöße im Anhang | Originale verbundene Zellen, Lücken, Überlappungen und Begriffe erhalten; keine unbelegte Sanktionsautomatik. S. 20–21 |
| BB2-OQ-05 | Kombinationstabelle, Doppelförderung/ÖR-Abgrenzung und B-Grundlagen | Historische externe Bedingungen fehlen für eine konkrete Kombinations-/Gesamtprämienentscheidung. S. 3, 10–11, 17 |
| BB2-OQ-06 | `general-variable-area` | Original nennt einmal 2022/2115 und einmal 2021/2115. Inhaltliche Doppelbedingung einmal gespeichert, abweichender Quellwortlaut erhalten. S. 5–6 |
| BB2-OQ-07 | Kulissen, Bindungen/NC und Einzelfallunterlagen | Geometrien, historische Gruppencodes, Genehmigungen, Pläne, Vereinbarungen und Bescheide bleiben externe Abhängigkeiten. Keine Erfindung weiterer Inhalte |
| BB2-OQ-08 | Acht JRC-CSP-Kandidaten | Originalcodeliste/Fassungsbeleg fehlt; alle acht bleiben offen, keine neue Assertion |

Weitere vertretbare Entscheidungen sind im JSON ausdrücklich erläutert: ein gemeinsamer jährlicher Nutzungsfakt mit „Beweidung und/oder Mahd“, Oberklassen ohne redundante Vervielfachung aller Kinder, gemeinsame gespeicherte Auflagen mit ausdrücklicher Zuordnung sowie gruppierte Definitions-/Verfahrensfakten mit erhaltenen Bedingungen im Label und Wert. Solche Entscheidungen sind nicht allein wegen einer möglichen feineren Modellierung zu korrigieren. Maßgeblich ist, ob der fachliche Aussagekontext und die tatsächliche Reichweite erhalten bleiben.

## 8. Quelle-zu-Daten-Abdeckung sämtlicher 21 Seiten

Die Tabelle folgt der vor dem kanonischen Vergleich angelegten Quellenübersicht. Die JSON-Fassung ergänzt je Seite sämtliche zugehörigen Requirement-IDs und überprüften Anker-IDs. Damit lässt sich die Abdeckung von der Quellseite aus nachvollziehen; ein bloßer Gesamtzähler oder die Existenz eines Ankers ersetzt diesen Abgleich nicht.

| Physische Seite | Abschnitte | Quellenabdeckung |
| --- | --- | --- |
| 1 | Titel, I 1, I 1.1, I 1.2 Beginn | Titel und Fassungsdatum 24.01.2023; Brandenburg als Geltungsbereich; EU-, GAP-, GAK- und LHO-Verweise; Klima-, Ressourcen- und Chemikalienabhängigkeitsziele. |
| 2 | I 1.2, I 1.3, I 2, I 3 Beginn | Fortgesetzte Zielbeschreibung; fehlender Rechtsanspruch und Haushalts-/Ermessensvorbehalt; Revisionsklausel; freiwillige zusätzliche Umweltleistungen; fünf Abschnitte A–E; Empfängerdifferenzierung A/B/C gegenüber D/E. |
| 3 | I 3 Ende, I 4.1.1, I 4.1.2, I 4.1.3, I 4.2.1 Überschrift | Landwirts- und Flächendefinitionen; BB/Feldblockkataster und spezifische Kulissen; Parzellen unter 0,3 ha, Nutzungsrecht, gesetzliche Auflagen und Ausgleichs-/Ersatzmaßnahmen; Doppelförderungs- und Kombinationstabellenvorbehalt. |
| 4 | I 4.2.1, I 4.2.2, I 5.1–5.5 | Fünfjährige Mindestbindung, Beginn am 1. Januar und gesonderte Verlängerung; Abschluss der Schlagdokumentation zum 31. Dezember samt sämtlichen Mindestangaben; bedingte Dauerkultur-/Weideangaben und Weidetagebuchalternative; Förderform und 250-EUR-Bagatellgrenze. |
| 5 | I 6.1, I 6.2, I 6.3, I 6.4 Überschrift | Umwandlung, Anpassung und Flächenerweiterung; Genehmigung, Umweltziele, Gleich-/Höherwertigkeit, Neubeginn; 20 % ursprüngliche Fläche und zwei Jahre Restlaufzeit; Ersatzfall; variable Hektare mit zwei Bedingungen. Abweichender Normverweis 2022/2115 bleibt als Originaltext sichtbar. |
| 6 | I 6.4, I 6.5, I 6.6, I 6.7 | Übernahme und Neuantrag nach Restlaufzeit; empfohlener Zeitpunkt; Bodenordnung mit Anpassung bzw. Beendigung bei Unmöglichkeit; sonstige Änderungen; Änderungsantrag im Vorjahr, Übergabeanzeige; GAB/GLÖZ und Flächenerhaltung. |
| 7 | I 6.7 Fortsetzung, I 6.8, I 6.9 Beginn | Fünf unterschiedliche A–E-Listen zu GAB/GLÖZ; sieben beispielhafte Fallgruppen höherer Gewalt mit ihren Qualifikationen; Anzeige in Textform/Nachweise binnen 15 Arbeitstagen ab Fähigkeit; Zahlungs-/Sanktionsfolgen; Beginn der Prüfrechteliste. |
| 8 | I 6.9 Ende | Fortsetzung der Prüfrechte mit EU-Zahlstelle, Bescheinigender Stelle und beauftragten Dritten. Keine zusätzliche Maßnahme oder übersehene Anlage auf der sonst fast leeren Seite. |
| 9 | II A 1–5 | A: Förderzweck und Gegenstand, Empfängerwiederholung, Kulissen, echte Alternative 10–50-m-Gewässerstreifen oder Erosionsstandort; zwei vorherige Ackerjahre, Ansaat im ersten Frühjahr, N-Verbot, Beweidungsgrenze und Zahlung 1.600 EUR. |
| 10 | II A 6.1–6.5, II B 1–2 Beginn | A: jährliche Nutzung, Narbe/Gerätebeschränkung ab zweitem Jahr, leichte Pflege, PSM-Ausnahme, bedingte andere mineralische Nährstoffe mit Klasse C und höchstens 24 Monate altem Befund, Dauergrünland ab erstem Jahr. B: Zweck, Moorstandortgegenstand und Beginn der externen Zusatzfördergrundlagen. |
| 11 | II B 2.1–2.7, II B 3.1–3.7, II B 4.1–4.2 | B: vier externe Alternativgrundlagen für B1–B6; alle sieben Varianten und signierten Wasserhöhen; Winterzeitraum; Schaf-/Ziegenzuschlag; Paludikultur. Regelbarkeit, Markierungen, Stützschwellen, Pläne, Abstimmung, Einvernehmen, Zulassungen sowie Jahresnutzung und 0,3–1,4 RGV im Jahresmittel. |
| 12 | II B 5.1–5.7, II B 6.1–6.3, II C 1–2.1 | B: sieben eigenständige Jahressätze; Dauergrünlandnarbe, PSM- und mineralisches N-Verbot, Paludikulturverfahren/Natura-Ziele. C: Zweck und Gegenstand sowie erste Dauergrünlandvariante; Fortsetzung der Liste auf Seite 13. |
| 13 | II C 2.2–2.3, II C 3.1–3.6, II C 4.1–4.4, II C 5.1–5.3 | C: Schutzgebiets- und Ackervariante, Empfänger/Kulisse, besondere gesetzliche Beschränkungen, Zulassungen/Abstimmung/schriftliches Einvernehmen, Wasserrückhalt durch bauliche Anlagen oder Maßnahmen, Verzicht auf Verbesserung der Bodenbewirtschaftung durch Ent-/Bewässerung, C3-Gesamt-N und Kultur-/Bearbeitungsrestriktionen, C1-Weide-N/RGV; drei Jahressätze. |
| 14 | II C 6.1–6.5, II D 1–3.2 | C: Jahresernte bzw. Grünlandnutzung, Narbe und leichte Pflege, PSM-Verbot/Ausnahme nur C1/C3, weitere mineralische Nährstoffe unter Bedingungen. D: Zweck, Gegenstand, abweichender Begünstigtensatz und Gewässerrandkulisse. |
| 15 | II D 3.3–6.4, II E 1 | D: 10–50-m-Streifen auf Acker, Vegetations- und Narbenerhalt, Gerätebeschränkung, vollständiges Dünge-/PSM-/Beweidungsverbot, 366 EUR, Mahd/Beräumung und Verfütterungsverbot; freiwilliger jährlich wechselnder Winterrest bis 50 % der betreffenden Teilfläche; Acker-Hauptnutzung. E: Zweckbeginn. |
| 16 | II E 2–6.4 | E: Gegenstand und zwei Kulissenalternativen, Begünstigtensatz, mineralisches N-Verbot und organisches N bis 50 kg/ha/Jahr; ausdrücklich genannte Kulturgruppen und neun NC-Ausschlüsse; 241 EUR, Jahresernte, Bearbeitungs-/PSM-Verzicht und andere mineralische Nährstoffe unter Bedingungen. |
| 17 | III 1.1, III 1.2 Beginn | Förderantrag bis 31. Dezember vor Beginn; jährlicher Zahlungsantrag mit Sammelantrag im Mai und geltenden Fristen; 1 % je Kalendertag, strikt mehr als 25 Tage unzulässig; drei Zuständigkeitsfälle; Bindung/NC, Kombinationstabelle, Flächenüberwachung und externe Gesetze; Bewilligungskontrolle/Haushalt; Seitenwechsel im Satz zur Auszahlungsmitteilung. |
| 18 | III 1.2 Ende, III 1.3–1.6 Beginn | Fortsetzung Auszahlungsmitteilung; Zahlung nach Erfüllung mit geprüftem Nutzungsnachweis, mögliche Vorabzahlung des beanstandungsfreien Mindestbetrags; Nachweise/Fotos, ANBest-EU, behördliche Prüfung und Auskunft; LHO/EU-Vorrang, Verarbeitung/Veröffentlichung; Sanktionsprüfung. |
| 19 | III 1.6 Ende, III 2, Unterzeichnung | Verstoßbegriff, vollständige Ablehnung von Programm oder Fläche bei Voraussetzungsverstößen, mögliche Rückforderung; vier Matrixkriterien und höchstes Einzelkriterium; Feststellungsjahr; Wirkung 01.01.2023–31.12.2027 und Unterschrift 24.01.2023. |
| 20 | Anhang 1 Bewertungsmatrix | Visuell geprüfte Matrix: verbundene Klassen-/Kriterienzellen, sieben Bewertungsstufen und Kürzungsfolgen, Ausmaßintervalle/alternative Bezugsgrößen, Schwere, ein- und mehrjährige Dauer sowie Häufigkeit. Unabgedeckte und überlappende Grenzen bleiben offen. |
| 21 | Anhang 1 Hinweise | Matrixanwendung nach Förderprogramm/betroffenen Bindungen; nur vergangene Verstöße für Häufigkeit; höchstes Einzelkriterium, höchster Kürzungssatz mehrerer Verstöße und beide Rechenbeispiele; Folgen sehr schwerer Verstöße. |

Es wurden keine zusätzliche Anlage 2, kein Teil IV, keine eigene FP-Nummer und kein Kooperativenausschluss aus dieser Quelle abgeleitet. Die auf Seite 17 verlangte Kombinationstabelle ist keine in der PDF enthaltene Anlage. Wiederholte allgemeine Begünstigten-, Variabelflächen- und Maximumaussagen besitzen gemeinsame Datensätze mit zusätzlichen Belegen; sie wurden nicht als fehlende neue Auflagen gezählt. [S1, gesamte PDF; JSON `source_to_data_coverage`]

## 9. Validierung und Ausgangsfehler

### Tatsächliche Wörter, Positionen, Spannen und Referenzen

Die PDF wurde für den Ankerabgleich erneut direkt geöffnet. Aus ihr wurden 6.849 tatsächliche Wörter und Seitengeometrien gelesen. **291 Anker mit 6.301 annotierten Wort-/Boxvorkommen**, alle 207 Requirement-Segmentketten, alle 327 Fact- und 23 Rule-Evidenzspannen sowie 1.230 Quellreferenzfelder mit 1.767 Referenzvorkommen wurden geprüft. Ergebnis: keine Abweichung, keine unaufgelöste Referenz, keine doppelte geprüfte ID. Die Koordinatentoleranz betrug 0,002 pt. Das JSON enthält jede Anker-/Requirement-/Fact-/Rule-ID mit Einzelstatus und Nachweis. [JSON `source_anchor_integrity`]

Dieser Test belegt die Übereinstimmung von Wortlaut und Geometrie. Die semantische Prüfung wurde zusätzlich durchgeführt und ist gesondert dokumentiert; sie wird nicht aus der bloßen Existenz passender Koordinaten abgeleitet.

### Vorhandene Heuristik

`tools.review_requirements` wurde für alle 13 Maßnahmen mit PDF-Kontext ausgeführt. Die tatsächlich gescannte Menge entspricht exakt den 207 eindeutigen Ziel-Requirements. Das Ausgabelimit von 200 begrenzte Prüfpakete, nicht die geprüfte Quellmenge; es gab nur drei ausgegebene Verdachtsfälle. Alle drei Meldungen waren `P2 / dangling_ending` und wurden anhand der Originalseiten disponiert. [JSON `heuristic`]

| Requirement | Originalbefund | Ergebnis |
| --- | --- | --- |
| `req-bb-kw-2023-c-funding-object` | „durch“ leitet die separat erfassten C-Varianten ein; Seitenwechsel 12/13 | Varianten vollständig; keine Lücke |
| `req-bb-kw-2023-c-payment-2` | Listen-„und“ vor dem getrennten C-5.3-Prämiensatz, S. 13 | 179 und 261 EUR separat richtig zugeordnet; keine Summenpflicht |
| `req-bb-kw-2023-general-force-expropriation` | Listen-„und“ vor eigenständigem Naturereignis, S. 7 | Umfang/Unvorhersehbarkeit vollständig; nächster Fall separat vorhanden |

Ergebnis: drei abgeschlossene Dispositionen, null bestätigte Textgrenzenfehler, null offene Heuristiktreffer. Die anderen 204 Auflagen erhalten dadurch keine pauschale fachliche Freigabe; ihre Prüfung ist in den Einzelzeilen dokumentiert.

### 162 vorhandene Tests

Ausgeführt wurden die vorhandenen Suiten zu Quellenreferenzen, PDFs, Applicability, kompakten Fakten, Faktensuche, relationaler Projektion, Faktenverankerung sowie Assertions, Kontexten, Regeln, Quellenkontexten und Klassifikationsreview. **160 Tests bestanden, zwei scheiterten.** Es wurden keine neuen Tests angelegt, die nur die Extraktionsannahme spiegeln. Vollständiger Befehl und Originalausgabe stehen im JSON unter `validation.focused_tests`.

1. `test_schema_is_idempotent_and_validates_actual_index` scheitert an 92 expliziten `fact_id: null`-Werten in Thüringer KULAP-Klassifikationen. Das Schema erlaubt ein fehlendes Feld, bei vorhandener Eigenschaft aber einen nichtleeren String. Der benutzerdefinierte Validator unterscheidet hier nicht ausreichend zwischen fehlend und `null`. Die Testmeldungen sind dieselbe Fehlergruppe wie im Schemalauf, keine weiteren 92 Fehler.
2. `test_current_inventory_covers_every_source_and_measure` erwartet für alle Quellen `pdf_text` oder `pdf_text_and_layout`. Das unveränderte Inventar enthält 70 ausdrücklich `unreviewed` registrierte Quellen mit insgesamt 726 Seiten, null geprüften Seiten und ohne zugeordnete Maßnahmen. Ihre PDFs sind vorhanden. Darunter sind andere BB-Dokumente, jedoch nicht die geprüfte Klima/Wasser-Quelle. Der aktuelle Modellvalidator erlaubt den Status. Die Zielquelle steht im Inventar bei 21/21 Seiten und `pdf_text_and_layout`; diese vorhandenen Kennzeichen wurden nicht als Ersatz für die hier tatsächlich erfolgte Zweitprüfung verwendet.

### Schema und Gesamtkatalog

Der vollständige Schemaabgleich des tatsächlich geladenen Katalogs ergab **97 bereits bestehende Fehler**. Alle Fehlerpfade wurden auf konkrete IDs und Eigentümer aufgelöst:

- Fünf Fehler betreffen doppelte Quellenanker in `req-hh-aukm-bf2-saatqualitaet-2026`: das Requirement-Array, drei Faktenbelege und ein Quellsegment.
- 92 Fehler betreffen die genannten expliziten `null`-Felder in 92 Klassifikationsaussagen zu 17 Thüringer KULAP-Maßnahmen.
- Die Schnittmenge mit den geprüften BB-Maßnahmen, Requirements, Fakten, Assertions, Ankern und Dokumenten ist leer.

`python -B -m tools.build_catalog --check --verify-pdfs` wurde ausgeführt und endete mit Exitcode 1 sowie **21 Meldungen**. Zwei nicht exportierte Manifestdateien unter `web/assets/animals/gobkit/` und `web/assets/animals/quaternius/` fehlen; dadurch werden 19 vorhandene Legacy-Asseteinträge anschließend als unbekannt gemeldet. Die Manifestpfade stehen weder in `request.json` noch in `SELECTION.jsonl`. Ein enger erneuter Aufruf des zuständigen Legacy-Validators reproduzierte genau diese Meldungen. Daraus wird keine Beschädigung der ursprünglichen Tiermodelle und kein fachlicher BB-Fehler abgeleitet. [JSON `validation.baseline_diagnostics`]

Die reale SQLite-Projektion bestand Fremdschlüssel- und Integritätsprüfung. Alle ursprünglich gelieferten Dateien stimmen nach der Arbeit mit ihren im unveränderten SCE-Manifest enthaltenen SHA-256-Werten und Größen überein. Da die Lieferung nur Berichte ergänzt, wurde kein zweiter identischer kompletter Testlauf als neue Evidenz ausgegeben. Temporäre Caches, Projektionen, Browserkataloge, Renderbilder und Laufskripte gehören nicht zum Patch.

## 10. Lieferumfang und verbleibende Grenzen

Der beigefügte SCE-Builder erzeugt den Antwortpatch im angeforderten ZIP-Format mit Deflate, Stufe 6, anhand des unveränderten `request.json`. Der Patch enthält die zwei neuen Prüfberichte sowie SCE-Metadaten und `summary.md`. Es gibt keine Datenkorrekturen, Löschanweisungen, Downloads, Commit-Ausführung, Tags, Pushes oder Veröffentlichungen.

Die JSON-Datei ist der vollständige maschinenlesbare Prüfnachweis. Sie enthält alle 207 Einzelzeilen mit Fact-/Rule-IDs und Quellenwortlaut, die Abdeckung aller 21 Seiten, die Maßnahmenmatrix, alle Zahlungen/Kanten/Klassifikationen, die vollständigen Anker-/Spannenprüfungen, die tatsächlich erzeugten relevanten Projektionsdaten, die drei Heuristikentscheidungen, die technischen Originalausgaben und die aufgelösten Ausgangsfehler. Die nachgewiesenen offenen Fragen sind von bestätigten Fehlern getrennt; die Liste bestätigter Fehler ist leer.

Nicht durchgeführt wurden native Browser-, WPF-, Windows-PowerShell-, Clipboard- oder WebView2-Tests. Die fehlende JRC-CSP-Originalcodeliste, historische externe Kombinationen, konkrete Kulissen und Einzelfallunterlagen werden nicht als geprüft ausgegeben. Eine menschliche oder behördliche Freigabe und eine heutige Förderverfügbarkeit sind mit dieser Zweitprüfung nicht verbunden.
