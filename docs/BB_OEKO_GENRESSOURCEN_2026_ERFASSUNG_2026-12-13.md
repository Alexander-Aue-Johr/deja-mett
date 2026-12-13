# Brandenburg: Ökolandbau und genetische Ressourcen 2026

## Ergebnis und Reichweite

Ersterfassung von **FP3180, FP3160 und FP3170** aus der Richtlinie vom **31.03.2026**, einschließlich der tatsächlich einschlägigen gemeinsamen Bestimmungen, Anhänge 1–3 und Antragsunterlagen 2026. Die belegbare PDF-Erfassung ist abgeschlossen; die archivierte Kombinationstabelle und fallbezogene externe Voraussetzungen bleiben ausdrücklich offen.

Der Patch enthält **11 neue Maßnahmendatensätze**, **169 neue Requirements**, **479 neue Fakten**, **81 neue Regeln**, **268 neue PDF-Anker**, **59 neue Relationen** und **19 vorgeschlagene Klassifikationsassertions**. Vier bestehende gemeinsame Requirements sind gezielt ergänzt oder berichtigt. Sämtliche Zahlen stammen aus eindeutigen IDs des tatsächlichen Endstands; keine Sollmenge wurde vorgegeben.

**SCE-Request:** `03c870c0215a44efb78fb017ace7a75d`. **Prüfdatum:** 13.12.2026. Die gemeinsame Geltung für Brandenburg und Berlin wird an denselben Maßnahmen über `region_ids` geführt. Alle neuen Maßnahmen bleiben `partial`; alle neuen Assertions bleiben `proposed` und `human:not_reviewed`.

Die historische KULAP-Fassung 2020 und sämtliche bestehenden Maßnahmendateien bleiben bytegleich. Die fünf bestehenden aktuellen Programme A–E werden nicht erneut pauschal fachlich abgenommen. Andere im Antragsheft genannte Programme werden ausschließlich als belegter Kombinations- oder Verfahrenskontext behandelt.

## 1. Quellen und Abgrenzung

| Quelle | Fassung | Physische Seiten | Tatsächlicher Umfang |
|---|---|---:|---|
| `doc-supp-bb-aukm-biodiversitaet-2026` | 31.03.2026; in Kraft ab 01.01.2026, gültig bis 31.12.2029 | 33 | Ganze Quelle gelesen; neue fachliche Erfassung F/G/H, gemeinsame I-/III-Regeln und Anhänge 1–3. |
| `doc-supp-bb-agrarfoerderantrag-2026` | Impressum 24.02.2026 | 120 | Vollständigen Anfang und Identität geprüft; Zielabschnitte S88–91 und die unten ausgewiesenen allgemeinen Regeln/Querverweise. S92 grenzt FP3190 ab. |

