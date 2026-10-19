# Deja METT: Abnahme des wissenschaftlichen Atlas

## Ergebnis und Umfang

JRC und CAPRI besitzen einen vollständig in das bestehende Dashboard integrierten
Three.js-Atlas. JRC-CSP und die vollständigen ursprünglichen 2D-Hierarchien bleiben
verfügbar. Diese Umsetzung ersetzt den bisherigen CSS-Perspektivrenderer. Sie
verändert weder den lokalen Python-Starter noch die Serverarchitektur.

Die Abnahme verwendet den vollständigen übergebenen Datenbestand. **Alle 32
JavaScript-Testdateien und alle 28 Browser-Prüffälle bestehen.** Der vollständige
Python-Lauf umfasst 150 Tests: 147 bestanden, ein Test wurde vom vorhandenen
Prüfprogramm übersprungen, zwei Tests scheitern ausschließlich an Dateien, die
im Eingangsarchiv fehlen. Diese beiden Einschränkungen sind unten konkret
aufgeführt; die Prüfung wurde dafür nicht abgeschwächt.

Die fachlichen Entscheidungen und sämtliche Originalquellen erläutert
[CAPRI_ATLAS_QUELLEN.md](sources/CAPRI_ATLAS_QUELLEN.md). Architektur, Datenmodell,
Bedienung und Pflege stehen in [TAXONOMIE_ANSICHT.md](TAXONOMIE_ANSICHT.md).

## Gestaltung und vollständig umgesetzte Ausschnitte

Die Ansicht verwendet dunklen, leicht bläulichen Schiefer, matte Karten mit
geringer geometrischer Tiefe, abgerundete Kanten, gerichtetes Licht und
perspektivisch versetzte Kapitel. Die aktive Klasse erhält eine warme
ockerfarbene Kontur mit ◆ und ruhigem Puls. Weitere tatsächlich zugeordnete
Klassen tragen Emailleblau und ●. Native HTML-Typografie bleibt scharf; lange
Beschreibungen und Belege stehen im Detailbereich.

Der zuerst geprüfte JRC-Ausschnitt war Pflanzenschutz mit `jrc:P211`, seiner
Elternfolge, Geschwistern, Beschriftung und Kamerafahrt. Die Abnahme zeigt
zusätzlich die reale Maßnahmenzuordnung von `jrc:G221` im Abschnitt Grünland
und Beweidung: G221 ist aktiv, die ebenfalls zugeordnete Klasse G21 erscheint
blau. Von diesem Ausschnitt funktionieren Auflagen-, JSON- und PDF-Aktionen.
Die größte JRC-Section, Landschaft mit 77 Klassen, wurde ebenfalls geprüft.
Alle 18 Abschnitte entstehen aus den Daten; ihre Zahl ist nicht fest im
Renderer codiert.

Der CAPRI-Ausschnitt verbindet die Produktionsaktivität
`capri:supply_activity:OLIV` mit `capri:landuse:OLIVGR`. Der Vergleich zeigt
beide fachlichen Perspektiven und die dokumentierte Zuordnung. Eine konkrete
Mitgliedschaft unter OILS führt zum dafür erzeugten OLIV-Vorkommen. SOWS
erscheint gleichzeitig unter PIG und DENNY; die Karten nennen ihren jeweiligen
Pfad. GRAS wird als fünf verschiedene qualifizierte Definitionen untersucht.
Ein gleiches Kürzel übernimmt keine Zuordnung einer anderen Definition.

Diese Ausschnitte sind Bestandteile der vollständigen Ansicht. Sämtliche
435 bestehenden CAPRI-Klassen besitzen mindestens ein Vorkommen. Die sechs
Perspektiven sind redaktionelle Ansichten und keine neuen offiziellen Klassen.

## Unabhängige Prüfung des Ausgangsstands

Die Dateien wurden gegen die exakten Bytes des hochgeladenen SCE-Exports
verglichen, einschließlich seiner bereits uncommitteten Änderungen.

