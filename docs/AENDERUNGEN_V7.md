# Deja METT V7

Stand: 8. Oktober 2026. Diese Fassung erweitert das beigefügte V6-Projekt um gemeinsame Filter für Maßnahmen und Kombinationen, verständliche Auswahlbegriffe und einen zusätzlichen typisierten Index für die Bezüge von Fakten. Alle Original-PDFs, Auflagentexte, Zahlenwerte, Regeln, Quellenbelege und historischen Datensätze bleiben erhalten.

## Dieselben Filter auf beiden Übersichten

Die Kombinationsseite bietet jetzt auch Dokumentfassung, CAPRI, JRC, Klassifikationsstatus, Prämienart, Prämienbasis, Einheit, Zahlungszeitraum, Betragsbereich, Auflagen-Prüfstatus und semantische Bedingungen. Die übergeordneten Felder Bundesland, Förderperiode und Programm bleiben oben. Matrix und Regelliste verwenden dieselbe gefilterte Maßnahmenmenge wie die Maßnahmenübersicht.

Die Filter begrenzen beide Matrixachsen. Eine ausgewählte Fokusmaßnahme oder ein ausgewähltes Paar wird zurückgesetzt, sobald es nicht mehr zur Auswahl passt. Kombinationsregeln, Prämienberechnung und ihre Originalbelege bleiben unverändert. Die URL speichert auch die zusätzlichen Filter, Suche, Matrix-/Listenansicht und UND/ODER-Verknüpfungen.

## Neue Bedingungen und verfügbare Auswahlwerte

Eine neue Bedingung beginnt mit **Alle Merkmale** und hat ohne Auswahl keine Filterwirkung. Die Eingabereihenfolge ist:

1. Bedeutung, etwa Pflicht, Verbot, Voraussetzung oder Ausnahme.
2. Merkmal, etwa Tierzahl, Fläche, Datum oder Tätigkeit.
3. Tierart und Einheit, soweit vorhanden bzw. für den Typ sinnvoll.
4. Gruppierter Bezug.
5. Optional Tätigkeit, Gegenstand und genauer Originalbezug.
6. Optionaler Zahlen-/Datumswert und Vergleichsart.

Jedes nachfolgende Auswahlfeld wird aus den zuvor gewählten Kriterien und dem übergeordnet gefilterten Maßnahmenbestand gebildet. Bedeutung, Tierart, Bezug, Einheit und Wert einer Zeile müssen zu derselben anwendbaren Einzelaussage passen. Eine gemeinsame Auflage kann deshalb nicht den speziellen Schnitttermin einer anderen Maßnahmenvariante liefern.

Andere Bedingungszeilen begrenzen die Auswahlmöglichkeiten nicht vorab: Eine neue ODER-Alternative soll die Treffermenge erweitern können. Die vollständige UND/ODER-Verknüpfung wirkt auf die Ergebnisse. Beim Tippen im Suchfeld bleiben vorhandene Auswahlen sichtbar; ein aktuell unmöglicher gespeicherter Wert wird entsprechend gekennzeichnet. Ein Wechsel vorangehender Auswahlfelder bereinigt unpassende nachfolgende Felder.

## Deutsche Begriffe und echte Synonyme

Ein kontrolliertes Filtervokabular trennt technische Kennungen und Anzeigetexte. `buffalo`, `water_buffalo` und „Wasserbüffel“ führen zu derselben Auswahl. Englische Tierkennungen und bisher sichtbare technische Namen wie `legal_penalty_amount` erhalten bewusst gewählte deutsche Beschriftungen.

Mutterschaf und Mutterziege bleiben eigene Untergruppen von Schaf und Ziege. Eine Suche nach Schaf kann einen ausdrücklich genannten Mutterschafbestand finden; eine allgemeine Schafnennung wird dadurch nicht zu einem belegten Mutterschafbestand. GV und RGV, Arbeitstage und Kalendertage sowie Stückzahlen und Besatzdichten bleiben getrennt. Quell-IDs und gespeicherte Einheiten werden für diese Darstellung nicht umgeschrieben.

## Gruppierte Bezüge mit eindeutig benannten Rollen

