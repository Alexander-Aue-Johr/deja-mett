# Hessen HALM vom 02.11.2020 – unabhängige Zweitprüfung

**Prüfdatum: 14.12.2026 · Historischer Quellenstand: 02.11.2020 · Förderperiode: p2014**

## Ergebnis

Die vollständige Zweitprüfung der **22 Maßnahmen-/Varianteneditionen, aller 66 physischen PDF-Seiten und sämtlicher Anlagen 1–13** ist abgeschlossen. Der Patch korrigiert fünf Befundgruppen: einen falsch ausgeschnittenen Zahlungsbeleg, acht Klassifikationskontexte, eine zu weit gefasste Zusammenfassung, acht unpassend belegte Zusammenfassungen sowie die Vermischung von Begrünungspflicht und Einsaaterlaubnis. Ein dadurch verwaister Doppelanker wird entfernt. Weitere wesentliche, sicher belegbare Auslassungen wurden im geprüften Dokument nicht bestätigt.

Der Ausgangsbestand wurde in beiden Richtungen geprüft: vom Original zu den Daten und von jedem Datensatz zurück zum Original. Die Prüfung umfasst alle ursprünglichen 474 Requirements, 1.280 Fakten, 243 Regeln, 45 Zahlungsobjekte, 459 gerichteten Relationen, 47 Klassifikationsassertions und 1.653 Anker. Im Ergebnis stehen **1.281 Fakten und 1.652 Anker**; die übrigen Objektzahlen bleiben gleich. Alle bestehenden Requirement-, Fact- und Rule-IDs bleiben erhalten.

Das Ergebnis ist eine maschinelle fachliche Prüfung mit dokumentierten Grenzen. Vorhandene `partial`-Kennzeichnungen bleiben bestehen; alle 47 Assertions bleiben `proposed` und menschlich `not_reviewed`. Eine menschliche oder behördliche Abnahme sowie eine aktuelle Förderzusage werden nicht behauptet.

## 1. Quelle, Identität und Unabhängigkeit

Maßgeblich ist ausschließlich `sources/pdf/doc-supp-he-halm-2020.pdf`, Dokument-ID `doc-supp-he-halm-2020`: **2.030.823 Bytes, 66 physische Seiten**, SHA-256 `e8530993ffa0426021eb27bcc1e55d40f54b6eff4e63e5724dbebdf4dd8f20d9`. Vollständiger Anfang, Inhaltsverzeichnis, Seitenfolge und Dokumentende einschließlich Anlage 13 und Kontakten auf S.66 wurden kontrolliert.

Ausfertigung am 02.11.2020 und Inkrafttreten am Tag nach Verkündung sind getrennte Angaben. Ein genaues Verkündungsdatum ist aus dieser Quelle nicht gesichert. Die Übergangsregel für Altverpflichtungen bleibt erhalten. Spätere HALM2-, Öko- oder Kombinationstabellen wurden nicht rückübertragen.

Das bereitgestellte ZIP wurde auf CRC sowie sämtliche 1.313 enthaltenen Projektdateien gegen `request.json` geprüft. Die vier fachlich abgegrenzten Prüfbereiche erstellten zuerst eigene Quellenübersichten; erst danach folgte der Vergleich mit der Extraktion. Komplexe Tabellen, verbundene Zellen, Leerfelder, Legenden, Formulare und Fußnoten wurden zusätzlich visuell gelesen. Frühere Erfassungsberichte und erwartete Zählwerte waren keine unabhängigen Belege.

Für die Klassifikation wurden die einschlägigen Primärseiten von `doc-supp-csp-methodology` einschließlich Eltern- und Nachbarklassen sowie die mitgelieferten CAPRI-Primärtabellen gelesen. Jeder der 47 Zuordnungsfälle besitzt in der JSON-Prüfliste eine eigene Begründung und Quellenzuordnung.

