# Unabhängige technische Gegenprüfung V9

Die Prüfung verwendet die vorhandenen Anwendungsfunktionen und die dokumentierten Datenänderungen. Sie stellt keine neue vollständige fachliche Prüfung sämtlicher PDF-Seiten dar.

## Filterausführung

Der Vorherlauf führte den Original-App-Start und die ursprünglichen Event-Handler mit einem tatsächlich über HTTP gelieferten V8-Katalog aus. Alle 28 CAPRI-/JRC-CSP-Kategorien wurden geprüft. Die Vergleiche nutzten insgesamt 32 Teilabfragen mit jeweils höchstens 20 Bedingungen; breite Flächeninventuren wurden dafür auf mehrere getrennte Abfragen verteilt. Jede ausgewählte Topic-, Gegenstands-, Originalbezugs- oder Tierartoption wurde in der vom App-Code erzeugten Auswahlliste bestätigt.

Alle Ergebnis-IDs wurden zusätzlich aus sämtlichen erzeugten Ergebnisseiten gelesen. Die beiden Mengen jedes Vergleichs stimmen exakt mit der unabhängig vorbereiteten Bestandsinventur in `comparison_before.json` überein. Zurücksetzen löschte Regeln, Codes und Facetten; der Hauptfall begann danach wieder bei allen 453 sichtbaren Maßnahmenfassungen. Die Kombinationsansicht bewahrt beim Zurücksetzen absichtlich Bundesland, Förderperiode und Ansichtsart, entfernt aber die fachlichen Einschränkungen.

Die Testumgebung ersetzt DOM und PDF-Workspace durch ausdrücklich benannte Fixtures. Es wurde keine native Browserdarstellung behauptet. Der abschließende Nachherlauf einschließlich automatischem Abgleich zu `comparison_after.json` steht in `filter_execution_review_final.json`; dessen Beschreibung und HTTP-Dateihashes bestimmen den tatsächlich geprüften Datenstand.

Der abschließende Lauf ist vollständig bestanden: 28 Kategorien, 32 tatsächlich ausgeführte nichtleere Teilabfragen und bei jedem Vergleich exakt dieselben Maßnahmen-IDs wie in der unabhängigen Nachherinventur. Der über HTTP ausgelieferte Auflagenstand trägt SHA-256 `a692c0a98c5b5b2d76b7f5084c9590192fe426340688adbb4ddaf3cf3ad25481`; der ausgelieferte Katalog wurde ebenfalls mit seinem Dateihash protokolliert. Die Hauptabfrage Ziege ODER Schaf und der nach Zurücksetzen gewählte SHGT-Code liefern dieselben 19 Maßnahmenfassungen.

## Prüfung der Korrekturen

Für alle 14 geänderten Auflagensätze wurden Originaltext, Auflagen-Quellverweise, Quellsegmente und sämtliche vorhandenen Fakt-IDs mit dem Vorgänger verglichen. Sie sind erhalten. Werte, Maximalwerte, Einheiten und Vergleichsoperatoren der bestehenden Fakten sind ebenfalls erhalten. Der vollständige Änderungsnachweis wurde für alle 85 darin aufgeführten Dateien rückwärts verifiziert.

Die beiden korrigierten Mahd-/Hüteschaf-Auflagen verbinden ihre Tätigkeiten nun mit einer ODER-Verknüpfung. Häufigkeit und Hauptnutzungstermin stehen gemeinsam neben dieser Alternative. Die Regeln verweisen auf die vier zugehörigen Faktenbelege und tragen den exakten Textausschnitt der jeweiligen Quelle. Rinderverbote bleiben eigenständige Verbote; aus ihnen wird keine positiv belegte Rinderhaltung abgeleitet.

Die Beschränkung des Streuobst-Sanktionsfakts steht sowohl am Fakt als auch an seiner verknüpften Filterfacette. Der Fakt ist als Definition bezeichnet und gilt nur für die ausdrücklich benannten Maßnahmencodes. Eine verschwundene Originalbezugs-Option wird bei der Nachherinventur als leere Teilmenge protokolliert; sie wird nicht durch eine uneingeschränkte Suche ersetzt.

Tierattribute wurden an den vorhandenen beurteilten Fakten ergänzt, soweit die eigene Quelle und ihr belegter unmittelbarer Kontext die Art tragen. Die allgemeine Tierartsuche bleibt von positiven Flächen-/Tierkategorien unterscheidbar. Deshalb müssen etwa Besatzverbote, Bienen als begünstigte Art oder unspezifische GV-Regeln nicht dieselbe Liste wie eine positive Erzeugungs- oder Tierkategorie ergeben.

Eine eng begrenzte Gegenprüfung der fünf verbleibenden OANI-Abweichungen fand zwei weitere fehlende Fischbezüge an bereits vorhandenen Verbotsfakten. Bei R05 ist die Angelfischerei ausdrücklich verboten. Der Bezug `fish` wurde am identischen Fakt ergänzt; damit trifft auch die kombinierte Suche nach Fisch und Verbot die richtige Auflage. Bei H45 war der allgemeine Treffer bereits durch das Fischbesatzverbot vorhanden, aber die engere Suche nach dem ursprünglichen Bezug „Fische füttern“ traf nicht den eigenen Fütterungsfakt. Dessen Fischbezug ist nun mit der eigenen Teichüberschrift als zusätzlichem Kontextbeleg dokumentiert. Der Wortlaut des Fütterungsverbots wurde nicht verändert; er nennt die Tierart nicht nochmals selbst.

Beide Korrekturen behalten die Verbotsmodalität und erzeugen keine positive OANI-Zuordnung. Die vorhandenen Fischbesatzverbote der drei weiteren Teichfälle waren bereits korrekt filterbar. K56 bleibt ein Bienenbezug als Begünstigte einer Blühfläche, ohne daraus eine Haltungskategorie abzuleiten. Diese Nachprüfung war auf die dokumentierten fünf Restfälle begrenzt.

## Historische Schutzprüfungen

Die bestehenden Hash- und Reproduzierbarkeitsprüfungen wurden erhalten. `review_ledger_v9.py` rekonstruiert den historischen Stand ausschließlich aus protokollierten Änderungen: Er prüft den aktuellen Dateihash, jeden konkreten Nachherwert und anschließend den Hash der rekonstruierten Vorherdatei. Python erhält dabei die ursprüngliche JSON-Schlüsselreihenfolge und Zahlenformate wie `100.0`.

Neun gezielte Helper-Tests prüfen unter anderem nachträgliche unbekannte Änderungen, falsche Nachher- und Vorherwerte, Bool-/Zahl-Verwechslungen, überlappende Änderungspfade und unveränderte Dateien. Die historischen V7-/V8-Generatorprüfungen verwenden ausschließlich den verifizierten Rückbau. Aktuelle semantische Tests prüfen weiterhin die heutigen Daten.

Die fünf neuen App-Event-Regressionen, die 18 vorhandenen V8-JavaScript-Verträge und die 14 gezielten V9-Regressionsfälle bestanden auf dem endgültigen korrigierten Datenstand (37 Tests). Sie prüfen unter anderem deutsche/englische Tiernamen, ODER, das echte Zurücksetzen, frische URL-Zustände, die Kombinationsansicht sowie die Trennung zwischen bloßer Tiernennung und einer tatsächlich belegten numerischen Tierzahl. Die beiden Fischfälle prüfen außerdem die richtige konkrete Verbotsauflage und ihre Quellen einschließlich des gesonderten H45-Kontextbelegs.
