# MV Boden und Wasser: unabhängige Zweitprüfung

**Prüfdatum:** 14.12.2026, Europe/Berlin
**Geprüfte Richtlinienfassung:** 14.12.2023
**SCE-Request:** `0fb4031bf6774b3a907838afd48f5196`
**Projekt:** Déjà Mett, `a8ebfc51160ca009dd2890d791f45ba6`

## 1. Ergebnis

Die sieben beauftragten Profile wurden unabhängig gegen die vier beigefügten MV-Lesefassungen geprüft. Es wurden **drei belegte Fehler in strukturierten Kurztexten beziehungsweise Erläuterungen korrigiert**. Zwei betreffen die Darstellung von Sanktionsbestimmungen; einer betrifft den Bezug einer Vor-Ort-Kontrolle zum Antragsjahr. Die Originaltexte und ihre Quellenbelege waren an diesen Stellen bereits richtig.

Der Patch ändert drei Requirements und eine Anwendbarkeitszuordnung in `data/requirements.json` und `data/requirement_applicability.json`. Es sind **14 Einzelwertänderungen einschließlich der Prüfvermerke**. Hinzu kommen dieser Bericht und die gleichnamige JSON-Beilage. Alle übrigen 1.325 exportierten Projektdateien bleiben bytegleich. Die Datensatzanzahlen ändern sich nicht.

Bei den übrigen geprüften Inhalten wurde kein weiterer belegter Korrekturbedarf festgestellt. Insbesondere stimmen die 156 Kombinationstabellenzellen mit den 180 vorhandenen gerichteten Beziehungen überein. Alle 26 Klassifikationsvorschläge wurden an den einschlägigen Primärdefinitionen geprüft und bleiben `proposed`; der menschliche Prüfstatus bleibt `not_reviewed`.

Das Ergebnis ist eine dokumentierte Zweitprüfung dieses abgegrenzten Bestands. Die Grenzen bei externen Grundlagen, visueller Prüfung und globalen Tests sind unten ausdrücklich festgehalten. Es liegt keine menschliche Freigabe und keine Förderentscheidung vor.

## 2. Quellen und unabhängiger Prüfweg

Die vier registrierten MV-PDFs sind **zusammengesetzte Lesefassungen aus amtlichen Komponenten**. Es wird keine amtlich veröffentlichte Gesamtdatei behauptet. Dokument-IDs, Bytes, Hashes und physische Seitenzählung wurden erhalten. Sämtliche folgenden Seitenangaben bezeichnen physische PDF-Seiten.

| Kürzel | Dokument-ID | Profile | Seiten | Kombinationstabellen | Blankoformular |
|---|---|---|---:|---|---|
| Q1 | `doc-supp-mv-gewaesserschutzstreifen-2023` | FP521 | 18 | S. 17–18 | — |
| Q2 | `doc-supp-mv-erosionsschutz-2023` | FP532, FP533 Strip-Till, FP533 Direktsaat | 19 | S. 18–19 | — |
| Q3 | `doc-supp-mv-acker-dauergruenland-2023` | FP530 | 18 | S. 16–17 | Eigentümererklärung, S. 18 |
| Q4 | `doc-supp-mv-moorschonende-stauhaltung-paludi-2023` | FP531, FP535 | 22 | S. 20–21 | Wasserstandsbestätigung, S. 22 |

Zunächst wurden alle **77 Seiten vollständig textlich gelesen** und eigene Inventare für Haupttext, Anlagen, Fristen, Zahlungen, Tabellen und Formulare erstellt. Erst nachdem alle vier Inventare vorlagen, wurde der kanonische Datenbestand zum Abgleich geöffnet. Die protokollierte Freigabe dieses zweiten Schritts erfolgte am 14.12.2026 um 15:25:19 Uhr MEZ. Die vorhandenen Erfassungsberichte wurden nicht als Beleg für fachliche Richtigkeit oder Vollständigkeit verwendet.

