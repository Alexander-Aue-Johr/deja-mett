# Taxonomien: wissenschaftlicher Atlas, Quellen und Bedienung

JRC und CAPRI haben neben ihrer vollständigen 2D-Ansicht einen räumlichen
wissenschaftlichen Atlas. Ein lokaler Three.js-Renderer zeichnet matte,
leicht abgerundete Klassenkarten mit tatsächlicher Tiefe, Kapitelräume und
Verbindungen. Ein dunkler, bläulicher Schieferhintergrund, gerichtetes Licht
und versetzte Kapitel machen ihre Lage im Raum erkennbar. Die Beschriftungen
bleiben scharfe HTML-Texte. JRC-CSP verwendet weiterhin seine kompakte
2D-Ansicht. Die Anwendung läuft mit dem vorhandenen lokalen Python-Starter.

## Überblick, Arbeitsansicht und Vergleich

**Überblick** zeigt die JRC-Abschnitte beziehungsweise CAPRI-Perspektiven mit
Titeln und Klassenanzahl. Details und einzelne Querverbindungen treten zurück.
Ein Klick auf einen Kapitelraum oder seinen Titel öffnet den Bereich. Auf sehr
kleinen Flächen werden die Titel verdichtet; die Bereichsauswahl bleibt
vollständig beschriftet.

Die **Arbeitsansicht** richtet die gewählte Klasse groß und nahezu frontal
aus. Ihr belegter Pfad wird hervorgehoben; benachbarte Bereiche bleiben
räumlicher Kontext. Beim Öffnen über eine konkrete Klasse erscheint dieser
Ausschnitt unmittelbar. Die Taxonomiewurzel öffnet den Überblick. Es gibt
keine vorgeschaltete Einführung oder automatische Weiterfahrt beim Lesen.

Bei CAPRI öffnet **Zusammen ansehen** beziehungsweise **Perspektiven
vergleichen** einen Ausschnitt mit den beteiligten Vorkommen. Sichtbare Bögen
und kurze Beschriftungen erklären den gewählten Zusammenhang. Der Detailbereich
hält Definition, Namensraum, Pfad und Quellenbeleg daneben bereit. Ein Klick
auf ein Beziehungsziel führt zur betreffenden Definition und ihrem belegten
Vorkommen. **Zurück** stellt den vorherigen Ausschnitt wieder her.

Alle drei Betrachtungsweisen verwenden dieselben Objekte und Positionen.
Eine Auswahl verändert Kamera, Beschriftungsdichte und Hervorhebung. Sie sortiert
die Klassen nicht neu. Auf ausreichend großen Zeichenflächen zeigt die kleine
**Atlaslage** zusätzlich die Lage des aktuellen Bereichs im Gesamtatlas.
Ihre Kapitel sind anklickbar; die Eingabetaste öffnet dort den Überblick.

Die aktive Karte trägt eine warme ockerfarbene Kontur, das Symbol **◆** und
einen langsamen Puls. Weitere der aktuellen Maßnahme zugeordnete Definitionen
erscheinen emailleblau mit **●**, ohne Puls. Weitere Vorkommen derselben
Definition tragen einen eigenen Hinweis. Strukturknoten und ungeprüfte
Zwischenknoten bleiben durch **◇** beziehungsweise **?** erkennbar.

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
beide Sprachen, Codes, vollständige IDs und die vorhandenen Suchaliase.
Exakte Code- und ID-Treffer haben Vorrang. Bei mehreren Treffern wechselt
wiederholtes **Finden** zum nächsten Treffer. Klasse, Maßnahmenkontext und
ausgewählter Beleg bleiben beim Umschalten von Sprache, Informationsumfang
oder 2D/3D erhalten.

Die Sprachwahl betrifft die Bezeichnungen. Die längeren englischen
Definitionen bleiben als **Originalbeschreibung · Englisch** gekennzeichnet.
Die deutschen Projektübersetzungen sind lokale Anzeigebezeichnungen. Unter
**Alle Informationen** stehen Originalbezeichnungen und Hinweise zu
redaktionellen Sonderfällen. Die Informationsstufen **Codes & Labels**,
**Mit Beschreibungen** und **Alle Informationen** bleiben verfügbar; lange
Texte stehen im ruhigen Detailbereich. Kartenhöhen berücksichtigen beide
Sprachen bereits bei der Layoutberechnung, damit ein Sprachwechsel die
räumliche Anordnung nicht verändert.

