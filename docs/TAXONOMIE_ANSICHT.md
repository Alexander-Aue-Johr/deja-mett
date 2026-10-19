# Taxonomien: Sprachwahl und räumliche Navigation

## Deutsche und englische Bezeichnungen

JRC, CAPRI und JRC-CSP haben je eine Sprachwahl **DE | EN** an ihren Filtern
und im Taxonomiefenster. Die Flaggen sind eingebundene SVGs und funktionieren
auch auf Systemen ohne Flaggen-Emojis. Die Wahl bleibt pro System im Browser
gespeichert. Bei gesperrtem Browserspeicher funktioniert sie für die laufende
Sitzung weiter.

Der Katalog enthält deutsche und englische Labels für alle 874 Knoten:
385 JRC-Knoten, 472 CAPRI-Knoten und 17 JRC-CSP-Knoten. Darin enthalten sind
814 Klassen sowie Wurzeln, Abschnitte und Ordnungsgruppen. Die 14
JRC-CSP-Klassen verwenden die bereits vorhandenen deutschen und englischen
Bezeichnungen der Institutsquelle wörtlich.

Die Suche im Taxonomiefenster und in den Klassifikationsfiltern berücksichtigt
beide Sprachen, Codes, vollständige IDs und die vorhandenen Suchaliase. Bei
mehreren Treffern wechselt wiederholtes **Finden** zum nächsten Treffer.
Klasse, Maßnahmenkontext und ausgewählter Beleg bleiben beim Umschalten
von Sprache, Informationsumfang oder 2D/3D erhalten.

Die Sprachwahl betrifft die Bezeichnungen. Die längeren englischen
Definitionen bleiben als **Originalbeschreibung · Englisch** gekennzeichnet.
Die deutschen Projektübersetzungen sind lokale Anzeigebezeichnungen. Unter
**Alle Informationen** stehen Originalbezeichnungen und Hinweise zu
redaktionellen Sonderfällen.

## JRC: Ein Abschnitt pro Tiefenebene

Die Hierarchie der eingebundenen Quelle hat 18 Abschnitte, etwa Pflanzenschutz
oder Grünland und Beweidung. Jeder vollständige Abschnitt (Section) erhält
in 3D eine Ebene entlang der Z-Achse. Seine Klassen der Stufen 1, 2 und 3
stehen mit ihren ursprünglichen Beziehungen in drei Spalten auf dieser
Ebene in X- und Y-Richtung. Der Abschnittstitel steht über den Klassen.
Beim Öffnen eines Abschnitts wird die erste zusammengehörige Klassenfolge
auf einer Höhe ausgerichtet. Beim Auswählen einer Klasse folgt diese
Ausrichtung ihrer jeweiligen Elternfolge.

Die aktive Ebene steht im Vordergrund. Weitere Ebenen werden mit zunehmender
Tiefe kleiner und transparenter. Die Ebenenauswahl oben zeigt den Abschnitt
und seine Position in der Folge der 18 Sections. Nach der letzten Ebene
folgt wieder die erste; in der Gegenrichtung funktioniert der Übergang
ebenso. Die zuletzt besuchte Klasse
je Ebene bleibt während des geöffneten Fensters als Rücksprungziel erhalten.

Ein Abschnittsknoten öffnet in 3D die gesamte zugehörige Section. Beim Öffnen
der Taxonomiewurzel wird der erste Abschnitt gezeigt. In 2D bleibt
der vollständige ursprüngliche Baum einschließlich aller Strukturknoten
sichtbar. Die unbestätigte W14X-Zwischengruppe behält ihre Kennzeichnung.

## CAPRI: Eigene Bereiche für Tabellen und Namensräume

Der vorhandene CAPRI-Bestand umfasst zwölf Tabellen-/Namensraumbereiche aus
den Tabellen 1 bis 9. Eine Tabelle kann mehrere gesonderte Namensräume
enthalten. Jeder Bereich erhält seine eigene Tiefenebene. Dokumentierte
Gruppen bekommen gemeinsame Rahmen, ihre Kategorien stehen in einem Raster
mit bis zu vier Spalten. Beispielsweise werden die 104 REGIO-Zeilen in vier
Spalten und 26 Reihen angeordnet.

