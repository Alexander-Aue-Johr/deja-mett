# Tiermodelle

Die Illustrationen stammen von **Gobkit / Alsomind Tech Co., Ltd.** und
werden unter **CC0-1.0** mitgeführt. Die beiden Lizenzdateien liegen neben
den Modellen unter `web/assets/animals/gobkit/`.

| Modell | Klasse | Lokale Datei | Ursprüngliches Paket |
| --- | --- | --- | --- |
| Schaf | A4100 | `Sheep.glb` | Gobkit Farm Pack |
| Ziege | A4200 | `Goat.glb` | Gobkit Animal B Pack |
| Schwein | A3100 | `Pig.glb` | Gobkit Farm Pack |
| Biene | A6710 | `Bee.glb` | Gobkit Animal B Pack |

Bezugsquelle: [Gobkit-Manifest](https://gobkit.com/api/free).
`web/assets/animals/gobkit/manifest.json` enthält pro Datei Original-URL,
Autor, Lizenz, SHA-256, Paketnachweis, Clips und Vorschaugrafik. Das zugehörige
abgerufene Manifest bleibt komprimiert unter `tools/asset_sources/` erhalten.
Die Modelle wurden unverändert übernommen. Die PNG-Vorschauen wurden aus
denselben GLBs erzeugt.

## Darstellung

Alle vier Dateien besitzen ein Skelett und getrennte Clips `idle`, `attack`,
`dead` und `walk`. Die Oberfläche spielt ausschließlich `idle`. Ihre Zuordnung
zu Klassen steht in `web/js/animal-illustrations.js`. Unterklassen ohne eigenes
Modell übernehmen die Illustration der nächsten belegten Oberklasse.
Gruppenzugehörigkeiten und statistische Bestandteile übertragen kein Modell.

`taxonomy-animal-models.js` lädt die lokalen GLBs bei Bedarf und verwendet
den vorhandenen Atlas-Renderer. Höchstens drei sichtbare Modelle bewegen sich
gleichzeitig. Klone besitzen eigene Skelette und Mixer; Geometrien,
Materialien und Texturen werden wiederverwendet.

**Tiermodelle** und **Animationen** können getrennt ausgeschaltet werden.
Bei reduzierter Bewegung bleiben Standbilder sichtbar. Verborgene Ansichten
pausieren; fehlende Modelle beeinträchtigen Filter und Quellenaktionen nicht.
Die Darstellung ist beispielhaft und verändert keine Klassenzuordnung.

## Prüfung und weitere Quellen

Die Tests prüfen GLB-Struktur, lokale Ressourcen, Skin, Idle-Clip, Lizenzen
und Prüfsummen. Für die tatsächliche Darstellung bei laufender Anwendung:

```sh
node tools/check_animals_browser.mjs --suite atlas --url http://127.0.0.1:8765
```

Three.js und die Addons verwenden dieselbe fixierte Fassung; die MIT-Lizenz
liegt unter `web/vendor/three/LICENSE`.

Die älteren [Quaternius-Tierpakete](https://quaternius.itch.io/lowpoly-animated-animals)
wurden als weitere Quelle geprüft, aber nicht eingebunden. Die konkrete
Lizenzdatei des verlinkten Downloadordners war beim Abruf nicht verfügbar.
Für weitere Assets muss die Lizenz der jeweiligen Veröffentlichung geprüft
werden; eine allgemeine Aussage zum Anbieter genügt dafür nicht.