## JRC: ursprüngliche Abschnitte als räumliche Kapitel

Jeder tatsächliche JRC-Abschnitt erhält einen eigenen Kapitelraum. Der
Renderer leitet die Abschnitte aus dem Datenbestand ab; im eingebundenen
Stand sind es 18. Die vorhandenen Hierarchiestufen stehen in klaren Spalten.
Die Äste verbinden die ursprünglichen Eltern und Kinder einschließlich der
Strukturknoten. Die aktive Elternfolge wird hervorgehoben. Geschwister und
Kinder sind über Karten, Pfad und Tastatur erreichbar.

Die einmal berechnete Anordnung bleibt stabil, auch wenn eine andere
Klasse gewählt wird. Bei großen Sections zeigt **Bereich einpassen** die
gesamte Struktur; **Aktive Klasse** stellt die Lesbarkeit der Auswahl wieder
her. Entfernte Klassen werden zuerst auf ihre Codes verdichtet und danach
ausgeblendet. Ihre Definitionen bleiben über Suche und Navigation erreichbar.

Die Bereichsauswahl und ihre Pfeilbuttons wechseln zyklisch zwischen den
Sections. Nach dem letzten Abschnitt folgt der erste; rückwärts gilt dasselbe.
Die zuletzt besuchte Klasse je Abschnitt bleibt während des geöffneten
Fensters als Ziel erhalten. Ein Abschnittsknoten führt in seinen eigenen
Kapitelraum. Die 2D-Ansicht zeigt weiterhin die vollständige ursprüngliche
Hierarchie. Die unbestätigte W14X-Zwischengruppe behält ihre Kennzeichnung.

## CAPRI: fachliche Perspektiven und belegte Beziehungen

CAPRI besitzt mehrere fachliche Ordnungen. Die räumliche Ansicht ordnet den
vorhandenen Definitionsbestand in sechs beschriftete Perspektiven:

| Perspektive | Enthaltene Sicht auf die vorhandenen Definitionen |
| --- | --- |
| Landnutzung und Flächenaggregate | Landnutzungsklassen und belegte Bestandteile von Flächenaggregaten |
| Produktionsaktivitäten und Gruppen | Produktionsaktivitäten, benannte Quellengruppen und zweckgebundene Aktivitätsmengen |
| Tieraktivitäten und Tiergruppen | Tieraktivitäten und ihre dokumentierten Gruppen beziehungsweise Mengen |
| Erzeugnisse und Produktionsmengen | Erzeugnisdefinitionen und ihre belegten Gruppen |
| Futter und weitere Vorleistungen | Inputs, Futtermittel und dokumentierte Eingangspositionen |
| Statistische Erfassung und Zuordnungen | Statistische Definitionen und der Kontext der Zuordnungstabellen |

Diese Perspektiven sind **redaktionelle Ansichten des Atlas und keine
zusätzlichen offiziellen CAPRI-Klassen**. Sie haben eigene Anzeigemetadaten,
aber keine neuen Definitions-IDs. Die Zuordnung einer Definition zu einer
Perspektive erzeugt keine fachliche Beziehung.

Innerhalb eines Bereichs entstehen Äste und Gruppenräume aus belegten
Mitgliedschaften und Aggregationen. Größere Geschwistergruppen fächern sich
in stabile Zweige auf. Definitionen ohne belegte strukturelle Verbindung
stehen eigenständig. Die Tabellen bleiben als Quellenkontext erhalten; ihre
Zeilenfolge wird nicht in eine fachliche Hierarchie umgedeutet. In 2D bleibt
die bisherige Organisation nach Tabellen und Namensräumen verfügbar.

### Definition, Vorkommen und Beziehung

Eine **Definition** ist der bestehende Knoten mit seiner vollständigen,
qualifizierten ID, seinem Code, seiner Bedeutung und seinem Quellenkontext.
Beispielsweise sind `capri:supply_activity:GRAS` und
`capri:landuse_aggregate:GRAS` eigenständige Definitionen. Gleich geschriebene
Kürzel führen nicht zur Zusammenlegung von Namensräumen.

