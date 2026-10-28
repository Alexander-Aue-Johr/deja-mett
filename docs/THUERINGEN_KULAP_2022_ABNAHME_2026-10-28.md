# Thüringen KULAP 2022 – Schließung der offenen Abnahmelücken

Prüfstand: **28.10.2026**. Gegenstand: Richtlinie vom **21.12.2022**, Erstveröffentlichung **ThürStAnz 6/2023, S. 299–354**. Alle nachstehenden Seitenzahlen bezeichnen die **56 physischen PDF-Seiten**, nicht die gedruckten Amtsblattseiten. Die Änderung vom 14.05.2024 ist ausgeschlossen.

## 1. Ergebnis und Prüfentscheidung

Die im Bericht vom 23.10.2026 offenen Anlagenprüfungen wurden für **Anlagen 3–13, PDF-S. 24–56**, anhand des Originals abgeschlossen: fachlich relevante Tabellenzellen, Zeilen, Überschriften, Legenden und Fußnoten wurden gelesen und gegen die Daten geprüft. Dazu kommen die Klassifikationsprüfung aller **20 Maßnahmen in vier Systemen** sowie gezielte gemeinsame Regeln und Grenzfälle des Hauptteils. Belegte Auslassungen und Fehlzuordnungen sind im beigefügten Patch korrigiert. Mehrdeutige Quellen und Grenzen des vorhandenen Datenmodells bleiben ausdrücklich sichtbar.

Das ist **keine vorbehaltlose Vollabnahme aller Einzelklauseln der 56 Seiten**. Zwölf im Inventar abgegrenzte Restbereiche des Hauptteils sind gelesen, aber in dieser Runde nicht vollständig erneut gegen alle Daten und Regelverknüpfungen abgeglichen. Auch die vollständige Anlagenlektüre löst weder widersprüchliche Originalangaben noch fehlende externe Definitionen auf. Menschliche oder behördliche Freigaben wurden nicht behauptet oder eingetragen.

Die dauerhaften Prüfunterlagen sind:

- [Abnahmeinventar](THUERINGEN_KULAP_2022_ABNAHMEINVENTAR_2026-10-28.json): sämtliche 2.663 Prüfeinheiten, genaue Quellenorte, betroffene Daten-IDs, Vorher-/Nachstatus und 29 dokumentierte Befunde.
- [Klassifikationsentscheidungen](THUERINGEN_KULAP_2022_KLASSIFIKATIONEN_2026-10-28.md): lesbare Tabelle aller 20 × 4 Entscheidungen einschließlich begründeter Nichtzuordnungen.
- [Prüfnachweise](THUERINGEN_KULAP_2022_PRUEFNACHWEISE_2026-10-28.json): ausgeführte Prüfungen, Logs, SQL-Ergebnisse, Datenänderungen und gesicherte Vorher-Datensätze.
- [Ausgangsbericht](THUERINGEN_KULAP_2022_UNABHAENGIGE_ABNAHME_2026-10-23.md): unverändert als historischer Prüfstand erhalten.

## 2. Quellenbasis und Vorgehen

Maßgeblich ist ausschließlich [die gelieferte Erstfassungs-PDF](../sources/pdf/doc-th-kulap-2022-erstfassung-2023.pdf), Dokument-ID `doc-th-kulap-2022-erstfassung-2023`, 694.693 Bytes, SHA-256:

`382afb0b241122f5304adc61b61e5ca03017e4843c35488b97f52dab3fbefaf8`

Der aktuelle SCE-Auftrag hat die Kennung `9fac8838690949ae8c8ee824b6a3a602`; Projektkennung `a8ebfc51160ca009dd2890d791f45ba6`. Der Export enthält 1.276 Dateien mit Inhalt und 353 ausgelassene Dateiinhalte. Die tatsächlich exportierten Bytes wurden als Ausgangsstand gesichert und gegen die Auftragshashes geprüft. Auslassungen wurden nicht als Löschauftrag interpretiert. Die Quell-PDF, generierte PDF-/Webdaten und nicht exportierte Inhalte wurden nicht verändert oder ersetzt.

Die Prüfeinheiten wurden aus Seitenbild, Spalten, Tabellenzeilen und Zellen der Quelle gewonnen. Erst anschließend erfolgte der Vergleich mit Anforderungen, Fakten, Regeln, Maßnahmelinks, Anwendbarkeit, Relationen und Klassifikationen. Vorhandene Tests, Review-Labels und SQL-Zahlen dienten als Such- und Prüfhilfen; sie wurden nicht als Ersatz für Quellenbelege verwendet. Bei mehrdeutiger Extraktion wurde das gerenderte Original geprüft. Die Artenlisten und Matrixmarkierungen wurden einschließlich leerer oder grauer Felder berücksichtigt.

`read=true` bedeutet Quellenlektüre. `compared=true` bedeutet den Abgleich der jeweils konkret beschriebenen Einheit mit den Daten. Die Felder `status_before` und `status_after` unterscheiden den vor Korrektur gesicherten Befund vom integrierten Ergebnis. Vollständige Tabellenabschriften sind eine bewusste Abbildung, wenn eine zusätzliche atomare Pflicht oder eine automatische Entscheidung fachlich nicht gerechtfertigt wäre.

### Inventarstatus

| Status | Vor Korrektur | Nach Integration |
|---|---:|---:|
| korrekt erfasst | 768 | 1.569 |
| fehlt | 1.364 | 0 |
| fehlerhaft | 89 | 0 |
| bewusst nur textlich erfasst | 376 | 1.006 |
| unklar | 54 | 76 |
| ungeprüft | 12 | 12 |
| **Summe** | **2.663** | **2.663** |

