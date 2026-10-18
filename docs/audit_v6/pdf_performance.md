# PDF-Viewer: Trace, Wiederholungen und mehrteilige Markierungen

## Ergebnis

Ein weiterer Klick auf dieselbe PDF-Quelle verwendet nun die vorhandene Ansicht: Bedienleiste, PDF-Seiten, Canvas, Markierungsbuttons und Zoom bleiben bestehen. Es wird erneut zur Quelle gescrollt und die vollständige Auswahl hervorgehoben. Auch noch laufende Dokument- und Seitenanforderungen werden geteilt.

Markierungen entstehen erst für die Zielseite und Seiten in der Nähe des sichtbaren Ausschnitts. Ihre unveränderlichen Rechtecke, die Zusammenfassung deckungsgleicher Quellen und die Namen der zugehörigen Maßnahmen werden gespeichert. Ein Wechsel der Auswahl oder der betrachteten Maßnahme aktualisiert die Farben bereits vorhandener Buttons. Identische Werte werden nicht nochmals in das DOM geschrieben.

Die beiden gemeldeten langen Quellen sind mit ihren tatsächlichen Datensätzen geprüft: Der Antragstellertext auf Seite 35 von `doc-04` aktiviert alle **neun** zugehörigen Rechtecke, der Weidenabschnitt auf Seite 39 alle **vier**. Vorspann und Haupttext bleiben getrennte PDF-Rechtecke derselben logischen Auswahl.

## Was der mitgelieferte Trace zeigt

Ausgewertet wurde `Trace-20261008T114715.json.gz` mit **59.669 Ereignissen**. Die Aufnahme enthält auch 66 Screenshot-Frames. Zwei Frames wurden lokal betrachtet und erlauben die Zuordnung des reproduzierten Falls:

- Kombination D21 mit D19;
- Bayern, VNP-Kombinationstabelle 2025–2029 für Wiesen;
- `doc-01`, physische Seite **56 von 98**;
- Beziehung `rel-529c29012e2f28ca` mit vier Quellenreferenzen.

Die drei aufgezeichneten Klick-Handler dauern **520,122 ms**, **557,208 ms** und **548,142 ms**. Im Anschluss wiederholen sich umfangreiche Stil- und Layoutberechnungen. Drei durch `goAnnotation` ausgelöste Stilberechnungen betreffen jeweils 7.757 Elemente; die zugehörigen Layouts melden jeweils 7.966 veränderte Objekte. Damit passt das beobachtete Ruckeln zum wiederholten Aufbau der Quellansicht.

Die CPU-Stichproben zeigen über die gesamte Aufnahme unter anderem folgende Zeiten einschließlich Unteraufrufen:

| Funktion | Gesampelte Zeit |
| --- | ---: |
| `loadDocument` | 1.306,768 ms |
| `buildPages` | 1.072,164 ms |
| `refreshHighlights` | 923,069 ms |
| `category` | 302,806 ms |
| `applyVisibility` | 282,211 ms |
| `relationCategory` | 263,738 ms |

Diese Werte überlappen sich durch verschachtelte Aufrufe und dürfen nicht addiert werden. CPU-Sampling misst außerdem nicht jeden Funktionsaufruf einzeln. Die vollständigen aggregierten Werte, Trace-Prüfsumme und Layout-Ereignisse stehen in [pdf_trace_summary.json](pdf_trace_summary.json). Der ursprüngliche Trace und die extrahierten Screenshotbilder werden nicht in das Projektpaket übernommen.

Der alte Viewer speicherte die PDF.js-Dokument-Promises bereits. Der hauptsächliche wiederholte Aufwand bestand deshalb im Neubau von Ansicht, Seiten und Markierungen sowie den erneuten Beziehungsauswertungen. Aus dem Trace wird ausdrücklich kein dreimaliger Download derselben PDF abgeleitet.

## Vergleich am tatsächlich betroffenen Datensatz

