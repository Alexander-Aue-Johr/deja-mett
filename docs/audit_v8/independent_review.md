# Unabhängige Prüfung der V8-Erweiterung

## Ergebnis und Umfang

Die gezielte Abnahme umfasst **34 bestandene Tests**: 18 zur Klassifikations-
und Datenlogik, 10 zu den tatsächlichen Darstellungsfunktionen und
Ereignishandlern der Oberfläche sowie 6 zum CSV-Export. Die bestehenden Tests
wurden dafür nicht abgeschwächt oder ersetzt. Die vollständige Testsuite, der
HTTP-Start und die ZIP-Prüfung sind separate Freigabeschritte.

Zusätzlich wurden die Ableitungsregeln und fachlich kritische Beleggruppen
gelesen. Dazu gehören sämtliche neu angebundenen Pflanzenschutz- und
Düngeverzicht-Untercodebelege, die verwendeten Tätigkeits-, Verfahrens-,
Tierart- und Ausnahmebegriffe sowie die unterschiedlichen Verknüpfungen
mehrteiliger Belege. Das war eine gezielte Prüfung der Erweiterung anhand
vorhandener Originalzitate und strukturierter Fakten, keine erneute
Vollprüfung aller PDF-Seiten.

Der abschließend festgehaltene Datenstand enthält **3.473 Klassifikationsbelege**:
1.360 für CAPRI, 914 für JRC und 1.199 für JRC-CSP. 3.464 Belege referenzieren
insgesamt 1.320 unterschiedliche vorhandene Fakten. Insgesamt bestehen 6.191
Verknüpfungen zu Maßnahmen. Der Datenindex hat den SHA-256-Wert
`65bc44c0094ce07850425a4d8bb163fbfe3e7b267461a2abf6f7a91040c8e800`.

## Fachliche Gegenbeispiele

**Nachsaat:** Die drei vorhandenen, konkret belegten Grünland-Nachsaatverbote
sind unter `jrc:G24` erreichbar und betreffen genau 19 NW-Maßnahmenfassungen.
Sie liefern Treffer bei „Verbot“ und keine Treffer bei einer verpflichtenden
Nachsaat. Der eigenständige bayerische Maßnahmen-Code `G24` wird nicht mit
dem JRC-Code verwechselt. Nachsaat als Ausnahme eines Bodenbearbeitungsverbots,
Buntbrachenpflege und die bloße Erwähnung von Sanktionen erzeugen keine
zusätzlichen Grünland-Nachsaatverbote.

**Tierkategorien:** Die 14 beigefügten JRC-CSP-Codes und ihre Quellen wurden
übernommen. Die breite Aliasliste wird nicht als automatische Tierzuordnung
benutzt. Weder GV/RGV noch Geflügelmist begründen eine konkrete Geflügelhaltung.
Im vorhandenen Katalog gibt es deshalb keine belegte OPOU-Haltung mit
erfundenen Puten-/Gänsewerten. Die Funktion für solche späteren Daten ist mit
ausdrücklich synthetischen Testbelegen geprüft.

**Belegzusammenhang:** Mehrere gewählte Facetten müssen zu derselben
Klassifikationsaussage passen. Ein Walzverbot kann nicht mit einem getrennten
Schleppverfahren kombiniert werden. Die Geltung eines Fakts für eine bestimmte
Maßnahmenvariante wird berücksichtigt. Ein bloßer Hauptklassifikationscode
erfindet keine Modalität. Eine verbindliche Zeitvorgabe bleibt als solche
erkennbar; daraus entsteht keine uneingeschränkte Pflicht zur Durchführung
der Tätigkeit.

## Im Review behobene Probleme

- **„Schnitt“ als Teil eines längeren Bezugs:** Baumpflegeschnitte wurden
  zunächst als Mähen gruppiert. Auch „Beim ersten Schnitt mulchen“ und
  „Problempflanzen vor dem Schnittzeitpunkt bekämpfen“ erhielten fälschlich
  die Tätigkeit Mähen. Die konkreten Tätigkeiten Baumschnitt, Mulchen und
  Problempflanzenbekämpfung bleiben jetzt getrennt. Ein Mulchverbot wird
  dadurch nicht zu einem Mähverbot.