| Prüfbereich | Requirements | Fakten vorher | Regeln |
|---|---:|---:|---:|
| I/III und Anlagen 1/10 | 89 | 214 | 28 |
| A/B/C und Anlagen 4/6 | 163 | 352 | 37 |
| D/E/G und Anlagen 7/8/11/12/13 | 126 | 380 | 93 |
| H und Anlagen 2/3/5/9 | 96 | 334 | 85 |
| **Eindeutige Gesamtmenge** | **474** | **1.280** | **243** |

## 2. Bestätigte und umgesetzte Korrekturen

### F01 – C.2: falscher Ausschnitt des Öko-Zahlungsbelegs

Der Beleg begann bei Zeichen 46 mitten in der Zahl 150 und erzeugte dadurch scheinbar einen Satz von 50 EUR für C.2a. Der Ökosatz selbst war richtig gespeichert. Nun belegt ausschließlich die tatsächliche 50-EUR-Klausel auf S.12 den Fakt (250–358). Der danach verwaiste breite S.11-Anker wurde entfernt; die präzisen 150-/100-EUR-Anker bleiben bestehen.

**Quelle:** physische PDF-S. 11, 12.

> 50 Euro je Hektar Zwischenfrüchte bei Betrieben, die an dem Förderverfahren ökologischer Landbau teilnehmen,

**Betroffene IDs:** `ann-he-halm2020-8fdf4b3d6f74bb1a8f7f`; `fac-he-halm2020-c2-payment-rates-organic`.

Die unveränderten Einzelanker für 150 und 100 EUR sind `ann-he-halm2020-cce0d6fb4951dfb561a9` und `ann-he-halm2020-ec10b2b3dc9973c8b844`. Der Ökobeleg verweist auf `ann-he-halm2020-7bad09510da9727ae2a6`. Zahlungsbeträge und Einheiten werden nicht geändert.

### F02 – Acht Klassifikationskontexte mit falschem Geltungsbereich

C.1 bezieht Mindestartenanzahl und Leguminosenquote auf die Betriebsackerfläche, nicht den Einzelschlag. B.1-Beibehaltung/Umstellung sind Fördervarianten. D.1–D.3-Mahd ist eine Alternative auf der Verpflichtungsfläche. H.1-C3S1 ist eine gewählte NSL-Option. Der Modellwert branch bezeichnet einen Betriebszweig, getrennt von der AST-Position. Klassen, Alternativkontexte, Einschränkungen, proposed und human=not_reviewed bleiben erhalten.

**Quelle:** physische PDF-S. 8, 9, 10, 17, 18, 54.

> Der Zuwendungsempfänger baut im Verpflichtungszeitraum auf der Ackerfläche des Betriebs jährlich mindestens fünf verschiedene Hauptfruchtarten an.

> Auf mindestens 10 Prozent der Ackerfläche sind Leguminosen oder Leguminosengemenge gemäß Merkblatt zum Gemeinsamen Antrag anzubauen.

> Gefördert wird die Einführung oder Beibehaltung eines ökologischen Anbauverfahrens nach den Vorschriften der Verordnung (EG) Nr. 834/2007.

**Modellgrundlage:** `docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md` definiert `branch` als Betriebszweig, `plot` als Einzelfläche, `variant` als bestimmte Variante und `option` als Zusatzoption. `rule_context.branch` bezeichnet davon getrennt die Position im Regel-AST.

| Assertion-ID | Vorher | Nachher |
|---|---|---|
| `cla-he-halm2020-c1-annual-crop-count-count-jrc-r14` | `plot` | `measure` |
| `cla-he-halm2020-c1-legume-minimum-and-mixtures-area-minimum-jrc-r121` | `plot` | `measure` |
| `cla-he-halm2020-b1-object-organic-framework-jrc-o11` | `branch` | `variant` |
| `cla-he-halm2020-b1-object-organic-framework-jrc-012` | `branch` | `variant` |
| `cla-he-halm2020-d1-annual-use-mow-jrc-g21` | `branch` | `plot` |
| `cla-he-halm2020-d2-annual-use-mow-jrc-g21` | `branch` | `plot` |
| `cla-he-halm2020-d3-annual-use-mow-jrc-g21` | `branch` | `plot` |
| `cla-he-halm2020-h1-nsl-c3-s1-leave-first-jrc-g223` | `branch` | `option` |