Von diesen Einheiten sind **2.651 abgeglichen**; zwölf sind ausschließlich gelesen. Die Zahlen zählen Prüfperspektiven, darunter gerichtete Matrixzellen und Klassifikationsentscheidungen. Sie sind weder die Anzahl rechtlicher Pflichten noch eine Qualitätsquote. Der Anstieg unklarer Einheiten entsteht unter anderem dadurch, dass bislang fehlende Matrixbezüge nach Prüfung als ausdrücklich unaufgelöst erfasst wurden. Null verbleibende Einheiten mit Status „fehlt“ oder „fehlerhaft“ bezeichnet nur die konkret abgeglichenen und behandelten Befunde dieses Inventars; daraus folgt keine Fehlerfreiheit der ungeprüften Restbereiche.

## 3. Geschlossene Anlagenlücken

| Quelle | Tatsächlich abgeglichener Umfang | Ergebnis und verbleibende Grenze |
|---|---|---|
| Anlage 3, S. 24–25 | **729** KULAP-/ÖL-Zellen einer 27 × 27-Matrix; beide Richtungen, Köpfe, Graufelder, Zeichen und sämtliche Fußnoten | 338 zusätzliche Paarrelationen; davon 13 wegen K/K1/K2 ausdrücklich unaufgelöst. Zulässigkeit und Zahlung bleiben getrennt. ÖL-Quellvarianten werden zusätzlich vollständig als Tabellentext erhalten. |
| Anlage 3, S. 26–27 | **250** ÖR-Zellen einer 25 × 10-Matrix einschließlich Legende und Sonderfällen | Flächen-/Variantenbezug und Zahlungsvorbehalte geprüft; kein allgemeiner Summenrechner. Gedrucktes „S-Schlagteilung“ ist anhand des eindeutigen Sachbezugs als SG eingeordnet, der Originalwortlaut bleibt erhalten. |
| Anlage 4, S. 28–29 | **400 gerichtete Wechselzellen**, sämtliche Nummern und Laufzeit-/Genehmigungsbedingungen | Vollständige Tabelle im bestehenden Quellenkontext ergänzt. Leere Felder werden nicht zu allgemeinen Verboten umgedeutet. F1-Wechseleintrag auf die richtige Nr. 2 korrigiert. |
| Anlage 5, S. 30 | Sieben GAK-Korrespondenzen einschließlich Tabellenkopf | Konkrete Entsprechungen ergänzt; keine rechtliche Nachfolge behauptet. |
| Anlage 6, S. 31 | K1: 18 Tier-/Alterszeilen mit **31 ausgefüllten Faktoren**, fünf leeren RGV-Feldern; getrennte H-Tabelle | GVE/RGV und Produktionseinheiten bleiben getrennt. K1-Faktoren dienen Auswahlprioritäten; der bereits richtige H-Faktor 0,15 für Schafe/Ziegen über zehn Monate wurde bestätigt. |
| Anlage 7, S. 32–41 | Sämtliche B2a-, B- und U-Mischungszeilen, Werte, Alternativ-/Zusatzarten und Fußnoten | Vorhandene Tabellen umfassend gegengeprüft. B2a: zwölf Arten, Summe 100 %, 50 kg/ha als Empfehlung. B-Grundtabellen: 28/30/29/28/26 Zeilen, Diasporensummen 586/700/736/734/648. U-Tabellen: 13/14/46/45 Zeilen. Der Widerspruch 25/26 bleibt offen. |
| Anlage 8, S. 42 | Alle **42 nummerierten Kennartenzeilen**, beide X-Spalten und Standortüberschriften | K1/Liste A enthält **30**, K2/Liste B **42** Zeilen. Zwölf Zeilen sind ausschließlich Liste B zugeordnet. Gruppen mit mehreren Artenbeispielen bleiben eine nummerierte Zeile. |
| Anlage 9, S. 43–45 | Definitionen, Bedingungen und ÖL-Abschnitte einschließlich der bereits 23.10. ergänzten Anforderungen | Sieben fehlende Definitionskontexte ergänzt, vorhandene Definitionen sachgerecht zugänglich gemacht; strikte Grenzen und ÖL-Ausnahmen geprüft. Keine neue allgemeine Bewirtschaftungspflicht aus einer Definition. |
| Anlage 10, S. 46–47 | Alle **74 SG-Kulturzeilen**, Codes und Gruppenbezüge | Bestehende Zuordnung bestätigt; die Liste ist eine Wahl-/Gruppierungsgrundlage, kein gleichzeitiger Anbauauftrag. |
| Anlage 11, S. 48–52 | Alle **174 E-Kulturzeilen**, Gruppen, Bedingungen und Fußnoten | Bestehende kulturabhängige Berechnungs-/Wahlkontexte bestätigt; keine Gleichsetzung des E1-Schlags mit dem E2-Betriebsbezug. |
| Anlage 12, S. 53–54 | Überschriften, vier Ackerangaben, neun Grünlandangaben, fünf Weideverfahren- und neun Tierartencodes | Dokumentationsreichweite korrigiert. Codes beschreiben tatsächliche Vorgänge; sie erzeugen keine Tierhaltung, Düngung oder PSM-Anwendung. E-/ÖL-Formularreichweite bleibt teilweise offen. |
| Anlage 13, S. 55–56; Ausnahmen S. 8 | Acht Begriffsdefinitionen, Wiederholung, Stufenanpassung, fünf Stufen, Begrenzungen und Rückforderung sowie die drei Ausnahmewege | Vorhandene Mechanik bestätigt; Stufe-5-Gesamtbetriebsregel bleibt auf SG/E2/ÖL1/ÖL2 begrenzt. Der erwähnte externe TMIL-Erlass mit Einzelfallbewertung ist nicht Bestandteil der PDF und wird nicht rekonstruiert. |

