# Räumliche PDF-Übersicht

Die Schaltfläche **3D-Übersicht** im PDF-Fenster öffnet eine zusätzliche
Vollbildansicht des aktuellen Dokuments. Die Maßnahmen liegen an den vier Rändern
des Seitenfelds. Bei vielen Maßnahmen entstehen weitere Reihen nach außen.
Die bestehende Leseansicht behält Dokument, Zoom und Leseposition.

## Entwurfsreferenzen und Entscheidung

Die folgenden KI-generierten Konzeptbilder wurden vom Nutzer bereitgestellt.
**Gew?hlt wurde B: Ma?nahmen am Rand.** Die Karten umgeben das Seitenraster,
damit die Dokumentfl?che frei bleibt. A und C bleiben als verworfene Alternativen
zum Vergleich dokumentiert; ihre Ablage beauftragt keine zus?tzlichen Ansichten.
Die damalige LLM-Empfehlung, B und C zu kombinieren, ist keine beschlossene
Erweiterung.

Alle Bilder vergleichen links Codes mit Hover-Titel und rechts Code plus Titel.
Sie sind Gestaltungsreferenzen, keine Screenshots der Implementierung und keine
fachlichen Quellen. Beispielcodes, PDF-Inhalte, Seitenzahlen und eine im Bild
gezeigte Kategorie ?Global? sind illustrative Angaben, keine Datenanforderungen.
Die Darstellung erfindet keine globalen Zuordnungen im kanonischen Bestand.

### B: Ma?nahmen am Rand ? gew?hlt

![Konzept B: Karten rings um das PDF-Seitenraster, links Codes mit Hover-Titel, rechts Code und Titel.](images/pdf-atlas/concept-b-perimeter.png)

### A: Schwebende Ma?nahmenebene ? Alternative

![Konzept A: Ma?nahmenkarten auf einer eigenen Ebene ?ber dem PDF-Seitenraster.](images/pdf-atlas/concept-a-floating.png)

### C: Ma?nahmen ?ber ihren Seiten ? Alternative

![Konzept C: lokale Karten an den jeweiligen Fundstellen; derselbe Code kann mehrfach erscheinen.](images/pdf-atlas/concept-c-page-anchors.png)

## Bedienung

- **Code / Code + Titel** schaltet die Kartenbeschriftung um. Code ist der
  platzsparende Ausgangszustand. Hover und Tastaturfokus zeigen den vollständigen
  Titel in der Detailleiste; ein Klick heftet die Auswahl an.
- **Maßnahme suchen** durchsucht Codes, Titel und IDs sämtlicher Maßnahmen des
  Dokuments. Die räumlichen Karten bleiben dabei erhalten. Bei mehr als
  30 Treffern lässt sich die Suche weiter eingrenzen.
- **Je Seite** zeichnet für die aktive Maßnahme je sichtbarer Seite eine
  repräsentative Verbindung pro Zuordnungsart. **Je Bereich** zeichnet eine
  Verbindung zu jedem zusammengeführten Bereich. Die Detailleiste nennt die
  Anzahl der Bereiche und der tatsächlich gezeichneten Verbindungen getrennt.
- **Perspektive / Draufsicht**, **Einpassen** und die Zoomtasten steuern die
  Kamera. Ziehen dreht, Umschalt oder die rechte Maustaste plus Ziehen verschiebt,
  das Mausrad zoomt. Auf der fokussierten Zeichenfläche funktionieren auch
  Pfeiltasten, Umschalt plus Pfeiltasten, Plus/Minus und Pos1.
- **Fokussieren** passt die aktive Maßnahme und die verbundenen sichtbaren
  Seiten ein. **Fundstelle lesen** öffnet eine ihrer Fundstellen in der
  bestehenden Leseansicht; **Maßnahme öffnen** verwendet die vorhandene
  Navigation des Dashboards.
- Ein Klick auf einen markierten Bereich öffnet dessen Belege. Bei bereits
  überlappenden Quellmarkierungen werden sämtliche dort getroffenen Belege
  angeboten. Ein Klick auf eine unmarkierte Seitenfläche fokussiert die Seite;
  ein Doppelklick öffnet sie in der Leseansicht.
- Die Paginierung links unten wechselt **Ansichten**, nicht einzelne PDF-Seiten.
  Rechts davon stehen automatisch erzeugte Rastertasten mit der genauen Zahl
  an Zeilen und Spalten. Freie Positionen erscheinen am Ende der Miniatur
  zurückgenommen. Ein Rasterwechsel behält die zuvor erste sichtbare Seite in
  der neuen Ansicht.