Die drei G.2-Zuordnungen zu Rindern, Schafen und Ziegen behalten `branch`: Hier kann der jeweilige Tierhaltungszweig sachgerecht gemeint sein. Eine pauschale Ersetzung aller `branch`-Werte wäre unbegründet.

### F03 – E.1: zu weit gefasstes Pflanzenschutzverbot in der Zusammenfassung

Die Quelle verbietet chemische Pflanzenschutzmittel mit gleichem Bekämpfungsziel. Diese Begrenzung fehlte in der Zusammenfassung; die strukturierten Fakten und Ausnahmeregeln waren bereits korrekt.

**Quelle:** physische PDF-S. 19.

> Es dürfen keine chemischen Pflanzenschutzmittel mit gleichem Bekämpfungsziel eingesetzt werden.

**Betroffene IDs:** `he-2014-halm-e-1-2020`.

### F04 – Acht Zusammenfassungen ohne passenden Sachbeleg

D.1, D.2, D.3, E.1, E.2.1, E.2.2, E.3 und G.2 enthielten operative Zusammenfassungen, deren summary_source_refs nur Überschriften belegten. Nun sind die bereits vorhandenen 28 passenden Sachanker hinterlegt. Bei den übrigen 14 Maßnahmen entspricht die Zusammenfassung dem belegten Titel einschließlich Variantenbezeichnung.

**Quelle:** physische PDF-S. 16, 17, 18, 19, 20, 21, 22, 49, 65.

Die 28 Sachanker wurden einzeln gegen das Original geprüft. Die vorherigen Titelanker bleiben als Titel-/Codebelege erhalten; es werden keine neuen Koordinaten erfunden. Die JSON-Befundliste enthält den Originalwortlaut jedes dieser Sachanker.

**Betroffene IDs:** `he-2014-halm-d-1-2020`; `he-2014-halm-d-2-2020`; `he-2014-halm-d-3-2020`; `he-2014-halm-e-1-2020`; `he-2014-halm-e-2-1-2020`; `he-2014-halm-e-2-2-2020`; `he-2014-halm-e-3-2020`; `he-2014-halm-g-2-2020`.

### F05 – E.3/Anlage 12 B2: Begrünungspflicht und Einsaaterlaubnis vermischt

B2 verlangt Begrünung im Zwischenzeilenbereich der Junganlage vom 15. September bis 15. März und bezeichnet Einsaat ausdrücklich als zulässige Methode. Ein neuer Begrünungsfakt trägt die Pflicht; der vorhandene Einsaatfakt trägt permission/permitted. Die Regel zur organischen Abdeckung bleibt an tatsächliche unzureichende Bodenbedeckung aus Einsaat gebunden. Andere ungenannte Begrünungsmethoden werden damit nicht als erlaubt behauptet.

**Quelle:** physische PDF-S. 62.

> B2. Junganlagen (1. bis 4. Standjahr) sind in der Zeit vom 15. September eines Jahres bis zum 15. März des darauffolgenden Jahres im Zwischenzeilenbereich zu begrünen.

> Zulässig ist die Begrünung durch Einsaat einer Begrünungspflanze oder einer Begrünungspflanzenmischung.

**Betroffene IDs:** `fac-he-halm2020-e3-b2-greening`; `fac-he-halm2020-e3-b2-sown-cover`; `req-he-halm2020-e3-b2`; `rule-he-halm2020-e3-b2-young-cover`.

Der neue Fakt `fac-he-halm2020-e3-b2-greening` belegt exakt den ersten Satz, Zeichen 0–167. Alle 26 Wörter dieses Satzes wurden zusätzlich mit PDF-Wortpositionen und einem frischen Seitenausschnitt kontrolliert. Die beiden bestehenden Regeln bleiben in ihrer Identität erhalten; nur die allgemeine Begrünungsregel erhält den zusätzlich getrennten Pflichtfakt.

## 3. Abdeckung aller 22 Maßnahmen