Für den Vergleich laufen der unveränderte V5-Viewer und der V6-Viewer gegen **denselben unveränderten V5-Katalog**. Damit verbessert die separate Datenbereinigung das Ergebnis dieses Vergleichs nicht künstlich. Dreimal wird dieselbe Beziehung geöffnet; als nahe Seiten werden 55, 56 und 57 vorgegeben. Das kontrollierte DOM/PDF-Modell zählt die tatsächlich ausgelösten Arbeiten der beiden Implementierungen.

| Arbeit pro Klick | V5, erster Klick | V5, jeder weitere gleiche Klick | V6, erster Klick | V6, jeder weitere gleiche Klick |
| --- | ---: | ---: | ---: | ---: |
| Neue Markierungsbuttons | 7.463 | 7.463 | 1.654 | **0** |
| Neue Canvas-Elemente | 3 | 3 | 3 | **0** |
| PDF-Seitenanforderungen | 3 | 3 | 3 | **0** |
| Aufrufe zum Rendern einer PDF-Seite | 3 | 3 | 3 | **0** |
| Ersetzung der Viewer-Bedienoberfläche | 1 | 1 | 1 | **0** |
| Erfasste Attributänderungen an Markierungen | 29.852 | 29.852 | 6.616 | **0** |
| Zugriffe auf die Beziehungsliste | 53.579 | 53.579 | 66 | **0** |

Über alle drei Klicks erstellt V5 im Vergleich **22.389 Markierungsbuttons** und **neun Canvas-Elemente**, V6 **1.654 Markierungsbuttons** und **drei Canvas-Elemente**. Die weiteren Klicks aktualisieren den Zielausschnitt und die kurze Hervorhebung der Auswahl.

Auf Seite 56 allein liegen 1.349 verschiedene aktive Rechtecke. Die ursprüngliche Markierung aller zugeordneten Angaben innerhalb einer PDF bleibt verfügbar: Beim Blättern werden die Markierungen weiterer Seiten angelegt. Sie sind nicht dauerhaft unsichtbar und werden nicht aus den Daten entfernt.

Die protokollierten Zähler beweisen den entfallenen Aufwand. Sie sind **keine Messung der Laufzeit, Framerate oder Beschleunigung auf dem Rechner des Nutzers**. Das Modell ersetzt echtes PDF-Zeichnen, CSS-Layout und GPU-Arbeit. Je nach Größe des PDF-Panes kann der echte `IntersectionObserver` außerdem mehr oder weniger Nachbarseiten einbeziehen. Ein neuer Browser-Vergleich war in der bereitgestellten Umgebung nicht ausführbar; der lokale Browser fehlte und der entfernte Browser konnte den lokalen Server nicht erreichen.

Der Vergleich ist mit einer entpackten V5-Version erneut ausführbar:

```bash
node tools/benchmark_pdf_viewer_v6.mjs --baseline /Pfad/zur/V5/deja-mett
```

Vollständige Zähler, identische Eingabedaten und Code-Prüfsummen: [pdf_workload.json](pdf_workload.json).

## Umsetzung

### Ansicht und Laden wiederverwenden

`SourceViewer.open` unterscheidet zwischen einer neuen Ansicht, einem anderen Dokument und einer anderen Auswahl innerhalb desselben Dokuments. Beim wiederholten Öffnen derselben Quelle wird die bestehende Shell erhalten. Die Methode setzt weder Zoom noch Canvas zurück. Das bleibt auch beim tatsächlichen Aufruf über `SourceWorkspace.open` sowie beim Aus- und Einblenden des PDF-Panes erhalten, solange sich die notwendige Renderbreite nicht geändert hat.

Gleichzeitige Anforderungen derselben PDF verwenden eine gemeinsame laufende Ladeoperation. Die aktuellste Auswahl entscheidet anschließend über den Zielausschnitt. Eine während des Ladens gewählte andere Seite erhält Vorrang vor dem alten Quellenklick. Abgelöste Dokumentanforderungen dürfen weder eine andere PDF ersetzen noch zurück zu ihrem alten Ziel scrollen.

Auch die Wartephase vor dem eigentlichen PDF.js-Seitenrender ist nun registriert. Zwei Aufrufe für dieselbe Seite starten deshalb nicht zweimal `getPage`. Bei Zoom, Dokumentwechsel oder Schließen werden alte Aufträge entwertet. Eine verspätet zurückkehrende alte Seite darf kein Canvas in die neue Ansicht einsetzen und deren Renderstatus nicht entfernen.