Die Gruppen umfassen 1.544 Einheiten für Anlagen 3–6, 741 für Anlagen 7–11 einschließlich des ergänzend geprüften ÖL-Kulturenabsatzes auf S. 4 und 62 für Anlagen 12–13 einschließlich Sanktionsausnahmen auf S. 8. Klassifikationen und Haupttextgrenzfälle sind zusätzlich und gesondert gezählt. Die genaue Zell-/Zeilenlokalisierung und jede betroffene ID stehen im Inventar.

## 4. Wesentliche Befunde: Ausgangszustand, Wirkung und Korrektur

### 4.1 Kombinationen, Wechsel und Tierfaktoren – A36-F1 bis A36-F7

**Vorher** gab es 138 ausgehende Thüringen-Relationen aus B/ST/R/U. Für später ergänzte Familien fehlten entsprechende Paarbelege. Die vollständige gerichtete Wechselmatrix war aus dem gemeinsamen Anlage-4-Text ausgelassen; S. 30 war lediglich über das Anlagenverzeichnis, nicht über ihre konkreten GAK-Zeilen vertreten. Die K1-Prioritätswerte waren gespeichert, der zugehörige Mehrartenschlüssel fehlte. Diese Lücken beeinträchtigten Nachprüfbarkeit und Such-/Kombinationsdarstellung. Quellen: S. 24–31.

**Korrigiert** wurden die im bestehenden Modell eindeutig darstellbaren Paarbeziehungen, Tabellenkontexte und Faktoren. Für die KULAP-Matrix wurde die Übereinstimmung der beiden Richtungen tatsächlich an allen Zellen überprüft. Sie wurde nicht vorausgesetzt. Die Wechselmatrix bleibt gerichtet: M11 → W12 ist beispielsweise markiert, der umgekehrte Weg nicht. `req-th-anlage-4-massnahmenwechsel-2023` enthält jetzt die vollständige Tabelle mit ihren besonderen UNB-, Antrags- und Laufzeitbedingungen. Der spezialisierte F1-Eintrag `req-th-p01-f1-massnahmenwechsel-f2-f3-2023` verweist nun auf Nr. 2, während sein früherer Text ausschließlich den anderen ÖL-Wechsel nach Nr. 1 enthielt.

Ein Pluszeichen ist keine pauschale additive Zahlungszusage. Die F2-Blühteilflächen, die BE-Grundförderung und der Ersatz einer Zahlung durch ÖL bleiben bedingt. Für die genaue Zahlung auf der F2-Blühteilfläche bei Kombination mit externem Pflanzenschutz-Erschwernisausgleich ergibt sich aus Fußnote #1 keine hinreichend konkrete Bestimmung; dieser Teil bleibt `not_determined` (A36-F7).

Die Quellenüberschrift der K-Zeile nennt „K1 … 6 bzw. 8 Kennarten“, der Spaltenkopf dagegen „K … 6 bzw. 8 Kennarten“. Die 13 neuen betroffenen K-Paare bleiben deshalb `unresolved`, der K-Tabellenkontext `reviewed_ambiguous`. Für ausgehende ÖL-Varianten fehlt im bestehenden Relationsmodell eine interpretierte Quellvariantenstruktur. Vollständige Quellenabschriften erhalten diese Aussagen, ohne sie auf eine gesamte ÖL-Familie zu verallgemeinern (A36-F2).

Die 31 K1-Faktorwerte stehen im vorhandenen Prioritätskontext `req-th-p02-k-17-2023`. Fünf leere RGV-Felder bleiben leer. Werte je Produktionseinheit werden nicht in Werte je Einzeltier umgerechnet. Die getrennte H-Bedingung wird weder auf K1 übertragen noch aus K1 eine H-/K2-Besatzpflicht abgeleitet (A36-F6).

### 4.2 F1-/F2-/F3-Quelltexte und Dokumentation – ROOT-01

**Vorher** enthielt `req-th-p01-f1-guelle-2023` einen Dokumentationsrest und den Beginn eines anderen Abschnitts; das tatsächliche Gülle-/Jaucheverbot stand im Stoppelruheeintrag. Bei F3 war die Bewirtschaftungsruhe unter der Wechselhälfte eingeordnet, während der Ruhe-Eintrag Dokumentation enthielt. F2-Dokumentation war ein dupliziertes Schlussfragment. Der F3-Ansaattext enthielt bereits den unvollständigen Anfang der Folgepflicht. Quellen: S. 22, F1 Nr. 2–5 und F2 Nr. 7–9; S. 23, F3 Nr. 1–6.

**Korrigiert** wurden die Textgrenzen, Originalzeilenanker und Belegspannen unter Erhalt der fachlich passenden stabilen IDs. F1 Nr. 4 bezeichnet jetzt tatsächlich den Verzicht auf Gülle/Jauche. F3 Nr. 5 erhält das jährlich über den Jahreswechsel laufende Ruhefenster **21. April bis 31. Januar**. Der Teilumbruch nach Nr. 4 bleibt gesondert mit 40–60 % und seinem Jahresbezug erhalten. F1 Nr. 5, F2 Nr. 9 und F3 Nr. 6 sind jeweils vollständig und ohne doppelte Dokumentationspflicht vertreten.