Die folgende Tabelle zählt Verknüpfungen zu Requirements, Zahlungen und Assertions. **Requirements und Assertions sind wegen Mehrfachzuordnungen nicht additiv**; insbesondere teilen C.3.1a und C.3.1b eine Klassifikationsassertion. Die JSON-Prüfliste enthält die vollständigen eindeutigen ID-Mengen und je Requirement sämtliche endgültigen Fact-/Rule-IDs.

| Code | Maßnahme/Variante | Zugeordnete Requirements | Zahlungen | Assertions |
|---|---|---:|---:|---:|
| A.1 | Erarbeitung von Konzepten | 60 | 3 | 0 |
| A.2 | Umsetzung und Begleitung von Konzepten | 60 | 2 | 0 |
| B.1 | Ökologischer Landbau | 98 | 6 | 2 |
| C.1 | Vielfältige Kulturen im Ackerbau | 89 | 4 | 2 |
| C.2 | Beibehaltung von Zwischenfrüchten über den Winter | 95 | 4 | 1 |
| C.3.1 a | Einjährige Blühstreifen/-flächen – Variante a | 95 | 1 | 1 |
| C.3.1 b | Einjährige Blühstreifen/-flächen – Variante b | 95 | 1 | 1 |
| C.3.2 | Mehrjährige Blühstreifen/-flächen | 104 | 1 | 1 |
| C.3.3 | Gewässer-/Erosionsschutzstreifen | 94 | 1 | 0 |
| C.3.4 | Ackerrandstreifen | 91 | 1 | 0 |
| C.3.5 a | Ackerwildkrautflächen – Späte Bodenbearbeitung | 90 | 1 | 0 |
| C.3.5 b | Ackerwildkrautflächen – Lichtstreifen | 90 | 1 | 0 |
| D.1 | Grünlandextensivierung | 91 | 1 | 3 |
| D.2 | Bodenbrüterschutz | 88 | 1 | 3 |
| D.3 | Kennartennachweis | 89 | 3 | 6 |
| E.1 | Pheromoneinsatz im Weinbau | 78 | 1 | 1 |
| E.2.1 | Erhaltung von Streuobstbeständen – Erhaltungsschnitt | 88 | 1 | 1 |
| E.2.2 | Erhaltung von Streuobstbeständen – Nachpflanzung | 98 | 2 | 1 |
| E.3 | Erhaltung des Weinbaus in Steillagen | 117 | 3 | 1 |
| G.2 | Tiergenetische Ressourcen | 86 | 3 | 4 |
| H.1 | Naturschutzfachliche Sonderleistungen auf Grünland | 110 | 3 | 20 |
| H.2 | Arten- und Biotopschutz im Offenland | 72 | 1 | 0 |

C.3.1a/b, C.3.5a/b sowie E.2.1/E.2.2 bleiben getrennte Editionen. Öko-Kulturgruppen, D.3-Kennartenstufen, E.3-Hangstufen, G.2-Tiergruppen und H.1-NSL-Bausteine bleiben innerhalb ihrer jeweiligen Maßnahme modelliert. Die unbelegten/unbesetzten Verfahren B.2, F und G.1 erzeugen keine neuen Maßnahmen.

Alle 474 Anwendbarkeitszuweisungen wurden mit den Maßnahmelisten in beiden Richtungen verglichen. Tatsächlich gibt es **42 faktinterne `applies_to`-Zuordnungen**: 38 aus I/III, zwei Deckel der Anlage-3-Legende und zwei C.3.1-Zahlungsvarianten. Die im Auftrag besonders hervorgehobene gemeinsame Teilmenge umfasst somit 40; beide zusätzlichen C.3.1-Zuweisungen sind ebenfalls geprüft. G.2 erbt keine sachfremde FNN-/Schlagpflicht aus gemeinsamen Nachweiskontexten.

## 4. Zahlungen, Relationen und sämtliche Anlagen

