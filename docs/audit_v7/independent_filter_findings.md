# Unabhängige Prüffälle für die Filter in V7

## Grundlage

Die Prüfung verwendet den angehängten V6-Datenstand und die tatsächlichen Abfragefunktionen. Sie ist eine Prüfung der Suchsemantik und ihrer Darstellung, kein erneuter vollständiger PDF-Abgleich.

## Konkrete Fälle aus dem Bestand

| Gegenstand | Beleg im Datenmodell | Erwartung |
|---|---|---|
| Dreifacher Eintrag für Wasserbüffel | `buffalo`, `water_buffalo`, `Wasserbüffel`; vier Maßnahmenfassungen F31/H31 (2015) und D31/G31 (2023) | Eine deutsche Auswahl; alle bisherigen Schreibweisen liefern dieselben vier Fassungen. |
| Unterart beziehungsweise Tiergruppe | A27: Mutterschaf/-ziege, Mindestbestand 10 | 12 Tiere passen. „Mutterschaf“ darf nicht jede allgemeine Schafbedingung treffen. |
| Tierart ohne Zahl | NW 5500 | Ziegenbezug bleibt auffindbar; die bloße Nennung erzeugt weder eine Tierzahl noch eine Pflicht. |
| Varianten in gemeinsamem Quelltext | `req-480f444f4a1b1c2d`: 01.08. nur G24, 01.09. nur G25 | Ein Bezug darf für D21, das denselben Quelltext verwendet, keine dieser Bedingungen anbieten oder anwenden. |
| Abweichende Betreff- und Kontexttexte | Q13, `req-65adc7d07620a03c` | Sowohl „Spezielle Mähtechnik auch beim Zusatzschnitt verwenden“ als auch „Bei Kombination der Grundleistung mit Q08–Q11“ bleiben auffindbar. |
| Zwei Entfernungsstaffeln | `req-v4-byh-2015-steep-slope-phosphate` | Der allgemeine Bezug darf gruppieren; 3–10 m und 10–20 m behalten getrennte Werte und exakt auswählbare Beschreibungen. |
| Hangneigung innerhalb einer Messstrecke | Derselbe Quelltext, `fact-v4-byh-8e49078c67c8a995` | 10 % ist die Hangneigung; 20 m ist die Strecke der Beurteilung. Die Suchabfrage darf beide Rollen nicht austauschen. |
| Grenzfall am Gewässer | `fact-v4-byh-d6618e17955ad883` | Der vorhandene Operator `< 3 m` bleibt bei der reinen Gruppierung erhalten. Die Formulierung „bis 3 m“ ist eine bestehende abweichende Grenzbeschreibung; aus dem neuen Datenmodell folgt keine automatische Korrektur zu `≤`. |
| Strafbetrag statt Förderprämie | `req-v4f-7fccf6c8611fe83e`, `legal_penalty_amount` | Deutsche Bezeichnung; die Geldbußenschwelle bleibt vom Prämienfilter getrennt. |
| Durchschnitt eines Tierbesatzes | Unter anderem `req-fb980ebc5837aee3` und `req-v4-byh-2022-average-stock` | „Durchschnitt“ darf durch die enthaltene Zeichenfolge „Schnitt“ nicht unter Mahd eingeordnet werden. Der Fehler wurde bei der unabhängigen Stichprobe gefunden und behoben. |
| Herkunft eines Streifens | `req-c28d8b4605fae160`, „Streifen stammt aus vorangegangener Verpflichtung“ | „stammt“ bezeichnet keinen Baumstamm. Der Fall wurde der Verpflichtung zugeordnet. |

## Verknüpfungen und Abhängigkeiten

- Ohne ausdrücklich gesetzte Verknüpfung bleibt eine alte Filter-URL eine UND-Abfrage.
- `A ODER B UND C` bedeutet `A ODER (B UND C)`.
- `A UND B ODER C` bedeutet `(A UND B) ODER C`.
- Ein leerer Baustein ist noch keine Suchbedingung. Auch nach ODER darf er nicht alle Maßnahmen treffen.
- Die Verknüpfung gehört zur folgenden aktiven Zeile. Wird eine leere Zeile ignoriert, bleibt diese Regel eindeutig.
- Bundesland, Programm, Förderperiode, Klassifikation und Prämienfilter begrenzen die Grundmenge weiterhin außerhalb der ODER-Auswahl.
- Merkmal, Tierart, Einheit, Bedeutung, Bezug und Zahlenwert innerhalb eines Bausteins müssen zu demselben anwendbaren Fakt gehören. Zwei widersprechende oder verschieden bezogene Fakten dürfen nicht zusammen einen falschen Treffer ergeben.
- Die abhängigen Auswahlwerte werden auf dieser selben Grundlage berechnet. Beispielsweise darf ein Verbot nicht den Bezug einer anderen Pflicht anbieten.
- Ein Bezug wird erst nach Bedeutung, Merkmal und den folgenden Eingrenzungen angeboten. Neu gewählte genaue Beschreibungen verwenden einen expliziten Exaktvergleich; ältere Textabfragen bleiben kompatibel.