Sieben danach unbenutzte, falsch begrenzte Annotationen wurden durch präzise neue Zeilenanker ersetzt. Es wurden keine Quelldateien gelöscht. Die Prüfnachweise sichern die alten Annotationsdatensätze und betroffenen Anforderungen.

### 4.3 Gemeinsame Geltung, Alternativen und jährlicher Umfang – ROOT-02 bis ROOT-04, AP-01 bis AP-03

**UNB-Leistungsparameter (ROOT-02, S. 6 Nr. 7.3.2):** Der zu enge frühere B/ST/U-Kreis wurde im Fakt `fact-th-unb-leistungsparameter-b-st-u-2023` auf **B/RA/ST/U/M/W/H/BE/G/S** korrigiert. Die im Original von diesem Schritt ausgenommenen R/F1/F2/F3/K2 erhalten daraus keine allgemeine Registerparameterpflicht. Ihre mögliche oder erforderliche UNB-Beteiligung in anderen Schritten bleibt getrennt. K1 wird nicht in die allgemeine K2-Vorabstimmung einbezogen.

**Flächenaktivität (ROOT-03, S. 4 Nr. 6.3):** Die besondere Behandlung von Blüh-/Schonflächen muss B/ST/F3 sowie die Blühkomponente von F2 erfassen. Der allgemeine Aktivitäts-/Terminpfad gilt bei F2 nur für die übrige Fläche. Die alternative Spezialregel wurde nicht zu einer kumulativen Zusatzpflicht gemacht. Der abgebrochene ÖL-Satzanfang wurde aus diesem allgemeinen Text entfernt und in den vollständigen eigenen ÖL-Kontext überführt.

**Hauptfruchtstellung (ROOT-04, S. 3 Nr. 4):** Der vorhandene Quellenkontext wurde auch F1/F2/F3 und ÖL1/ÖL2 zugänglich gemacht. Sein **1. Juni bis 15. Juli** betreffender Teil-2-Bezug wird nicht als allgemeines Datum aller Maßnahmen formalisiert. Die übrige kulturbezogene Definition bleibt im Originaltext abgrenzbar.

**K2-Alternative (AP-01, S. 20 K Nr. 2a):** `req-th-p02-k-04-2023` war als kumulative Kulissen-/UNB-Pflicht strukturiert. Der Originalsatz nennt dagegen ausdrücklich die Alternative **(Kulissenbezug bei Antragstellung und UNB-Förderwürdigkeit) oder UNB-Förderwürdigkeit**. Diese im Wortlaut redundante Alternative ist erhalten; daraus entsteht keine automatische Förderzusage. Auch die Bedingung von `pay-th-p02-k2-2023` wurde entsprechend berichtigt. Die Zahlungssätze bleiben unverändert, K1 bleibt getrennt.

**RA-/F1-Flächenwechsel (AP-02, S. 5 Nr. 6.9, S. 12 RA Nr. 2c, S. 22 F1 Nr. 2c):** Das allgemeine Austauschverbot verdeckte in strukturierter Form die bereits textlich vorhandenen Spezialausnahmen. Der bestehende gemeinsame Eintrag enthält jetzt eine eng familiengebundene Ausnahmeregel: RA verlangt die neue UNB-Abstimmung, F1 die UNB-Zustimmung. Die Ausnahme wird auf keine andere Familie übertragen; eine zweite allgemeine Anforderung wurde nicht angelegt.

**Jährlicher Flächenumfang (AP-03, S. 5 Nr. 6.9 Absätze 2–4):** Drei vollständige Absätze fehlten sowohl in Anforderungstexten als auch in Annotationen. Ergänzt wurden getrennte Kontexte für SG/E2, für ÖL1/ÖL2 und für die ÖL-Reihenfolge bei Überschreitung des bewilligten Umfangs. Bis einschließlich **15 %** Unterschreitung liegt die genannte Grenze vor; erst **mehr als 15 %** löst die bezeichnete Anpassung an die im Auszahlungsantrag beantragte Fläche aus. Bei ÖL ist die bewilligte **Gesamtzahl der Maßnahmenhektare** über die Kulturgruppen maßgeblich. Bei Überschreitung mit unterschiedlichen Beihilfesätzen nennt die Quelle die Flächen mit dem **geringsten Satz** als nicht beihilfeberechtigt. Der Vorbehalt von Nr. 1.3 bei höherer jährlicher Auszahlung bleibt vollständig textlich erhalten. Keine dieser Regeln verspricht automatisch eine Zahlung.

### 4.4 UNB-Fortsetzung und notwendige Ausnahmebedingungen – UNB-C1 bis UNB-C4

Die Prüfung der Fortsetzung von Nr. 7.3.2 auf **S. 6 rechts unten und S. 7 links oben** ergab vier weitere konkrete Befunde:

