# Brandenburg AUKM 2026: unabhängige Gegenprüfung

Prüfstand: **29. Oktober 2026**. Gegenstand sind ausschließlich die vorhandenen Programme **FP 3110, 3120, 3210, 3150 und 3230**, einschließlich ihrer gemeinsamen Anforderungen und der einschlägigen Kombinationen. Die Maßnahmen behalten ihre bisherigen IDs und den ausdrücklich partiellen Extraktionsstatus. Es wurden keine Commits erstellt und keine menschliche oder behördliche Freigabe behauptet.

## 1. Ergebnis und Wegweiser

Die Gegenprüfung bestätigt vier Gruppen tatsächlicher Datenfehler: ein unvollständiges Originalzitat, vermischte Behördenbefugnisse und Zustimmungsvoraussetzungen, als Auswahl modellierte kumulative Dokumentationsangaben sowie zwei unzutreffende Normalisierungen zur Genehmigungseinholung. Hinzu kommen zwei konservative Rückbindungen unbelegter Aussagen, eine Präzisierung im Zahlungskontext und ein neu erkannter Quellengegensatz zur Kombination ÖR 4/11Z. **Neun vorhandene Anforderungen** werden gezielt geändert; zutreffende Beträge, Alternativen und Klassifikationen bleiben erhalten.

Die amtliche XLSX ist jetzt mit **93 bedingten Beziehungen** und **zwei Quellenkontexten für interne Variantenkombinationen** erschlossen. Alle neuen Beziehungen lassen den Gesamtbetrag unbestimmt. Die vollständige Liste mit Bindungen, Zellbereichen und offenen Fällen steht im [Matrixbericht](audits/bb-aukm-2026-10-29/matrix_report.md). Das [Zellinventar](audits/bb-aukm-2026-10-29/matrix_audit.json) enthält 1.650 fachliche Zellen; die [Gegenkontrollen](audits/bb-aukm-2026-10-29/matrix_cross_checks.json) dokumentieren 2.768 Vergleiche wiederholter oder spiegelbildlicher Zellen.

Das [Einzelprüfinventar](audits/bb-aukm-2026-10-29/requirement_audit.json) weist die tatsächlich bearbeiteten Anforderungen, Belegstellen, Klassifikationsprüfungen und Grenzen aus. Die [technische Quellenkontrolle](audits/bb-aukm-2026-10-29/source_geometry_report.json), die [Änderungsabgrenzung](audits/bb-aukm-2026-10-29/scope_isolation.json) und das [Prüfprotokoll](audits/bb-aukm-2026-10-29/verification.json) ergänzen diesen Bericht.

| Bestand | Vorher | Nachher |
|---|---:|---:|
| Ausgewählte Programme | 5 | 5 |
| Eindeutige Anforderungen | 133 | 135 |
| Strukturierte Fakten | 341 | 345 |
| Regeln | 109 | 111 |
| Klassifikationsvorschläge | 87 | 87, unverändert |
| Zahlungskomponenten | 22 | 22, Beträge unverändert |
| Quellenannotationen für diesen Bestand | 165 | 167 |
| Neue Matrixbeziehungen | 0 | 93 |
| Offene BB-Kontexte dieses Prüfauftrags | 10 | 11 |

Gemeinsame Anforderungen werden einmal gezählt. Die Summen der fünf Programmoberflächen sind entsprechend größer. Die neuen zwei PDF-Annotationen gehören zu einer zusätzlich beschafften amtlichen Landkreispräsentation; XLSX-Zellen werden nicht als PDF-Annotationen ausgegeben.

## 2. Quellen, Fassungen und tatsächliche Prüfsummen

Alle Seitenzahlen in diesem Bericht bezeichnen **physische PDF-Seiten**. Erlassdatum, Wirksamkeit, Antragsjahr, Dateizeitstempel und Abrufdatum werden getrennt behandelt. Vorhandene Prüfberichte und Tests dienten der Orientierung; die Befunde wurden gegen Originaltext, Tabellenlayout beziehungsweise tatsächliche XLSX-Zellen geprüft.

