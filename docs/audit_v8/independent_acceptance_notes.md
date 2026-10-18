# Unabhängige Prüffälle für V8

Diese Notizen beschreiben die vor der Implementierung aus dem V7-Bestand
abgeleiteten Gegenbeispiele. Die tatsächlichen Testergebnisse werden nach
Abschluss der Implementierung getrennt dokumentiert.

## Klassifikation und Belegbindung

- Der Maßnahmen-Code `G24` in Bayern ist nicht der JRC-Code `jrc:G24`.
  Der Filter muss den vollständig qualifizierten Klassifikationsbezug verwenden.
- Das Nachsaatverbot ist bereits als Tätigkeit **Nachsäen** mit Modalität
  **Verbot** modelliert: unter anderem `fact-6811783ca9da4e75` in
  `req-73059b7e71ea2cd7` und `fact-53d6d8a6b8ff9317` in
  `req-6528d7b9e3b3d06a`. Die bestehende Wortform darf bei der Suche nicht
  übersehen werden.
- Die Auflagen `req-465fe09bdc98cf7a`, `req-7755120837703e85` und
  `req-ec7682a1e769d58e` verbieten Bodenbearbeitung **über notwendige Nachsaat
  hinaus**. Daraus folgt kein Nachsaatverbot.
- Die Nachsaat-Sperrzeit in `req-8c39b8a9173a2224` betrifft Buntbrachen.
  Eine Nachsaatnennung allein belegt keine Grünlandpraxis.
- `req-6814adf396811d60` nennt Rechtsfolgen bei Verstößen. Die konditionale
  Nennung eines Verstoßes begründet keine zusätzliche eigenständige
  Bewirtschaftungsverpflichtung für alle 45 verknüpften Maßnahmen.
- Die tatsächlichen Walzen-Fakten in `req-ff896b306df48a28` und
  `req-52a746e835e813ae` sind Erlaubnisse im Zusammenhang mit Zwischenfrüchten
  und Leguminosen. Sie dürfen weder zu einem Verbot noch ohne zusätzlichen
  Grünlandbeleg zu einer Grünlandpraxis umgedeutet werden.
- Mehrere ausgewählte Klassifikationsfacetten müssen gemeinsam zum selben
  anwendbaren Beleg gehören. Ein Termin einer anderen Variante oder ein
  Verbot einer anderen Tätigkeit darf keinen kombinierten Treffer erzeugen.

## JRC-CSP und Tierarten

- Die beigefügte Liste enthält genau 14 Codes. Originalcodes, deutsche und
  englische Benennungen sowie Quellenmetadaten sollen nachvollziehbar erhalten
  bleiben; eine neue Verwendung als drittes System ändert bestehende CAPRI-
  und JRC-Kennungen nicht.
- Die bereitgestellten Aliaslisten enthalten sehr allgemeine Begriffe wie
  `GVE`, `RGV` und `Rinder`. Sie sind keine hinreichenden Belege für
  Milchkühe, Schweine, Legehennen oder bestimmte andere Geflügelarten.
- Der V7-Tierbestand enthält keine konkret belegte Geflügel-Unterart.
  Geflügelmist und Geflügelkot sind im Bestand Düngungsbezüge; sie dürfen
  keine Geflügelhaltung oder konkrete Art vortäuschen.
- Synthetische, klar gekennzeichnete Testdaten können die Filterlogik für
  Gänse/Puten unter `OPOU` prüfen, ohne diese Tiere in den Katalog einzufügen.

## CSV

- Der Export muss dieselbe vollständig gefilterte Ergebnismenge verwenden wie
  die aktive Übersicht; keine Begrenzung auf die sichtbare Kartenmenge.
- Eine Datensatzzeile pro Maßnahmenfassung; ohne Filter alle regulär
  angezeigten Maßnahmen. Platzhalter bleiben entsprechend der bestehenden
  Übersicht getrennt.
- Die drei Systeme haben jeweils eine eigene Spalte. Mehrere Codes stehen
  kommasepariert in derselben Zelle. Keine langen Auflagen, Facetten oder
  verschachtelten Daten werden ausgegeben.
- Titel mit Trennzeichen, Anführungszeichen und Zeilenumbrüchen dürfen die
  Tabellenstruktur nicht beschädigen. Umlaute müssen in UTF-8 erhalten
  bleiben. Ein Tabellenprogramm darf textuelle Inhalte nicht als Formeln
  ausführen.

## Prüfung der Oberfläche

Die Umgebung hat keinen installierten nativen Browser. Geplant sind deshalb
Tests der echten Darstellungsfunktionen und Ereignisbehandlung in einer
DOM-Fixture, keine Behauptung einer visuellen Browserprüfung.