| Befund | Vorher und fachliche Wirkung | Integrierte Korrektur |
|---|---|---|
| UNB-C1 | Beweidungsberatung nur ST/U zugänglich; fremder Anfang „Des“ im Schluss des Absatzes | Bedingt ST/U/M/W/H/BE/G/K, bei K ausschließlich **K2**. Bei M nur zulässige Schonflächen-/Nachbeweidung; BE nur mit der gewählten M-/W-/H-Grundmaßnahme. Satzgrenze und Annotation korrigiert. Keine Tierhaltungs- oder Beweidungspflicht. |
| UNB-C2 | Vollständiger Satz zu Naturschutzkonzept/Fachplanung fehlte | Neuer Quellenkontext `req-th-audit-unb-naturschutzkonzept-teil2-2023`, ausschließlich **F1/F2/F3/S**. Konzept **oder** entsprechende Fachplanung und GAK-Verweis erhalten; keine erfundene zusätzliche Vorlagepflicht. |
| UNB-C3 | Ausnahmsweise Parameteränderung nur B/ST/U zugeordnet | Kreis **B/RA/ST/U/M/W/H/BE/G/S**, nur tatsächlich vereinbarte Parameter und vorgegebene Optionen; Wirkung erst im **nächsten Verpflichtungsjahr**. |
| UNB-C4 | UNB-Genehmigung, Anzeige und zehn Tage führten in einer hinreichenden Regel zur Erlaubnis | `rule-th-ausnahme-voraussetzungen-2023` bildet jetzt die **notwendige** Richtung ab: Durchführung setzt den maßnahmengleichen genehmigungsfähigen Anlage-2-Tatbestand, PORTIA-Antrag, UNB-Genehmigung, Anzeigeeingang und mindestens zehn Tage ab diesem Eingang voraus. Kein automatisches Abweichungsrecht. |

Die bereits richtigen Werte **10 Tage**, `gte` und der Bezug auf den Eingang der Anzeige bei der Bewilligungsbehörde wurden bei UNB-C4 nicht geändert. Korrigiert wurde die logische Wirkung der Regel. Das Verhältnis der allgemeinen F2-Ausnahme im Registerschritt zur besonderen F2-Leistungsparameterstelle auf S. 22 bleibt gesondert offen.

### 4.5 Kennarten, Definitionen und ÖL-Kulturen – A7-11-F1 bis A7-11-F4

Auf S. 42 fehlte der konkrete Kennartenkatalog trotz vorhandener Verweise. `req-th-audit-kennartenkatalog-anlage8-2023` enthält jetzt die Originaltabelle und zwei Variantenlisten. Die ausschließlich in K2/Liste B markierten Nummern sind **3, 6, 13, 15, 17, 20, 22, 28, 30, 31, 34 und 41**. Die Habitatüberschriften nach Zeile 10 und 33 wurden im unabhängigen Review vom jeweiligen Pflanzennamen getrennt; „Thymian-Arten“ und „Zaun- und Vogel-Wicke“ enthalten keine angehängte Standortüberschrift.

Die fehlenden Definitionen auf S. 44–45 werden gezielt zugeordnet: intensive Portionsweide **unter einem Tag** zu W/H, Schonfläche **unter 50 %** der gesamten förderfähigen Einzelfläche zu M, isolierte Splitterfläche **unter zwei Hektar bei Mahd bzw. fünf Hektar bei Weide** zu M und Maisengsaat **unter 45 cm** zu E1/E2. Hinzu kommen Begleitpflanzen, belegene Ackerfläche und GVE/RGV. Definitionen sind als solche gekennzeichnet; Schonfläche des Grünlands wird nicht mit ST-Ackerschonfläche gleichgesetzt. Bereits vorhandene Dauergrünland-/Mahd-/Weidebegriffe erhalten sachlich begrenzte gemeinsame Zuordnungen.

Zusätzlich fehlte auf S. 4 Nr. 6.3 der ÖL-Kulturenabsatz. `req-th-audit-oel-foerderfaehige-kulturen-2023` erhält die notwendige Alternative **bereits in Verkehr gebracht oder zur Vermarktung bestimmt oder primäres Ziel nach Art. 6 a und d**. Die beiden Buchstaben sind innerhalb des dritten Wegs kumulativ. Es entsteht weder eine allgemeine Vermarktungspflicht noch eine hinreichende Förderzusage. Die bereits ergänzten Mindestnutzungs-, Dauerkultur- und Umstellungsregeln auf S. 45 wurden separat bestätigt.

### 4.6 Dokumentation und Sanktionen – ROOT-05, ROOT-06 und Anlagenkontrolle

Die zuvor nur U zugänglichen Grünlanddetails und Weidecodes der Anlage 12 sind jetzt **U/M/W/H/G/K/BE** zugänglich, bei BE entsprechend der tatsächlichen Grundmaßnahme. Als Beleg dienen neben dem Formular die konkreten Dokumentationsnummern der Maßnahmen. Die jährliche Dokumentation erfasst tatsächlich ausgeführte Vorgänge; nicht jede mögliche Tätigkeit ist deshalb jährlich auszuführen. Codes sind Definitionen, keine Bewirtschaftungsgebote. Quellen: S. 16–20 sowie S. 53–54.

Für das Ackerformular sind die Pflichtfakten auf **B/RA/ST/SG/R/U/F1/F2/F3** begrenzt. Die Links für **E1/E2/ÖL1/ÖL2** bleiben als `scope=unresolved` sichtbar, weil der breite Formularkopf allein die konkrete Verpflichtung dieser Familien nicht ausreichend belegt. Auch die Reichweite des Grünlandformulars für ÖL ist offen. Diese Fälle wurden nicht durch Entfernen des Quellenkontexts oder durch eine unbelegte Pflicht entschieden.

Bei Anlage 13 wurden die bereits vorhandenen Regeln bestätigt: Wiederholung zählt betroffene Jahre, nicht einfach Vorfälle; bei zwei Jahren steigt die Stufe um eins, bei mehr als zwei um zwei. Stufen 1/2 verwenden **1,5-/2-fachen Kürzungsansatz**, begrenzt auf den Beihilfesatz; Stufen 3/4/5 verwenden **1-/1,5-/2-fachen Beihilfesatz**. Jährliche Begrenzungen heben die besondere Rückforderung früherer Jahre bei Stufe 5 nicht auf. Die Gesamtbewilligung des Betriebs betrifft dabei nur **SG/E2/ÖL1/ÖL2**. Die auf S. 8 genannten Ausnahmewege – höhere Gewalt, nicht erkennbarer Behördenfehler oder behördlich anerkanntes fehlendes Verschulden – bleiben alternativ. Eine konkrete Schwere-/Dauerbewertung einzelner Verstöße wird aus dem nicht gelieferten TMIL-Erlass nicht erfunden.