Ein **Vorkommen** ist eine sichtbare Karte dieser Definition in einem
bestimmten Gruppenpfad oder einer Perspektive. Eine Definition mit mehreren
belegten Mitgliedschaften besitzt mehrere Vorkommen. Deren Auswahl hebt
jeweils genau den gewählten Pfad hervor. Der Detailbereich nennt die anderen
Vorkommen und erlaubt den Wechsel oder Vergleich.

Eine **Beziehung** verbindet belegte Endpunkte und führt einen eigenen Typ,
Kontext und Quellenbeleg. Mehrstellige Zuordnungen behalten ihre gesamte
Originalzeile. Beziehungen, Identität und bloße Kürzelgleichheit bleiben
getrennt.

Die Maßnahmenzuordnung gehört weiterhin zur exakten qualifizierten Definition.
Ihre verschiedenen sichtbaren Vorkommen können denselben Zuordnungsmarker
tragen. Eine andere Definition mit demselben Code erhält dadurch keine
Zuordnung. Auch der Verlauf speichert das ausgewählte Vorkommen und seinen
Pfad zusätzlich zur Definitions-ID.

### Visuelle Grammatik

| Zusammenhang | Darstellung und Aussage |
| --- | --- |
| Ursprüngliche Hierarchie | Zusammenhängende Äste und hervorgehobene Elternfolge; in JRC die bestehenden Eltern-Kind-Beziehungen |
| `member_of` | **∈**, gestrichelte Verbindungen und gemeinsame Gruppenräume: „ist Mitglied dieser Gruppe“ |
| `component_of` | **Σ**, verzweigende Zusammensetzung: „ist Bestandteil dieses Aggregats“ |
| `mapped_to` | **⇢**, gerichtete Brücke: „wird dieser Kategorie zugeordnet“ |
| Mehrstellige Mappingzeile | Direkte Bögen von der betrachteten Klasse zu den weiteren Teilnehmern, mit gemeinsamem Quellenkontext; keine Gleichsetzung der Teilnehmer |
| `produces` / `uses` | **→** beziehungsweise **↦**, beschriftete Beziehungen im ausdrücklich angegebenen Modellkontext |
| `same_code` | **≋**, zurückhaltende, ungerichtete Verbindung und eigener Hinweis: „verwendet dasselbe Kürzel; Bedeutung separat prüfen“ |
| Weitere Vorkommen derselben Definition | Eigener Vorkommenshinweis und bei Vergleich eine ungerichtete Darstellungsverbindung; die Definitions-ID bleibt identisch |

Farbe ist damit nicht das einzige Unterscheidungsmerkmal. Symbole,
Linienmuster, Pfeile und Beziehungssätze erklären den Typ. Im Detailbereich
passt sich der Satz der gewählten Seite an: Bei einer ausgewählten Gruppe
heißt es beispielsweise „enthält dieses dokumentierte Mitglied“.

Hover und Auswahl nennen den Zusammenhang und seine konkreten Endpunkte.
Der Quellenbeleg nennt die Originalseite, die Fundstelle, den verfügbaren
Dokumentationsstand und Hinweise auf Unklarheiten. Eine gerichtete Brücke
wird nur für eine entsprechend dokumentierte Richtung verwendet. Es gibt
eine gestrichelte Innenlinie auf einem breiteren Band. Beim Hover läuft sie
zum weiter entfernten Ende, beim Kartenhover von der Karte weg. Diese Bewegung
zeigt das Navigationsziel, keine zusätzliche fachliche Richtung. Ein Klick auf
das Band aktiviert das weiter entfernte Ende. Alternative belegte Elternpfade
sind ebenfalls als direkte Bögen sichtbar.

Im Überblick erscheinen keine einzelnen CAPRI-Querverbindungen. Die
Arbeitsansicht zeigt die zur aktiven Klasse gehörenden Brücken; der
Detailbereich bietet sämtliche zur Definition hinterlegten Beziehungen.
Ein bewusst geöffneter Vergleich zeigt die Teilnehmer des gewählten
Beziehungsdatensatzes. Mappingzeilen behalten dabei ihren gemeinsamen
Kontext, auch wenn nicht jeder Endpunkt zugleich groß beschriftet werden kann.