### Rechtecke und Beziehungen speichern

`web/js/pdf-highlight-index.js` bildet einen Index pro Dokument und Seite. Historische Annotationen mit `historical_only` gehören weiterhin zum Datenbestand, aber nicht zu den aktiven Markierungen.

Deckungsgleiche Rechtecke bleiben eine gemeinsame anklickbare Oberfläche. Ihre sämtlichen Annotationen und Besitzer bleiben für das Quellen-Popup erhalten. Nur exakt gleiche Geometrie wird zusammengefasst; unterschiedliche oder bloß überlappende Rechtecke werden nicht zusammengezogen. PDF-Koordinaten werden durch diese Optimierung nicht verändert.

Die Beziehungskategorie eines Besitzers wird pro aktuell betrachteter Maßnahme nur einmal ausgewertet. Resultate für Annotationen werden ebenfalls gespeichert. Der bestehende Vertrag von `relationCategory` bleibt maßgeblich: dokumentierte Erweiterungsrichtung, Gegenrichtung, Kombinierbarkeit und Ausschlusspriorität ändern sich nicht. Bis zu sechs bereits besuchte Maßnahmenkontexte bleiben im Speicher; die Daten werden beim erneuten Laden des Katalogs neu aufgebaut.

Beim Verlassen einer Seite können deren Markierungsbuttons aus dem DOM entfernt werden; ihre geometrischen Gruppen bleiben im Index. Fertige Canvas-Seiten verwenden einen kleinen Vorrat mit Zielgröße acht. Seiten im aktuellen Vorladebereich sowie die aktuelle Zielseite werden dabei vor Verdrängung geschützt; in einem ungewöhnlich großen gleichzeitig sichtbaren Bereich kann dieser Schutz die Zielgröße vorübergehend überschreiten.

### Mehrteilige Quellen gemeinsam hervorheben

Der bisherige Animationsaufruf verwendete `querySelector` und fand dadurch nur das erste Rechteck einer Annotation. V6 prüft alle momentan angelegten Rechteckgruppen gegen die gesamte Auswahl. Damit werden sowohl mehrere Zeilen einer einzelnen Annotation als auch getrennte Annotationen für Vorspann, Haupttext oder Seitenfortsetzung gemeinsam hervorgehoben.

Eine deckungsgleiche Gruppe wird einmal animiert, auch wenn sie mehrere ausgewählte Quell-IDs enthält. Nachträglich sichtbar werdende Quellteile teilen denselben Ablaufzeitpunkt. Ein weiterer Klick ersetzt laufende Animationen. Das Abschalten der Farbe „Ausgewählte Angabe“ beendet auch eine bereits laufende orange Animation. Die Einstellung für reduzierte Animationen wird beachtet.

Zoom und eine tatsächliche Breitenänderung rendern weiterhin in der passenden Auflösung und behalten den relativen Lesepunkt innerhalb der Seite. Gleicher Zoom oder unveränderte Breite verursachen keinen erneuten Seitenaufbau.

## Prüfung und Grenzen

Die neuen Regressionen prüfen unter anderem drei identische Klicks, unveränderte DOM-/Canvas-Identität, Wechsel von Auswahl und Maßnahme, Dokumentauswahl über den vorhandenen Selektor, zusammenfallende Rechtecke, alle Quellteile der beiden gemeldeten Original-Datensätze, ausstehende Ladeoperationen, Abbruch beim Schließen, Zoom, Größenänderung, die Canvas-Vorratshaltung und das tatsächliche Zusammenspiel mit dem Quellen-Workspace.

Der gezielte Lauf umfasst zusammen mit den bestehenden PDF- und Workspace-Prüfungen **44 bestandene Tests**. Sein Protokoll liegt in pdf_targeted_tests.tap (Git-Historie). Diese JavaScript-Prüfungen sichern Verhalten und Arbeitsschritte; sie ersetzen keine visuelle Browserabnahme. Die abschließenden projektweiten Prüfungen sind separat im Release-Prüfbericht dokumentiert.