Danach erfolgte der Abgleich in beiden Richtungen: Quelle → Daten auf Auslassungen und Bedeutungsverschiebungen sowie Daten → Quelle auf Überinterpretation. Text, Geltung, Modalität, logische Verknüpfungen, Ausnahmen, Einheiten, Fristen, Bezugsflächen und Belege wurden zusammen betrachtet. Gemeinsame Datensätze wurden in jedem ihrer eigenen Quellenkontexte geprüft.

Die visuelle Prüfung umfasste **53 der 77 Seiten**, darunter sämtliche acht Tabellen und beide vollständigen Blankoformulare. Die übrigen Seiten wurden vollständig textlich gelesen. Die genaue Auswahl war:

- Q1: S. 4–7, 9–10, 13–14 und 17–18.
- Q2: sämtliche S. 1–19.
- Q3: S. 1, 4–6, 8, 11, 13–14 und 16–18.
- Q4: S. 4–10, 13, 16–17 und 20–22.

Eine redaktionell ungenaue Zweckparaphrase im **eigenen** Q3-Quelleninventar wurde beim erneuten Originalabgleich berichtigt: Der Zweckabsatz auf S. 2 nennt die Umwandlung von Ackerflächen in Dauergrünland als nachhaltiges Produktionsverfahren zur Verbesserung der natürlichen und wirtschaftlichen Produktionsbedingungen. Der zutreffende Originalvolltext stand bereits im Inventar. Das ursprüngliche Inventar und sein Prüfsummenbeleg bleiben erhalten; die Berichtigung ist separat dokumentiert. Dies ist kein zusätzlicher Fehler des kanonischen Datenbestands.

## 3. Tatsächlich geprüfte Mengen

Die Mengen wurden aus den exportierten Datensätzen neu ermittelt. Die Vereinigungsmenge aller vier Einzelprüfungen deckt die ausgewählten IDs vollständig ab; es fehlen keine IDs und es wurden keine fremden Datensätze in diese Mengen aufgenommen.

| Gegenstand | Ausgangsstand | Abschlussstand |
|---|---:|---:|
| Profile | 7 | 7 |
| Eindeutige Requirements einschließlich Quellenkontexten | 418 | 418 |
| Fakten | 711 | 711 |
| Regeln | 106 | 106 |
| Zahlungsobjekte | 9 | 9 |
| Gerichtete Beziehungen | 180 | 180 |
| Klassifikationsvorschläge | 26 | 26 |
| PDF-Quellenanker | 1.267 | 1.267 |
| Gemeinsam wiederverwendete Requirements | 34 | 34 |
| Eigene Quellenkontexte der gemeinsamen Requirements | 118 | 118 |
| Anwendbarkeitszuordnungen | 418 | 418 |
| Verknüpfungen zwischen Profilen und Requirements | 797 | 797 |

Die dokumentweisen Prüfungen enthalten gemeinsame Objekte mehrfach. Ihre Zahlen dürfen deshalb nicht zur eindeutigen Gesamtmenge addiert werden.

| Teilprüfung | Requirements | Fakten | Regeln | Zahlungen | Beziehungen | Klassifikationen |
|---|---:|---:|---:|---:|---:|---:|
| Q1 / FP521 | 108 | 186 | 29 | 2 | 26 | 8 |
| Q2 / FP532 und beide FP533-Profile | 127 | 190 | 21 | 3 | 76 | 8 |
| Q3 / FP530 | 100 | 174 | 23 | 1 | 26 | 5 |
| Q4 / FP531 und FP535 | 167 | 300 | 47 | 3 | 52 | 5 |

## 4. Bestätigte und umgesetzte Korrekturen

### 4.1 Alternative bei der Bemessung der Sanktionsdauer