- **Zwei ältere ungenaue Aktionsfakten:** Eine Quelle erlaubt das Schließen
  von Schlitzen nach der Wirtschaftsdüngerinjektion; ein alter Fakt hatte
  daraus eine allgemeine Ausbringungserlaubnis gemacht. Ein weiterer Fakt
  leitete aus einer FNN-Kennzeichnungspflicht ein eigenes Ausbringungsverbot
  ab. Diese Fakten wurden im Originalbestand erhalten und aus der neuen
  Klassifikationsableitung ausgeschlossen. Weitere ungeprüfte ältere
  Pattern-Aktionsfakten werden ebenfalls konservativ zurückgestellt; die
  Gründe sind im Anreicherungsbericht dokumentiert.
- **Doppelte Ausnahme:** Die explizit gespeicherte Kalkungsausnahme und die
  ergänzende Subject-Auswertung lieferten zunächst zwei gleich beschriftete
  Auswahlwerte. Sie verwenden jetzt dieselbe Kennung. Kalken bleibt eine
  Ausnahme und wird nicht selbst als verbotene Tätigkeit angeboten.
- **Verfahren versus Quellenverweis:** „Anlage 1“, „Anlage 2“ und „Artenliste
  der Anlage 2“ werden nicht als agronomische Verfahren angeboten. Ihre
  ursprünglichen Werte und Quellenbezüge bleiben in den Quelldaten erhalten.

## Oberfläche und CSV

Die echten UI-Funktionen wurden mit einer DOM-Fixture aufgerufen. Beide
Übersichten bieten die drei Klassifikationssysteme und sämtliche bisherigen
Filter an. Zusätzliche Facetten erscheinen nach einer Codeauswahl und
verwenden belegte Werte. Codewechsel entfernen nur die Facetten des
betroffenen Systems; URL-Roundtrips erhalten zusätzlich die bisherigen
UND-/ODER-Bedingungen. Nicht mehr passende gespeicherte Werte bleiben sichtbar
und können entfernt werden. Neue Klassifikationsbelege besitzen eindeutige
Detailanker sowie Verweise in die PDF und auf den kanonischen JSON-Datensatz.

Der CSV-Export wurde mit einem unabhängigen CSV-Parser geprüft. Ohne Filter
enthält er **453 reguläre Maßnahmenfassungen**, auch wenn die Oberfläche nur
eine spätere Ergebnisseite anzeigt. Der Export aus der Kombinationstabelle
verwendet ebenfalls die vollständige gefilterte Auswahl, selbst bei einer
einzelnen Fokuszeile. Er hat zehn kurze Spalten, darunter genau eine pro
Klassifikationssystem. Codes sind innerhalb der Zelle kommasepariert.

Semikolons, Anführungszeichen und Umlaute bleiben korrekt. Zeilenumbrüche in
kurzen Textfeldern beschädigen die Tabellenstruktur nicht. Die Datei enthält
eine UTF-8-BOM und nutzt Semikolons; möglicherweise als Tabellenformeln
interpretierbare Texte werden neutralisiert. Eine leere Auswahl liefert eine
gültige Datei mit Kopfzeile. Auflagentexte, Facetten und verschachtelte Objekte
werden nicht exportiert.

## Erhalt des Ausgangsbestands und praktische Grenzen

Der unabhängige Vergleich mit dem hochgeladenen V7-Archiv bestätigt:

- alle 458 bisherigen Maßnahmenobjekte sind nach Entfernen ausschließlich
  der neuen JRC-CSP-Zuordnung inhaltlich identisch;
- die ursprünglichen CAPRI-/JRC-Klassifikationen und Vokabulare sind erhalten;
- Auflagen, Annotationen und Auflagengeltung sind byteidentisch;
- alle 18 Original-PDFs, das Sidebar-Bild und der PDF-Viewer sind unverändert.

Es stand kein nativer Browser zur Verfügung. Die DOM-Fixture prüft erzeugte
Inhalte und Ereignisbehandlung, aber keine visuelle Darstellung oder native
Download-Dialoge. Ebenso wurde kein tatsächlicher Windows-Lauf durchgeführt.
Die Klassifikationen bleiben fachliche Zuordnungsvorschläge; die zusätzliche
Strukturierung ersetzt keine Freigabe der Förderauslegung.

Die Testdateien liegen unter `tests/v8-*.test.mjs`. Das Protokoll der 34
gezielten Tests steht in `independent-tests-final.tap`; der gesonderte
Archivvergleich in `independent-core-comparison.json`.