Diese Aufteilung erhält den Kontext einer Kategorie. Zum ausgewählten Code
zeigt der Bereich unter dem Diagramm weitere Vorkommen desselben Kürzels
mit ihren jeweiligen Tabellen und Bezeichnungen. Ein Klick öffnet genau
diese andere Definition. Beispielsweise bleiben die verschiedenen
GRAS-Vorkommen als Dauergrünland, Grünfutter oder Gras und Beweidung
unterscheidbar. Die Links drücken übereinstimmende Schreibweise aus; sie
behaupten keine Gleichwertigkeit der Kategorien. Dokumentierte Mitglieder
und REGIO-Querverweise sind weiterhin unter **Alle Informationen** verfügbar.

## Bedienung

Zuerst ins Diagramm oder auf eine Klasse klicken, damit die Tastaturbefehle
für das Diagramm gelten. Suchfelder und Auswahllisten behalten ihre eigene
Tastaturbedienung.

| Eingabe | Wirkung |
| --- | --- |
| Linke Maustaste + Ziehen | Ansicht in X/Y verschieben |
| Mausrad | Zoomen |
| Alt oder Umschalt + linke Maustaste + Ziehen | 3D-Ansicht drehen |
| Rechte oder mittlere Maustaste + Ziehen | 3D-Ansicht drehen |
| Pfeil hoch/runter | Benachbarte Klasse wählen |
| Pfeil links/rechts bei JRC | Übergeordnete Klasse / Kind wählen |
| Pfeiltasten bei CAPRI | Räumlich benachbarte Karte; links am Rand zum übergeordneten Gruppenknoten, rechts vom Gruppenknoten zu seinen Kategorien |
| Strg + Pfeil hoch/runter | Nächste/vorherige 3D-Ebene, zyklisch |
| Pos1 / Home | Aktive Klasse zentrieren |
| R | 3D-Kamera zurücksetzen |
| + / − | Vergrößern / verkleinern |
| Umschalt + Pfeiltasten in 2D | Ansicht verschieben |
| Esc | Fenster schließen |

Die Ebenenauswahl sowie die beiden Pfeilbuttons funktionieren auch ohne
Tastenkombination. **Ebene einpassen** zeigt den gesamten aktiven Bereich;
**Aktive Klasse** kehrt zur Auswahl zurück. Sprache und 2D/3D werden je
System gespeichert. JRC und CAPRI starten beim ersten Öffnen mit 3D,
JRC-CSP hat ausschließlich 2D. Die Einstellung für reduzierte Bewegung
unterdrückt animierte Ebenenübergänge.

## Pflege und technische Grenzen

Die vollständigen Labels stehen in
`tools/taxonomy_sources/labels_de_en.json`, nach vollständiger Knoten-ID
geordnet. `python -m tools.build_taxonomies` übernimmt sie in
`data/taxonomies.json`, `data/vocabularies.json` und das bestehende
JRC-Hierarchiemodell in der Filterrichtlinie. Die Dateien sind offline und
wiederholbar aufbaubar. Fehlende oder leere Übersetzungen sowie unbekannte
Katalogeinträge führen vor dem Schreiben zum Fehler. Neue Quellenklassen
benötigen daher einen deutschen und einen englischen Eintrag.

`labels.de` und `labels.en` sind die expliziten Anzeigefelder. Das bestehende
`label` enthält für ältere Verbraucher den deutschen Wert. `original_label`
und die ursprünglichen Quellenbeschreibungen bleiben erhalten.
`label_catalog` dokumentiert Herkunft und Prüfsumme des Übersetzungskatalogs;
`label_note` erklärt Sonderfälle. Codes, Namensräume, Elternbeziehungen und
Maßnahmenzuordnungen werden durch die Übersetzungen nicht abgeleitet.

Die 3D-Ansicht verwendet CSS-Perspektive und räumlich angeordnete Ebenen ohne
zusätzliche Downloads oder Bibliotheken. Während Verschieben, Zoomen und
Drehen wird nur die Kameratransformation aktualisiert. Fünf Ebenen werden
gleichzeitig vorgehalten; während eines Übergangs kann eine ausblendende
sechste hinzukommen. Große Einzelbereiche können weiterhin breiter oder
höher als das Fenster sein. Die Tiefennavigation reduziert den Umfang auf
den aktiven Bereich; Verschieben und Zoomen bleiben dafür verfügbar.