- `doc-supp-bb-aukm-biodiversitaet-2026`: 480,175 Bytes; SHA-256 `0efda2f85b4604bce3880850d1aad446fba6ddf3846a325cfc4f331bd66afdb7`. [Registrierte amtliche Downloadadresse](https://mleuv.brandenburg.de/sixcms/media.php/9/RL-AUKM-Biodiversitaet-Bodenschutz.pdf).
- `doc-supp-bb-agrarfoerderantrag-2026`: 1,564,649 Bytes; SHA-256 `4a49bd67a146b912e800d53a5e374b0226da625c83fa61d8e1a6067d28a97c52`. [Registrierte amtliche Downloadadresse](https://mleuv.brandenburg.de/sixcms/media.php/9/Agrarfoerderantrag2026-Hinweisbroschuere-Antragsjahr2026.pdf).

Die tatsächlich bereitgestellte Antragsdatei ist die im Register dokumentierte komprimierte Arbeitsfassung; ihre Textpositionen und Seitengeometrie wurden unmittelbar geprüft. Die Quellen wurden weder ersetzt noch umnummeriert. Eine erneute Prüfung aller Bilddetails des gesonderten Viewer-Originals wird nicht behauptet.

| Teil | Physische Seiten | Erschlossener Inhalt |
|---|---|---|
| RL: I | 1–8 | Rechtsgrundlagen, Begünstigte, Fördergebiet, Dauer, Nachweise, Änderungen, Baselines, höhere Gewalt, Kontrollen |
| RL: II F | 19–22 | FP3180: fünf Nutzungsarten, Betriebsbindung, Kontrolle/Zertifikat, Ertragsanlagen, Pflege, Phasen, Transaktionskosten, ÖR-Abgrenzung |
| RL: II G | 22–24 | FP3160: Druschkulturen, unselbständiger Kleinpartienzuschlag, Genreserve-Dauerkulturen, Anerkennung, Obergrenzen, Beratung, unvermeidbarer Rückgang |
| RL: II H | 24–25 | FP3170: 13 Rassen, vier Gruppen, jährliche Bestätigungen, Zahlungen, Bereitstellung, Rückgang und Genbankbereitschaft |
| RL: III | 25–28 | Verfahren, Auszahlung, Verwendungsnachweis, Sanktionen, Inkrafttreten und Geltungsende |
| RL: Anhang 1 | 29–31 | Bewertungsmatrix und Anwendungshinweise; begrenzte Formalisierung ohne vollständige Sanktionsfunktion |
| RL: Anhang 2 | 32 | Anerkennung kleiner Partien, Isolationsabstände und Prüfdichten; Ansprechpartner nur Kontext |
| RL: Anhang 3 | 33 | Zwölf Umrechnungszeilen; RGV/GVE, Grenzen und alternative Mastwege |
| Antrag: FP3160/3170/3180 | 88–91 | Antragsbindungen, Nachweise, Übergang FP880, Einheitenkonflikte und ÖR-Tabelle |
| Antrag: Allgemeine Antragsregeln | 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39 | Nur für F/G/H einschlägige Verfahrensregeln und bedingte Flächenkontexte. Hanf-/Direktzahlungsdetails und reine Beispielrechnungen sind kein eigenes Förderprogramm dieses Patches. |
| Antrag: Einschlägige Querverweise | 40, 41, 44, 50, 57, 70, 71, 76, 77, 78, 79, 80, 81, 82, 84, 85, 86, 93, 94, 96, 97, 98, 99, 100, 101, 106, 107 | Öko-spezifische Baselinehinweise, PDF-belegte Kombinationen, Kooperativen, Übertragungen, Dokumentation und Antragseinreichung; keine Vollerfassung fremder Programme. |
| Antrag: Identität, Navigation und Abgrenzung | 1, 2, 3, 4, 5, 6, 92 | Vollständiger Anfang, Impressum und Inhaltsverzeichnis; S92 beginnt FP3190 und gehört nicht zur Ersterfassung. |

## 2. Maßnahmenstruktur und Zahlungen

Fünf Öko-Nutzungsarten, zwei pflanzengenetische Fördergegenstände und vier Tiergruppen bilden die fachlichen Maßnahmeneinheiten. Einführungs-/Beibehaltungsphasen und unselbständige Zuschläge sind innerhalb dieser Einheiten modelliert. Die Einführungsprämie enthält bereits die Grundprämie; eine EP-Bindung ist nur die Aufstockung. [RL F5 S21; Antrag S90–91]

| Maßnahme | Normierte Zahlung | Beleg |
|---|---|---|
| `bb-2023-aukm-fp3180-acker-2026` | 335 EUR/ha/Jahr Einführung (Verpflichtungsjahre 1–2); 220 EUR/ha/Jahr Beibehaltung danach | RL S. 21 |
| `bb-2023-aukm-fp3180-dgl-2026` | 210 EUR/ha/Jahr Einführung (Verpflichtungsjahre 1–2); 210 EUR/ha/Jahr Beibehaltung danach | RL S. 21 |
| `bb-2023-aukm-fp3180-gemuese-2026` | 630 EUR/ha/Jahr Einführung (Verpflichtungsjahre 1–2); 490 EUR/ha/Jahr Beibehaltung danach | RL S. 21 |
| `bb-2023-aukm-fp3180-stein-kernobst-2026` | 1553 EUR/ha/Jahr Einführung (Verpflichtungsjahre 1–2); 994 EUR/ha/Jahr Beibehaltung danach | RL S. 21 |
| `bb-2023-aukm-fp3180-beeren-strauchobst-2026` | 1350 EUR/ha/Jahr Einführung (Verpflichtungsjahre 1–2); 830 EUR/ha/Jahr Beibehaltung danach | RL S. 21 |
| `bb-2023-aukm-fp3160-druschkulturen-2026` | 158 EUR/ha/Jahr; bedingter Zusatz 85 EUR/Sorte/Jahr | RL S. 23 |
| `bb-2023-aukm-fp3160-dauerkulturen-2026` | 540 EUR/ha/Jahr | RL S. 23 |
| `bb-2023-aukm-fp3170-rinder-2026` | 480 EUR/GVE/Jahr; zusätzlich 240 EUR/GVE/Jahr nur bei tatsächlichem Bereitstellungstatbestand | RL S. 25 |
| `bb-2023-aukm-fp3170-schafe-ziegen-2026` | 384 EUR/GVE/Jahr; zusätzlich 240 EUR/GVE/Jahr nur bei tatsächlichem Bereitstellungstatbestand | RL S. 25 |
| `bb-2023-aukm-fp3170-schweine-2026` | 480 EUR/GVE/Jahr; zusätzlich 240 EUR/GVE/Jahr nur bei tatsächlichem Bereitstellungstatbestand | RL S. 25 |
| `bb-2023-aukm-fp3170-pferde-2026` | 384 EUR/GVE/Jahr; zusätzlich 240 EUR/GVE/Jahr nur bei tatsächlichem Bereitstellungstatbestand | RL S. 25 |

### FP3180: Ökolandbau

Die gesamtbetriebliche ökologische Bewirtschaftung, Teilnahme aller Produktionseinheiten am Kontrollverfahren und Ausnahmen für Algen-/Aquakulturerzeugnisse sowie Imkerei sind getrennt erfasst. Ein lückenloses Zertifikat ist von dem zulässigen anderweitigen Nachweis in der Umstellung unterschieden. Kontrollteilnahme wird nicht als bereits vorhandene Zertifizierung ausgegeben. [RL F2/F3 S19–20; Antrag S91]

Bei Obst-Dauerkulturen bleiben geschlossene tragende Bestände zu Verpflichtungsbeginn, Ausschluss aufgelassener oder während des Verpflichtungszeitraums ertragsloser Anlagen, jährliche Beerntung, Schnitt mindestens in jedem zweiten Jahr und fachliche Schnittqualifikation erhalten. Gehölzbeseitigung ist nur für abgestorbene oder erkrankte Gehölze erlaubt; Ersatz erfolgt im Beseitigungsjahr, spätestens im folgenden Kalenderjahr. Beweidung ist ausschließlich eine erlaubte Nutzungsalternative für DGL. [RL F3.4/F4/F6 S20–22]

**Transaktionskosten:** `req-bb-aukm-2026-f-transaktionskosten` speichert einmal 40 EUR/ha/Jahr und genau einen gemeinsamen Deckel von 600 EUR je Unternehmen und Jahr. Die fünf Maßnahmen teilen diese Requirement; es gibt keine fünf duplizierten 600-EUR-Deckel und keine zusätzlichen identischen Payment-Zeilen. Die genannten Arbeitszeitbereiche beschreiben den Zuschlagszweck. [RL F5.3 S21]

ÖR1a/b schließen die Ökozahlung auf den betroffenen Flächen aus. Der Fortbestand der Bindungen ist nur für die ausdrücklich benannten 3181/3181EP-Ackerbindungen festgehalten. ÖR4 führt ausschließlich auf dem zugehörigen DGL zu 50 EUR/ha Abzug. ÖR6 richtet sich nach dem jeweils einschlägigen tatsächlich zahlbaren ÖR6-Betrag; die im Antrag genannten geplanten 150/50 EUR sind Kontextwerte und keine pauschale FP3180-Prämie. Der Übergang FP880→FP3180, Ende der alten Verpflichtungen am 31.12.2024, höchstens zweijährige EP-Bindung und mindestens fünfjährige Dauerkulturnutzung beim bezeichneten Bindungswechsel bleiben getrennte Aussagen. [RL F5.4–5.6 S21–22; Antrag S70–71,90–91]

### FP3160: pflanzengenetische Ressourcen

Die BLE-Rote-Liste, Besichtigung durch LELF L3, Herkunftsbeleg und Anerkennung sind externe oder individuelle Voraussetzungen. Die Normierung des Kleinpartienzuschlags stützt sich ausdrücklich auf G5.2: 85 EUR je Sorte und Jahr, nur bei Anbau unter einem Hektar je Sorte, mit gemeinsamem Deckel 400 EUR je Betrieb/Jahr. Die Obergrenzen betragen 10 ha je Sorte/Betrieb und bei Getreide 20 ha je Sorte/Betrieb. [RL G2–G5 S22–23]

Anhang 2 ist vollständig erschlossen: Roggen 250 m; Gerste, Weizen, Spelzweizen und Emmer jeweils die bezeichneten 20-m-Bezüge; andere Selbstbefruchter mit durchgehendem 40-cm-Trennstreifen; Fremdbefruchter mit externem Saatgutverordnungsbezug. Die Prüfdichten je 150 m² bleiben nach Kultur und Befallsart unterschieden: andere Getreidearten höchstens 10, Flughafer höchstens 2 beziehungsweise 0 in Haferflächen, Mutterkorn 20, Brandkrankheiten 5, Knötericharten 50 sowie schwer trennbare Arten zusammen 90. Der Anerkennungsfall bei Antragsflächen über 1 ha wird nicht eigenmächtig mit der Zuschlagsgrenze unter 1 ha harmonisiert. [RL Anhang 2 S32]

Pflanzplan und Beschilderung der Dauerkulturen, Beratung/Koordination, das Pflichtformular und die getrennten Zahlungsantragsbelege sind erfasst. Der Feldbestand muss bewertbar und erntewürdig sein; erforderliche Stützfrüchte, Aussaattermin und Vorfrucht behalten ihren Gegenstandsbezug. Beantragte Sorten stehen im Hauptfruchtzeitraum 1. Juni–15. Juli. Die Beratungsbestätigung wird im ersten Verpflichtungsjahr einmal für den gesamten dreijährigen Zeitraum eingereicht. Der Bonus-Rückforderungsverzicht bei kleinen Partien bezieht sich auf das bezeichnete Abstandskriterium. [RL G4/G6 S23–24; Antrag S89]

### FP3170: tiergenetische Ressourcen

Alle 13 ausdrücklich festgelegten Rassen sind den vier Tiergruppen zugeordnet. Zuchtbucheintrag, dessen jährliche Bestätigung, jährlicher Nachweis der Teilnahme am Erhaltungszuchtprogramm und Fachgremienvorgaben sind unterscheidbar. Der Zusatz von 240 EUR/GVE/Jahr setzt die tatsächliche Bereitstellung nach H5e voraus; die allgemeine Bereitschaft auf Anfrage nach H6.3 reicht dafür nicht aus. [RL H2–H6 S24–25; Antrag S89–90]

Anhang 3 ist in zwölf Originalzeilen erschlossen. Sieben gemeinsame RGV/GVE-Zeilen erhalten getrennte RGV- und GVE-Definitionen. Alters-/Gewichtsgrenzen und die alternative Gesamt- oder zweistufige Mastbetrachtung bleiben erhalten. Für exakt sechs Monate alte Equiden wird kein Faktor erfunden; weitere unaufgeführte Alterskategorien werden ebenfalls nicht durch Werte anderer Fassungen ergänzt. [RL Anhang 3 S33]

Der Durchschnitt während des Verpflichtungszeitraums nach H6.2 ist vom voraussichtlichen Kalenderjahresdurchschnitt 2026 des allgemeinen Tierbestandsnachweises getrennt. Rückforderungsverzicht für bereits erbrachte Leistungen, dauerhafte natürliche Abgänge, Ersatzmeldung und die Ersatzfrist eines halben Jahres nach dem Tod des beantragten Tieres sind eigenständige Regeln; ihr Rechtsverhältnis wird ohne individuelle Bescheide nicht abschließend harmonisiert. [RL H6.2 S25; Antrag S90,100]

## 3. Gemeinsame Anforderungen und gezielte Wiederverwendung

30 vorhandene gemeinsame Requirements derselben Quelle und Fassung werden über ihre tatsächliche Reichweite wiederverwendet. Flächenbezogene Zulässigkeit, Schlaggröße, Schlagdokumentation, Flächenerweiterung und Verfügungsberechtigung werden F/G zugeordnet. H erhält das gesonderte Einzeltierregister. Betriebliche oder verfahrensbezogene Vorgaben behalten ihre internen Bedingungen; ein G/H-Begünstigter muss nicht allein wegen eines gemeinsamen Nachweiskontexts zum aktiven Landwirt umgedeutet werden.

| Bestehende Requirement | Notwendige, begrenzte Änderung |
|---|---|
| `req-bb-all-disposal-right-2026` | Bestehender Text S15 und zwei bisherige Fakten bleiben erhalten; S16 ergänzt Nachweiskontexte und Flurneuordnungsausnahme. Kein zweiter Datensatz für dieselbe Verfügungsberechtigung. |
| `req-bb-all-utilisation-proof-2026` | Der in III1.4 schon enthaltene Tierbezug ist im bisherigen Faktenlabel und Scope ergänzt, damit H keine sachfremde Schlagaufzeichnung verlangt. |
| `req-bb-all-sanctions-matrix-2026` | 36 neue belegte Fakten bei unverändertem Originaltext und Ankern. |
| `req-bb-all-rgv-table-2026` | Vorhandene Tabelle strukturiert; ursprüngliche FP3110-Zuordnung bleibt erhalten. |

Die Sanktionsmatrix erhält die Stufen 0–VI, verbundenen Tabellenzellen und Hinweise. Der höchste Einzelmaßstab und bei mehreren Verstößen der höchste Kürzungssatz gelten; die Kriterien oder Einzelsanktionen werden nicht summiert. Zusätzlich belegte Konditionalitätsmechanismen (halber höchster relevanter Satz beziehungsweise gleicher Satz bei Vorsatz) bleiben getrennt. Intervallgrenzen und behördliche Einstufung werden nicht zu einer vollständigen deterministischen Sanktionsfunktion verdichtet. [RL S27–31]

Die neuen allgemeinen Antragshinweise behandeln insbesondere elektronische Einreichung, Stammdaten, aktive Betriebsinhabereigenschaft, tatsächliche Änderungsmeldung, freiwillige Antragsänderung, Kontrollsperren, Nachweise und Dokumentation. Allgemeine Änderungserlaubnisse gelten auch für H; Parzellennachmeldungen bleiben F/G vorbehalten. Die Verfügbarkeit am 15. Mai und der Abschluss am 31. Dezember sind jeweils nur einmal operativ erfasst. Zusätzliche Flächendefinitionen und bedingte Agroforst-/Agri-PV-/ELP- oder Giftpflanzenkontexte begründen keine allgemeine Förderzusage.

## 4. Quellenkonflikte und offene Regelbezüge

Die JSON-Fassung enthält für jeden Eintrag beide Originalbelege mit IDs, physischen Seiten und Zitaten. Gedruckte Abweichungen werden nicht als amtlich korrigierte Druckfehler behandelt.

| Konflikt / offener Bezug | Behandlung |
|---|---|
| FP3160: 85 EUR je Sorte gegen 85 EUR/Hektar | Normierte Zahlung nur nach RL G5.2 S23; abweichender Antrag S88 erhalten, keine Addition. |
| FP3160: Zuschlag unter 1 ha, Anerkennungsfall über 1 ha | RL S23 und Anhang 2 S32 getrennt; keine erfundene zusätzliche Ausschlussbedingung. |
| FP3170: Schweine 480 EUR/GVE gegen EUR/Hektar | Zahlung nur nach RL H5c S25; Antragsangabe S89 separat erhalten. |
| FP3170: Zuschlag 240 EUR/GVE gegen EUR/Hektar | Zahlung nur nach RL H5e S25; widersprüchlicher Antragswortlaut S89 erhalten. |
| FP3170: Tiere zur Gewinnung versus Embryonen/Sperma | Unterschiedliche Leistungsbeschreibung RL S25/Antrag S89 nicht rechtlich gleichgesetzt. |
| FP3170: Rückgang/Durchschnitt/Rückforderung versus Ersatzfrist | RL S25 und Antrag S90 unabhängig gespeichert; individuelle Entscheidung fehlt. |
| FP3180/ÖR6: „im gesamten Betrieb“ gegen einzelne/alle Flächen | Antrag S91/S70; kein betriebsweiter ÖR6-Zwang und kein Abzug auf unbeteiligten Flächen. |
| FP3180: Beispiel 3114/FP3210 gegen 3214 | Antrag S99/S94; keine normierte neue Kombinationsregel aus dem ungeklärten Beispiel. |
| FP3180: zusätzliche Wildobstnennung im Antrag | RL S20 nennt Beeren-/Strauchobst; Antrag S90 separat, keine allgemeine Wildgehölzerweiterung. |
| Höhere Gewalt: 15 Arbeitstage gegen 15 Werktage | RL S8/Antrag S39; Begriffe und Einheiten nicht gleichgesetzt. |
| Verspätung: 25 Kalendertage / 31. Mai / Arbeitstage | Bestehender Konflikt RL S25/Antrag S12,15 wiederverwendet; keine eigene Harmonisierung. |

### Fehlende Kombinationstabelle

Die im Bestand referenzierte Datei `sources/xlsx/doc-supp-bb-kombinationen-2026.xlsx` fehlt im Export: **96.510 Bytes**, SHA-256 `408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda`. Sie wurde gezielt nachgefordert. Die amtliche Downloadadresse lieferte inzwischen eine abweichende **November-2026-Fassung** mit 94.946 Bytes und SHA-256 `e153ab34b97704af40c23aca05a46a6217bf01fcd099627e6b9e9f6ff39c40c1`.

[Geprüfte amtliche Downloadadresse](https://mleuv.brandenburg.de/sixcms/media.php/9/Kombinationstabelle-AUKM-Natura-%C3%96R.xlsx). Die spätere Datei wird nicht als Ersatz verwendet und nicht mitgeliefert. Ausschließlich aus der fehlenden Fassung belegbare Kombinationszellen bleiben offen. Vorhandene XLSX-Relationen sind unverändert, werden aber nicht als unabhängig verifizierte F/G/H-Aussagen übernommen.

Weitere offene Abhängigkeiten sind insbesondere die anwendbare BLE-Rote-Liste, konkrete Erhaltungszuchtprogramme, Bescheinigungen, Zertifikate, Saatgut-/Herkunftsbelege, Feldblock- und Kulissenstatus, Ausnahmegenehmigungen, anwendbare externe Rechtsfassungen sowie individuelle Bewilligungs-/Änderungsbescheide. Unbezifferte Kürzungen (zum Beispiel GLÖZ4) werden nicht als Nullbetrag interpretiert.

## 5. Klassifikationen und Relationen

Die JRC- und CAPRI-Vorschläge wurden anhand der bereitgestellten Primärdefinitionen einschließlich benachbarter Klassen geprüft. Maßgeblich sind JRC133862 (`doc-supp-csp-methodology`, insbesondere physische S45,53,61–62) und der registrierte offizielle CAPRI-Annex-Snapshot. Semantische Ähnlichkeit allein ist kein Zuordnungsbeleg.

| Assertion | Klasse | Reichweite |
|---|---|---|
| `cla-bb-2026-f3180-jrc-organic` | `jrc:O1X` | obligation; measure; RL S. 19 |
| `cla-bb-2026-f3180-jrc-einfuehrung` | `jrc:012` | eligibility; variant; RL S. 21 |
| `cla-bb-2026-f3180-jrc-beibehaltung` | `jrc:O11` | eligibility; variant; RL S. 21 |
| `cla-bb-2026-f3180-jrc-dgl-beweidung` | `jrc:G1X` | Erlaubte alternative DGL-Nutzung; keine tatsächliche Beweidung, keine Mindestweidedauer und kein Tierbesatz behauptet.; RL S. 20 |
| `cla-bb-2026-f3180-capri-acker` | `capri:regio_row:ARAB` | eligibility; land_use; RL S. 20 |
| `cla-bb-2026-f3180-capri-dgl` | `capri:regio_row:GRAS` | eligibility; land_use; RL S. 20 |
| `cla-bb-2026-f3180-capri-gemuese-ackerbindung` | `capri:regio_row:ARAB` | Flächenkategorie aus ausdrücklich genannter Ackerbindung 3183, keine vollständige feinere CAPRI-Kulturzuordnung.; Antrag S. 90 |
| `cla-bb-2026-f3180-capri-stein-kernobst` | `capri:landuse_aggregate:FRUN` | Breiteres Flächenaggregat umfasst die ausdrücklich geförderte Obst-/Baumschulnutzung; andere FRUN-Nutzungen werden dadurch nicht förderfähig.; RL S. 20 |
| `cla-bb-2026-f3180-capri-beeren-strauchobst` | `capri:landuse_aggregate:FRUN` | Breiteres Flächenaggregat umfasst die ausdrücklich geförderte Obst-/Baumschulnutzung; andere FRUN-Nutzungen werden dadurch nicht förderfähig.; RL S. 20 |
| `cla-bb-aukm-2026-g-jrc-drusch-z21` | `jrc:Z21` | obligation; measure; RL S. 22 |
| `cla-bb-aukm-2026-g-jrc-permanent-z21` | `jrc:Z21` | JRC 133862, physische Seite 53: Z 21 schließt die Erhaltung lokaler und seltener Nutzpflanzen ein. Die Pflege als Genreserve nach G 2.3 ist durch G 2/G 3.3 und Antrag Seite 88 auf gefährdete Dauerkulturen bezogen. Für L 41 fehlt ein Beleg, dass die Anlagen traditionelle Obstanlagen im Sinne dieser engeren Klasse sind.; RL S. 22 |
| `cla-bb-aukm-2026-g-capri-arable` | `capri:landuse_aggregate:ARAB` | condition; measure; RL S. 22 |
| `cla-bb-aukm-2026-g-capri-permanent` | `capri:landuse_aggregate:PERM` | condition; measure; RL S. 23 |
| `cla-bb-aukm-2026-h-conserve-breeds` | `jrc:Z22` | Zucht und Haltung gefährdeter einheimischer Rassen im Erhaltungszuchtprogramm; keine zusätzlichen Leistungsauslese-, Weide- oder Tierwohlpflichten.; RL S. 24 |
| `cla-bb-aukm-2026-h-catt` | `capri:regio_row:CATT` | Nur ausdrücklich genannte Rassen; die breite Klasse erweitert die Rassenliste nicht. Keine Alters-, Geschlechts-, Milch-, Muttertier- oder Mastklasse aus Zucht/Haltung abgeleitet.; RL S. 24, 25 |
| `cla-bb-aukm-2026-h-shep` | `capri:regio_row:SHEP` | Nur ausdrücklich genannte Rassen; die breite Klasse erweitert die Rassenliste nicht. Keine Alters-, Geschlechts-, Milch-, Muttertier- oder Mastklasse aus Zucht/Haltung abgeleitet. Schafe und/oder Ziegen sind Alternativen dieser Fördergruppe, keine gemeinsame Mindesthaltung beider Arten.; RL S. 24, 25 |
| `cla-bb-aukm-2026-h-goat` | `capri:regio_row:GOAT` | Nur ausdrücklich genannte Rassen; die breite Klasse erweitert die Rassenliste nicht. Keine Alters-, Geschlechts-, Milch-, Muttertier- oder Mastklasse aus Zucht/Haltung abgeleitet. Schafe und/oder Ziegen sind Alternativen dieser Fördergruppe, keine gemeinsame Mindesthaltung beider Arten.; RL S. 24, 25 |
| `cla-bb-aukm-2026-h-pigs` | `capri:regio_row:PIGS` | Nur ausdrücklich genannte Rassen; die breite Klasse erweitert die Rassenliste nicht. Keine Alters-, Geschlechts-, Milch-, Muttertier- oder Mastklasse aus Zucht/Haltung abgeleitet.; RL S. 24, 25 |
| `cla-bb-aukm-2026-h-euqi` | `capri:regio_row:EUQI` | Nur ausdrücklich genannte Rassen; die breite Klasse erweitert die Rassenliste nicht. Keine Alters-, Geschlechts-, Milch-, Muttertier- oder Mastklasse aus Zucht/Haltung abgeleitet. Rheinisch Deutsches Kaltblut ist eine Pferderasse innerhalb der breiteren Equidengruppe; Esel und andere Equiden werden damit nicht förderfähig.; RL S. 24, 25 |

Keine unbelegten Alters-, Geschlechts- oder Produktionsklassen wurden aus Zuchtbegriffen abgeleitet. Ökologische Landwirtschaft erzeugt keine redundanten pauschalen PSM-/Mineraldüngerzuordnungen. Erlaubte DGL-Beweidung bleibt eine bedingte Erlaubnis; produktive Obstbestände werden nicht als nichtproduktive Landschaftselemente klassifiziert.

Die **59 Relationen** bestehen aus **54 Kombinations-/Verfahrensbezügen und fünf historischen Übergangsbezügen**. Alle neuen Relationen sind unmittelbar durch die beiden PDFs belegt. ÖR4 bleibt auf DGL, ÖR6 auf die betreffenden Acker-/Dauerkulturflächen, der FP3230-Ausschluss auf den Betrieb und FP890 auf Haupt-/Nebennutzungsflächen bezogen. Es wird keine garantierte Gesamtprämie berechnet. Jede einzelne Relation einschließlich Ziel, Fassung, Scope, Belegen und Abzugslogik steht im JSON-Bericht.

## 6. Tatsächlich ausgeführte Prüfungen

| Prüfung | Ergebnis |
|---|---|
| Originaldateien vor Bearbeitung | Alle 1.537 exportierten Dateien anhand der Request-Hashes geprüft; keine Abweichung. |
| Finale Wort-/Positionsprüfung | 11,489 Originalwörter in 268 neuen Ankern geprüft, einschließlich zulässiger zusammengefasster Wortläufe; keine Abweichung. |
| Evidence-Spans und Text-Fingerprints | 564 Fakten-/Regelspannen exakt geprüft; alle betroffenen Review-Hashes passen zum tatsächlichen Text. |
| Applicability / Erhalt des Altbestands | Alle ursprünglichen Zeilen und Zielzuordnungen erhalten; keine flächenbezogene Pflicht pauschal auf H übertragen. |
| Relationale Integrität | Vollständige aktuelle Projektion in echtem SQLite: `PRAGMA integrity_check = ok`, `foreign_key_check = []`. Keine DB ausgeliefert. |
| Textheuristik | Profil über gesamten kanonischen Bestand, 26 Zielhinweise einzeln am Original beurteilt. Ein Requirement mit zwei Grenzfehlern korrigiert; übrige Fälle fachlich begründet. |
| `python -B -m tools.build_catalog --check --verify-pdfs` | Exit 1 mit exakt denselben 21 Ausgangsdiagnosen; keine neue Diagnose. |
| Vollständiges JSON-Schema | 97 Ausgangsfehler und dieselben 97 Endfehler; keine neuen Fehler. |
| Bestehende Unit-Testmodule | 13 Module, 168 Tests; dieselben zwei bereits im Ausgangsstand fehlgeschlagenen Tests. Vier Quellen-/Textmodule nach letzter Textkorrektur erneut erfolgreich. |

Die 21 unveränderten Katalogdiagnosen betreffen die absichtlich nicht exportierten alten Tierasset-Manifeste (gobkit/quaternius) und daraus folgende unbekannte Asset-IDs. Die 97 unveränderten Schemafehler bestehen aus 92 vorhandenen `None`-Werten an stringpflichtigen Assertionfeldern und fünf bestehenden doppelten Quellenreferenzen in fremden Requirements. Sie wurden weder kaschiert noch außerhalb des Auftrags bereinigt.

Die beiden bestehenden Testfehler betreffen `test_subject_model` (Abweichung der Vokabular-Reihenfolge gegenüber der generierten Erwartung) und `test_classification_assertions` (dieselben 92 alten Schemafehler). Alle fachlichen Zielprüfungen, Referenz-/Ankerprüfungen und die finale relationale Prüfung bestanden. Der Bericht weist den Gesamtbuild daher ausdrücklich nicht als pauschal grün aus.

Vor Auslieferung wurden zwei unzulässige leere abgeleitete `classifications`-Felder aus den neuen FP3160-Maßnahmen entfernt. Die gesonderten fachlichen Klassifikationsassertions bleiben erhalten. Der anschließende Lauf des Klassifikationsmoduls enthält wieder ausschließlich seinen bekannten Ausgangsfehler. Für den Vergleich werden Anzahl und Namen aller fehlgeschlagenen Einzeltests geprüft, nicht allein die Exitcodes. Die Quellenprüfungen des ursprünglichen FP3160-Fragments und die abschließende Strukturkorrektur sind im JSON getrennt dokumentiert.

Die abschließende S24-Korrektur vervollständigt den Satz zu Erklärungen und Transparenz und entfernt einen fremden Fußnotenstern. Danach wurden vollständiges Schema, Katalog, Wort-/Positionsanker, Spans, Hashes und relationale Integrität auf den abschließenden Bytes erneut geprüft. Browser-/Endnutzerprüfung, Windows-/WPF-/SCE-Desktopimport und behördliche Einzelfallentscheidung wurden nicht ausgeführt.

### Bestehende Testmodule

| Modul | Tests | Ausgang / Endstand |
|---|---:|---|
| `test_applicability` | 6 | bestanden / bestanden |
| `test_source_references` | 6 | bestanden / bestanden |
| `test_compact_facts` | 8 | bestanden / bestanden |
| `test_subject_model` | 17 | bestehender Fehler / gleicher bestehender Fehler |
| `test_classification_assertions` | 27 | bestehender Fehler / gleicher bestehender Fehler |
| `test_source_supplements` | 5 | bestanden / bestanden |
| `test_requirement_lifecycle` | 8 | bestanden / bestanden |
| `test_relational_projection` | 25 | bestanden / bestanden |
| `test_measure_regions` | 4 | bestanden / bestanden |
| `test_subject_source_semantics` | 19 | bestanden / bestanden |
| `test_fact_anchoring` | 2 | bestanden / bestanden |
| `test_requirement_text_review` | 23 | bestanden / bestanden |
| `test_requirement_review_sources` | 18 | bestanden / bestanden |

## 7. Prüfinventar der Anforderungen

Das folgende Register umfasst jede neue oder gezielt aktualisierte Requirement mit Quellenort und eindeutigen Fakten-/Regelzahlen. Die JSON-Fassung enthält zusätzlich alle einzelnen Fakten- und Regel-IDs, Modalitäten, Werte, Einheiten, sachlichen Reichweiten, Spans, Maßnahmezuordnungen sowie unverändert wiederverwendete Requirements. Sie enthält kein kopiertes Volltextprotokoll pro Fakt.

| Requirement-ID | Änderung | Fakten / Regeln | Quellen |
|---|---|---:|---|
| `req-bb-all-disposal-right-2026` | gezielt ergänzt | 5 / 0 | Antrag S. 15, 16 |
| `req-bb-all-rgv-table-2026` | gezielt ergänzt | 31 / 11 | RL S. 33 |
| `req-bb-all-sanctions-matrix-2026` | gezielt ergänzt | 36 / 0 | RL S. 29, 30, 31 |
| `req-bb-all-utilisation-proof-2026` | gezielt ergänzt | 2 / 0 | RL S. 27 |
| `req-bb-aukm-2026-common-active-farmer-evidence` | neu | 6 / 0 | Antrag S. 25, 26 |
| `req-bb-aukm-2026-common-all-land-declaration` | neu | 1 / 0 | Antrag S. 15 |
| `req-bb-aukm-2026-common-animal-stock-application-2026` | neu | 2 / 0 | Antrag S. 100 |
| `req-bb-aukm-2026-common-applicant-identity` | neu | 2 / 0 | Antrag S. 21 |
| `req-bb-aukm-2026-common-application-agripv-area` | neu | 6 / 1 | Antrag S. 19, 20 |
| `req-bb-aukm-2026-common-application-agroforestry-area` | neu | 12 / 0 | Antrag S. 18, 19 |
| `req-bb-aukm-2026-common-application-amendments` | neu | 2 / 0 | Antrag S. 27 |
| `req-bb-aukm-2026-common-application-declarations` | neu | 2 / 0 | Antrag S. 107 |
| `req-bb-aukm-2026-common-application-electronic` | neu | 2 / 0 | Antrag S. 15 |
| `req-bb-aukm-2026-common-application-elp-definition` | neu | 2 / 0 | Antrag S. 34 |
| `req-bb-aukm-2026-common-application-grassland-emergence` | neu | 9 / 0 | Antrag S. 32, 33, 34 |
| `req-bb-aukm-2026-common-application-land-definitions` | neu | 4 / 0 | Antrag S. 17 |
| `req-bb-aukm-2026-common-application-landscape-elements` | neu | 5 / 0 | Antrag S. 17 |
| `req-bb-aukm-2026-common-application-main-crop-definition` | neu | 4 / 0 | Antrag S. 31, 32 |
| `req-bb-aukm-2026-common-application-noneligible-geometry` | neu | 3 / 0 | Antrag S. 18 |
| `req-bb-aukm-2026-common-application-record-details` | neu | 4 / 0 | Antrag S. 99 |
| `req-bb-aukm-2026-common-application-toxic-plants-exception` | neu | 6 / 1 | Antrag S. 36 |
| `req-bb-aukm-2026-common-application-withdrawal` | neu | 2 / 0 | Antrag S. 27 |
| `req-bb-aukm-2026-common-area-application-amendments` | neu | 1 / 0 | Antrag S. 27 |
| `req-bb-aukm-2026-common-area-year-round` | neu | 2 / 1 | Antrag S. 16 |
| `req-bb-aukm-2026-common-artificial-conditions` | neu | 1 / 0 | Antrag S. 26 |
| `req-bb-aukm-2026-common-beneficiary-transfer-application` | neu | 4 / 0 | Antrag S. 97, 98 |
| `req-bb-aukm-2026-common-changes-actual-circumstances` | neu | 3 / 0 | Antrag S. 26, 27 |
| `req-bb-aukm-2026-common-combination-symbols` | neu | 3 / 0 | Antrag S. 98, 99 |
| `req-bb-aukm-2026-common-corporate-group` | neu | 2 / 0 | Antrag S. 25 |
| `req-bb-aukm-2026-common-early-termination` | neu | 4 / 0 | Antrag S. 98 |
| `req-bb-aukm-2026-common-f-baseline-links` | neu | 1 / 0 | RL S. 7 |
| `req-bb-aukm-2026-common-force-majeure-workday-context` | neu | 1 / 0 | Antrag S. 39 |
| `req-bb-aukm-2026-common-g-baseline-links` | neu | 1 / 0 | RL S. 7 |
| `req-bb-aukm-2026-common-h-baseline-links` | neu | 1 / 0 | RL S. 7 |
| `req-bb-aukm-2026-common-individual-animal-register` | neu | 6 / 0 | RL S. 4 |
| `req-bb-aukm-2026-common-individual-cooperative-application` | neu | 2 / 0 | Antrag S. 96 |
| `req-bb-aukm-2026-common-inspection-cooperation` | neu | 5 / 0 | Antrag S. 38, 39 |
| `req-bb-aukm-2026-common-maintenance-residue-storage` | neu | 1 / 0 | Antrag S. 30 |
| `req-bb-aukm-2026-common-master-data` | neu | 3 / 0 | Antrag S. 23, 24 |
| `req-bb-aukm-2026-common-master-data-correction-and-representatives` | neu | 3 / 0 | Antrag S. 24 |
| `req-bb-aukm-2026-common-monitoring-photo-proof` | neu | 3 / 0 | Antrag S. 37, 38 |
| `req-bb-aukm-2026-common-non-agricultural-use` | neu | 5 / 0 | Antrag S. 28, 29, 30 |
| `req-bb-aukm-2026-common-record-form-and-inspection` | neu | 5 / 0 | Antrag S. 99, 100 |
| `req-bb-aukm-2026-common-regional-application` | neu | 3 / 0 | Antrag S. 22 |
| `req-bb-aukm-2026-common-soil-interaction` | neu | 2 / 0 | Antrag S. 16 |
| `req-bb-aukm-2026-common-submission-completion-and-corrections` | neu | 2 / 0 | Antrag S. 106, 107 |
| `req-bb-aukm-2026-common-temporary-storage` | neu | 3 / 0 | Antrag S. 30 |
| `req-bb-aukm-2026-f-aufgelassene-anlagen` | neu | 4 / 1 | RL S. 20 |
| `req-bb-aukm-2026-f-baseline-gloez1` | neu | 3 / 1 | Antrag S. 40 |
| `req-bb-aukm-2026-f-baseline-gloez1-ersatzflaeche` | neu | 5 / 2 | Antrag S. 41 |
| `req-bb-aukm-2026-f-baseline-gloez5-oeko` | neu | 8 / 2 | Antrag S. 44 |
| `req-bb-aukm-2026-f-baseline-gloez7-oeko` | neu | 2 / 1 | Antrag S. 50 |
| `req-bb-aukm-2026-f-beguenstigte` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-berlin` | neu | 1 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungsart-acker` | neu | 2 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungsart-beeren-strauchobst` | neu | 3 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungsart-dgl` | neu | 1 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungsart-gemuese` | neu | 3 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungsart-stein-kernobst` | neu | 2 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bindungswechsel-dauerkultur` | neu | 4 / 1 | Antrag S. 90 |
| `req-bb-aukm-2026-f-bjs` | neu | 3 / 1 | Antrag S. 78 |
| `req-bb-aukm-2026-f-ep-antragsbindung` | neu | 4 / 1 | Antrag S. 90 |
| `req-bb-aukm-2026-f-ertragsanlagen` | neu | 2 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-ertragslose-anlagen` | neu | 2 / 1 | RL S. 20 |
| `req-bb-aukm-2026-f-fp3200-kombinationspflicht` | neu | 3 / 1 | Antrag S. 94 |
| `req-bb-aukm-2026-f-fp880-uebergang` | neu | 2 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-f-fp890-hauptnutzung` | neu | 3 / 1 | Antrag S. 80 |
| `req-bb-aukm-2026-f-gegenstand-acker` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-gegenstand-beeren-strauchobst` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-gegenstand-dgl` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-gegenstand-gemuese` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-gegenstand-stein-kernobst` | neu | 1 / 0 | RL S. 20 |
| `req-bb-aukm-2026-f-gehoelzerhalt` | neu | 6 / 3 | RL S. 20, 21 |
| `req-bb-aukm-2026-f-gesamtbetrieb` | neu | 1 / 0 | RL S. 19 |
| `req-bb-aukm-2026-f-gloez4-kombination` | neu | 2 / 1 | Antrag S. 90 |
| `req-bb-aukm-2026-f-jaehrliche-beerntung` | neu | 3 / 1 | RL S. 20 |
| `req-bb-aukm-2026-f-kombinationsbeispiel-bindungskonflikt` | neu | 0 / 0 | Antrag S. 94, 99 |
| `req-bb-aukm-2026-f-kontrollverfahren` | neu | 2 / 1 | RL S. 20 |
| `req-bb-aukm-2026-f-oe1-keine-zahlung` | neu | 4 / 2 | Antrag S. 90, 91; RL S. 21 |
| `req-bb-aukm-2026-f-oe1c-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-oe1d-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-oe2-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-oe3-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-oe4-abzug` | neu | 2 / 1 | RL S. 22 |
| `req-bb-aukm-2026-f-oe5-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-oe6-abzug` | neu | 5 / 2 | Antrag S. 70, 71; RL S. 22 |
| `req-bb-aukm-2026-f-oe6-geplante-stufen` | neu | 2 / 0 | Antrag S. 71 |
| `req-bb-aukm-2026-f-oe6-scope-hinweis` | neu | 0 / 0 | Antrag S. 70, 91 |
| `req-bb-aukm-2026-f-oe7-kombination` | neu | 2 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-schnitt` | neu | 2 / 1 | RL S. 20 |
| `req-bb-aukm-2026-f-schnittqualifikation` | neu | 1 / 0 | Antrag S. 91; RL S. 22 |
| `req-bb-aukm-2026-f-tk-antragsbezug` | neu | 1 / 0 | Antrag S. 91 |
| `req-bb-aukm-2026-f-transaktionskosten` | neu | 3 / 1 | RL S. 20, 21 |
| `req-bb-aukm-2026-f-umstellungsnachweis-antrag` | neu | 5 / 1 | Antrag S. 91 |
| `req-bb-aukm-2026-f-vns-keine-zahlung` | neu | 7 / 3 | Antrag S. 100, 101 |
| `req-bb-aukm-2026-f-zahlung-beibehaltung` | neu | 6 / 5 | RL S. 21 |
| `req-bb-aukm-2026-f-zahlung-einfuehrung` | neu | 7 / 5 | RL S. 21 |
| `req-bb-aukm-2026-f-zertifikat` | neu | 7 / 3 | RL S. 20 |
| `req-bb-aukm-2026-f-zweck` | neu | 0 / 0 | RL S. 19 |
| `req-bb-aukm-2026-g-advice-proof-once` | neu | 4 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-ann2-contacts` | neu | 0 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-cross-pollination` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-area` | neu | 3 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-barley` | neu | 2 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-emmer` | neu | 2 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-rye` | neu | 2 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-spelt` | neu | 2 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-distance-wheat` | neu | 2 / 1 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-ergot` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-hard-to-separate` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-knotweed` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-other-cereals` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-smut` | neu | 1 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-quality-wild-oats` | neu | 3 / 2 | RL S. 32 |
| `req-bb-aukm-2026-g-ann2-self-pollination` | neu | 2 / 0 | RL S. 32 |
| `req-bb-aukm-2026-g-application-supporting-documents` | neu | 5 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-beneficiaries` | neu | 2 / 1 | RL S. 22 |
| `req-bb-aukm-2026-g-berlin` | neu | 1 / 0 | RL S. 22 |
| `req-bb-aukm-2026-g-binding-3161` | neu | 3 / 0 | Antrag S. 88 |
| `req-bb-aukm-2026-g-binding-3161a` | neu | 4 / 0 | Antrag S. 88 |
| `req-bb-aukm-2026-g-binding-3162` | neu | 1 / 0 | Antrag S. 88 |
| `req-bb-aukm-2026-g-drusch-cultivation` | neu | 2 / 0 | RL S. 22 |
| `req-bb-aukm-2026-g-drusch-payment` | neu | 1 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-field-inspection` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-funded-area-caps` | neu | 3 / 2 | RL S. 23 |
| `req-bb-aukm-2026-g-harvestable-stand` | neu | 2 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-land-use` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-main-crop-period` | neu | 2 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-muencheberg-advice` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-payment-application-list` | neu | 4 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-permanent-maintenance` | neu | 1 / 0 | RL S. 22 |
| `req-bb-aukm-2026-g-permanent-payment` | neu | 1 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-permanent-planting-plan` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-purpose` | neu | 0 / 0 | RL S. 22 |
| `req-bb-aukm-2026-g-red-list` | neu | 1 / 0 | RL S. 22, 23 |
| `req-bb-aukm-2026-g-small-lot-bonus-recovery` | neu | 2 / 1 | RL S. 23 |
| `req-bb-aukm-2026-g-small-lot-distance-approval` | neu | 3 / 1 | RL S. 23 |
| `req-bb-aukm-2026-g-small-lot-limits` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-small-lot-payment` | neu | 1 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-small-lot-purpose` | neu | 0 / 0 | RL S. 22 |
| `req-bb-aukm-2026-g-support-crops` | neu | 1 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-g-unavoidable-reduction` | neu | 4 / 1 | RL S. 23, 24 |
| `req-bb-aukm-2026-g-variety-origin` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-g-vern-advice` | neu | 2 / 0 | RL S. 23 |
| `req-bb-aukm-2026-gh-public-participation` | neu | 2 / 0 | RL S. 23, 24 |
| `req-bb-aukm-2026-h-beneficiaries` | neu | 2 / 1 | RL S. 24 |
| `req-bb-aukm-2026-h-binding-pferde` | neu | 1 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-h-binding-provision` | neu | 3 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-h-binding-rinder` | neu | 1 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-h-binding-schafe-ziegen` | neu | 1 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-h-binding-schweine` | neu | 2 / 0 | Antrag S. 89 |
| `req-bb-aukm-2026-h-breed-setting` | neu | 1 / 0 | Antrag S. 89; RL S. 24 |
| `req-bb-aukm-2026-h-breeds-pferde` | neu | 1 / 0 | Antrag S. 89; RL S. 24, 25 |
| `req-bb-aukm-2026-h-breeds-rinder` | neu | 1 / 0 | Antrag S. 89; RL S. 24, 25 |
| `req-bb-aukm-2026-h-breeds-schafe-ziegen` | neu | 1 / 0 | Antrag S. 89; RL S. 24, 25 |
| `req-bb-aukm-2026-h-breeds-schweine` | neu | 1 / 0 | Antrag S. 89; RL S. 24, 25 |
| `req-bb-aukm-2026-h-death-notice` | neu | 1 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-h-genbank-readiness` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-herdbook` | neu | 3 / 0 | Antrag S. 89; RL S. 24, 25 |
| `req-bb-aukm-2026-h-object` | neu | 1 / 0 | Antrag S. 89; RL S. 24 |
| `req-bb-aukm-2026-h-payment-basis` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-payment-pferde` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-payment-provision` | neu | 2 / 1 | RL S. 25 |
| `req-bb-aukm-2026-h-payment-rinder` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-payment-schafe-ziegen` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-payment-schweine` | neu | 1 / 0 | RL S. 25 |
| `req-bb-aukm-2026-h-programme-conditions` | neu | 1 / 0 | Antrag S. 90; RL S. 25 |
| `req-bb-aukm-2026-h-programme-proof` | neu | 1 / 0 | Antrag S. 90; RL S. 25 |
| `req-bb-aukm-2026-h-purpose` | neu | 2 / 0 | RL S. 24 |
| `req-bb-aukm-2026-h-regions` | neu | 1 / 0 | Antrag S. 89; RL S. 24 |
| `req-bb-aukm-2026-h-replacement-limit` | neu | 2 / 1 | Antrag S. 90 |
| `req-bb-aukm-2026-h-replacement-notice` | neu | 1 / 0 | Antrag S. 90 |
| `req-bb-aukm-2026-h-stock-reduction` | neu | 3 / 1 | RL S. 25 |

### Unveränderte gemeinsame Requirements und neue Zuordnungen

| Requirement-ID | Neue Zielmenge | Reichweite |
|---|---|---|
| `req-bb-all-rechtsgrundlagen-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-ermessen-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-revision-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-commitment-duration-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-funding-type-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-convert-commitment-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-adapt-commitment-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-transfer-commitment-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-changes-notification-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-baseline-laws-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-force-majeure-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-audit-rights-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-applications-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-payment-date-2026-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-award-procedure-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-payment-after-checks-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-utilisation-proof-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-procedure-laws-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-reductions-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-sanctions-matrix-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-validity-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-beneficiary-definition-2026` | F/G/H | Gemeinsame I-/III-Regel oder allgemeines Antragsverfahren; sachliche Bedingungen im jeweiligen Original bleiben erhalten. |
| `req-bb-all-eligible-area-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-excluded-area-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-combinations-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-plot-records-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-extend-area-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-land-reorganisation-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-disposal-right-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |
| `req-bb-all-late-application-conflict-2026` | F/G | Nur flächenbezogene Fördergegenstände F/G; keine Ausweitung auf die Tierförderung H. |

## 8. Lieferung

Der SCE-Patch enthält acht gezielt geänderte kanonische JSON-Dateien, elf neue Maßnahmendateien und die zwei angeforderten Berichte. Die acht Bestandsdateien werden als Unified Diffs über die verifizierten Originalbytes geliefert. Der unveränderte mitgelieferte Builder erstellt ZIP mit Deflate, Kompressionsstufe 6. Es gibt keine Löschanweisung, PDF-Dublette, heutige Ersatzquelle oder ausführbare Patch-Hilfsdatei.

Quelleninventar und Klassifikationsreview werden nur für den bearbeiteten Umfang fortgeschrieben. FP3130/3140/3190/3200/3220 bleiben im Antragsheft `not_imported`. Keine Werkzeuge, Schemas, Changelog-Dateien, Git-Versionen, Tags oder Veröffentlichungen wurden geändert. Hilfsskripte, Prüflogs, Datenbanken, Caches und die abweichende November-Tabelle sind nicht Bestandteil der Lieferung.

**Maschinenlesbarer Begleitbericht:** `BB_OEKO_GENRESSOURCEN_2026_ERFASSUNG_2026-12-13.json`.