Alle 45 Zahlungsobjekte wurden hinsichtlich Betrag oder Höchstbetrag, Einheit, Bezugsgröße, Kultur-/Tiergruppe und zeitlicher Phase am Original geprüft. Kostenförderung in A.1/A.2 bleibt Kostenförderung; B.1-Kontrollzuschlag hat genau einen Betriebsdeckel; E.2.2 trennt Pflanzjahr und Folgejahre; E.3 und H.2 enthalten Höchstbeträge beziehungsweise individuelle Kalkulationen. Keine neue Zahlung und kein neuer Förderbetrag wurde eingeführt.

| Anlage | Vollständiger Prüfgegenstand und Ergebnis |
|---|---|
| 1 | 51 Rechtsverweise als Verweisbestand; externe Rechtsakte nicht vollständig mitgeprüft. |
| 2 | 33 Kontext-/Auswahlrequirements, darunter 30 ausdrücklich mit Mittelknappheit verknüpfte Auswahlregeln. |
| 3 | Alle 441 gerichteten Zellen aus 21 Quellachsen: 124 Plus, 178 Minus, 92 Ab, 20 Zeichen „1“, vier weiße Felder und 23 Schraffuren. |
| 4 | Vollständiges leeres Ökokontrollformular, Felder, Fußnoten und Nachweisreichweite. |
| 5 | Alle 288 Zellen der 24×12-Matrix: 70 Auswahlmarkierungen, ein Ausschluss, 217 leere Felder; H.1-Kulissen nur bedingt aus D.1/D.2 übernommen. |
| 6a | Alle 45 Artenpaare und Zusammensetzungsangaben. |
| 6b | Neun Kulturarten und 110 Wildpflanzeneinträge (28/52/30 je Quellseite). |
| 6c | 23 Rezeptspalten, 257 Komponentenfelder (49 befüllt, 208 leer) und 23 Saatmengen, einschließlich Ploidie-/Grundmischungsbezug. |
| 6d | 23 Einträge in den Gruppen 11/8/4, zehn gedruckte Leerzellen und Beispielmischung. |
| 7 | 31 Kennartenzeilen, vollständige Transektmethode, jährlicher Nachweis, Dokumentation und Formularseiten. |
| 8 | 337 gedruckte Einträge: 200 Apfel, 40 Birne, fünf Quitte, zwei Walnuss, 37 Pflaumengruppe, 40 Kirsche, 13 Sonstige; Dubletten/Zusammenziehungen erhalten. |
| 9 | 18 operative NSL-Zellen, 18 Kurzbezeichnungszellen mit 24 Bezeichnungen, 39 Biotop-/LRT-Zeilen, 26 FFH- und 19 Vogelartenzeilen. |
| 10 | Sämtliche Definitionen einschließlich originaler Druck-/Klammerauffälligkeiten. |
| 11 | Alle 13 Zeilen, 22 Zahlenwerte und vier leere RGV-Felder; Leerheit ist kein Nullwert. |
| 12 | Sämtliche umweltschonenden Weinbaugrundsätze, Fristen, Bedingungen und Ausnahmen; B2 gezielt korrigiert. |
| 13 | Alle fünf Rassen, Tierrollen, Zuchtbuchabteilungen, Anerkennung, Programme und Kontaktangaben; vollständiges Dokumentende. |

Die 441 Quellzellen sind nach der tatsächlichen Maßnahmengranularität auf **458 Matrixrelationen** abgebildet; hinzu kommt die einseitige E.2.2→E.2.1-Voraussetzung. Sämtliche **459 Relationen** wurden nach Richtung, Symbol, Legende, Fläche/Betrieb, Ankergeometrie und Zahlungsfilter geprüft. Schraffuren erzeugen keine Selbstrelationen. Vier widersprüchliche Richtungen bleiben offen; aus paarweisen Plusfeldern folgt keine Dreifachfreigabe.

Zusätzlich wurden 287 gezielte Aufrufe der bestehenden Zahlungs-Kombinationsfunktion mit den tatsächlichen Zahlungsobjekten ausgeführt. Alle erwarteten Werte beziehungsweise Ablehnungen/Unbestimmtheiten stimmen. Kulturgruppen- und Phasenfilter verhindern etwa, dass eine Dauerkulturprämie mit einem Acker-Blühstreifen oder Pflanzjahr und Folgejahr unzulässig zusammengezählt werden. Dies war eine Funktionsprüfung, kein Browser- oder UI-Test.