### Quellenfälle: OLIV, GRAS und Mehrfachmitgliedschaften

**OLIV:** Die Angebotsaktivität `capri:supply_activity:OLIV` gehört in der
Quellentabelle zur Gruppe Oilseeds und zusätzlich zur zweckgebundenen Menge
`capri:activity_group:OILS`. Diese Mitgliedschaften ergeben zwei sichtbare
Pfade derselben Definition. Das Datenbankkapitel ordnet OLIV ausdrücklich
`capri:landuse:OLIVGR` zu. Der belegte Flächenpfad führt von OLIVGR über FRUN
und CROP zu UAAR. Aktivitätsgruppe, Schätzmenge und Flächenzusammensetzung
werden deshalb mit unterschiedlichen Beziehungstypen erklärt.

**GRAS:** Definitionen in statistischer Erfassung, SPEL-Aktivitäten,
Angebotsaktivitäten, Erzeugnissen und Landnutzungsaggregaten bleiben getrennt.
Belegte Mitgliedschaften und Mappingzeilen werden einzeln gezeigt. Eine
übereinstimmende Schreibweise wird ausdrücklich als solche gekennzeichnet.
Aus der Abbildung von Dauerwiesen und Dauerweiden im Flächenaggregat folgt
keine Gleichwertigkeit mit jeder anderen GRAS-Definition.

**SOWS:** Die belegte Mitgliedschaft in PIG und DENNY wird gleichzeitig
sichtbar, zusätzlich zur benannten Tiergruppe der Aktivitätstabelle.
Mehrere Vorkommen bilden diese Pfade ab; ein künstlicher einzelner Elternknoten
ist dafür nicht erforderlich.

Unerwartete Quellenangaben bleiben sichtbar. Dazu gehören PARI in OILS,
GRAS in SETT sowie die voneinander abweichenden historischen Rollen von
HEIF und HEIR. Nicht eindeutig auflösbare Token erhalten Hinweise; es werden
keine geratenen Definitionen oder Endpunkte ergänzt. Die ausführliche
[CAPRI-Quellenprüfung](sources/CAPRI_ATLAS_QUELLEN.md) dokumentiert diese Fälle,
die Originalabbildungen und alle verwendeten Fundstellen.

## Bedienung und Orientierung

Zuerst ins Diagramm oder auf eine Klasse klicken, damit die Tastaturbefehle
für das Diagramm gelten. Suchfelder, Links und Auswahllisten behalten ihre
eigene Tastaturbedienung. **Bedienung & Orientierung** im Fenster erklärt
die für die gewählte Dimension verfügbaren Gesten.

| Eingabe oder Schaltfläche | Wirkung |
| --- | --- |
| Linke Maustaste + Ziehen | Ansicht in der aktuellen Bildebene verschieben |
| Mausrad | Zum Mauszeiger zoomen |
| Alt oder Umschalt + linke Maustaste + Ziehen | 3D-Szene drehen |
| Rechte oder mittlere Maustaste + Ziehen | 3D-Szene drehen |
| Ein Finger | Verschieben; Antippen wählt eine Karte |
| Zwei Finger | Gemeinsam verschieben und durch Zusammen-/Auseinanderziehen zoomen |
| **Touch drehen** | Drehung mit einem Finger ein-/ausschalten; Zweifingergeste bleibt Verschieben und Zoomen |
| Pfeil hoch/runter | Benachbarte Klasse in der stabilen Reihenfolge der aktuellen Struktur wählen |
| Pfeil links/rechts | Dem aktuellen Elternpfad folgen beziehungsweise ein Kind wählen |
| Strg oder Cmd + Pfeil hoch/runter | Nächsten/vorherigen Bereich zyklisch öffnen |
| **Aktive Klasse**, Pos1 / Home | Auswahl in einen gut lesbaren Ausschnitt bringen |
| **Bereich einpassen** | Gesamten aktuellen Abschnitt beziehungsweise aktuelle Perspektive zeigen |
| **Überblick**, O | Gesamtanordnung mit auswählbaren Kapiteln zeigen |
| **Ansicht zurücksetzen**, R | Kamera frontal auf die aktive Klasse ausrichten |
| **Zurück**, Alt + Pfeil links | Vorherigen Auswahl-, Vergleichs- oder Überblickzustand wiederherstellen |
| + / − | Vergrößern / verkleinern |
| Umschalt + Pfeiltasten in 2D | Ansicht verschieben |
| Esc | Taxonomiefenster schließen; eine offene Elternauswahl zunächst schließen |