**Befund:** `MV2-SANCTION-DURATION-OR`
**Requirement:** `req-mvbw-common2023-sanction-duration`
**Fakt:** `fact-mvbw-common2023-sanction-duration-duration`

Der gemeinsame Fakt verwendete in `subject.label` und `value`:

> Dauer nach Wirkungsdauer und angemessenen Abhilfemöglichkeiten

Die Quellen verbinden die Gesichtspunkte ausdrücklich mit „oder“. Der neue Kurztext lautet:

> Dauer nach Wirkungsdauer oder Möglichkeiten, die Auswirkungen mit angemessenen Mitteln abzustellen

**Belege:** jeweils Nr. 8.2.3.5; Q1 S. 14, Q2 S. 15, Q3 S. 13 und Q4 S. 17. Die dazugehörigen Annotations-IDs sind `a-mvbw-gws2023-req-8-2-3-5-p14`, `ann-mvbw-erosion2023-sanction-duration-p15`, `a-mvbw-conversion2023-req-8-2-3-5-p13` und `ann-mvbw-moor2023-sanction-duration-s1-p17`.

Alle vier Originalstellen wurden gegengeprüft. Der Fehler betrifft die paraphrasierte Kategorie. Originaltext, Quote, Textspanne und Regelbestand waren bereits korrekt; eine fehlerhafte ausführbare UND-Regel lag hier nicht vor. Das gemeinsame Objekt wurde einmal korrigiert. Der Befund wird trotz seiner Bedeutung für alle sieben Profile nur einmal gezählt.

### 4.2 Verbindlichkeit der Sanktionsfolge bei FP530

**Befund:** `MV2-CONVERSION-SANCTION-MODALITY`
**Requirement:** `req-mvbw-conversion2023-8-2-3-1`
**Fakt:** `fact-mvbw-conversion2023-other-noncompliance`

Der bisherige Kurztext in `subject.label` und `value` lautete:

> Andere Auflagenverstöße können vollständige oder teilweise Ablehnung/Rücknahme auslösen

Der neue Kurztext lautet:

> Andere Auflagenverstöße führen zu vollständiger oder teilweiser Ablehnung oder Rücknahme der beantragten Zuwendung

**Belege:** Q3 Nr. 8.2.3.1 und 8.2.3.2, S. 12; ergänzend die Ausnahme in Nr. 8.2.6, S. 14. Die Annotationen sind `a-mvbw-conversion2023-req-8-2-3-1-p12`, `a-mvbw-conversion2023-req-8-2-3-2-p12` und `a-mvbw-conversion2023-req-8-2-6-p14`.

Nr. 8.2.3.1 ordnet die Rechtsfolge bei erfülltem Tatbestand an. Die Bewertung nach Nr. 8.2.3.2 betrifft deren Ausmaß. Die bisherige „können“-Paraphrase schwächte die Verbindlichkeit der Folge ab. Der vorhandene Regelbaum bindet sie bereits an einen tatsächlichen Verstoß und das Fehlen höherer Gewalt. Dieser Zusammenhang bleibt erhalten. Der neue Text bedeutet weder eine stets vollständige Sanktion noch eine vollständig automatische Sanktionsentscheidung.

### 4.3 Bezug der Vor-Ort-Kontrolle zum Antragsjahr

**Befund:** `MV2-EROSION-DIARY-REFERENCE-YEAR`
**Requirement:** `req-mvbw-erosion2023-diary-submission`
**Fakt:** `fac-mvbw-erosion2023-on-site-control-took-place`

Das Faktlabel wurde von **„Vor-Ort-Kontrolle im Antragsjahr stattgefunden“** auf **„Vor-Ort-Kontrolle für das Antragsjahr stattgefunden“** geändert. Dieselbe Präzisierung wurde in `structured.coverage_note`, der Prüfbegründung und der Begründung der zugehörigen Anwendbarkeitszuordnung vorgenommen.

