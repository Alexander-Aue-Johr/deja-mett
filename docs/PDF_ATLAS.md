# Räumliche PDF-Übersicht

Die Schaltfläche **3D-Übersicht** im PDF-Fenster öffnet eine zusätzliche
Vollbildansicht des aktuellen Dokuments. **B · Am Rand** ordnet Maßnahmenkarten
an den vier Rändern des Seitenfelds an; **C · Bei den Seiten** zeigt lokale
Maßnahmenkarten oberhalb ihrer jeweiligen Seiten. Die bestehende Leseansicht
behält Dokument, Zoom und Leseposition.

## Entwurfsreferenzen und Entscheidung

Die folgenden KI-generierten Konzeptbilder wurden vom Nutzer bereitgestellt.
Zunächst wurde **B: Maßnahmen am Rand** gewählt und umgesetzt. Mit der
anschließenden ausdrücklichen Nutzeranfrage ist nun auch **C: Maßnahmen bei
ihren Seiten** beauftragt und als umschaltbare Ansicht implementiert. Die
damalige LLM-Empfehlung allein war noch kein Auftrag für diese Erweiterung.
A bleibt als nicht implementierte Alternative zum Vergleich dokumentiert.

Alle Bilder vergleichen links Codes mit Hover-Titel und rechts Code plus Titel.
Sie sind Gestaltungsreferenzen, keine Screenshots der Implementierung und keine
fachlichen Quellen. Beispielcodes, PDF-Inhalte, Seitenzahlen und eine im Bild
gezeigte Kategorie „Global“ sind illustrative Angaben, keine Datenanforderungen.
Die Darstellung erfindet keine globalen Zuordnungen im kanonischen Bestand.

### B: Maßnahmen am Rand – Standardansicht

![Konzept B: Karten rings um das PDF-Seitenraster, links Codes mit Hover-Titel, rechts Code und Titel.](images/pdf-atlas/concept-b-perimeter.png)

### A: Schwebende Maßnahmenebene – Alternative

![Konzept A: Maßnahmenkarten auf einer eigenen Ebene über dem PDF-Seitenraster.](images/pdf-atlas/concept-a-floating.png)

### C: Maßnahmen über ihren Seiten – zusätzliche Ansicht

![Konzept C: lokale Karten an den jeweiligen Fundstellen; derselbe Code kann mehrfach erscheinen.](images/pdf-atlas/concept-c-page-anchors.png)

## Bedienung

Die Ausgangseinstellungen sind **B · Am Rand**, **Auf diesen Seiten**, **Direkt**,
**Je Seite** und **Code**. **Alle Direktverbindungen** ist ausgeschaltet.

- **B · Am Rand / C · Bei den Seiten** wechselt die räumliche Anordnung. B
  verwendet bei vielen Maßnahmen weitere Reihen nach außen. C kann dieselbe
  Maßnahme auf mehreren Seiten zeigen; alle Karten behalten dieselbe fachliche
  Maßnahmen-ID und Farbe.
- **Auf diesen Seiten / Im ganzen Dokument** begrenzt die angezeigten
  Maßnahmenkarten auf die aktuelle Seitenansicht oder zeigt sämtliche
  Maßnahmen des Dokuments. Der Seitenfilter prüft tatsächliche Textregionen und
  berücksichtigt alle Zuordnungsarten, unabhängig vom Verbindungsfilter.
  Eine bloße Dokumentzugehörigkeit oder ein Beleg ohne Rechteck genügt nicht.
- **Direkt / Gemeinsam / Für alle / Alle Zuordnungen** filtert sowohl die
  farbigen Textmarkierungen als auch die Verbindungslinien. „Gemeinsam“ betrifft
  die Zuordnung zu mehreren Maßnahmen. „Für alle“ verlangt eine ausdrücklich
  globale Zuordnung; fehlt sie, zeigt die Ansicht einen entsprechenden Hinweis.
- **Alle Direktverbindungen** verbindet sämtliche angezeigten Maßnahmen mit
  ihren direkten Textbereichen auf den aktuellen Seiten. Ein Lichtband läuft
  von der Maßnahme zum Text. Der Schalter ist nur im Filter „Direkt“ verfügbar
  und wird beim Wechsel zu einer anderen Zuordnungsart ausgeschaltet.