| Bestand | Ergebnis |
| --- | --- |
| Ursprüngliche kanonische Dateien unter `data/` | 472 |
| Davon bytegleich | 471 |
| Geänderte kanonische Datei | Nur `data/taxonomies.json` |
| Maßnahmen-Dateien | Alle 458 bytegleich |
| Klassifikationsblöcke in diesen Maßnahmen | Alle 1.291 unverändert |
| Darin gespeicherte Klassen-ID-Zuordnungen | Alle 1.476 unverändert |
| Taxonomieknoten | 874: CAPRI 472, JRC 385, CSP 17 |
| Fachliche IDs, Codes, Namensräume und `parent_id` | Unverändert |
| DE/EN-Labels, Aliase, Originaltexte, Seiten, Mengen- und Crosswalk-Metadaten | Unverändert |
| Entfernte ursprüngliche Dateien | Keine |

In `taxonomies.json` wurden ausschließlich der CAPRI-Graph, zwei zusätzliche
Quellenanmerkungen an HEIF/HEIR, die Erläuterung der CAPRI-Darstellung sowie
Quellenänderungs- und Abrufmetadaten ergänzt beziehungsweise aktualisiert.
Auflagen, PDF-Annotationen, Klassifikationsassertionen, Filterrichtlinie,
Vokabulare und der Übersetzungskatalog sind bytegleich geblieben.

## Quellen- und Modellprüfung

Der Graph enthält 243 Mitgliedschaften, 18 Aggregatbestandteile, sechs
Aktivitäts-/Flächenzuordnungen, zwölf Erzeugnis- und neun Inputbeziehungen.
Zusätzlich enthält er 216 ausdrücklich als reine Kürzelgleichheit markierte
Hinweise sowie 49 vollständige mehrstellige Mappingzeilen. Keine dieser
Kürzelgleichheiten wird als fachliche Gleichwertigkeit behandelt.

Die Originalabbildungen 48, 3, 4, 5, 6 und 7 wurden visuell untersucht. Nur
belegte fachliche Zusammenhänge aus Abbildungen 48 und 5 und den zugehörigen
Tabellen/Texten erzeugen zusätzliche Beziehungen. Alle neun archivierten
Quell-Snapshots/Bilder stimmen mit ihren Manifest-Prüfsummen überein. Alle
16 lokalen Beleganker existieren. Die publizierten Bilder 48 und 5 sind
unveränderte Originale. Die lokale Belegseite lädt keine externen Ressourcen.

Die dauerhaften CAPRI-Tests prüfen Endpunkte und Quellenregister, n-äre
Mappingzeilen einschließlich ihrer Leerstellen, doppelte Mitgliedschaften,
gleichnamige Definitionen, offene Quelltokens und die Abweichungen HEIF/HEIR.
Auch die Abgrenzung gegenüber dem Register der Maßnahmen-PDF-Belege ist
getestet: Ein Taxonomiebeleg kann keine fehlende PDF-Annotation ersetzen.
Ein zweimaliger Offline-Build in einem temporären Verzeichnis liefert
bytegleiche Ergebnisse.

Das Atlasmodell wird auf vollständige Klassenabdeckung, unveränderte Daten,
deterministische Positionen, überlagerungsfreie Karten, Tastaturerreichbarkeit
und exakte Beziehungs-/Vorkommenspfade geprüft. Die 261 strukturellen
CAPRI-Beziehungen werden in beiden Richtungen auf die tatsächlich
zusammengehörenden Vorkommen aufgelöst. Kameratests prüfen Grenzen,
Unterbrechbarkeit, fehlende Rollbewegung, reduzierte Bewegung und Zoomanker
auch bei gebrochenen CSS-Pixelmaßen und unterschiedlicher tatsächlicher Tiefe.

## Browserabnahme

Ausgeführt mit Playwright und **Chromium 133.0.6943.0, WebGL2/SwiftShader**.
Die Oberfläche wurde über den tatsächlichen Dashboarddialog geöffnet.
Ein ausschließlich im Prüflauf eingesetzter Hook beobachtet dessen Instanz;
die Anwendung enthält keine Test-Globals und kein separates Demo-Datenmodell.
Quellenaktionen benutzen die vorhandenen Dashboard-Callbacks.

Der maschinenlesbare Bericht liegt in
[qa/atlas/browser-report.json](qa/atlas/browser-report.json).