**Beleg:** Q2 Nr. 7.3.5, S. 11, `ann-mvbw-erosion2023-diary-submission-p11`.

Die Quelle beschreibt, für welches Antragsjahr die Kontrolle erfolgt ist. Sie beschränkt den tatsächlichen Kontrolltermin nicht auf dieses Kalenderjahr. Die alte Erläuterung konnte daraus einen zusätzlichen zeitlichen Filter machen. Die Vorlage des Maßnahmetagebuchs bleibt an Kontrolle oder Behördenanforderung gebunden. Die Dokumentationspflicht und die Frist bis spätestens 31. Januar nach Ablauf des Verpflichtungsjahres bleiben erhalten. Die Korrektur gilt für FP532 und beide FP533-Profile.

### 4.4 Technischer Umfang

Die drei betroffenen Requirements und die eine betroffene Anwendbarkeitszuordnung erhalten einen passenden Prüfvermerk für diese Zweitprüfung. Der maschinenlesbare Bericht enthält für sämtliche 14 Änderungen den Dateipfad, JSON-Pointer, die Datensatz-ID sowie Vorher- und Nachher-Wert.

Originaltexte, Evidenzzitate, Textspannen, Quellenanker, IDs und Regelbäume bleiben unverändert. Damit bleiben auch die textbezogenen `review.input_sha256` gültig. An den drei geänderten Requirements hängen keine `reviewed_fact_bundles` oder Klassifikationsassertions, deren abgeleitete Fingerabdrücke anzupassen wären.

## 5. Fachliche Schwerpunkte ohne weiteren Korrekturbedarf

Die Einzelentscheidungen stehen mit IDs und Fundstellen in der JSON-Beilage. Die folgenden Punkte fassen die besonders kritischen Abgrenzungen des Auftrags zusammen.

| Profil | Geprüfte und erhaltene Abgrenzungen |
|---|---|
| FP521 Gewässerschutzstreifen | Breite und Mindestparzelle bleiben getrennt. Erlaubte Nutzungen werden nicht als allgemeine Nutzungspflicht ausgegeben. Mahd nach dem 31. August mit optionaler Abfuhr bei dieser Nutzung bleibt vom zweijährlichen Auffangfall mit verpflichtender Mahd und Abfuhr getrennt. Beweidungsbedingungen, Mulchverbot und Flächentauschverbot sind erhalten. 704 EUR/ha/Jahr, Schutzgebietsabzug, Natura-2000-Ausnahme und Landschaftselemente wurden im jeweiligen Kontext geprüft. |
| FP532 Erosionsschutzflächen | 500 EUR/ha/Jahr, Kulisse, Anlagefrist, Nutzung und Nachsaat wurden geprüft. Das Verbot von Stickstoff- und Phosphordüngern wurde nicht auf sämtliche Nährstoffe erweitert. Nutzungserlaubnisse und Mulchen begründen keine allgemeine Erntepflicht. |
| FP533 Strip-Till / Direktsaat | Die beiden Verfahren und ihre Anforderungen an verbleibende Ernterückstände bleiben getrennt. Flächenwechsel, Kulturen, 30-Tage-Mitteilung, 65 EUR/ha/Jahr und die Behandlung von Landschaftselementen wurden geprüft. Die ausdrückliche Totalherbizid-Erlaubnis vor der Saat wird nicht durch das Pflanzenschutzverbot von FP532 verdrängt. |
| FP530 Acker-/Dauergrünlandumwandlung | 1.300 EUR/ha/Jahr und die dauerhafte Grünlanderhaltung auch nach Ende des Zahlungszeitraums bleiben getrennt. Das Blankoformular belegt keine tatsächlich erteilte Eigentümerzustimmung. Selbstbegrünung bleibt eine ausdrücklich wählbare Alternative. Die Zweijahresgrenze beim Auslaufen ohne Rückzahlung wurde nicht auf die Übernahme einer Restverpflichtung übertragen. |
| FP531 moorschonende Stauhaltung | Die Stufen von 30 beziehungsweise 10 cm unter Flur, die Vergleichsrichtung, 70-Prozent-Kulisse, technische Bestätigung und wasserrechtliche Zulässigkeit wurden geprüft. Natürliche und aktive Absenkung sowie deren besondere Bedingungen bleiben getrennt. Die Zahlungsstufen von 150 beziehungsweise 450 EUR/ha/Jahr bleiben mit ihren Voraussetzungen verknüpft. |
| FP535 Paludikulturen | Die Verweisung auf Nr. 6.2.1–6.2.5 erfasst nicht automatisch die Ausnahme in Nr. 6.2.6. Eigene Anbau-, Nutzungs- und Dokumentationspflichten sowie der Ausschluss von Landschaftselementen wurden geprüft. Die Zahlung von 450 EUR/ha/Jahr bleibt an die zugehörigen Bedingungen gebunden. |