Die 1.939 unterschiedlichen ursprünglichen Subject-Texte werden über 37 Themen erschlossen, beispielsweise Düngung und Nährstoffe, Mahd und Schnitt, Tierhaltung oder Abstände. Der genaue Wortlaut bleibt als weitere Eingrenzung verfügbar. In der aufgeklappten **Strukturierten Bedeutung** sind zusätzliche Rollen wie Tätigkeit, Gegenstand, Eigenschaft, Bezugspunkt, Messbereich und ausgenommene Tätigkeit lesbar.

Die Erweiterung steht unter `fact.subject.normalized`; numerische Filterfacetten führen die passende abgeleitete Darstellung unter `constraint.subject_model`. Ein Validator prüft ihre Übereinstimmung. Originaltext, Facts, AST-Regeln und Reviewstatus bleiben erhalten. Komplexe Formulierungen werden nur gruppiert oder unverändert erreichbar gehalten, wenn eine sichere Zerlegung nicht vorliegt.

Die Modellentscheidung, Beispiele und Grenzen stehen in [BEZUEGE_UND_FILTER_V7.md](BEZUEGE_UND_FILTER_V7.md). Der maschinenlesbare Bericht zur Anreicherung liegt in [audit_v7/subject_enrichment.json](audit_v7/subject_enrichment.json).

## UND und ODER

Die Schaltfläche zwischen zwei wirksamen Bedingungen wechselt durch Anklicken zwischen **UND** und **ODER**. UND bindet stärker als ODER. Zusammengehörige UND-Bedingungen stehen in einer sichtbaren Gruppe; die Formel zeigt zum Beispiel `1 ODER (2 UND 3)`.

Leere Zeilen haben keine Filterwirkung und werden auch in der Formel nicht als wahre ODER-Alternative behandelt. Vorhandene Links ohne Verknüpfungsangaben behalten die bisherige UND-Bedeutung. Klassifikations-, Prämien- und andere übergeordnete Filter gelten für das Gesamtergebnis außerhalb dieser Formel.

## Bestehende Datumslinks bleiben sichtbar

Jährliche Termine wie `08-01` werden in einem beschrifteten Textfeld als `MM-TT` angezeigt. Vollständige gültige Datumswerte verwenden ein Kalenderfeld. Ein unvollständiger oder ungültiger gespeicherter Wert bleibt lesbar, statt als scheinbar leeres, trotzdem wirksames Datumsfeld zu erscheinen. Es wird kein künstliches Jahr ergänzt.

## Prüfung und Grenzen

Die bestehenden Tests bleiben enthalten. Neue unabhängige Regressionen prüfen unter anderem UND/ODER-Wahrheitstabellen, leere Zeilen, dieselben Filter auf beiden Seiten, beide Matrixachsen, URL-Wiederherstellung, tatsächliche Tier-Synonyme, Untergruppen, anwendbare Varianten, gleiche-Fakt-Bindung, abhängige Auswahlwerte und sichtbare Datumswerte. Die vollständigen Suiten bestehen mit **151 JavaScript- und 82 Python-Tests**. Zusätzlich wurden die tatsächlichen Detail-Darstellungsfunktionen aller **458 Maßnahmen-Datensätze**, ihre PDF-/JSON-Verweise und der lokale HTTP-Start geprüft. Alle **467 kanonischen JSON-Dateien** stimmen byteweise mit ihrer Browserprojektion überein. Die Ergebnisse stehen in qa/release-v7.json (Git-Historie).

Die Anreicherung wurde zusätzlich direkt gegen das hochgeladene V6-Archiv verglichen. Nach dem Entfernen ausschließlich der beiden neuen Subject-Pfade stimmen die Anforderungen vollständig mit V6 überein, einschließlich aller 2.473 Positionen und 65 archivierten Datensätze. Das bisherige Vokabular bleibt erhalten und wird um zwei getrennte Abschnitte ergänzt.

Eine native visuelle Browserprüfung war in dieser Umgebung nicht möglich. Die dokumentierten Prüfungen betreffen tatsächliche Darstellungsfunktionen mit DOM-Fixtures, Suchlogik, Katalog, Originaldateien und den lokalen Starter. V7 enthält keine neue vollständige PDF- oder fachliche Einzelprüfung; bestehende offene und unsichere Prüfstatus bleiben erhalten.