| Prüfbereich | Beobachtetes Ergebnis |
| --- | --- |
| Start und verzögertes Laden | Dashboard startet, bevor Three.js angefordert wird |
| JRC-Überblick | Echter WebGLRenderer und PerspectiveCamera; alle 18 Kapitel beschriftet; entfernte Einzeltexte reduziert |
| Direkter Klasseneinstieg | Arbeitsansicht ohne vorgeschaltete Animation; aktive Klasse vollständig lesbar |
| Maßnahmenkontext | Weitere zugeordnete Klasse über Auswahlmenü erreichbar; exakte qualifizierte ID bleibt maßgeblich |
| Sprache und Informationsumfang | DE/EN und Informationsstufen ändern weder Positionen noch Kamera |
| JRC-Navigation | Elternfolge, zyklischer Abschnittswechsel und letztes Ziel je Abschnitt funktionieren |
| Umfang und lange Labels | Größte JRC-Section und lange deutsche Bezeichnung lesbar |
| Maus | Ziehen verschiebt; Alt-Ziehen dreht; Radzoom bleibt am tatsächlich getroffenen Punkt |
| Schnelle Eingaben | Letzte Suche übernimmt den laufenden Übergang unmittelbar; keine Animationswarteschlange |
| 2D und CSP | Vollständige ursprüngliche Hierarchien; CSP-Aliassuche und reine 2D-Ansicht erhalten |
| CAPRI-Vollbestand | Sechs ausdrücklich redaktionelle Perspektiven, keine fehlende Klasse |
| OLIV/OLIVGR | Belegter Vergleich, Quelle, Verfolgen der Verbindung und Herkunftshinweis funktionieren |
| Zurück | Auswahl, Vorkommen, Vergleich und exakte Kameraposition wiederhergestellt |
| Mehrere Eltern | OILS-Pfad bleibt erhalten; Tastatur-Elternauswahl hält den Fokus und öffnet den gewählten Elternpfad |
| SOWS | Gleichzeitige PIG-/DENNY-Vorkommen mit gleicher Definitionsidentität und getrennt beschriftetem Kontext |
| GRAS | Fünf eigenständige Definitionen; Namensgleichheit ausdrücklich erklärt |
| Mappingzeilen | Alle fünf Originalspalten, Rollen und Leerstellen bleiben gemeinsam sichtbar |
| Kleine Fenster | 800 × 650 CSS-Pixel; aktive Karte, Touch-Drehschalter und Detailbereich erreichbar |
| Zoom | 800 × 500 CSS-Pixel bei DPR 2; aktive Karte vollständig lesbar und korrekt anklickbar |
| Reduzierte Bewegung | Keine Kamerafahrt, kein Puls und keine weiteren Renderframes beim ruhigen Lesen |
| Unsichtbarkeit | Render- und Pulsschleifen pausieren |
| JSON | Unveränderte kanonische Quelldatei und exakter JSON-Pointer im vorhandenen Betrachter |
| Dashboard | Rücksprung zur zugehörigen Angabe/Auflage mit korrekter Detail-ID |
| PDF | Unveränderte Annotation-IDs an vorhandenen PDF-Betrachter übergeben; Dateigrenze siehe unten |
| Lebenszyklus | Acht zusätzliche Öffnen-/Schließen-Zyklen: jeweils genau ein Canvas, anschließend keine GPU-/Labelinstanz und keine laufenden Timer |
| Kontextverlust | Erzwungener Verlust wechselt zu vollständigem 2D und erhält Auswahl |
| WebGL nicht verfügbar | Dashboardstart und vollständiges 2D bleiben nutzbar |
| 3D-Modul nicht ladbar | Fehler bleibt im Taxonomiedialog; vollständige 2D-Ansicht verfügbar |
| Touch | Echte Chromium-Touchereignisse: Pinch zoomt, explizites Drehen funktioniert, keine unbeabsichtigte Klassenauswahl |
| Laufzeitressourcen | Keine externen Requests für die 3D-Oberfläche; keine unbehandelten JavaScriptfehler |

Das Zoom-Szenario bildet die CSS-Fläche und Pixeldichte eines 1600 × 1000
Fensters bei 200 % Browserzoom nach. Es verwendet die offizielle
Browser-Emulation, keine nachträgliche Bildskalierung. Die Zoom-Schaltfläche
der Browser-Chrome wurde dabei nicht automatisiert. Touch wurde in Chromium
bei 390 × 844 CSS-Pixeln geprüft, nicht auf einem physischen iOS-/Android-Gerät.