## 5. Beibehaltene Grenzen und offene Quellenfragen

- **L01 (PDF-S. 36, 37):** C.3.4 zu C.3.5a/b zeigt weiße Verbotsfelder für denselben Betrieb; die Rückrichtungen zeigen Minus und erlauben denselben Betrieb. Die vier gerichteten Relationen bleiben unresolved/conditional/not_determined. Dieselbe Fläche ist in beiden Lesarten ausgeschlossen.

- **L02 (PDF-S. 9, 38):** B.1-Haupttext knüpft die Vorlage von Auswertungsschreiben an bestimmte Kontrollanlässe; Anlage 4 verlangt die unverzügliche Vorlage in jedem Fall. Beide Aussagen bleiben getrennt erhalten; keine unbelegte Vorrangentscheidung.

- **L03:** Parzellenscharfe historische HALM-Layer, GA-Merkblätter und Nutzungscodes, konkrete Bescheide, beantragte NSL-Auswahl, Genehmigungen und Nachweise bleiben externe oder individuelle Voraussetzungen. Die allgemeine Richtlinie beweist deren Erfüllung nicht.

- **L04 (PDF-S. 29, 30, 45, 61):** Anlage 1 enthält 51 Rechtsverweise, keine vollständig geprüften externen Rechtsakte. Der separat genannte LLH-Saatgutrahmen 2014–2015 sowie externe Zulassungen oder Nährstofftabellen wurden nicht vollständig beschafft. Vorliegende Tabellen/Verweisbedingungen sind geprüft; zusätzliche fremde Inhalte werden nicht behauptet.

- **L05 (PDF-S. 8, 9):** B.1 gilt im historischen Rahmen EG 834/2007. Die JRC-O1X-Primärdefinition bezieht sich auf EU 2018/848. Die Zuordnungen zu Beibehaltung und Einführung bleiben deshalb ausdrücklich qualified; keine Rückübertragung späterer Ökopflichten.

- **L06 (PDF-S. 14, 26, 34, 49, 54, 58, 60):** Originale Druck-/Verweisauffälligkeiten, der offene B.1-Gemüsegruppenwechsel, die Formulierung zum C.3.2-Schröpfschnitt, der H.2-Ausnahmeverweis im Erweiterungskontext, >45v% in der Auswahlrangfolge und die undatierte NSL-Zelle C5S3 bleiben erhalten. Keine eigenmächtige logische oder zeitliche Harmonisierung.

- **L07 (PDF-S. 36, 37, 39, 42, 43, 44, 45, 46, 47, 52, 53, 61):** Schraffuren ohne Legendenbedeutung erzeugen keine Freigabe; leere Kulissen-/Rezeptfelder und vier leere RGV-Zellen werden nicht zu Zulassungen, Saatanteilen oder Nullwerten. Gedruckte Sortendubletten und zusammengezogene Namen bleiben als gedruckte Einträge erhalten.

- **L08 (PDF-S. 62):** Die B2-Korrektur trennt ausdrückliche Pflicht und Erlaubnis. Sie behauptet keine Genehmigung weiterer ungenannter Begrünungsmethoden. Die zusätzliche organische Abdeckung setzt tatsächliche unzureichende Einsaatwirkung voraus.

## 6. Technische Verifikation und Abgrenzung vorhandener Fehler