## 5. Klassifikationen aller 20 Maßnahmen

Die Prüfung umfasst B, RA, ST, SG, R, U, E1, E2, M, W, H, BE, G, K, ÖL1, ÖL2, F1, F2, F3 und S in **CAPRI, JRC-Praktiken, JRC-CSP und Eurostat ANIMALS 7.0**. Es gibt 80 ausdrücklich begründete Maßnahmen-/Systementscheidungen und 147 einzeln nachvollziehbare Klassifikationsaussagen. Die 28 bisherigen Aussagen wurden überprüft; **119 Aussagen kamen hinzu, sieben wurden geändert**. Drei der neuen Aussagen sind bewusst unzugeordnete CSP-Rinderbezüge und keine positiven Klassenzuordnungen.

Belege sind die mitgelieferten Originaltaxonomien: CAPRI-HTML-Tabellen, `tools/taxonomy_sources/jrc_2024.tsv`, `docs/sources/jrc_csp.json`, die originale Eurostat-SDMX-Codeliste 7.0 und deren Abbildung in `data/taxonomies.json`. Das ausgelassene IFS-2020-PDF wurde nicht verwendet. Die Einzelentscheidungen nennen Klassen-IDs, Taxonomie-Pointer, Quellenanker und Rollen; die [separate Entscheidungstabelle](THUERINGEN_KULAP_2022_KLASSIFIKATIONEN_2026-10-28.md) erläutert jede Familie.

Die bestehenden Korrekturen unterscheiden sich fachlich:

- **C2:** Die gewählte ST-Mahdoption b/c enthält eine Mahdpflicht mit Termin. `cla-th-46c8eb13cb92b949` erhält **G21** statt der bloßen Mahdterminbeschränkung G221; der Termin bleibt Facette.
- **C3:** Fünf B/ST/U-Aussagen für F1X/P2X erhalten den räumlichen Vorbehalt der Originaldefinitionen zu ausgeschlossenen Gewässerrandstreifen ausdrücklich als bedingte Anwendbarkeit. Die Verpflichtung selbst wird dadurch nicht aufgehoben.
- **C4:** U-Grünlanderneuerung wird präziser **G25** statt der breiten Bodenbearbeitungsklasse S1X zugeordnet. Dies ist eine fachliche Präzisierung, keine neu erfundene Pflicht.

Fördergegenstand, Handlung, Zielorganismus, Flächentyp und Erwähnung bleiben getrennt. Wildlebende Feldhamster, Rotmilan oder Insekten erzeugen keine Nutztierhaltungsklasse. M-/W-/G-/BE-Weidetiere bleiben gegebenenfalls Alternativen oder Varianten; K1-/ÖL-Tierbezüge der Auswahlreihung bleiben Prioritäten. ÖL1 verwendet den Originalcode **012** mit führender Ziffer Null, ÖL2 **O11**. Offene CSP-Unterteilungen werden nicht aus ähnlichen Wörtern oder Suchaliasen abgeleitet. Alle Assertions bleiben Vorschläge; `human=not_reviewed` ist erhalten.

## 6. Datenumfang und Verifikation

### Fachlicher Änderungsumfang

| Bestand | Ausgangsexport | Integrierter Stand | Bedeutung |
|---|---:|---:|---|
| Thüringen-Anforderungen | 403 | 422 | 19 ergänzt; zusätzlich 20 vorhandene Anforderungen geändert |
| Thüringen-Fakten | 719 | 783 | +64, insbesondere Faktoren, Listen, eng begrenzte Definitionen und Alternativen |
| Thüringen-Regeln | 85 | 92 | +7; bestehende Ausnahme-Regel fachlich korrigiert |
| Thüringen-Relationsdatensätze | 138 | 476 | +338; davon 13 neue ausdrücklich unaufgelöst |
| Thüringen-Klassifikationsaussagen | 28 | 147 | +119 einschließlich drei bewusster Nichtzuordnungen; sieben bestehende geändert |
| Quellenannotation-Änderungen | – | 660 neu, sieben ersetzt/entfernt, drei geändert | Präzise Originalgeometrie; die PDF selbst bleibt unverändert |

Diese Mengen erklären die Patchgröße und sind kein Maß für Quellenabdeckung. Tabellen werden nicht allein zur Erhöhung einer Faktzahl in Einzelpflichten zerlegt. Neue Anforderungen vermeiden Doppelungen bestehender gemeinsamer Kontexte.

### Ausgeführte Prüfungen