SwiftShader ist ein Software-Renderer. Der Lauf bestätigt funktionierende
Darstellung mit dem vollständigen Datenbestand, begrenzte Detaildichte,
bedarfsgesteuerte Renderframes und Ressourcenfreigabe. Er liefert keine
aussagekräftige Bildratenmessung für unterschiedliche reale Grafikkarten.

## Konkrete Grenzen des übergebenen Exports

Im SCE-Eingangsarchiv fehlen alle 18 Original-PDFs
`web/pdf/doc-01.pdf` bis `web/pdf/doc-18.pdf`. Deshalb kann der unveränderte
reguläre Starter den Gesamtkatalog in dieser isolierten Kopie nicht freigeben.
Für die Browserabnahme wurde eine temporäre Projektion derselben kanonischen
Daten erstellt und mit einem lokalen statischen Python-HTTP-Server geöffnet.
Vorher wurde bestätigt, dass die Katalogvalidierung ausschließlich diese
18 fehlenden PDFs meldet. Dieser Testaufbau ist keine Änderung an der Anwendung
und ist nicht Bestandteil des Änderungspakets.

Die PDF-Aktion wurde bis zur exakten Übergabe der Original-Annotation-IDs
und zum Öffnen des bestehenden Quellenbetrachters geprüft. Der angeforderte
Beleg `doc-03.pdf` war nicht vorhanden. Tatsächliche PDF-Seiten, Markierungen
und Scrollpositionen konnten deshalb hier nicht visuell abgenommen werden.

Außerdem fehlen `deploy/nginx-static.conf.example` und
`deploy/nginx-proxy.conf.example`. Der vorhandene Nginx-Beispieltest kann
diese Dateien deshalb nicht lesen. Die beiden bekannten Ausfälle des
vollständigen Python-Laufs sind folglich:

- `TaxonomyReleaseTests.test_registry_and_all_other_data_validate`:
  ausschließlich die 18 fehlenden Original-PDFs.
- `TaxonomyReleaseTests.test_nginx_examples_preserve_paths_with_spaces`:
  fehlende ursprüngliche Deployment-Beispiele.

Zwei im ursprünglichen Dashboard referenzierte Hintergrund-/Markenbilder
(`deja-mett-sidebar.png`, `slate-texture.png`) fehlen ebenfalls im Export.
Die neue Atlasoberfläche benötigt sie nicht. Diese fehlenden Dateien werden
weder erfunden noch im Paket als Löschung ausgegeben.

## Screenshots und Übergabe

Die Abnahmebilder stehen unter `docs/qa/atlas/`:

| Datei | Inhalt |
| --- | --- |
| `01-jrc-ueberblick.png` | Alle 18 JRC-Kapitel |
| `02-jrc-arbeitsansicht.png` | G221 mit realem Maßnahmenkontext und blau zugeordnetem G21 |
| `03-capri-ueberblick.png` | Sechs fachliche Perspektiven |
| `04-capri-vergleich-oliv.png` | Belegter Übergang zwischen Aktivitäten und Landnutzung |
| `05-capri-mehrfachmitgliedschaft.png` | Dieselbe SOWS-Definition innerhalb von PIG und DENNY |
| `06-capri-gras-definitionen.png` | Fachlich getrennte gleichnamige GRAS-Definitionen |
| `07-kleines-fenster.png` | 800 × 650 CSS-Pixel |
| `08-zoom-200-prozent.png` | Zoom-Äquivalent mit DPR 2 |
| `09-touch-schmal.png` | Schmales Touchformat |

Das SCE-Paket wird mit dem unveränderten beigefügten `build_patch.py` und
der ursprünglichen `request.json` erzeugt. Die ursprünglichen Vorher-Prüfsummen
werden mechanisch übernommen. Es enthält nur neue/geänderte Dateien,
keine Löschoperationen, keine Browser-Testinstallation, keine temporäre
Katalogprojektion und keinen ausführbaren Installationsschritt.

Nach dem Import in den vollständigen lokalen Projektbestand wie bisher
`python start.py` beziehungsweise `START.bat` verwenden. Die bestehenden
Original-PDFs und nicht exportierten Dateien bleiben dort erhalten.

Reproduzierbare Prüfkommandos und das optionale Playwright-Werkzeug sind in
[TAXONOMIE_ANSICHT.md](TAXONOMIE_ANSICHT.md#dauerhafte-pr%C3%BCfungen-und-browserpr%C3%BCfung)
dokumentiert.