Die 34 wiederverwendeten Texte wurden mit ihren 118 eigenen Quellenkontexten und den jeweiligen Anwendbarkeiten geprüft. Die Textidentität wurde nur unter Normalisierung von Leerraum, Zeilenumbruchtrennungen und eigenen Abschnittspräfixen verglichen; semantische Gleichheit wurde zusätzlich fachlich geprüft. Die feineren Fakt- und Regelgeltungen wurden einbezogen.

Der Antragsmindestbetrag bleibt auf den tatsächlichen Antrag bezogen. Zusätzliche Fläche bis 20 Prozent **und** mindestens zwei verbleibende Jahre, Ersatzverpflichtungen, höhere Sanktionszweige und Fristgrenzen werden nicht zusammengezogen. Einschränkungen wie „grundsätzlich“, Unterschiede zwischen Arbeits- und Kalendertagen sowie erforderliche Zustimmungen bleiben erhalten.

## 6. Kombinationstabellen und Formulare

| Quelle | Tabellen | Ergebniszellen | Strich-Selbstbezüge | Daraus abgeleitete Beziehungen |
|---|---:|---:|---:|---:|
| Q1 | 2 | 26 | 1 | 26 |
| Q2 | 2 | 52 | 2 | 76 |
| Q3 | 2 | 26 | 1 | 26 |
| Q4 | 2 | 52 | 2 | 52 |
| **Gesamt** | **8** | **156** | **6** | **180** |

Alle Ergebniszellen wurden aus dem Originalinventar gegen die Daten geprüft, einschließlich Legenden, Fußnoten, Zeilen-/Spaltenrichtung und Bezug auf dieselbe Fläche. Aus den sechs Strich-Selbstbezügen entstehen keine Beziehungen. Die verbleibenden 150 Quellzellen ergeben durch die ausdrückliche Aufteilung von FP533 in zwei Profile 180 gerichtete Beziehungen: **147 `incompatible` und 33 `combinable`**. Alle 180 erwarteten Beziehungen wurden eindeutig gefunden; es bestehen keine fehlenden, zusätzlichen oder falsch zugeordneten Beziehungen.

Die Prüfung leitete keine automatische Gegenrichtung, keine Erlaubnis aus Nichtnennung und keine Zulässigkeit einer Mehrfachkombination aus paarweisen Aussagen ab. Die Fußnote mit je 30 EUR bei FP525/FP528 wurde nicht als pauschaler 60-EUR-Abzug in FP531 oder als Dreifachkombinationsfreigabe behandelt. Individuelle Förderbedingungen und Zahlungsgrenzen bleiben auch bei einem „ja“ zusätzlich maßgeblich.

Interne Zielidentitäten und Fassungen wurden an den vorhandenen Registern geprüft. Für das absichtlich nicht beigefügte FP520-PDF ist damit die gespeicherte Zielidentität geprüft, nicht dessen vollständiger fachlicher Inhalt. Unbekannte externe Ziele wurden nicht erfunden.