- **Code / Code + Titel** schaltet die Kartenbeschriftung um. Code ist der
  platzsparende Ausgangszustand. Hover und Tastaturfokus zeigen den vollständigen
  Titel in der Detailleiste; ein Klick heftet die Auswahl an.
- **Maßnahme suchen** durchsucht Codes, Titel und IDs der angezeigten Maßnahmen.
  Unter „Im ganzen Dokument“ umfasst die Suche den gesamten Dokumentbestand.
  Die räumlichen Karten bleiben erhalten. Bei mehr als 30 Treffern lässt sich
  die Suche weiter eingrenzen.
- **Je Seite** zeichnet für die aktive Maßnahme je sichtbarer Seite eine
  repräsentative Verbindung pro Zuordnungsart. **Je Bereich** zeichnet eine
  Verbindung zu jedem zusammengeführten Bereich. Die Detailleiste nennt die
  Anzahl der Bereiche und der tatsächlich gezeichneten Verbindungen getrennt.
  Im Modus „Alle Direktverbindungen“ bleibt die Zusammenfassung je Maßnahme
  getrennt, damit keine Verbindung einem fremden Maßnahmenknoten zugeschlagen wird.
- **Perspektive / Draufsicht**, **Einpassen** und die Zoomtasten steuern die
  Kamera. Ziehen dreht, Umschalt oder die rechte Maustaste plus Ziehen verschiebt,
  das Mausrad zoomt. Auf der fokussierten Zeichenfläche funktionieren auch
  Pfeiltasten, Umschalt plus Pfeiltasten, Plus/Minus und Pos1.
- **Fokussieren** passt die aktive Maßnahme und die verbundenen sichtbaren
  Seiten ein. **Fundstelle lesen** öffnet die erste Fundstelle, die zur aktuellen
  Seitenansicht und zum gewählten Zuordnungsfilter passt. Gibt es keine, ist
  diese Schaltfläche deaktiviert. **Maßnahme öffnen** verwendet unabhängig davon
  die vorhandene Navigation des Dashboards.
- Ein Klick auf einen markierten Bereich öffnet dessen Belege. Bei bereits
  überlappenden Quellmarkierungen werden sämtliche dort getroffenen Belege
  angeboten. Ein Klick auf eine unmarkierte Seitenfläche fokussiert die Seite;
  ein Doppelklick öffnet sie in der Leseansicht.
- Die Paginierung links unten wechselt **Ansichten**, nicht einzelne PDF-Seiten.
  Rechts davon stehen automatisch erzeugte Rastertasten mit der genauen Zahl
  an Zeilen und Spalten. Freie Positionen erscheinen am Ende der Miniatur
  zurückgenommen. Ein Rasterwechsel behält die zuvor erste sichtbare Seite in
  der neuen Ansicht.
- **Spalten / Zeilen / Übernehmen** legt ein eigenes Raster unabhängig von den
  Vorgabetasten fest, beispielsweise 1 × 1, 2 × 3 oder 7 × 2. Auch ein Dokument
  mit nur einer Seite kann mehrere Rasterpositionen reservieren. Ungültige
  Eingaben verändern die aktive Ansicht nicht und werden mit einem Hinweis
  abgewiesen. Eine Rastervorgabe beendet den manuellen Rastermodus.
- Escape schließt zunächst offene Suchergebnisse, anschließend die räumliche
  Übersicht. Das darunterliegende Quellenfenster bleibt geöffnet, auch wenn
  eine inzwischen deaktivierte Paginierungstaste zuvor den Fokus hatte.

## Bedeutung der Markierungen

Die Übersicht verwendet ausschließlich die vorhandenen, beim Katalogaufbau
projizierten Annotationseigentümer (`owners`). Eine physische Bounding Box kann
mehrere Belege und mehrere Maßnahmen haben. Identische Rechtecke werden zuerst
dedupliziert; ihre Beleg-IDs und Eigentümer werden vollständig vereinigt.