| Prüfung | Ergebnis |
|---|---|
| ZIP/Exportidentität | CRC korrekt; alle 1.313 ursprünglichen Projektdateien vor Bearbeitung gegen Request-Hashes und Größen geprüft. |
| Vorhandene Tests | 230 Tests in 17 Modulen: 226 bestanden, drei bestehende Fehlschläge und ein bestehender Fehler; Vorher-/Nachher-Ergebnisse identisch. |
| Schema | 97 bereits vorhandene Fehler unverändert; **kein Fehler im Hessen-HALM-2020-Zielbestand**. |
| Katalog/PDF-Check | Exit 1; endgültige 275 Meldungszeilen bytegleich zum Baseline-Log. Keine neue Zielmeldung. |
| Originalbelege | Alle 1.653 Ausgangsanker und nach Bereinigung 1.652 verbleibenden Anker geprüft; 33.178 ursprüngliche bzw. 33.149 endgültige Wortpositionsreferenzen, einschließlich Worttext und Geometrie. |
| Evidenz/Fingerprints | 1.551 endgültige Evidenzspannen und 590 Requirement-Quellsegmente stimmen; alle Textfingerprints gültig. |
| Visuelle Leeranker | Fünf: vier weiße Matrixzellen und weißes Legendenfeld visuell bestätigt. |
| Wortgrenzsignale | Fehlerhafter C.2-Treffer behoben; zwei verbleibende NSL-Treffer enden korrekt vor hochgestellter Fußnotenziffer in „Fläche1“. |
| Textheuristik | Alle 474 Zielrequirements analysiert; 74 Signale in 67 Requirements einzeln am Original beurteilt. Keine pauschale Zerlegung nach Länge. |
| Zahlungsprojektion | 287 gezielte Berechnungsfälle korrekt; keine Selbstrelationen. |
| Nach Ankerbereinigung | Alle Originalanker/Spannen und Katalogreferenzen erneut geprüft; zusätzlich sechs bestehende Referenztests bestanden. |
| Änderungsumfang | Elf kanonische Dateien geändert, zwei neue Prüfberichte; die übrigen 1.302 exportierten Projektdateien byteidentisch. |

Die drei bestehenden Testfehlschläge betreffen eine Reihenfolgeabweichung des allgemeinen Fachvokabulars, 92 `null`-Faktverweise fremder Klassifikationsassertions und den globalen Quellenprüfstatus. Der bestehende Testfehler betrifft die absichtlich nicht beigelegte Thüringen-KULAP-PDF. Die übrigen fünf Schemafehler betreffen wiederholte Quellverweise außerhalb des Zielbestands. Diese Probleme wurden nicht durch Änderungen an anderen Ländern, Werkzeugen oder Schemas verdeckt.

Nicht ausgeführt wurden Browser-/Endnutzerprüfungen, Windows/WPF, Windows PowerShell 5.1, WebView2 sowie Shell-/Clipboard-Integration der Zielanwendung. Die historischen Original-PDFs und bisherigen Erfassungsberichte bleiben unverändert. Keine Commits, Tags oder Veröffentlichungen wurden ausgeführt.

## 7. Inhalt des Antwortpatches und maschinenlesbarer Prüfnachweis

Der SCE-Antwortpatch enthält ausschließlich die bestätigten Änderungen in `data/requirements.json`, `data/classification_assertions.json`, `data/annotations.json`, den acht betroffenen Maßnahmendateien sowie diese beiden neuen Berichte. Vorhandene Dateien werden als überprüfbare Unified-Diffs, die neuen Berichte als Dateien geliefert. Der mitgelieferte Builder, Request und Patchvertrag bleiben unverändert; Format ist ZIP/Deflate, Stufe 6.

Die begleitende Datei `HE_HALM_2020_ZWEITPRUEFUNG_2026-12-14.json` ist vollständig und eigenständig: Sie enthält die eindeutige Prüfliste aller 474 Requirements mit endgültigen Fact-/Rule-IDs und Einzelentscheidungen, alle 22 Maßnahmen, 45 Zahlungen, 459 Relationen, 47 Assertions, 66 Seiten, 42 faktinternen Zuordnungen, 67 Heuristikentscheidungen sowie die vollständigen unabhängig erfassten Tabellen-/Listenregister und konkreten Vorher-/Nachher-Änderungen. Temporäre Zwischenprotokolle sind für die Nachprüfung nicht erforderlich.

**Commit-Vorschlag:** `fix(data): correct independently reviewed Hessen HALM 2020 evidence and contexts`