- Escape schließt die räumliche Übersicht. Das darunterliegende Quellenfenster
  bleibt geöffnet.

## Bedeutung der Markierungen

Die Übersicht verwendet ausschließlich die vorhandenen, beim Katalogaufbau
projizierten Annotationseigentümer (`owners`). Eine physische Bounding Box kann
mehrere Belege und mehrere Maßnahmen haben. Identische Rechtecke werden zuerst
dedupliziert; ihre Beleg-IDs und Eigentümer werden vollständig vereinigt.

| Kennzeichnung | Grundlage |
| --- | --- |
| Individuelle Maßnahmenfarbe | Genau ein Maßnahmeneigentümer |
| Gedämpftes Violett | Mehrere Maßnahmeneigentümer |
| Bernstein | Noch kein Maßnahmeneigentümer |

Die Farben bleiben innerhalb des Dokuments über Rasterwechsel und Paginierung
stabil. Historische bzw. ersetzte Annotationen erzeugen keine aktuellen Knoten.
Die Farbpalette wiederholt sich bei vielen Maßnahmen; Identität und Navigation
beruhen weiterhin auf der vollständigen Maßnahmen-ID.

Der aktuelle Datenbestand enthält keine ausdrückliche Klassifikation von
Annotationen als „global“ oder „irrelevant“. Diese beiden Bedeutungen werden
daher nicht aus Eigentümeranzahl oder unmarkierter Fläche abgeleitet.

### Zusammenhängende Flächen

`mergeHighlightRegions()` verbindet nur nahe Rechtecke mit identischer
Zuordnung. Standardwerte sind zwei PDF-Punkte Erweiterung und höchstens vier
PDF-Punkte Verbindungsabstand. Fremde Markierungen sperren die Verbindung;
zusätzliche Trennstreifen verhindern ein Umfließen einer schmalen fremden
Markierung. Große Spaltenabstände werden nicht überbrückt.

Der Painter vereinigt die Rechtecke und zulässigen Brücken zunächst zu einer
deckenden Maske. Erst die fertige Fläche erhält ihren weich auslaufenden äußeren
Rand und eine einmalige transparente Einfärbung. Innere Übergänge erhalten
dadurch dieselbe Farbintensität wie die ursprünglichen Rechtecke, ohne dunklere
Mehrfachüberlagerung innerhalb einer Region.

Die Erweiterung schrumpft in der Nähe fremder Rechtecke. Wenn ursprüngliche
Quellrechtecke verschiedener Zuordnung bereits überlappen, wird die zusätzliche
Erweiterung dort konservativ unterdrückt. Die ursprünglichen Quellrechtecke
bleiben erhalten; vorhandene Mehrdeutigkeit wird nicht durch Geometrieänderungen
verdeckt.

Ein Verbindungsanker liegt immer im Mittelpunkt eines ursprünglichen
Rechtecks, möglichst nahe am flächengewichteten Mittelpunkt der Region. Bei
**Je Seite** wird wiederum ein vorhandener Regionsanker nahe dem gewichteten
Mittelpunkt der passenden Seitenbereiche ausgewählt. Eine Verbindung endet
somit auf belegtem Text und nicht im Zwischenraum zweier Spalten.

Diese Verarbeitung ändert die Darstellung. Sie verändert weder die
Annotationen noch ihre fachlichen Zuordnungen oder die kanonischen JSON-Dateien.

## Raster und Kamera

Die Seitengrößen stammen aus den tatsächlichen PDF.js-Viewports. Die
Rasterberechnung prüft die ganzzahligen Spaltenzahlen, berücksichtigt gemischte
Seitengrößen und Abstände und maximiert den gemeinsamen Maßstab innerhalb der
nutzbaren Dokumentfläche. Die Bedienelemente liegen außerhalb der Zeichenfläche;
für die Maßnahmenkarten wird zusätzlich Raum reserviert. Bei gleichem Maßstab
gewinnt das Raster mit weniger freien Positionen.

Die Kamera passt anschließend die tatsächlich projizierten Ecken des
Seitenfelds und der zur Kamera ausgerichteten Karten ein. Eine zusätzliche
Abstandsberechnung hält erhöhte Karten in der standardmäßigen Perspektive vom
PDF-Feld fern, auch bei kleinen Dokumenten.