Bei CAPRI folgt Pfeil hoch/runter einer stabilen, vollständigen Reihenfolge
innerhalb der fachlichen Struktur. Auch räumlich aufgefächerte Geschwister
bleiben damit erreichbar. Wenn mehrere belegte Elternpfade möglich sind,
öffnet Pfeil links eine beschriftete Auswahl. Dort bewegen die Pfeiltasten
den Fokus; Pos1 und Ende wählen den ersten beziehungsweise letzten Eintrag,
Eingabe aktiviert ihn und Esc kehrt zur aktuellen Klasse zurück. Der
gewählte Pfad bestimmt anschließend die Eltern-/Kindnavigation.

Die Bereichsauswahl und ihre beiden Pfeilbuttons funktionieren ohne
Tastenkombination. Zusätzlich zu den zuletzt besuchten Zielen je Bereich
führt die Ansicht einen Verlauf mit bis zu 40 Betrachtungszuständen. Ein
Rücksprung stellt Definitions-ID, Vorkommen, Pfad, Perspektive, Kamera und
einen vorhandenen Vergleich gemeinsam wieder her. Nach dem Folgen einer
Beziehung nennt die Herkunftszeile den Ausgangspunkt und den gewählten
Zusammenhang. Der Verlauf gilt für das aktuell geöffnete Taxonomiefenster.

Sprache und 2D/3D werden je System gespeichert. JRC und CAPRI starten beim
ersten Öffnen mit 3D; JRC-CSP hat ausschließlich 2D. Kamerafahrten dauern im
Regelfall 500 ms. Neue Eingaben übernehmen einen laufenden Übergang sofort;
es entsteht keine Animationswarteschlange. Drehwinkel, Entfernung und
Verschiebung sind begrenzt, die Kamera rollt nicht. Die Systemeinstellung
für reduzierte Bewegung unterdrückt Kamerafahrten und Puls.

## Taxonomiequelle und Maßnahmenbeleg

Der Detailbereich trennt zwei verschiedene Nachweise:

- **Quelle der Taxonomiedefinition** erklärt, wo Code, Label und Bedeutung
  definiert sind. Bei CAPRI führen konkrete lokale Tabellenbelege und die
  Original-URL zur Quelle. Jeder zusätzliche fachliche Zusammenhang besitzt
  außerdem seinen eigenen aufklappbaren **Quellenbeleg** mit Fundstelle,
  Kontext und gegebenenfalls Quellenabweichung.
- **Zuordnung zur Maßnahme** enthält die vorhandenen Belege dafür, dass eine
  Maßnahme dieser qualifizierten Klasse zugeordnet wurde. Hier öffnen **PDF**
  und **JSON** die bestehenden Fundstellen; **Zur Auflage** führt zur passenden
  Angabe im Dashboard. Bei mehreren Belegen bleibt die Belegauswahl verfügbar.
  Weitere der Maßnahme zugeordnete Klassen sind separat auswählbar.

Ein CAPRI-Manualbeleg ersetzt keinen PDF-Beleg einer Maßnahmenzuordnung.
Der Atlas bearbeitet weder Klassifikationszuordnungen noch Maßnahmenfassungen,
Auflagen oder Original-PDFs. Die bestehende Zielauflösung in
`web/js/detail-locator.js` bleibt Grundlage der Dashboardnavigation.

## Architektur und Datenfluss