| Kennzeichnung | Grundlage |
| --- | --- |
| Individuelle Maßnahmenfarbe | Genau ein Maßnahmeneigentümer |
| Gedämpftes Violett | Mehrere Maßnahmeneigentümer |
| Zurückhaltendes Blaugrau | Ausdrücklich globale Zuordnung; im aktuellen Bestand nicht vorhanden |

Annotationen ohne Maßnahmeneigentümer erfüllen keinen der Zuordnungsfilter.
Sie bleiben im Datenbestand erhalten; auch „Alle Zuordnungen“ macht aus einem
noch unzugeordneten Bereich keine bestätigte Zuordnung.

Die Farben bleiben innerhalb des Dokuments über Rasterwechsel und Paginierung
stabil. Historische bzw. ersetzte Annotationen erzeugen keine aktuellen Knoten.
Die Farbpalette wiederholt sich bei vielen Maßnahmen; Identität und Navigation
beruhen weiterhin auf der vollständigen Maßnahmen-ID.

Der aktuelle Datenbestand enthält keine ausdrückliche Klassifikation von
Annotationen als „global“ oder „irrelevant“. Diese beiden Bedeutungen werden
daher nicht aus Eigentümeranzahl oder unmarkierter Fläche abgeleitet.
Auch eine gemeinsame Auflage oder ein Rechteck, das zufällig allen aktuell
sichtbaren Maßnahmen zugeordnet ist, wird nicht als global eingestuft. Im
aktuellen Bestand liefert **Für alle** deshalb keine Treffer.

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

Ein manuelles Raster erhält seine vorgegebenen Zeilen und Spalten auch bei
Fenstergrößenänderung und beim Wechsel zwischen B und C. Technische Grenzen
sind **1 bis 1.024 je Achse** und **höchstens 65.536 Rasterpositionen**. Werte
werden nicht stillschweigend gekürzt. Große Miniaturen werden als Canvas
gezeichnet, damit nicht für jede freie Position ein DOM-Element entsteht.
Paginierung und Seitenreihenfolge folgen derselben Berechnung wie bei den
Vorgaben. Bei einer automatisch notwendigen Rasteränderung bleibt die vorher
erste sichtbare Seite in der neuen Ansicht enthalten.
Bei sehr langen oder breiten manuellen Rastern erweitert sich die hintere
Clipping-Ebene der Kamera passend zur Szene, damit auch gültige Raster mit
vielen freien Positionen sichtbar bleiben.

### Seitenbezogene Anordnung C

C reserviert oberhalb jeder Seitenreihe Platz für lokale Maßnahmenkarten.
Eine Maßnahme erhält auf jeder Seite mit einer passenden Textregion eine
eigene Karte. Die Karte trägt eine eindeutige Darstellungs-ID sowie die
unveränderte fachliche Maßnahmen-ID und Seitennummer; die Verbindung startet
deshalb beim richtigen lokalen Knoten. Klick und Fokus beziehen sich weiterhin
auf die kanonische Maßnahme.

Die Kartenbänder vergrößern bei Bedarf Zeilen- und Spaltenabstände. Die
ursprünglichen Seitenflächen und Seitenverhältnisse bleiben erhalten. Dichte
Kartenbänder verwenden mehrere Spalten. Bei bis zu zwölf lokalen Karten pro
Seite erhalten die Beschriftungen mehr Platz: Sie werden etwas größer angelegt
und auf höchstens ein Viertel der Seitenhöhe begrenzt. Der Abstand berücksichtigt
ihre lokale Projektion, statt den großen Außenabstand von B zu übernehmen.
Dichtere Seiten behalten kompakte Karten mit höchstens einem Zwölftel der
Seitenhöhe. Karten und Seiten überdecken sich in den Layoutkoordinaten nicht.