| Prüfung | Ergebnis | Grenze |
|---|---|---|
| Thüringen-Gesamtsuite nach letzter Integration | **84/84 bestanden** | Einschließlich zwölf tatsächlich ausgeführter PDF-Quellenprüfungen |
| Dieselbe Suite ohne Site-Packages/optionale PDF-Bibliothek (`python -B -S`) | **72 bestanden, zwölf PDF-Prüfungen ausdrücklich übersprungen** | Datenprüfungen laufen ohne PyMuPDF |
| Klassifikationssuite | **26 bestanden, ein Skip** bei 27 registrierten Tests | Optionales `jsonschema` fehlt; der neue Quellen-/Taxonomietest lief. Nach Klassifikationsintegration, vor dem abschließenden fachlich unabhängigen S.-5–7-Zusatz |
| Klassifikationssuite ohne Site-Packages | **25 bestanden, zwei Skips** bei 27 registrierten Tests | `jsonschema` und die ausdrücklich markierte PDF-Quellenprüfung fehlen |
| Katalogvalidator `--check --verify-pdfs` | **Exit 1, genau 21 unveränderte Ausgangsfehler** | Zwei ausgelassene Tiermodell-Manifeste und 19 dadurch unbekannte Legacy-Assets; kein vollständiger grüner Build |
| JavaScript | Vier quellcodebezogene Module bestanden; drei katalogabhängige Module gegen die aktuelle echte Prüfprojektion mit TAP **3 bestanden / 0 Fehler / 0 Skips** | Ein erster direkter Lauf traf fehlende generierte Exportdateien; im abschließenden Lauf scheiterte erst die nachgelagerte Prüfskript-Protokollierung an zwei entfernten temporären Arbeitsdateien |
| SQL-Abbildung | Fremdschlüsselprüfung ohne Befund, `quick_check=ok`; alle 20 Familien mit Klassifikationsaussagen | Technische Datenprüfung, keine eigenständige fachliche Freigabe |

Die vorhandenen thematischen Python-Tests wurden erweitert; eine zusätzliche parallele Thüringen-Testsammlung wurde nicht angelegt. Neue Prüfungen sichern unter anderem gerichtete Wechsel, K1-Einheiten, Kennartenlisten, F1/F3-Textgrenzen, eng begrenzte Formularpflichten, K2-Alternativen, RA-/F1-Ausnahmen, die 15-%-Schwelle und notwendige UNB-Ausnahmebedingungen.

Im bestehenden JavaScript-Test `applicability-data.test.mjs` war die globale Erwartung „keine unaufgelösten Links“ mit den fachlich gebotenen offenen Fällen unvereinbar. Der Test verlangt jetzt genau die vier dokumentierten E-/ÖL-Ackerformularlinks und den K-Matrixlink einschließlich Begründungen und Quellenankern. Weitere unaufgelöste Links, doppelte Paare oder ungültige Verweise führen weiterhin zum Fehler. Die übrigen katalogabhängigen Module sind `classification-context-catalogue.test.mjs` und `query-model.test.mjs`. Die temporäre Datenprojektion wurde tatsächlich aus den bestehenden Funktionen erzeugt; fehlende generierte Dateien wurden nicht durch Attrappen ersetzt und `project/web/data` wurde nicht befüllt.

Das vollständige abschließende TAP-Protokoll weist die drei erfolgreichen Module aus. Danach wollte das umgebende Prüfskript auch zwei zwischenzeitlich bereinigte temporäre Arbeitsdateien erneut lesen und brach bei dieser zusätzlichen Protokollierung ab. Der Node-Prozess-Exitcode wurde deshalb nicht als gesicherter Einzelwert gespeichert und wird nicht nachträglich als beobachtete Null ausgegeben. Ein separater Hashabgleich bestätigt, dass alle **764 kanonischen Eingabedateien** und sämtliche fortbestehenden kopierten Code-/Datendateien während des Tests unverändert waren. Der technische Nachlauf-Fehler und die aus dem tatsächlichen TAP gewonnenen Ergebnisse stehen ausdrücklich in den Prüfnachweisen; die Tests wurden nicht zur Erzeugung eines schöneren Protokolls wiederholt.

SQL-Abfragen vergleichen Klassifikationen je Maßnahme, Anforderungen ohne Fakten und externe Relationsziele vor/nach Integration. Im Endstand haben **194** Thüringen-Anforderungen ohne Fakten den Status `reviewed_context`, eine den Status `reviewed_ambiguous`. Diese Fälle sind nicht automatisch Auslassungen: vollständige Definitionen, Tabellen und unklare K-Kontexte können bewusst textlich bleiben. **323 externe Relationsziele** sind kein pauschaler Linkfehler; sie umfassen ÖR-/ÖL-Varianten und andere externe Programme. Konkrete Abfragen, Ergebnisse, Projektionssignaturen und Testlogs stehen in den Prüfnachweisen.

## 7. Verbleibende offene Punkte und Auswirkungen