| Modul | Verantwortung |
| --- | --- |
| `web/js/taxonomy-model.js` | Bestehender Definitionsindex, Suche, Baum- und 2D-Grundlagen |
| `web/js/taxonomy-depth-model.js` | Bestehende JRC-Abschnitts- und Hierarchielayouts als Grundlage des Atlas |
| `web/js/taxonomy-atlas-model.js` | Reines, deterministisches Ansichtsmodell: Perspektiven, Vorkommen, Gruppenpfade, lokale Layouts und Navigation |
| `web/js/taxonomy-atlas-scene.js` | Three.js-Geometrien, Licht, Materialzustände, stabile Kapitelpositionen, Verbindungsbögen, Miniaturatlas und Picking |
| `web/js/taxonomy-atlas-camera.js` | `PerspectiveCamera`, begrenzte Kamerazustände, Ausschnittsberechnung, weiche unterbrechbare Übergänge und Zoomen zum Zeiger |
| `web/js/taxonomy-atlas-labels.js` | HTML-Beschriftungen, Detailstufen, gemessene Kollisionsflächen, Tiefenprüfung, Vergleichshinweise und Elternauswahl |
| `web/js/taxonomy-depth-view.js` | Verbindung von Modell, Szene, Kamera und Labels; Auswahl, Vorkommen, Verlauf, Sichtbarkeit und Ressourcenlebenszyklus |
| `web/js/taxonomy-atlas-details.js` | Beziehungssätze, vollständige Mappingzeilen und konkrete Quellenbelege unabhängig von der Grafik |
| `web/js/taxonomy-dialog.js` | Dashboardintegration, 2D/3D, Sprache, Suche, Maßnahmenkontext, Gesten und bestehende Quellenaktionen |
| `web/js/taxonomy-labels.js`, `web/taxonomy.css` | Sprachwahl und Anzeigetexte beziehungsweise Gestaltung des Dialogs und seiner HTML-Beschriftungen |

`buildAtlas(index)` erzeugt aus dem vorhandenen Index unter anderem
`panels`, `layouts`, `occurrences` und `definitionOccurrences`. Die
Vorkommen verweisen auf bestehende Definitionen. Layout, Beschriftungen und
Kamera werden nicht in den fachlichen Datensatz zurückgeschrieben.

`pathForOccurrence` und `navigateAtlas` arbeiten auf dem konkreten
Vorkommenspfad. `relationOccurrences` löst Beziehungsendpunkte in ihre
passenden sichtbaren Vorkommen auf. So führt beispielsweise die Mitgliedschaft
von OLIV in OILS genau in diesen Gruppenpfad, auch wenn OLIV zusätzlich
unter Oilseeds sichtbar ist. Ein bloßer Treffer auf dieselbe Definitions-ID
würde diesen Kontext nicht ausreichend bestimmen.

Der zusätzliche fachliche Graph liegt unter
`taxonomies.schemes.capri.graph`. Er enthält Quellen, typisierte binäre
Beziehungen, mehrstellige Mappings, Anmerkungen und ungeklärte Quelltoken.
Jede Beziehung führt qualifizierte Endpunkte, Kontext, `source_refs` und eine
konkrete Fundstelle. Bei Mitgliedschaft und Aggregation verläuft `from` vom
Mitglied beziehungsweise Bestandteil zu `to`, der Gruppe oder dem Aggregat.
`same_code` ist ausdrücklich ungerichtet.

Eine Mappingzeile behält ihre Teilnehmerrollen, Originalspalten und leeren
Zellen. Ihre Darstellung als gemeinsamer Verbindungsknoten erzeugt keinen
zusätzlichen fachlichen Knoten. Die bisherigen `parent_id`-Werte bleiben für
bestehende Schnittstellen und 2D erhalten. Räumliche Positionen,
Vorkommens-IDs, Kamerazustände und temporäre Fokusindizes gehören ausschließlich
zur Ansicht.

## Offline-Betrieb, Lesbarkeit und Ressourcen

Three.js **0.180.0** liegt mit den benötigten ES-Modulen lokal unter
`web/vendor/three/`. `VERSION.json` hält Version, Paketquelle und SHA-256 fest;
`LICENSE` enthält die MIT-Lizenz. Es gibt keine CDN-Anfrage zur Laufzeit und
keinen neuen Framework- oder Serverbedarf. Die Beschriftungen verwenden lokale
Systemschriften. Flaggen und CAPRI-Quellenabbildungen werden mitgeliefert.