Bei **Im ganzen Dokument** bleiben Maßnahmen ohne Fundstelle in der aktuellen
Seitenansicht erreichbar: Sie liegen an einem gesonderten Rand um die lokale
Anordnung. Verbindungslinien führen weiterhin ausschließlich zu sichtbaren
PDF-Seiten. Eine angeheftete, durch den Seitenfilter vorübergehend ausgeblendete
Maßnahme wird beim Zurückkehren zu ihren Seiten wieder ausgewählt.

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
| `web/js/pdf-atlas-model.js` | Eigentümerprojektion, Sichtbarkeits-/Zuordnungsfilter, freie Raster, Paginierung und Anordnungen B/C |
| `web/js/pdf-highlight-regions.js` | Seitenlokale, deterministische Zusammenführung und Verbindungsanker |
| `web/js/pdf-region-painter.js` | Transparente Flächen mit abgerundeten, auslaufenden Außenrändern |
| `web/js/pdf-atlas-camera.js` | Projektionsmathematik, Einpassen und Abstand erhöhter Karten |
| `web/js/pdf-atlas-scene.js` | Three.js-Szene, Kamera, lokale Karteninstanzen, gerichteter Linieneffekt und GPU-Ressourcen |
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
Nachrendern; Hover zeichnet keine PDF-Seiten neu. Ein Zuordnungsfilterwechsel
verwirft die alten eingefärbten Texturen und rendert sie mit dem neuen Filter.
Dabei gelten dieselben Abbruch- und Speichergrenzen.

Ohne laufenden Linieneffekt rendert die Szene nur bei Änderungen. Kurven werden
je Zuordnungsart in einer Geometrie gebündelt; ihre Endpunkte verwenden
Instanzen. Pro Zuordnungsart entstehen dadurch zwei Zeichenaufrufe unabhängig
von der Zahl der Verbindungen: im Modus „Alle Direktverbindungen“ zwei, bei
drei vorhandenen Zuordnungsarten höchstens sechs. Diese Obergrenze betrifft
Kurven und Endpunkte, nicht die gesamte Szene.

Auch die Maßnahmenmarker und ihre senkrechten Stützen werden gebündelt:
Eine Instanzgeometrie und eine Liniengeometrie genügen für sämtliche Knoten.
Die zur Kamera ausgerichteten Beschriftungen bleiben einzelne DOM-Karten. Eine
Gesamtansicht mit sehr vielen lokalen Karten in C benötigt zum Lesen weiterhin
Zoom, Fokussierung oder ein kleineres Seitenraster.

Der Linieneffekt verändert einen gemeinsamen Zeitwert im Material; er baut
weder Kurvengeometrien noch Endpunkte in jedem Bild neu auf. Seine Richtung ist
**Maßnahme → PDF-Text**. Bei `prefers-reduced-motion: reduce` bleiben dieselben
Verbindungen statisch sichtbar. Bei verborgenem Browser-Tab pausiert das
Rendering; Ausschalten, Kontextverlust und Schließen beenden die laufende
Animation. Die GPU-Ressourcen werden beim Schließen freigegeben, das gemeinsam
genutzte PDF bleibt erhalten.

## Verifikation

Die fokussierten Tests verwenden die mitgelieferten Projektabhängigkeiten. Der
Szenentest benötigt insbesondere die Originaldateien unter `web/vendor/three/`:

```sh
node --test --test-concurrency=2 \
  tests/pdf-atlas-camera.test.mjs \
  tests/pdf-atlas-controller.test.mjs \
  tests/pdf-atlas-lifecycle.test.mjs \
  tests/pdf-atlas-model.test.mjs \
  tests/pdf-atlas-scene.test.mjs \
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
Lebenszyklustests verwenden kontrollierte PDF-/DOM-/Szenen-Doubles. Der Szenentest
verwendet die vorhandenen Three.js-Geometrien und Kameras mit einer kontrollierten
Bildwarteschlange; die tatsächliche WebGL-Ausgabe wird dort nicht ausgeführt.

Die Originaldateien von Three.js und PDF.js sind im aktuellen Export enthalten.
Die tatsächlich ausgeführten Browserprüfungen und verbleibenden Grenzen stehen
im Übergabebericht der jeweiligen Änderung. Mathematische Projektionstests,
native Canvas-Tests und Szenentests ersetzen die Prüfung von PDF.js-Rendering,
Shader-Kompilierung, Kartenlesbarkeit und Pointer-Interaktion im Browser nicht.