Beide Formulare wurden vollständig visuell gelesen, einschließlich Auswahlfelder, leerer Zeilen, Spalten, Unterschriften beziehungsweise Bestätigungsfelder. Leere Formularfelder sind als Struktur erfasst; sie werden nicht als erteiltes Einverständnis, tatsächlicher Wasserstand oder bereits vorliegende Bestätigung interpretiert.

## 7. Klassifikationen

Alle 26 vorhandenen Aussagen wurden an den einschlägigen Abschnitten von `doc-supp-csp-methodology` und den mitgelieferten CAPRI-Primärsnapshots geprüft. Dazu gehörten erforderliche Eltern-, Kinder- und Geschwisterabgrenzungen sowie die tatsächliche Geltung der zugeordneten Auflage.

Bei FP521 wurde unter anderem zwischen Randstreifen, Nutzungsbedingungen, Bewuchs und regionaler Ackernutzung unterschieden. Im Erosionsschutz wurden Vegetationsbedeckung, reduzierte Bodenbearbeitung, Direktsaat, Ernterückstände sowie Stickstoff-/Phosphor- und Pflanzenschutzbeschränkungen getrennt geprüft. Bei FP530 wurden Umwandlung und dauerhafte Erhaltung auseinandergehalten; `capri:regio_row:ARAB` beschreibt den Ausgang und `capri:regio_row:GRAS` den Zielzustand. Moor- und Paludi-Aussagen wurden gegen Wasserhaltung, Moorerhaltung, Paludikultur sowie Dünge- und Pflanzenschutzverbote abgegrenzt. Allein aus Schilf, Rohrkolben oder Biomasse wurde keine zusätzliche CAPRI-Aktivität abgeleitet.

Die Primärprüfung umfasste die für diese 26 Aussagen einschlägigen Definitionen. Eine vollständige Lektüre aller 76 JRC-Seiten oder aller CAPRI-Sektoren wird nicht behauptet. Keine Assertion wurde ergänzt, gelöscht oder auf menschlich geprüft gesetzt.

## 8. Quellenanker, Textheuristik und technische Prüfungen

### Vollständige Belegprüfung

- **1.267 PDF-Annotationen:** Native PDF-Wörter, Wortindizes, Zitate, Rechtecke und Textläufe wurden geprüft; geometrische Toleranz 0,001 PDF-Punkt. Die Prüfung umfasst 25.092 referenzierte Wortvorkommen, nicht ebenso viele unterschiedliche Wörter.
- **817 Fact-/Rule-Belege:** Alle 711 Fakten und 106 Regeln wurden mit ihren exakten Unicode-Textspannen gegen den aktuellen Requirement-Text geprüft.
- **118 gemeinsame Quellenkontexte:** Jeder eigene Kontext wurde gegen die tatsächliche Passage geprüft.

Diese mechanischen Prüfungen ergaben nach der Korrektur **keine Abweichung**. Sie ersetzen nicht den fachlichen Quellenvergleich. Eine visuelle Einzelprüfung sämtlicher 1.267 Markierungen wird nicht behauptet; Tabellen und Blankofelder wurden zusätzlich visuell kontrolliert.

### Auffällige Auflagentexte

Das vorhandene Werkzeug `requirement-text-review` prüfte alle 418 ausgewählten Requirements unter Verwendung seiner globalen Kalibrierung. Es lieferte zehn Kandidaten, einen mit Priorität P1 und neun mit P2. Alle zehn wurden einzeln fachlich entschieden:

- FP530: die zusammengehörige Voraussetzungsliste in `req-mvbw-conversion2023-4-1`.
- Erosionsschutz: `req-mvbw-erosion2023-undeclared-area-sanction` und `req-mvbw-erosion2023-erosion-area-layer`.
- Moor/Paludi: `req-mvbw-moor2023-incompatible-other-area`, `req-mvbw-moor2023-premature-end-recovery`, `req-mvbw-moor2023-stau-10cm-payment`, `req-mvbw-moor2023-stau-30cm-payment`, `req-mvbw-moor2023-section-headings`, `req-mvbw-moor2023-height-verification-water-permit` und `req-mvbw-moor2023-water-authority-document`.

Es handelt sich um vollständige Original-Aufzählungen, sachlich benötigte und separat belegte Ausnahmekontexte oder einen ausdrücklich als Quellenkontext geführten Überschriftenblock ohne Fakten und Regeln. Eine fachlich notwendige Aufteilung wurde bei keinem dieser zehn Kandidaten festgestellt. Die Einzelgründe stehen in der JSON-Beilage.

### Vergleich mit dem unveränderten Ausgangsstand

| Prüfung | Ausgangsstand | Nach Korrektur | Bewertung |
|---|---|---|---|
| `python -B -m tools.build_catalog --check --verify-pdfs` | Exit 1, 272 Meldungen | Exit 1, dieselben 272 Meldungen | Diagnostik bytegleich |
| 16 relevante vorhandene Testdateien | 204 Tests: 200 erfolgreich, 3 Failures, 1 Error, 0 Skips | Identisches Ergebnis | Auch Failure-/Error-IDs und gespeicherte Tracebacks identisch |
| Vollständige Quellenanker-/Textspannenprüfung | Keine Abweichung | Keine Abweichung | Alle ausgewählten Belege erfasst |
| Quelleninventar → Beziehungsmatrix | 180 erwartete und 180 eindeutige vorhandene Beziehungen | Beziehungen unverändert | Keine Abweichung |
| Exportintegrität und Änderungsumfang | 1.327 Dateien verifiziert | Genau zwei vorhandene Dateien geändert | Alle übrigen Originaldateien bytegleich |

Die 272 Katalogmeldungen bestehen aus 21 Meldungen zu fehlenden älteren Tiermodell-/Asset-Grundlagen und 251 Meldungen zu absichtlich nicht exportierten fremden PDFs. Die vorhandenen Testprobleme betreffen:

1. Einen Klassifikations-Schematest, der 92 `null`-Klassen-IDs außerhalb der geprüften 26 Aussagen beanstandet.
2. Einen Test, der für den gesamten globalen Bestand abgeschlossene Quellen-/Maßnahmenprüfungen voraussetzt.
3. Die Reihenfolge der kontrollierten Subject-Begriffe `destroy_stubbles` und `drive_on_land`.
4. Einen Fehler beim Öffnen des absichtlich nicht beigefügten Thüringen-PDFs `doc-th-kulap-2022-erstfassung-2023.pdf`.

Diese Ergebnisse sind **kein grüner Gesamttestlauf**. Sie zeigen dieselben Ausgangsprobleme ohne zusätzliche Abweichung im Abschlusslauf. Tests, Schemata und Werkzeuge wurden nicht verändert. Die JSON-Beilage enthält die tatsächlich ausgeführten Befehle, Testmuster, Returncodes, Tracebacks und die Katalogdiagnostik.

Eine Anwendung in der produktiven SCE-Instanz, Windows-/WPF-/PowerShell-5.1-/WebView2- oder Browser-UI-Prüfungen sowie die gesamte globale Testsuite wurden nicht ausgeführt. Die Prüfung des Datenpatches und seiner Rekonstruktion erfolgt lokal; diese begründet keine Aussage über einen bereits durchgeführten produktiven Import.

## 9. Offene externe Grundlagen und Aussagegrenzen

Die Tabellen und beiden Formulare des Auftrags liegen vor. Offen bleiben solche externen Details, die die beigefügten Richtlinientexte nur referenzieren:

- Konkrete räumliche Kulissen und teilweise Wasserschutzgebietszonen.
- Merkblätter zu Saatmischungen, Konditionalität und einschlägigen Grundanforderungen.
- Vorgegebene Online-Antragsunterlagen und Maßnahmetagebücher, soweit sie nicht Bestandteil der beigefügten Lesefassung sind.
- Individuelle Eigentümerzustimmungen, Nutzungspläne, technische Bestätigungen, Stellungnahmen sowie wasserrechtliche Zulassungen oder Zustimmungen.
- Details des ausdrücklich unveröffentlichten Sanktionserlasses.
- Weitergehende Inhalte zitierter EU-, Bundes- und Landesnormen, soweit sie im geprüften Richtlinientext nicht wiedergegeben sind.

Die Anforderungen, solche Nachweise oder Grundlagen zu berücksichtigen, sind prüfbar und erfasst. Ihr individueller Inhalt oder ihr tatsächliches Vorliegen wird daraus nicht abgeleitet. Die maschinenlesbaren Einzelprüfungen ordnen diese Grenzen den jeweiligen Quellenabschnitten zu. Die Fassung vom 14.12.2023 wurde nicht durch heutige Förderaufrufe ersetzt; eine aktuelle Förderzusage wird nicht abgeleitet.

## 10. Maschinenlesbarer Nachweis und Übergabe

Die Datei `MV_BODEN_WASSER_ZWEITPRUEFUNG_2026-12-14.json` enthält die ursprünglichen Quelleninventare mit Prüfsummen, beide Prüfrichtungen für alle vier Quellen, vollständige ID-Abdeckungslisten, die 156 Tabellenzellen einschließlich der sechs Selbstbezüge, die daraus geprüften 180 Beziehungen, die einzelnen Belegprüfungen, alle zehn Heuristikentscheidungen sowie die drei konsolidierten Befunde mit den 14 tatsächlich umgesetzten Einzeländerungen.

Die eingebetteten Teilprüfungen halten den **Ausgangsstand** fest. Dort verbleibende Angaben wie `correction_required` und kürzere Änderungsvorschläge sind historische Prüfentscheidungen. Die tatsächlich umgesetzte Endfassung steht unter `confirmed_findings` und `correction_receipt`. Historische `review/`-Pfade innerhalb der Protokolle bezeichnen temporäre Arbeitsbelege; die erforderlichen Inhalte sind in der JSON-Beilage eingebettet.

Der SCE-Antwortpatch enthält genau vier Dateioperationen: zwei Unified Diffs für die vorhandenen Datendateien und zwei neue vollständige Berichtdateien. Er wird mit dem unveränderten mitgelieferten Builder im angeforderten ZIP-/Deflate-Format erstellt. Historische Erfassungsberichte, andere Programme, PDFs, Changelog, Werkzeuge, Tests und Schemata bleiben erhalten; es werden keine Kataloge, Modelle oder Caches mitgeliefert.

### Prüfsummen der unveränderten MV-Quellen

| Quelle | Bytes | SHA-256 |
|---|---:|---|
| Q1 | 188.309 | `b331a98108f6547f6be36cf738c4c6bf4b8a66d54fdc80dc198079fb0e1fe93a` |
| Q2 | 104.028 | `459ce24f813076f05abe4bae92c8e1b1fa8530a572749a28c2d17599b87c092a` |
| Q3 | 249.053 | `8706036b1202e734d9d9dcc6639ef201b7da5f5ed04ddfc6db993ae49af437bd` |
| Q4 | 263.364 | `34330a58138e287594d0ec452c30a4bdf89225aea083844f13123aab00ab2c1f` |

Das Eingabearchiv umfasst 25.184.392 Bytes; SHA-256: `9318e0e61f2f1df440b7dcb3d3beead1146e56694b7611469de0d1ad8c99ee6b`. Alle 1.327 exportierten Projektdateien wurden vor der Bearbeitung gegen die in `request.json` angegebenen Originalwerte verifiziert.