Der Dialog lädt die 3D-Module erst beim Wechsel in 3D dynamisch. Der eigentliche
räumliche Renderer ist `THREE.WebGLRenderer`; Karten sind dreidimensionale,
abgerundete Geometrien. Geometrien und Materialien werden wiederverwendet,
gleichartige Karten pro Bereich und Größe mit `InstancedMesh` gezeichnet.
Alle Bereiche bleiben beim Verschieben und Zoomen zugänglich, ohne dass zuerst
ihre Überschrift angeklickt werden muss. Die Kamera begrenzt den Bildausschnitt.
Die Qualitätseinstellungen **Sparsam**, **Ausgewogen** und **Hohe Qualität**
begrenzen die Pixeldichte auf 1, 1,5 beziehungsweise 2. **Sparsam** deaktiviert
zusätzlich den Puls. Die Konturwirkung entsteht ohne Unschärfe auf den Texten.

Das Labelsystem priorisiert Auswahl, Vergleich, Pfad und Maßnahmenzuordnung.
Es misst die tatsächliche HTML-Höhe langer Beschriftungen, prüft Überlagerungen
und blendet zu kleine oder verdeckte Beschriftungen aus. Karten und Texte
skalieren gemeinsam, ohne dass Wörter beim Herauszoomen neu umbrechen.
Ein Hover nahe einer CAPRI-Verbindung nennt den Zielbereich direkt am Zeiger.
Vergrößerte Vergleichsbeschriftungen können mit kurzen Hinweislinien neben
ihrem Endpunkt stehen. Browserzoom und Resize ändern Projektion und
Beschriftungsdichte, nicht das fachliche Layout.

HTML-Labels liegen über dem WebGL-Bild, besitzen aber keine pauschal
klickbare Vollfläche. Raycasting prüft den tatsächlich sichtbaren Treffer.
Verdeckte Karten werden aus der Beschriftung genommen; ein Klick auf eine
Beschriftung wird zusätzlich gegen die Szenenverdeckung geprüft. Ziehen und
Touchgesten unterdrücken den nachfolgenden Auswahlklick.

Gerendert wird bei Änderungen, Interaktion und aktiven Animationen. Der ruhige
Konturpuls hat einen gedrosselten Timer; die Kamera bleibt im Lesemodus stehen.
Unsichtbare Tabs und außerhalb des sichtbaren Bereichs liegende Ansichten
pausieren. Beim Schließen oder Umschalten auf 2D werden Timer, WebGL-Geometrien,
Materialien, Renderer und HTML-Labels freigegeben. Das vollständige
`dispose()` entfernt zusätzlich Observer und Eventlistener.

Fehlen WebGL oder die lokal geladenen 3D-Module, wechselt der Dialog zur
vollständigen 2D-Taxonomie. Dasselbe gilt nach einem verlorenen WebGL-Kontext.
Auswahl, Maßnahmenkontext und Quellenaktionen bleiben dabei erhalten. Der
Fehlerhinweis erscheint im Taxonomiefenster; der Dashboardstart hängt nicht
vom Erfolg der 3D-Initialisierung ab.

## Quellenpflege und Build

Die vollständigen Labels stehen in
`tools/taxonomy_sources/labels_de_en.json`, nach vollständiger Knoten-ID
geordnet. `labels.de` und `labels.en` sind die expliziten Anzeigefelder.
Das bestehende `label` enthält für ältere Verbraucher den deutschen Wert.
`original_label` und die ursprünglichen Quellenbeschreibungen bleiben erhalten.
`label_catalog` dokumentiert Herkunft und Prüfsumme des Übersetzungskatalogs;
`label_note` erklärt Sonderfälle. Fehlende oder leere Übersetzungen sowie
unbekannte Katalogeinträge führen vor dem Schreiben zum Fehler.