| Quelle | Tatsächlich vorgefundene Fassung | Größe und SHA-256 |
|---|---|---|
| Richtlinie AUKM Biodiversität und Bodenschutz | Erlass 31.03.2026; III 2, S. 28: Wirkung ab **01.01.2026**, Ende 31.12.2029. 33 Seiten. Erneuter amtlicher Download am 29.10.2026 stimmt bytegenau mit der bereitgestellten Originaldatei überein. | 480.175 Bytes; `0efda2f85b4604bce3880850d1aad446fba6ddf3846a325cfc4f331bd66afdb7` |
| Hinweisbroschüre Agrarförderantrag 2026, Original | Impressum S. 2: **24.02.2026**. 120 Seiten. Original erneut amtlich geladen und für Glyph-/Layoutkontrolle verwendet. | 2.212.790 Bytes; `1e32cd347fd0f77581e7360f94156fdf0e7ca3467737fb3958b01a99c5654bc9` |
| Bereitgestellte Broschüren-Arbeitsdatei | In `documents.json` korrekt als komprimierte Arbeitsfassung dokumentiert; keine andere fachliche Fassung. | 1.564.649 Bytes; `4a49bd67a146b912e800d53a5e374b0226da625c83fa61d8e1a6067d28a97c52` |
| Kombinationstabelle AUKM Natura ÖR | Hauptblätter **11.03.2026**; Natura-Selbstmatrix **01.08.2025**; Öko-Spezialblatt **27.03.2025**. ÖR-Blatt trägt gleichzeitig A1=27.03.2025 und B1=11.03.2026. | 96.510 Bytes; `408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda` |
| Landkreis Dahme-Spreewald, Informationsveranstaltung Agrarförderantrag 2026 | Auf den Folien **23.04.2026**; 95 Seiten. Ausschließlich S. 4 und 39 als ergänzende örtliche Vollzugshinweise verwendet. | 4.151.302 Bytes; `9e8200471883dd71639e5309f60df0125015a226e1c01cbad3dc3dc08c611279` |
| Ministeriumsportal, HTML-Arbeitsbeleg | Abruf 29.10.2026; kein gesichertes Fassungsdatum des Beratungsabschnitts. | 256.096 Bytes; `af8de5c3092413a8d539cb8a763dc2a5c08d7961f38502a3115181d00c29a1e7` |
| Amtliches Formblatt Naturschutzberatung | Undatiertes Formular; kein Programmverzeichnis und keine ausdrückliche Berichtigung. | 61.623 Bytes; `a9bbde8fbf407b9b188ad41baffc3cd8d30c4ba6d4f202980b679efb12f8af56` |

Amtliche Herkunft:

- [Ausgangsseite des Ministeriums](https://mleuv.brandenburg.de/mleuv/de/service/foerderung/landwirtschaft/foerderung-aukm-biodiversitaet-und-bodenschutz/)
- [Original-Richtlinie](https://mleuv.brandenburg.de/sixcms/media.php/9/RL-AUKM-Biodiversitaet-Bodenschutz.pdf)
- [Originalbroschüre](https://mleuv.brandenburg.de/sixcms/media.php/9/Agrarfoerderantrag2026-Hinweisbroschuere-Antragsjahr2026.pdf)
- [Original-XLSX](https://mleuv.brandenburg.de/sixcms/media.php/9/Kombinationstabelle-AUKM-Natura-%C3%96R.xlsx)
- [Landkreispräsentation](https://www.dahme-spreewald.de/media_fast/595/Mai-Antrag%202026.pdf)
- [Beratungsnachweis](https://mleuv.brandenburg.de/sixcms/media.php/9/Nachweis-Naturschutzberatung.docx)

Die beiden neu in den Projektbestand aufgenommenen Originaldateien sind als hashgebundene SCE-Downloads vorgesehen: `sources/xlsx/doc-supp-bb-kombinationen-2026.xlsx` und `sources/pdf/doc-supp-bb-lds-maiantrag-2026.pdf`. Die vorhandene Richtlinie und die korrekt dokumentierte komprimierte Broschüre werden nicht ersetzt. HTML und DOCX wurden ergänzend gelesen; daraus entstehen keine neuen Pflichtfakten. Der technische XLSX-Änderungszeitstempel 16.03.2026 und der Abruf 29.10.2026 ersetzen nicht die sichtbaren Blattfassungen.

Die Portalzusammenfassung nennt Wirkung zum 31.03.2026, während die Richtlinie selbst Wirkung ab 01.01.2026 regelt. Die bestehenden Richtlinienmetadaten stimmen mit dem Original überein und bleiben erhalten.

## 3. Priorisierte Befundliste

**A** = bestätigter Datenfehler; **B** = tatsächlicher Quellenwiderspruch; **C** = fehlende oder unzureichende Grundlage; **D** = bewusst unvollständige Erfassung ohne falsche Gesamtaussage; **E** = kein Fehler. Eine Quellenfrage kann B und zusätzlich C hinsichtlich ihrer abschließenden Reichweite sein. „Geprüft“ ist keine individuelle Bewilligungsentscheidung.

### Hohe Priorität: korrigierte Daten und neue Kombinationsbedingungen

| ID / Klasse | Betroffener Datensatz und bisherige Aussage | Genaue Quelle und Begründung | Behandlung |
|---|---|---|---|
| BB-01 / **A** | `req-bb-3110-use-pause-exception-2026`: „erste Nutzung festlegen/aussetzen oder Nutzungspause verkürzen“ mit gemeinsamem Trigger „Artenschutzaspekte bzw. Zustimmung“. | RL II A 6.8.2, S. 11, drei Sätze. Festlegung/Aussetzung ist Befugnis der Naturschutzbehörde aus Artenschutzgründen; Verkürzung setzt deren Zustimmung voraus; tatsächliche Abweichungen muss die Behörde der Bewilligungsbehörde mitteilen. | Drei getrennte Zweige. Die behördliche Befugnis wird nicht als bereits ergangene Entscheidung behandelt. Artenschutzaspekte allein erlauben keine Verkürzung. Mitteilungspflicht mit richtigem Akteur ergänzt. |
| BB-02 / **A** | `req-bb-all-plot-records-2026`, Fakt `record-fields`: sechs Mindestangaben als `category/in`-Werteliste. | RL I 4.2.2, S. 4: alle sechs Aufzählungspunkte sind kumulativ erforderlich. Das Modell definiert `subject.items` als konjunktive Gegenstände; die Oberfläche stellt `in` als „aus … / …“ dar. | Ein Dokumentations-Pflichtfakt mit sechs UND-Gegenständen und Tätigkeit `document`. Bedingte zusätzliche Dokumentation bleibt getrennt. |
| BB-03 / **A** | `req-bb-3110-management-plans-2026` / `obey-plan` und `req-bb-3120-plan-2026` / `follow-plan`: normalisiert als `obtain_approval`. | RL II A 6.8, S. 11, und II B 6.3, S. 13. Begünstigte halten einen tatsächlich vorgegebenen Plan ein; die Behörde kontrolliert und bestätigt. Das Vokabular `obtain_approval` bezeichnet dagegen das Einholen einer Zustimmung/Genehmigung. | Falsche spezifische Normalisierung entfernt. Bedingte Pflicht „Vorgegebenen Nutzungsplan einhalten“ bleibt als `grouped/partial`, Thema `commitment`. Keine neue Vokabel oder Klasse erfunden; behördliche Kontrolle bleibt im Originalkontext. |
| BB-04 / **A** | `req-bb-3110-compatible-foundations-2026`, Annotation `a-bb-2026-a70ce1b3cc888f4c21`: Zitat endet auf S. 9 eine Zeile zu früh. | RL II A 2.3, S. 9 unten und S. 10 oben. Die fehlende Zeile nennt die ökologischen Anbauverfahren auf Dauergrünland als möglichen Grundförderungsweg. Die strukturierten Grundförderungsoptionen waren bereits richtig. | Genau die Originalzeile und ihr echtes Glyphrechteck ergänzt. Quellen-, Evidenz- und Restspannen sowie Text-Hash angepasst. Keine Rekonstruktion aus Sekundärtext. |
| BB-05 / **B/C** | `req-bb-3110-bindings-and-pdf-combinations-2026`, Fakt `prohibited-or4`: unbedingter Ausschluss ÖR 4 mit 3111 **oder 11Z**. | Broschüre S. 84 schließt beide aus. XLSX `AUKM u FP 40_NATURA2000 m ÖR!J68` zeigt für 11Z `x)`; `D87:F87` bedeutet zulässig mit Prämienabzug; Übersicht `BO92` stimmt damit überein. | Verbotsfakt auf den konsistenten Teil ÖR 4/3111 begrenzt. Originalzitat mit 11Z bleibt erhalten; neuer offener Kontext `open-bb-3110-natura-or4-2026`. Keine pauschale Freigabe, kein 115-EUR-Rechner und keine Dreierkombination aus Paarzeichen. |
| BB-06 / **C**, Lücke geschlossen; **D**, ergänzt | Keine übernommenen Matrixrelationen; bisherige Reviewbehauptung ersetzt nicht die fehlende Originaldatei im Export. | Original-XLSX mit obigem Hash; alle sieben Blätter, 22 relevante Positionen, Tabellenköpfe und Legenden. | Original beschafft, 93 Beziehungen und zwei interne Quellenkontexte ergänzt. Fundstellen enthalten Blatt, Zellbereich, Fassung und Hash. |
| BB-07 / **D**, ergänzt | 3216/ÖR 5 bislang nicht als Matrixbeziehung erfasst. Ein reiner Zellenwert würde K45 als Verbot lesen. | ÖR-Blatt `K45` ist leer; Zeilentitel `A45:B45` trägt `x2)`; `H86:M86` erlaubt die Kombination nach der Übergangsphase. | `rel-bb-matrix-2026-e7a18af755662521`: ausdrückliche Bedingung „nach der Übergangsphase“. Keine erfundene Dauer oder sofortige Erlaubnis. |
| BB-08 / **E** für den alten Ausschluss, bei Ergänzung beachtet | Das Matrix-Dreieck für 3123/3182 reicht allein nicht für GL-ELP. | XLSX `Kombi AUKM_AUKM!BC40,BH40`: `▲`; Broschüre S. 85: Kombination 3182/3111 auf beweidetem GL-ELP, NC 492, nicht zugelassen. | Neue Relation `rel-bb-matrix-2026-40ad6a1316e4e3ca` enthält den NC-492-Ausschluss ausdrücklich. PDF-Beleg stützt ausschließlich diese Zusatzbedingung; Matrixzeichen bleibt über XLSX belegt. |

### Mittlere Priorität: unbelegte Verallgemeinerungen und Quellenfragen

| ID / Klasse | Betroffen / bisherige Aussage | Quelle und Einordnung | Behandlung |
|---|---|---|---|
| BB-09 / **C** | `req-bb-3210-permanent-conversion-2026`: Beginn 01.01.2024 **oder** neue Erweiterungsflächen. | RL II C 4.4.1, S. 15, nennt Beginn 01.01.2024 mit Klammerzusatz zu Erweiterungen. Eine davon losgelöste zusätzliche Alternative ist nicht eindeutig belegt. | Quellenwortlaut zur Kohorte einschließlich Erweiterungen verwenden; keine Geltung für andere Beginne daraus ableiten. Kein behaupteter Nachweis einer bisher falschen Einzelbewilligung. |
| BB-10 / **C** | FP 3150 und `req-bb-3150-application-binding-2026`: „Altcode 2151A“. | Broschüre S. 88: Anweisung 3151A, Beispiele 2151A, danach wieder 3151A. Historische Herkunft des abweichenden Codes ist nicht belegt. | „Abweichender Beispielcode“; beide Originalangaben bleiben. Kein neues Programm und keine eigenmächtige Korrektur des Zitats. |
| BB-11 / **D** | FP 3230 und `req-bb-3230-payment-2026`: isolierte Zahlungsbedingung nennt konventionelle Fläche. | RL II E 3.2, S. 18, schließt ökologisch wirtschaftende **Betriebe** aus; der eigene Förderfähigkeitsfakt erfasste das bereits richtig. | Betriebsausschluss auch in Zahlungsbedingung ausdrücklich nennen. Keine Behauptung, das Gesamtmodell habe den Ausschluss zuvor nicht enthalten. |
| BB-12 / **B/C** | Beratung FP 3150. | RL I 6.10, S. 8: A–C. Broschüre S. 81: zusätzlich 3150. Landkreis 23.04.2026, S. 39: ausdrücklich auch 3150 bei Beginn **01.01.2024**. Ministeriumsportal nennt ebenfalls 3150, aber ohne gesichertes Passagendatum. | Offen halten. Die spätere örtliche Quelle widerlegt die einfache Erklärung „nur veraltete Broschüre“, ist aber keine förmliche landesweite Berichtigung für alle Beginne. Keine universelle Pflicht oder Befreiung setzen. |
| BB-13 / **B/C** | NC 213 / Winter-Erbsen bei FP 3230. | RL II E 4.1, S. 18–19: zwölf Codes ohne 213. Broschüre S. 97: Winter-Erbsen/213 zusätzlich. Tabellen am Original geprüft; keine ergänzende Fußnote gefunden. | Zwölferliste ausdrücklich als Richtlinienliste erhalten; 213 bleibt offen. Weder Listen vereinigen noch endgültige Nichtförderfähigkeit allein aus dem fehlenden Code ableiten. |
| BB-14 / **C**, teilweise **B** | 3216: Beginn, Gebiet, LRT 6510, Bestätigung. | RL II C 4.4.1, S. 15: Beginn 2024, Verantwortungs-LRT, außerhalb Feuchtgebiete/Moore; Bestätigung zum ersten Zahlungsantrag. Broschüre S. 83/95 nennt zusätzlich ELER-Antragstellung 2026 und 6510, auf S. 95 FFH-/NSG-Lage und Bestätigung mit Förderantrag. | Kohorten unterscheiden. Fehlende 6510-Nennung im Absatz zur 2024-Kohorte widerlegt die zusätzliche 2026-Fallgruppe nicht. Für die überlappende Kohorte bleibt der Vorlagezeitpunkt tatsächlich verschieden. 2216 bleibt Quellenabweichung, kein Programm. |
| BB-15 / **B/C** | Ansaat bei 3216. | RL II C 4.4.2, S. 15: bis zum ersten Zahlungsantrag; Broschüre S. 95: zum Verpflichtungsbeginn. Für diese Absätze ist keine ausdrücklich andere Fallkonstellation belegt. | Beide Bezugspunkte behalten. Ansaat nach Beginn, aber vor erstem Zahlungsantrag wäre unterschiedlich bewertet; keine gemeinsame Frist errechnen und keine unbelegte Rückwirkung behaupten. |
| BB-16 / **B/C** | Verspätete Zahlungsanträge. | RL III 1.1, S. 25: Kalender-, 25-Kalendertage-Regel und jährlich maßgebliche Termine. Broschüre S. 12: 16.–31.05.2026, 1 % je Kalendertag, Ablehnung ab 01.06.; S. 15: Arbeitstage. Landkreis S. 4 bestätigt den konkreten Kalenderzeitraum. | Fristgerecht 15.05.2026 bleibt gesichert. Allgemeine Regel, konkretes Antragsjahr und interne Broschürenabweichung trennen; keine Sanktionsberechnung. |
| BB-17 / **E/C** | Verpflichtungsdauer gegenüber pauschal „fünfjährigem“ Nachweistext. | RL I 4.2.1, S. 4: Beginn 2023/2024 fünf, 2025 vier, 2026 drei Jahre; II A 3.2, S. 10, und Broschüre S. 95 nennen fünfjährig. | Laufzeitfakten bestätigt. Beginn 2024 ist widerspruchsfrei; spätere Verpflichtungen werden durch Nachweisformulierungen nicht verlängert. |

### Bestätigte Aussagen und bewusst partielle Erfassung

| ID / Klasse | Gegenprüfung | Ergebnis |
|---|---|---|
| BB-18 / **E** | FP 3110, RL S. 9–11 und Broschüre S. 82–85: Grundförderung/Zusätze, Termine, Tierbesatz, Teilmahd. | Grundförderung nur mit zulässigem Zusatz; Gruppen 1–3 und 4–6 ausgeschlossen. Strikt nach 01.07./15.07., vor 15.06. und nach 31.08. bleiben erhalten. 0,3 RGV/ha betrifft das Betriebsdauergrünland nur bei 3111B/C; E1/E2-Ausnahme im Nenner. Teilmahd: erste Nutzung, höchstens 50 % je Termin, mindestens zehn Tage nach Abschluss der ersten Hälfte; spätere Beweidung erlaubt. |
| BB-19 / **E** | FP 3120, RL S. 12–13, Broschüre S. 85. | Heide-/Grünlandvarianten und Tieralternativen stimmen. Schafe, Ziegen, Equiden sind inklusives ODER; Rinder werden nicht auf Milchvieh eingeengt. Jährliche Beweidung und zulässige überjährige Teilfläche bleiben getrennt. Keine aus FP 3110 übernommene generelle Dünge-/PSM-Auflage. |
| BB-20 / **E** | FP 3210, RL II C, S. 13–17. | Feldvogelinsel: Elternparzelle ≥5 ha, Einzelinsel 0,5–2 ha, 50 m Breite/Abstand, Summe der Inseln ≤50 % der Elternparzelle. Lichtacker: Reihenabstand verdoppeln UND Aussaatstärke halbieren; die Breite 10–50 m gilt nur für die Streifenvariante, ganze Parzellen bleiben eine Alternative. Betriebsackeranteil ≤4 %. Bei 3214/3216 Beweidung ODER Mahd mit Beräumung; bis 50 % wechselnde Überjährigkeit. |
| BB-21 / **E** | FP 3150, RL II D, S. 17–18, Broschüre S. 88. | 8,50 EUR je gepflegtem Baum; 40–100 Bäume/ha der **Antragsparzelle**. Schnitt im ersten ODER zweiten Verpflichtungsjahr. Erwartete Stammhöhe ≥1,80 m betrifft Nachpflanzung. Beräumung frühestens drei Tage nach Schnitt. Keine pauschale Hektarprämie. |
| BB-22 / **E** | FP 3230, RL II E, S. 18–19, Broschüre S. 97. | 60 % betrifft den **Gewichtsanteil an der Aussaatmenge** bei NC 250; 60 ist eingeschlossen. Stickstoff bis 30 kg N/ha/Jahr nur zur Bestandsetablierung. Sonstige mineralische Düngung bleibt an ihre Voraussetzungen gebunden. Fördersatz 85 EUR/ha/Jahr bestätigt. |
| BB-23 / **E** | Alle 87 Klassifikationen gegen Definition und konkreten Fakt/Regelzweig. | Keine zusätzliche belegte Fehlklasse gefunden. Betrieblicher Besatz bleibt A8; Pflug-/Grubber-/Scheibenverbot wird nicht zur Nutzungsumwandlung. Tieralternativen behalten ihren Bedingungs-/Alternativkontext. Zielvögel, Tabellen-Tierarten, Saatmischungen und Artenlisten erzeugen keine produktiven Verpflichtungen. Vorschlagsstatus und fehlende menschliche Freigabe unverändert. |
| BB-24 / **D** | Allgemeine Rechtsverweise, Sanktionsmatrix S. 29–31 und RGV/GVE-Schlüssel S. 33. | Originalkontexte geprüft, keine vollständige Formalisierung behauptet. Tierarten im Umrechnungsschlüssel begründen keine Haltungspflicht. Aus der Sanktionsmatrix wird kein unvollständiger automatischer Rechner gebaut. |

## 4. Umfang der Kombinationserschließung

| Beziehungskreis | Neue Einträge | Bedeutung |
|---|---:|---|
| Fünf Programme untereinander | 10 | Die jeweils dargestellten Bindungen sind auf derselben Parzelle nicht kombinierbar; beide Matrixrichtungen sind geprüft. Keine betriebsweite Sperre. |
| Öko-Regelungen | 60 | Zehn ÖR-Spalten, bei abweichenden Zeichen nach Bindungsgruppen getrennt; insbesondere Grundförderung gegenüber Zuschlag, Heide gegenüber Grünland und 3216-Übergangsphase. |
| Natura-Ausgleich FP 3050 | 15 | Positive und negative Bindungsgruppen einschließlich `x1)` für späte Nutzung; nur 3215B positiv zu 51Z. |
| Externes Grundförderungsziel 3182 | 8 | Erforderliche Öko-Bezüge, einschließlich `▲` und NC-492-Ausnahme; kein vollständiges FP 3180 angelegt. |

Die Formulierungen „dieselbe Parzelle/Fläche“ folgen den Tabellenköpfen. ÖR 2 und ÖR 4 behalten daneben ihre betrieblichen Voraussetzungen. Die Zugehörigkeit eines Betriebs zu mehreren Programmen auf unterschiedlichen Flächen ist durch diese Parzellenmatrix nicht verboten. Teilnahme, Bedingungen und Auszahlung werden nicht gleichgesetzt.

`▲` verlangt Einhaltung beider Verpflichtungen und Beantragung des höheren Fördersatzes. Es liefert allein noch keine vollständig bestimmte Zahlungsvariante. `x)` nennt einen Prämienabzug; der genaue aktuelle Betrag und die zulässige Gesamtkonstellation müssen zusätzlich belegt sein. Deshalb erhalten auch diese Fälle `combination.mode: not_determined`. Die bestehende Engine gibt für die 93 Beziehungen keinen Gesamtbetrag aus.

Ein Beispiel für die erforderliche Vorsicht ist 3110 + 11Z + ÖR 4: Positive Einzelpaarungen und der abweichende Broschürenausschluss ergeben keine geprüfte Dreierfreigabe. Ebenso wird der ausdrücklich formulierte externe Natura-/ÖR-6-Mehrfachfall in `H87:M87` des ÖR-Blatts nicht automatisch um AUKM-Zuschläge erweitert. Der Änderungsvermerk von 2023 zum Abzug von 115 EUR/ha ist keine hinreichende aktuelle 2026-Rechenregel.

Alle fachlichen Zielspalten der 22 ausgewählten Matrixpositionen sind inventarisiert. Andere AUKM-Ziele außerhalb der zehn Programmpaare und des erforderlichen 3182-Bezugs, etwa 3214/3181 und 3215B/3181, bleiben im Zellinventar dokumentiert, aber ohne zusätzliche kanonische Beziehungen. FP-40-Zellen wurden ebenfalls gelesen; hier gibt es für die fünf Programme keine weiteren positiven Zeichen. Der Patch umfasst keine vollständigen externen ÖR-, Natura-, Öko- oder FP-40-Programme.

**Belegmodellgrenze:** Die bestehende PDF-Annotation verlangt eine physische Seite und echte Rechtecke. Beides wäre für eine XLSX-Zelle erfunden. Daher führen die neuen Relationen und Quellenkontexte einen `source_locator` mit Originalpfad, URL, SHA-256, Blatt, Zellbereichen, Kopfzellen und Legende. `source_refs` bleibt für reine XLSX-Beziehungen leer. Die bestehende PDF-Anzeige kann diese Fundstellen nicht als PDF-Markierungen anzeigen. Die geschlossene Struktur der offenen Prüfkontexte erhält XLSX-Orte im bestehenden Textfeld `dependency`; das Schema wurde nicht erweitert. PDF-Verweise der neuen Anwendbarkeitszuordnungen belegen ausdrücklich nur die Zuordnung der Bindungen zum Programm.

## 5. Quellenanker und tatsächlich geleistete Einzelprüfung

Die gespeicherten Aussagen der **133 vorhandenen Anforderungen** wurden in vier Blöcken gegengeprüft: 33 gemeinsame Anforderungen, 32 programmspezifische Anforderungen zu FP 3110, zwölf zu FP 3120 und 56 zu FP 3210/3150/3230. Dazu kamen die neuen Matrixkontexte. Der Prüfstatus im Inventar begrenzt insbesondere externe Normen, Sortenlisten, Geodaten und ungelöste Quellenfragen. Dies ist keine Behauptung, sämtliche rechtlichen Voraussetzungen einer konkreten Zahlung vollständig automatisiert oder alle referenzierten Normen vollständig gelesen zu haben.

Die einschlägigen Richtlinienteile I, II A–E und III wurden einschließlich Einleitungen, Ausnahmen und Verweisen gelesen; Anlage 1 einschließlich Fortsetzungen und Anlage 3 wurden zusätzlich als Originaltabellen betrachtet. Die angrenzenden Teile F–H auf den physischen Seiten 19/25 und Anlage 2 auf Seite 32 wurden nicht fachlich geprüft. Bei der Broschüre wurden die einschlägigen Abschnitte auf S. 1–2, 7–12, 14–16, 36, 76–78, 81–85, 88 und 94–97 herangezogen; fremde Programme auf denselben Seiten sind nicht mitgeprüft.

Zusätzliche Sichtprüfungen erfolgten auf Richtlinienseiten 9–19, 29–31 und 33; Broschürenseiten 12, 81–85, 88, 94, 95 und 97 sowie Landkreis-Seiten 4 und 39. Alle sieben XLSX-Blätter wurden gerendert; relevante Ausschnitte wurden vergrößert gesichtet. Farben, verbundene Zellen, Fußnoten und Sichtbarkeit wurden berücksichtigt. Keine ausgeblendeten Blätter, Zeilen oder Spalten und keine Formeln, Kommentare oder bedingten Formatierungen wurden vorgefunden. Ein eigener Zweitblick kontrollierte besonders NC 492/3182, 3216/ÖR 5, 11Z/ÖR 4 und Baumzahlung gegenüber Flächenkombination.

Die technische Originalglyphprüfung erfasste nach Korrektur **167 Annotationen und 1.532 Textläufe**: alle 1.532 normalisierten Texte stimmen mit den Glyphen innerhalb ihrer echten Rechtecke überein; alle 167 Zitate mit den zusammengesetzten Textläufen. Alle Seiten/Boxen sind gültig. **165 Quellsegmente und 456 Fakt-/Regelbelegspannen** stimmen mit den Anforderungstexten überein; die Text-Hashes sind korrekt. Es wird keine manuelle Einzelansicht jedes Rechtecks behauptet.

Der zusätzliche Seitenübergangscheck unterscheidet die reparierte fehlende letzte Zeile von RL S. 9 von der sachgerechten Auslassung am Ende von S. 4: Das Einzeltierregister betrifft den hier ausgeschlossenen Teil H und wird nicht zur gemeinsamen Pflicht der fünf Flächenprogramme. Nach der Korrektur verbleibt genau dieser dokumentierte, gewollte Auslassungsfall. Technische Übereinstimmung eines ausgewählten Ausschnitts allein beweist nicht seine fachliche Vollständigkeit.

## 6. Ausgeführte Tests und technische Grenzen

| Prüfung | Tatsächliches Ergebnis |
|---|---|
| Baseline: vorhandene `test_bb_aukm_2026.py` | 23 Tests bestanden, vor Änderungen. Das war keine unabhängige Quellenbestätigung. |
| Final: `python3 -m unittest discover -s tests -p 'test_bb_aukm*.py' -v` | **46 Tests bestanden**: 23 bestehende, fünf C–E-, zwölf Matrix- und sechs Originalaudit-Regressionsfälle. |
| `node --test tests/bb-aukm-matrix-2026.test.mjs tests/bb-aukm-original-audit-2026.test.mjs tests/combination-conditions.test.mjs tests/hamburg-combinations.test.mjs` | **Vier Testdateien erfolgreich**, Exit 0. Die neuen Fälle rufen die tatsächlichen Kombinationen- und Darstellungsfunktionen auf. Zusätzlich wurde die Matrixdatei direkt mit vier erfolgreichen Fällen ausgeführt. |
| Bestehende Python-Tests für Quellenreferenzen, Requirement-Lifecycle, Anwendbarkeit, Klassifikationsassertionen und Relationskontexte | **57 Fälle ausgeführt: 56 bestanden, einer übersprungen**. Der optionale direkte JSON-Schema-Test benötigt das hier nicht installierte Paket `jsonschema`. |
| `python3 tools/build_catalog.py --check` | Ausgeführt, final **Exit 1**: ausschließlich dieselben 21 Meldungen zum fehlenden Legacy-Tiergrafikbestand wie in der Baseline. Zwei fehlende Manifeste und 19 daraus nicht auflösbare Legacy-Assets. Keine zusätzliche fachliche Datenvalidierungsmeldung des Patches im finalen Lauf. |
| XLSX-Gegenkontrollen | 2.768 Vergleiche ohne abweichende Zeichen; kein Ersatz für die getrennte Layout- und Fachprüfung. |
| Original-PDF-Glyphprüfung | 1.532/1.532 Textläufe, 167/167 Zitate, 456 Evidenzspannen; nur der dokumentierte nicht einschlägige Einzeltierregister-Auslassungsfall. |
| Scope-Isolation | Vorhandene Nicht-BB-Daten und Klassifikationen unverändert; alle bisherigen 12.295 Relationen und 7.693 Anwendbarkeitszuordnungen unverändert; ausschließlich 93 beziehungsweise zwei Ergänzungen. |

Die Katalogprüfung kann in diesem SCE-Export **nicht vollständig grün** werden, weil die folgenden Dateien laut Auswahl nur als Kontext, ohne Inhalt, exportiert wurden:

- `web/assets/animals/gobkit/manifest.json`
- `web/assets/animals/quaternius/manifest.json`

Diese Dateien wurden nicht erfunden, ersetzt oder mit Platzhaltern umgangen. Für einen vollständig erfolgreichen Gesamtlauf müssen ihre vorhandenen Originalinhalte im Zielrepository verfügbar sein. Es wurden keine zusätzlichen Projektabhängigkeiten eingeführt. Ein temporär installiertes `py7zr` dient ausschließlich der vom SCE-Vertrag verlangten 7z/LZMA2-Verpackung.

Nicht ausgeführt wurden ein vollständiger Testlauf aller Projektbereiche, eine interaktive Browserabnahme, Microsoft Excel, eine Prüfung aller fremden PDFs mit `--verify-pdfs` oder ein Neuaufbau sämtlicher generierter Webdaten. Die getesteten bestehenden JavaScript-Funktionen erhalten unveränderten Code. Die fachlichen Regressionen sichern insbesondere echte Tier-/Nutzungsalternativen, eingeschlossene 40-/100-Bäume-Grenzen, 60 Gewichtsprozent, fallbezogene Ausnahmen und nicht berechnete Kombinationssummen.

## 7. Prüfstatus je Programm und Themenbereich

„Geprüft“ bezieht sich auf die gespeicherten Aussagen beziehungsweise die ausdrücklich erfassten Matrixpositionen. „Teilweise geprüft“ bedeutet, dass externe oder unaufgelöste Voraussetzungen für eine vollständige Anwendungsentscheidung fehlen. Die Klassifikationsprüfung bewertet Definition und konkreten Belegzusammenhang, nicht erneut die gesamte Herkunftsgeschichte der Taxonomien.

| Programm | Gespeicherte Kernbedingungen / Alternativen | Einzelprämien / Basis | Räumliche und individuelle Anwendbarkeit | Bestehende Klassifikationen | Erfasste Matrixbeziehungen | Verbleibende fachliche Fragen |
|---|---|---|---|---|---|---|
| FP 3110 | **Geprüft**, Quellen-/Behörden-/Planfehler korrigiert | **Geprüft**, neun Komponenten; Gesamtbetrag offen | **Teilweise geprüft**: Kulisseninhalt und Bescheide nicht vorliegend | **Geprüft** | **Geprüft** einschließlich Varianten; externe Gesamtbedingungen teilweise | ÖR 4/11Z, Dauerbezug einzelner Nachweise, konkrete behördliche Termine |
| FP 3120 | **Geprüft**, Plan-Normalisierung korrigiert | **Geprüft**, vier Alternativsätze | **Teilweise geprüft**: konkrete Fläche/Plan; NC-492-Ausschluss erhalten | **Geprüft**, feinere Rinderproduktionsklassen bleiben offen | **Geprüft**, Heide/Grünland und NC 492 differenziert | Externe GAB-2-Regeln und individuelle Pläne |
| FP 3210 | **Teilweise geprüft**: übrige Kernbedingungen geprüft, 3216-Reichweite offen | **Geprüft**, sieben Komponenten; externe Summen offen | **Teilweise geprüft**: 3216-Kohorte, 6510, Einzelfallbestätigung | **Geprüft** | **Geprüft** einschließlich Übergangsphasen-Fußnote | Bestätigungs-/Ansaatzeitpunkt, 6510-Reichweite, konkrete BLE-Sorten |
| FP 3150 | **Teilweise geprüft**: Pflegebedingungen geprüft, Beratung offen | **Geprüft**, Baumzahlung | **Teilweise geprüft**: individuelle Fläche/Bewilligung | **Geprüft** | **Geprüft** für dargestellte Bindung 3151A | Beratung nach Kohorte/Zuständigkeit; Herkunft des Beispielcodes 2151A |
| FP 3230 | **Teilweise geprüft**: übrige Kernbedingungen geprüft, NC 213 offen | **Geprüft**, 85 EUR/ha/Jahr, Betriebsausschluss | **Teilweise geprüft**: konkrete NC-213-Fallzuordnung | **Geprüft** | **Geprüft** für 3231, insbesondere ÖR 2/6 | Maßgebliche Codezuordnung von Winter-Erbsen |

Programmübergreifend bleiben die einheitliche Behandlung verspäteter Anträge und eine automatische Sanktionsermittlung **offen**. Die allgemeinen gespeicherten Aussagen wurden geprüft; externe Normen und vollständige Vollzugsverfahren sind **teilweise geprüft**. PDF-Anker sind im beschriebenen technischen Vollumfang **geprüft**, die zusätzlichen manuellen Sichtkontrollen im ausdrücklich genannten Seitenumfang.

## 8. Patchgrenze und verbleibende Arbeit

Die Änderungen betreffen ausschließlich die fünf vorhandenen Maßnahmen, ihre neun korrigierten Anforderungen, zwei neue Matrixkontexte, eine reparierte und zwei neue PDF-Annotationen, passende Quellen-/Prüfmetadaten, 93 neue Beziehungen, zwei neue Anwendbarkeitszuordnungen und die zugehörigen Tests/Berichte. Bestehende Klassifikationsaussagen, Taxonomien, andere Länder und historische Fassungen bleiben unverändert; die zugehörigen Brandenburg-Prüfmetadaten werden angepasst. Es gibt keine neuen vollständigen Programme, Berliner Kopien oder eigenständigen Maßnahmen für Zuschläge beziehungsweise abweichende Codes.

Gezielte amtliche Recherchen haben keine belastbare landesweite Berichtigung gefunden, die sämtliche offenen Fragen auflöst. Das ist ein begrenztes Rechercheergebnis und keine Behauptung, eine solche Klarstellung könne nicht existieren. Das undatierte Beratungsformular liefert keine Programmzuordnung. Ein nicht verfügbarer früherer Broschürentreffer wurde nicht als Beleg verwendet. Es wurde keine Behörde angeschrieben.

Für die endgültige Einzelfallanwendung bleiben erforderlich: maßgeblicher Verpflichtungsbeginn/Bescheid, zutreffende Flächenkulisse, individuelle Bestätigung oder Zustimmung, bei 3215B die tatsächlich einschlägige BLE-Sorte und die vollständigen Zahlungsbedingungen externer Kombinationen. Keine dieser offenen Tatsachen wird durch einen positiven Katalogfilter oder ein `x` der Matrix ersetzt.