| Punkt | Ursache/Quelle | Auswirkung und Behandlung |
|---|---|---|
| B-Mischung: 25 gegenüber 26 Grundarten | Widerspruch innerhalb Anlage 7, fünfte B-Mischung | Keine stillschweigende Korrektur der Artenzahl oder Entfernung einer Art; Originalwerte und vorhandener offener Kontext bleiben bestehen. |
| K2-Reichweite der Kombinationsmatrix | K-/K1-Beschriftung zusammen mit „6 bzw. 8 Kennarten“, S. 24/26 | 13 neue K-Relationspaare ausdrücklich unaufgelöst; keine sichere K2-Entscheidung aus dem Kopf allein. |
| Ausgehende ÖL-Quellvarianten | Vorhandenes Relationsmodell besitzt keine interpretierte Quellvariante | Vollständige Tabellenabschriften; keine pauschalen Familienrelationen für reine Varianten-/externe Paare. |
| F2-Blühteilfläche × Pflanzenschutz-Erschwernisausgleich | Fußnote #1, S. 25, bestimmt keine konkrete Ersatz-/Höchstzahlung für diesen Teilfall | Kombination mit Einschränkung erfasst; Zahlung im Teilfall `not_determined`. |
| E-/ÖL-Dokumentationsformulare | Breiter Formularkopf ohne hinreichend eindeutige maßnahmenspezifische Anbindung | E1/E2/ÖL1/ÖL2-Ackerlinks unaufgelöst; auch ÖL-Grünlandformular nicht als sichere Pflicht angenommen. |
| F2-Leistungsparameter | Allgemeine Ausnahme S. 6 Nr. 7.3.2 gegenüber besonderem F2-Antragspunkt S. 22 Nr. 2b | Beide Quelltexte bleiben erhalten; keine pauschale Befreiung oder zusätzliche allgemeine Pflicht. |
| Taxonomische Unterteilungen | Generische Rinder ohne Nutzungsrichtung; fehlende ORCH/GRAS-Abgrenzung für S; ÖL-DK als Sammelgruppe | Bewusste Nichtzuordnung bzw. offene Entscheidung; keine erfundenen CSP-/Tierunterklassen. |
| Einzelfall-Sanktionsbewertung | In Anlage 13 referenzierter externer TMIL-Erlass fehlt in der Quelle | Allgemeine Stufenmechanik geprüft, keine Rekonstruktion fallbezogener Schwere-/Dauerwerte. |
| Vollständiger Katalog-/UI-/SCE-Lauf | Export lässt Tiermodell-Manifeste/generierte Dateien aus; ursprünglicher Nutzer-PC steht nicht zur Verfügung | Validator bleibt mit 21 Ausgangsfehlern rot. Keine Windows/WPF/PowerShell-/WebView2-Ausführung, keine vollständige Browserprüfung und kein tatsächlicher Import auf dem Nutzer-PC behauptet. |

### Gelesene, nicht vollständig erneut abgeglichene Restbereiche

Die folgenden zwölf Quellenbereiche bleiben im Inventar `ungeprüft`. Das betrifft jeweils die außerhalb der konkret geprüften Einheiten verbleibenden Detailklauseln, nicht die in diesem Bericht bereits ausgewiesenen Einzelprüfungen:

| Inventar-ID | Physische Seiten und Restumfang |
|---|---|
| `app-th-rechtsgrundlagen` | 1–3: Rechtsgrundlagen, Beihilfe-/Ermessens- und Indikatorenverweise |
| `app-th-beguenstigte` | 3: Begünstigte, Eigenbewirtschaftung, KMU- und Ausschlussdetails |
| `app-th-vorzeitiger-ausstieg` | 4: sämtliche Ausstiegs-/Rückzahlungsausnahmen |
| `app-th-uebertragung-gewalt` | 4–5: Übertragungsfälle und deren vollständige Frist-/Ausnahmeverknüpfung |
| `app-th-kombinationen-gemeinsam` | 5: gesamte allgemeine Nr. 6.8 einschließlich Altprogrammgrenze; Anlage 3 ist separat vollständig geprüft |
| `app-th-sozial-revision` | 5: soziale Konditionalität und sämtliche Revisions-/24-Monats-Verweise |
| `app-th-allgemeine-antragsdetails` | 6: sämtliche allgemeinen Erklärungen, Fristen und Verfahrensdetails |
| `app-th-verfahren-details` | 7–9: übrige Bescheid-, Auszahlungs-, Kontroll-, Veröffentlichungs- und Beihilfeverfahren |
| `app-th-inkrafttreten` | 9: sämtliche Metadaten-/Übergangsbezüge von Gleichstellung, Inkraft- und Außerkrafttreten |
| `app-th-rest-acker-details` | 12–16: übrige Acker-Einzelbedingungen außerhalb der belegten Grenzfälle |
| `app-th-rest-gruenland-details` | 16–20: übrige Grünland-Genehmigungen, Management-/Prioritätsdetails |
| `app-th-rest-oel-teil2-details` | 20–23: übrige ÖL-/Teil-2-Kultur-, Zahlungs- und Sonderbewilligungsdetails |

### Redaktionelle Quellenauffälligkeiten

„S-Schlagteilung“ in Anlage 3 wird sachlich SG zugeordnet; der Originalcode bleibt im Beleg. Der Verweis auf „SG und E2 des Teils 2“ in Nr. 6.9 ist im Original erhalten und als auffällig erläutert, weil die expliziten Familien Anlage 1 zufolge Teil 1 angehören. Die SG-Liste enthält „Lupinen (vicia faba)“; eine botanische Berichtigung wurde nicht als Quellenwortlaut ausgegeben. Der B-Artenzahlwiderspruch bleibt eine fachliche offene Frage. Diese Punkte werden von tatsächlichen Datenzuordnungsfehlern getrennt.

## 8. Übernahme und Commit-Vorschlag

Die SCE-Antwort wird mit dem gelieferten `build_patch.py` außerhalb von `project/` erzeugt. Sie enthält die notwendigen Daten-/Teständerungen und diese vier dauerhaften Prüfunterlagen; Arbeits- und Erzeugungsskripte der Prüfung werden nicht mitgeliefert. Die Antwort benutzt die ursprünglichen Request-/Projektkennungen und SHA-256-Ausgangswerte. Es gibt keinen Datei-Löschauftrag, keinen Git-Commit und keinen Push.

Die Archivprüfung umfasst das erneute Öffnen/Entpacken, sichere relative Pfade, Kennungen, Operationen, Vorher-/Nachher-Hashes und Übereinstimmung mit den tatsächlichen Projektdateien. Sie belegt den prüfbaren Antwortcontainer, ersetzt aber keinen Import im Windows-SCE des Nutzers. Das Ergebnis dieser Abschlussprüfung wird in der äußeren `summary.md` und der Übergabe genannt.

Commit-Vorschlag: fix(th-kulap-2023): complete annex audit and correct shared scope