`tools/taxonomy_sources/capri_graph.py` erzeugt den fachlichen CAPRI-Graphen
aus bestehenden Definitionen und eingefrorenen offiziellen Quellen.
`tools/taxonomy_sources/capri_evidence/manifest.json` dokumentiert URLs,
Abrufdatum, Dokumentationsstand, Lizenzen und SHA-256-Werte der Snapshots.
Die Originalzeilen der Mappingtabelle werden beim Build aus dem archivierten
HTML gelesen. Dadurch entsteht keine zweite manuell gepflegte Kopie ihrer
Definitionen. Der Build benötigt keine Netzverbindung.

`python -m tools.build_taxonomies` validiert und erzeugt Taxonomien,
Vokabulare, den bestehenden JRC-Teil der Filterrichtlinie und die lokalen
CAPRI-Nachweise unter `web/assets/taxonomy-sources/`. Die dortige
`capri-evidence.html` enthält Tabellen, ausgewählte Originalabsätze und die
unveränderten Originalabbildungen 48 und 5. Die Manual-Quellen weisen CC0 1.0
aus. Lizenz- und Quellenabweichungen sind in der
[Quellendokumentation](sources/CAPRI_ATLAS_QUELLEN.md) erläutert.

Nach einer Änderung der Taxonomien wird der Browserkatalog wie bisher gebaut:

```sh
python -m tools.build_taxonomies
python -m tools.build_catalog --verify-pdfs
```

Die vollständige Katalogprüfung benötigt die tatsächlichen Original-PDFs
des Projekts. Taxonomiequellen und Maßnahmenbelege besitzen getrennte
Validierungsregeln; ein Quellenbeleg im Graphen umgeht keine PDF- oder
Annotationsprüfung.

## Dauerhafte Prüfungen und Browserprüfung

Die Python-Tests prüfen Definitionsintegrität, Quellen, unveränderte
qualifizierte IDs, Mehrfachmitgliedschaften, vollständige Mappingzeilen,
Quellenabweichungen und einen wiederholbaren Offline-Build. Die JavaScript-Tests
prüfen unter anderem stabile, überlagerungsfreie Layouts, vollständige
Erreichbarkeit, Vorkommenspfade, relationstreue Endpunktwahl, Kameragrenzen,
unterbrechbare Übergänge, Beziehungssätze und sichere Quellenlinks.

```sh
python -m unittest tests.test_taxonomies tests.test_capri_graph
node --test tests/taxonomy-atlas-model.test.mjs tests/taxonomy-atlas-camera.test.mjs tests/taxonomy-atlas-details.test.mjs tests/taxonomy-labels.test.mjs
```

Für die tatsächliche Browserprüfung gibt es zusätzlich
`tools/check_taxonomy_atlas_browser.mjs`. Das optionale Prüfwerkzeug benötigt
Node.js ab Version 22 sowie Playwright mit Chromium. Playwright ist keine
Laufzeitabhängigkeit des Dashboards. `PLAYWRIGHT_CHROMIUM_EXECUTABLE` kann
auf ein bereits installiertes Chromium zeigen; ohne diese Variable verwendet
das Werkzeug den von Playwright bereitgestellten Browser.

In einem vollständigen Checkout mit Original-PDFs zunächst den regulären
Starter öffnen und anschließend in einem zweiten Terminal die Prüfung starten:

```sh
python start.py --port 8765 --no-browser
```

```sh
node tools/check_taxonomy_atlas_browser.mjs --url http://127.0.0.1:8765 --output /tmp/deja-mett-atlas-qa
```

Falls der Starter wegen eines belegten Ports einen Folgeport meldet, diesen
bei `--url` verwenden. Der Prüflauf schreibt einen Bericht und PNG-Screenshots
in das angegebene Ausgabeverzeichnis. Zu prüfen sind insbesondere JRC-Überblick
und große Sections, CAPRI-Vergleiche und Mehrfachmitgliedschaften, gleichnamige
Definitionen, lange deutsche Labels, kleine Fenster und Browserzoom,
schnelle Auswahlwechsel, reduzierte Bewegung, wiederholtes Öffnen sowie
WebGL-Ausfall und bestehende Quellenaktionen. Die konkreten ausgeführten
Browserfälle, Ergebnisse und Screenshots werden getrennt im
[Abnahmebericht](ATLAS_ABNAHME.md) festgehalten.