Die Rasteroptimierung betrifft die unverzerrte Grundanordnung. Sie durchsucht
nicht sämtliche möglichen perspektivischen Raster und Kameraposen. In frei
gedrehten, steilen Ansichten können Karten und Seiten einander in der Projektion
überlagern. **Einpassen** kehrt zur standardmäßigen Gesamtansicht zurück;
**Draufsicht** bietet eine orthografische Ausgangsansicht. Rasterwechsel ordnen
die Szene unmittelbar neu an; eine Übergangsanimation ist nicht enthalten.

## Zuständigkeiten und Ressourcen

| Datei | Aufgabe |
| --- | --- |
| `web/js/pdf-atlas.js` | Dialog, Auswahl, Rastersteuerung, Rendering-Warteschlange und begrenzter Texturcache |
| `web/js/pdf-atlas-model.js` | Eigentümerprojektion für die Ansicht, Raster, Paginierung und Maßnahmen am Rand |
| `web/js/pdf-highlight-regions.js` | Seitenlokale, deterministische Zusammenführung und Verbindungsanker |
| `web/js/pdf-region-painter.js` | Transparente Flächen mit abgerundeten, auslaufenden Außenrändern |
| `web/js/pdf-atlas-camera.js` | Projektionsmathematik, Einpassen und Abstand erhöhter Karten |
| `web/js/pdf-atlas-scene.js` | Three.js-Szene, Kamera, Picking und Freigabe der GPU-Ressourcen |
| `web/pdf-atlas.css` | Dialog, Karten, Legende und Rasterminiaturen |

`SourceViewer.showAtlas()` importiert den Controller erst beim Öffnen und
übergibt das bereits geladene PDF-Dokument. Die Übersicht besitzt dieses
Dokument nicht und ruft weder `destroy()` noch `cleanup()` darauf auf.
Dokumentwechsel, Ausblenden und Schließen invalidieren ausstehende Arbeit.

Es laufen höchstens zwei PDF-Renderaufträge gleichzeitig. Pro Seite sind
höchstens eine Million Canvas-Pixel vorgesehen. Der gemeinsame Zielbestand
liegt bei zehn Millionen Pixeln; mit laufenden Ersatzrenderings liegt die
Cache-/Reservierungsgrenze bei zwölf Millionen Pixeln. GPU-Kopien und temporäre
Markierungsmasken sind darin nicht enthalten. Zoom veranlasst verzögertes
Nachrendern; Hover zeichnet keine PDF-Seiten neu.

Die Szene rendert nur bei Änderungen. Direkte und gemeinsame Kurven werden in
zwei Geometrien gebündelt; ihre Endpunkte verwenden Instanzen. Für die
Verbindungen entstehen dadurch höchstens vier Zeichenaufrufe unabhängig von
der Zahl der gewählten Regionen. Diese Obergrenze gilt für Kurven und Endpunkte,
nicht für die gesamte Szene.

## Verifikation

Die fokussierten Tests lassen sich ohne die Browser-Vendor-Dateien ausführen:

```sh
node --test --test-concurrency=2 \
  tests/pdf-atlas-camera.test.mjs \
  tests/pdf-atlas-controller.test.mjs \
  tests/pdf-atlas-lifecycle.test.mjs \
  tests/pdf-atlas-model.test.mjs \
  tests/pdf-highlight-regions.test.mjs \
  tests/pdf-region-painter.test.mjs \
  tests/pdf-viewer-state.test.mjs \
  tests/source-workspace.test.mjs \
  tests/pdf-target-guides.test.mjs \
  tests/pdf-representation.test.mjs
```

Die optionalen tatsächlichen Canvas-Rastertests verwenden `@napi-rs/canvas`.
Fehlt dieses Testwerkzeug, melden sie ausdrücklich „skipped“. Es ist keine
zusätzliche Laufzeitabhängigkeit der Webanwendung. Controller- und
Lebenszyklustests verwenden kontrollierte PDF-/DOM-/Szenen-Doubles.

Die Freigabe im Browser erfordert zusätzlich die Originaldateien unter
`web/vendor/three/` und `web/vendor/pdfjs/`. Im SCE-Export dieser Änderung waren
deren Inhalte ausgelassen. Deshalb sind tatsächliches WebGL, PDF.js-Rendering,
Schriftlesbarkeit, Kartenplatzierung und Pointer-Interaktion im echten Browser
noch zu prüfen. Mathematische Projektionstests und native Canvas-Tests ersetzen
diese Prüfung nicht.
