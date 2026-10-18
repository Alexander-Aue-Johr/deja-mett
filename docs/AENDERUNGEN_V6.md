# Deja METT V6

Stand: 8. Oktober 2026. Grundlage ist das beigefügte V5-Projekt mit seinem dokumentierten vollständigen PDF-Seitenabgleich. Anwendung, Daten, sämtliche 18 Original-PDFs und die Startkonfiguration sind im Projekt enthalten.

## Wiederholte PDF-Aufrufe

Ein weiterer Klick auf dieselbe Quelle verwendet die vorhandene PDF-Ansicht. Der Viewer behält Bedienleiste, Seiten, Canvas, Markierungen und Zoom. Noch laufende identische Dokument- und Seitenanforderungen werden gemeinsam genutzt. Eine andere Auswahl derselben PDF aktualisiert die Auswahl und die notwendigen Farben. Seitenmarkierungen werden erst für die Zielseite und nahe Seiten aufgebaut; beim Blättern erscheinen die übrigen Markierungen weiterhin vollständig.

Der mitgelieferte Trace wurde bis zum tatsächlichen Aufruf D21 × D19 auf physischer Seite 56 von `doc-01` zurückverfolgt. Die drei ursprünglichen Klick-Handler benötigen dort 520,122, 557,208 und 548,142 Millisekunden. Ein Vergleich der tatsächlichen beiden Viewer-Implementierungen mit identischen V5-Daten zählt beim zweiten und dritten gleichen Klick in V6 **keine neuen Markierungsbuttons, Canvas-Elemente, Seitenrender oder Markierungsattribute**. V5 erstellt dagegen pro Klick 7.463 Buttons und drei Canvas-Elemente neu.

Dieser Vergleich zählt Arbeitsschritte in einem kontrollierten DOM/PDF-Modell. Er ist keine neue Laufzeitmessung auf dem Nutzerrechner. Die alte Version speicherte die PDF-Dokumente bereits; dreifaches Herunterladen wird deshalb nicht als Ursache behauptet. Einzelheiten, Grenzen und reproduzierbarer Vergleich: [audit_v6/pdf_performance.md](audit_v6/pdf_performance.md).

## Alle Teile einer Quelle pulsieren

Die Animation umfasst jetzt sämtliche angelegten Rechtecke der logischen Auswahl. Das gilt für mehrere Zeilen, den wiederholten Einleitungssatz, einen getrennten Haupttext und Seitenfortsetzungen. Deckungsgleiche Rechtecke werden einmal animiert und behalten alle ihre Quellenzuordnungen. Neue Klicks ersetzen laufende Animationen, statt sie zu stapeln; die Einstellung für reduzierte Animationen bleibt wirksam.

Die zwei gemeldeten Originalfälle sind als Regressionen enthalten: Der Antragstellerabsatz auf `doc-04`, Seite 35, umfasst neun ausgewählte Rechtecke; der Weidenabschnitt auf Seite 39 umfasst vier. Alle werden gemeinsam angesprochen.

## JSON und Quellenbereich

Ein bereits geöffneter identischer JSON-Datensatz behält seinen Baum und die geöffneten Äste. Die Auswahl wird wieder in den sichtbaren Bereich gebracht. Drei gleichzeitig gestartete identische Aufrufe teilen sich eine Ladeanforderung. Beim Wechsel von Datei, Feld oder Maßnahmenkontext wird die Auswahl aktualisiert. Überholte Antworten können eine neuere Auswahl nicht überschreiben.

Unveränderte Sichtbarkeit von PDF- und JSON-Pane schreibt das Quellenlayout nicht noch einmal. Echte Größenänderungen und das unabhängige Ein-/Ausblenden funktionieren weiterhin.

## Quellentreue Auflagen und nachvollziehbare Ablösung

- **65** geprüfte ältere Zusammenfassungen oder Sammelauflagen sind abgelöst.
- **99** aktive Einträge wurden am Original präzisiert.
- Alle **2.473** bestehenden Auflagenpositionen bleiben stabil: **2.408 aktiv**, **65 archiviert**.
- **26.339** aktive Maßnahmen-Auflagen-Verbindungen sind ihrem eigenen, unmittelbaren Parent- oder gemeinsamen Geltungsbereich ausdrücklich zugeordnet.
- Der aktive Bestand enthält **3.570 Fakten**, **408 Regeln** und **1.329 numerische/zeitliche Filterfacetten**.

Beim H33-Beispiel bleibt der vollständige Mindestflächensatz an JSON-Position `/1302` aktiv. Die ältere Zusammenfassung an `/1305` mit dem Zusatz zu Trägerkriterien und Teich-Sonderbestimmungen wird ausschließlich als abgelöster Datensatz aufbewahrt. Ihre Quellenrechtecke werden durch die aktive Auflage weiterhin abgedeckt. Unter **Datenhistorie** lässt sich die Ablösung einschließlich Originaldatensatz im JSON nachvollziehen.

Sammeltexte mit mehreren alternativen Schnittterminen hängen nicht mehr zusätzlich an jeder einzelnen Variante. Jede Variante erhält nur ihre belegten Nachfolger. Die Bereinigung umfasst auch nachgewiesene Fehler einzelner strukturierter Angaben, etwa eine Höchstgrenze, eine Sieben-Tage-Frist und den Bezug eines Flächenanteils. Unterschiedliche Förderfassungen und echte Zusatzauflagen bleiben getrennt.

Verfahren, Beispiele und Grenzen: [DATENBEREINIGUNG_V6.md](DATENBEREINIGUNG_V6.md). Die vollständigen Entscheidungen und ihre Vorher-/Nachher-Zustände liegen in `audit_v6/`.

## Prüfung und bestehende Funktionen

Der endgültige Testumfang und die Ergebnisse stehen in `qa/release-v6.json`. Dazu gehören die projektweiten JavaScript- und Python-Tests, die Katalogvalidierung, der tatsächliche lokale Start/HTTP-Abruf und die unveränderten PDF-Prüfsummen. Ein neuer visueller Browserlauf war in dieser Umgebung nicht möglich: Der lokale Browser fehlte, der entfernte Testbrowser erreichte den lokalen Server nicht. Es wird keine visuelle Browserabnahme oder Windows-Ausführung behauptet.

Die eigene/Parent/gemeinsame Auflagenansicht, das Sidebarbild, die Brotkrumennavigation, die Kombinationsmatrix und die VS-Code-Portabfrage bleiben enthalten. Der vollständige PDF-Seitenabgleich ist weiterhin als **V5-Prüfung** dokumentiert. V6 ist eine gezielte Quellen- und Datenbereinigung und behauptet keine neue vollständige Freigabe sämtlicher unveränderter Fakten.
