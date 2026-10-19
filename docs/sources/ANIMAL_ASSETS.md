# Tierillustrationen: Dateien, Herkunft, Lizenz und technische Prüfung

Die Modelle illustrieren vier genau benannte Eurostat-Klassen. Sie sind von Taxonomiedefinitionen, PDF-Belegen und Maßnahmenzuordnungen getrennt. Aus einem Modell wird keine Klasse und aus einer Klasse kein Artenmerkmal abgeleitet.

## Eingebundener Stand

Alle vier Dateien stammen aus zwei konkret heruntergeladenen CC0-Paketen desselben Autors. Der aktuelle öffentliche [Gobkit-Katalog](https://gobkit.com/api/free) wurde am **19. Oktober 2026** abgerufen. Sein vollständiger Originalinhalt ist komprimiert unter `tools/asset_sources/gobkit-free.json.gz` abgelegt. Die Prüfsumme des unkomprimierten Originals steht im maschinenlesbaren [Assetverzeichnis](../../web/assets/animals/gobkit/manifest.json).

| Asset | Genau illustrierte Klasse | Originaldatei | Größe | Tatsächlich verwendeter Clip |
|---|---|---|---:|---|
| Schaf | `eurostat:animals:A4100` – Live sheep | `Sheep.glb` | 107.420 Bytes | `idle`, 1,208333 s |
| Ziege | `eurostat:animals:A4200` – Live goats | `Goat.glb` | 166.456 Bytes | `idle`, 1,208333 s |
| Hausschwein | `eurostat:animals:A3100` – Live swine, domestic species | `Pig.glb` | 95.892 Bytes | `idle`, 1,208333 s |
| Biene | `eurostat:animals:A6710` – Bees | `Bee.glb` | 157.304 Bytes | `idle`, 1,208333 s |

**Autor:** Gobkit / Alsomind Tech Co., Ltd. Alle vier lokalen Modelle liegen in `web/assets/animals/gobkit/`. Sie wurden als selbständige binäre glTF-2.0-Dateien unverändert übernommen. Es erfolgte keine FBX-/Blender-Konvertierung und keine Änderung der Materialien, Geometrien oder Animationsdaten.

### Originalpakete und mitgelieferte Lizenzen

| Paket | Direkte Bezugsquelle | Lokal mitgeführte Original-Lizenz |
|---|---|---|
| Gobkit Free Animal Pack Vol. 2 – Ziege, Biene | [gobkit-animalB-pack.zip](https://gobkit.com/freebies/animalB/gobkit-animalB-pack.zip) · [Veröffentlichung auf itch.io](https://gobkit.itch.io/gobkit-free-animal-pack-vol-2) | `LICENSE-animalB.txt` |
| Gobkit Free Animal Pack Vol. 3 – Schaf, Hausschwein | [gobkit-farm-pack.zip](https://gobkit.com/freebies/animal005/gobkit-farm-pack.zip) · [Öffentliches Manifest](https://gobkit.com/api/free) | `LICENSE-farm.txt` |

Beide heruntergeladenen Archive enthielten eine ausdrückliche **CC0 1.0 Universal**-Lizenzdatei. Diese erlaubt Nutzung, Veränderung und Weiterverteilung einschließlich kommerzieller Nutzung. Die Original-Lizenzdateien sind im Projekt enthalten; die [vollständige CC0-Erklärung](https://creativecommons.org/publicdomain/zero/1.0/legalcode) ist dort verlinkt. Diese Feststellung betrifft die dokumentierten Dateien und Pakete, nicht beliebige weitere Angebote des Anbieters.

Das Assetverzeichnis enthält Autor, individuelle Original-URL, ursprünglichen ZIP-Namen, SHA-256 der beiden Archive, SHA-256 und Größe jedes GLB, Lizenzdatei, Clipname, vorhandene Clips sowie SHA-256 der jeweils daraus gerenderten PNG-Vorschau.

### Prüfsummen der unveränderten Originalmodelle

| Datei | SHA-256 |
|---|---|
| `Sheep.glb` | `1abb8e37f9c6323c3ad39780d1671eb071c4670df6dc5d7e5389902a96d4c21e` |
| `Goat.glb` | `daa55a55b96ced4d499986ad128704a80c6fb6122f54f2ca107787152bf12257` |
| `Pig.glb` | `3f6e197ac5f1838b55b4dfd61410e05904683a5fa650cdada8cd84554a8d60c2` |
| `Bee.glb` | `0e70e2dc8303bf05cf92649486c376a8bd2a9b833fcbef690f7f9742d6e43bba` |

## Tatsächliche Prüfung der Animationen

Die gelieferte Dokumentation war in einem Punkt widersprüchlich: Die ältere Vol.-2-README und die itch.io-Seite beschreiben eine zusammenhängende Spur mit Framebereichen für Idle, Angriff, Tod und Laufen. Der aktuelle öffentliche Katalog beschreibt bereits getrennte benannte Clips. **Die tatsächlich heruntergeladenen vier GLBs enthalten jeweils vier getrennte Clips: `idle`, `attack`, `dead`, `walk`.**

Die Anwendung sucht daher ausdrücklich `AnimationClip.findByName(gltf.animations, 'idle')`. Sie spielt ausschließlich dieses Ergebnis. Ein fehlender oder unerwartet langer Idle-Clip führt zu einer fehlenden Illustration; es gibt keinen Rückfall auf `animations[0]` oder die gesamte Animationsspur. `AnimationUtils.subclip` wird für diesen geprüften Stand nicht benötigt.

Die Idle-Clips besitzen jeweils 21 Tracks und eine Dauer von rund 1,208333 Sekunden. Alle vier Modelle besitzen ein Skin mit 16 Bones. Sie wurden mit **Chromium 133.0.6943.0, WebGL/ANGLE SwiftShader und Three.js 0.180.0** geladen und tatsächlich gerendert. Texturen, Materialien, Hautbindung und ruhige Idle-Bewegung wurden visuell geprüft. Zusätzlich wurde eine Veränderung der Bone-Quaternionen während der Idle-Sequenz gemessen. Kein Angriffs-, Todes- oder Laufclip wurde gestartet.

Bei Schaf und Schwein war eine Besonderheit der ursprünglichen FBX-Konvertierung sichtbar: Ein skalierter Mesh-Knoten und ein gesondert platzierter Rig ergeben bei veralteten Bone-Matrizen falsche Größenangaben. Vor der Normierung werden deshalb die gesamten Weltmatrizen und die Begrenzungen des aktuell verformten Skins aktualisiert. Die visuelle Kontrolle entdeckte dieses Problem; nach der Korrektur wurden beide Modelle erneut gerendert und überprüft.

Die vier transparenten PNG-Vorschaubilder wurden im Browser **aus diesen unveränderten GLBs** mit derselben Idle-Pose, denselben Materialien und derselben Beleuchtung erzeugt. Sie werden in 2D verwendet. Sie sind keine Fotos und liefern keine fachliche Evidenz.

## Bewusst begrenzte Illustration

Die Zuordnung von Illustration und Klasse ist eine kleine exakte Tabelle in `web/js/animal-illustrations.js`. Es gibt keine Zuordnung anhand beliebiger Suchwörter, Codepräfixe oder vererbter Modellhinweise.

- Allgemeine Rinder werden nicht durch ein Milchkühe darstellendes Modell eingeengt. In diesem Stand besitzt `A2000` daher keine Tierillustration.
- Die Gruppe `A0011` wird nicht durch ein einzelnes Schaf repräsentiert. Ihre tatsächlichen Mitglieder sind als belegte Beziehungen und eigene Karten zugänglich.
- Das Hausschwein illustriert ausschließlich die ausdrücklich domestizierte Kategorie `A3100`, nicht beliebige wildlebende Schweine.
- Gewichts-, Alters-, Geschlechts- und Produktionsklassen bekommen keine vermeintlich exakt passenden Tiermodelle.
- Für Fische oder einzelne Fischarten gibt es keine Ersatzmodelle. Eine Abdeckungslücke wird fachlich im Maßnahmenbeleg behandelt.

## Laufzeitverhalten

Die lokale Three.js-Version ist **0.180.0**. Die zusätzlichen lokalen Dateien `GLTFLoader.js`, `SkeletonUtils.js` und `BufferGeometryUtils.js` stammen aus demselben geprüften npm-Archiv wie die vorhandenen Three.js-Kerndateien. Ausschließlich deren Modulimporte wurden auf die lokalen relativen Pfade umgestellt. Die bestehende MIT-Lizenz bleibt unter `web/vendor/three/LICENSE` erhalten.

Das Taxonomiefenster verwendet **einen gemeinsamen WebGL-Renderer** für Diagramm und Tiermodelle. Die Modelle stehen in reservierten, vom beschrifteten Knoten getrennten Bereichen. Es gibt keine eigenständigen Renderer pro Label, keine Zufallspositionierung, keine Fortbewegung im Diagramm und keine Geräusche.

Nur die aktive passende Klasse und höchstens zwei nahe, der Maßnahme ebenfalls zugeordnete Klassen können ein animiertes Modell erhalten. Unsichtbare Modelle pausieren. Kamera und Diagramm haben stabile Positionen; Tiere verändern diese Positionen nicht.

Das Modellmodul wird erst bei Bedarf nachgeladen. Die vier Quelldateien werden bei Bedarf einmal gelesen und im Speicher wiederverwendet. Die Anwendung ruft im normalen Betrieb weder CDN-Dateien noch externe Modelle oder Lizenzserver ab. Klone erhalten mit `SkeletonUtils.clone` jeweils einen eigenen Rig und Mixer; Geometrien, Materialien und Texturen werden gemeinsam verwendet. Beim Schließen werden Klone, Mixer und Renderer freigegeben, gemeinsam verwendete Quelldaten jedoch nicht versehentlich zerstört.

**Tiermodelle** schaltet die Illustrationen ein oder aus. **Animationen an/aus** schaltet die Idle-Bewegung. `prefers-reduced-motion` wird vorrangig berücksichtigt; dann bleiben die Modelle ruhige Standbilder. Bewegung pausiert bei geschlossenem Dialog, unsichtbarer Dokumentseite und außerhalb der relevanten Ansicht. Ein fehlendes Modell beeinträchtigt die Klasse oder ihre Quellenaktionen nicht. Ohne WebGL beziehungsweise bei Context Loss bleibt die vollständige 2D-Ansicht erreichbar.

## Geprüfter weiterer Rechercheeinstieg: Quaternius

Die vom Auftrag genannten Seiten wurden geprüft:

- [LowPoly Animated Animals](https://quaternius.itch.io/lowpoly-animated-animals): ältere Veröffentlichung mit ausdrücklicher CC0-Angabe und beschriebenen Animationen.
- [Farm Animal Pack](https://quaternius.com/packs/farmanimal.html): nennt Juni 2018, sieben Modelle und CC0; der Download verweist auf einen öffentlichen Google-Drive-Ordner.

Der verlinkte ursprüngliche Ordner enthält eine `License.txt` sowie Blender- und FBX-Unterordner. Die sichtbaren FBX-Dateien heißen Cow, Horse, Llama, Pig, Pug, Sheep und Zebra. Beim Abruf der konkreten Lizenzdatei meldete Google Drive jedoch eine überschrittene Downloadquote. Deshalb werden keine Quaternius-Dateien als heruntergeladen oder technisch geprüft ausgegeben und keine davon im Projekt mitgeführt. Die verwendeten Gobkit-Dateien bieten bereits zusammenpassende, konkret geprüfte Modelle mit tatsächlich heruntergeladenen Lizenzdateien.

## Reproduzierbare Prüfung

Die Datei `tests/taxonomy-animals.test.mjs` prüft die vollständige Sichtbarkeit der offiziellen Klassen, quellgebundene Kanten, stabile Identitäten und Layouts, die begrenzte Illustrationstabelle sowie GLB-Header, eingebettete Ressourcen, Skin, Idle-Clip, Lizenzbelege und SHA-256 der Modelle.

`tools/check_animal_atlas_browser.mjs` prüft die tatsächlich laufende Anwendung im Browser: Klassenwechsel, 2D/3D, Sprache, Informationsumfang, Idle-Bewegung, Standbilder, reduzierte Bewegung, Tastaturbedienung, kleine Fenster, Modellfehler und WebGL-Fallback. Der letzte fachliche Bildbeleg verwendet die tatsächlichen K10-Zuordnungen des Katalogs; das Skript erzeugt dafür keine synthetischen Assertions. Der maschinenlesbare Bericht unterscheidet bestandene und fehlgeschlagene Prüfungen und dokumentiert die verwendete Browserfassung.

Am 19. Oktober 2026 bestanden **20 von 20 integrierten Browserprüfungen unter Chromium 155.0.8059.84 mit ANGLE SwiftShader**. Es traten keine unbehandelten JavaScript-Fehler, fehlerhaften HTTP-Antworten oder externen Laufzeit-Anfragen auf. Der [kompakte Bericht](../qa/eurostat/browser-report.json) enthält die Einzelprüfungen, Browserfassung und tatsächlichen K10-Assertion-IDs.

Die visuell geprüften Aufnahmen zeigen [K10 im 2D-Atlas](../qa/eurostat/eurostat-animals-2d-k10.png), [dieselbe Schafzuordnung mit dem 3D-Modell](../qa/eurostat/eurostat-animals-3d-k10.png) und den [räumlichen Überblick](../qa/eurostat/eurostat-animals-3d-overview.png). Die ausgewählte Aussage betrifft Sommerweiden für Wanderschafe innerhalb einer förderfähigen Nutzungsart; ihr eigener Quellenkontext bleibt neben dem Modell sichtbar.

Die Prüfung mit einer Software-GPU ist kein Hardwarebenchmark und ersetzt keine Prüfung aller Browser oder physischer Touchgeräte. Der Sichtbarkeits-Lebenszyklus wurde über den tatsächlichen `visibilitychange`-Handler mit kontrolliertem `document.hidden` geprüft, weil Headless-Chromium Hintergrundtabs nicht zuverlässig als verborgen meldet. Die 150-Prozent-Prüfung verwendet die entsprechende CSS-Fenstergröße und Pixeldichte; es wurde kein physisches Browsermenü zum Zoomen betätigt.