## Automatisierte Prüfung

`tests/v7-filter-contract.test.mjs` enthält unabhängige Akzeptanzfälle zu diesen Punkten. Die Datei verwendet reale Maßnahmen und Quellfakten sowie kleine künstliche Wahrheitswerttabellen für UND/ODER und die Bindung mehrerer Kriterien an einen einzelnen Fakt.

`tests/v7-filter-ui.test.mjs` prüft zusätzlich die tatsächlichen Darstellungsfunktionen und Ereignisbehandlungen beider Übersichten: neue leere Bedingungen, Verknüpfungen, URL-Rundlauf, Matrixachsen und Regelliste, das Entfernen eines nicht mehr passenden Maßnahmenfokus, die abhängige Bezugsauswahl und das Beispiel sowie Zurücksetzen der Filter.

Die unabhängige Prüfung hat zwei weitere Darstellungsfälle abgesichert:

- Eine leere ODER-Zeile darf keine sichtbare Alternativgruppe erzeugen, wenn die Abfrage diese leere Zeile ignoriert. Die Gruppen und die angezeigte Formel folgen jetzt derselben Regel.
- Ein gespeicherter jährlicher Termin wie `08-01` passt nicht in ein natives HTML-Datumsfeld. Solche Werte und ungültige Kalenderdaten bleiben sichtbar in einem Textfeld mit Formatangabe; es wird kein Jahr erfunden. Vollständige gültige Kalenderdaten verwenden weiterhin das Datumsfeld.

Die Normalisierung wurde direkt gegen `data/requirements.json` aus dem vom Nutzer angehängten V6-Archiv geprüft. Entfernt man ausschließlich die neu hinzugefügten Felder `subject.normalized` und `constraints[].subject_model`, stimmt das vollständige JSON-Objekt mit V6 überein. Alle 2.473 Auflagenpositionen und IDs sowie die 65 archivierten Auflagen bleiben erhalten. Ebenso bleiben die bisherigen Vokabularabschnitte unverändert. Insbesondere wurden keine numerischen Werte, Operatoren, Wortlaute, Originalbelege oder bestehenden logischen Regeln durch die Gruppierung ersetzt.

Die Typisierung des Suchindexes ergänzt diese erhaltene Bedeutung. Ein Düngungsverbot mit der Ausnahme Kalkung erhält die Tätigkeit Düngen und das Objekt Grünstreifen; Kalkung bleibt eine ausgenommene Tätigkeit. Die Ausnahme wird durch die Filterung nicht zu einem Kalkungsverbot, und ein Vertauschen von Tätigkeit und Objekt erzeugt keinen Treffer.

## Abschluss am eingefrorenen Datenstand

Alle **28 unabhängigen JavaScript-Akzeptanzfälle** bestehen: 16 für die Abfragesemantik und 12 für die Darstellung und Ereignisbehandlung. Das Protokoll liegt in `docs/audit_v7/independent_filter_tests.tap`, der maschinenlesbare Bericht mit Prüfsummen und dem V6-Abgleich in `docs/audit_v7/independent_filter_review.json`.

Der geprüfte Datenstand enthält 3.570 aktive strukturierte Fakten. Davon besitzen 1.528 mindestens eine typisierte Rolle, 1.891 ausschließlich eine thematische Einordnung und 151 bleiben mit ihrem unveränderten Wortlaut in der Sammelgruppe. Die Einstufung beschreibt die Erweiterung des Suchindexes, nicht eine neue fachliche Freigabe der ursprünglichen Förderbedingung.

Für die 453 sichtbaren Maßnahmenfassungen ergeben sich 37 übergeordnete Bezüge, 53 Merkmale, 13 Tierarten beziehungsweise Tiergruppen und 40 Einheiten ohne doppelte Anzeigenamen. 2.241 unterschiedliche genaue Betreff- und Kontextangaben bleiben hinter der Eingrenzung zugänglich. Auswahlwerte aus späteren Feldern hängen von den vorausgehenden Kriterien und tatsächlich anwendbaren Quellfakten ab.

Die lokale Laufzeit enthält das Playwright-Paket, aber keinen ausführbaren Chromium-, Chrome- oder Firefox-Browser. Es wurden für diese Prüfung weder Browser heruntergeladen noch über eine Fernoberfläche gestartet. Abfrage- und DOM-Testmodelle ersetzen keine Messung von Darstellung oder Geschwindigkeit in einem echten Browser.
