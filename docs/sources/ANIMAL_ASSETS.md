# Tiermodelle

Die 15 Illustrationen stammen von **Gobkit / Alsomind Tech Co., Ltd.** und
werden unter **CC0-1.0** mitgeführt. Die Lizenztexte aus den jeweiligen
Paketarchiven liegen neben den Modellen unter `web/assets/animals/gobkit/`.

| Modell | Klasse | Lokale Datei |
| --- | --- | --- |
| Schaf | A4100 | `Sheep.glb` |
| Ziege | A4200 | `Goat.glb` |
| Hausschwein | A3100 | `Pig.glb` |
| Biene | A6710 | `Bee.glb` |
| Hausrind | A2500 | `HighlandCow.glb` |
| Jungvieh | A2510 | `Calf.glb` |
| Milchkuh | A2300F | `HolsteinCow.glb` |
| Ente | A5210 | `Duck.glb` |
| Gans | A5220 | `Goose.glb` |
| Wachtel | A5310 | `Quail.glb` |
| Hühnerküken | A5130 | `Chick.glb` |
| Hahn | A5120 | `Rooster.glb` |
| Hirsch | A6210 | `Doe.glb` |
| Wildschwein | A3200 | `Boar.glb` |
| Ratte | A6122 | `Rat.glb` |

Bezugsquelle: [Gobkit-Manifest](https://gobkit.com/api/free).
`web/assets/animals/gobkit/manifest.json` enthält pro Datei Original-URL,
Autor, Lizenz, SHA-256, Paketnachweis, Clips und Vorschaugrafik. Das zugehörige
abgerufene Manifest bleibt komprimiert unter `tools/asset_sources/` erhalten.
Die Modelle wurden unverändert übernommen. Die PNG-Vorschauen wurden aus
denselben GLBs erzeugt.

## Darstellung

Alle Modelle besitzen ein Skelett und einen eigenen `idle`-Clip. Die
Oberfläche spielt ausschließlich diesen Clip. Ihre Zuordnung zu Klassen
steht in `web/js/animal-illustrations.js`. Unterklassen ohne eigenes Modell
übernehmen die Illustration der nächsten belegten Oberklasse.
Gruppenzugehörigkeiten und statistische Bestandteile übertragen kein Modell.

Für Jungvieh ersetzt das Kalb das allgemeinere Hausrindmodell; Enten- und
Gänseküken übernehmen ihre jeweilige Art. Hennen erhalten kein Hahnmodell.
Breite Gruppen wie Geflügel, Raufutterfresser oder Rinder einschließlich
Büffeln bleiben ohne einzelne Tierdarstellung. Die Milchkuh zeigt ein Beispiel
für die Produktionsklasse A2300F, die laut Eurostat auch Milchbüffel umfasst.
Die Illustrationen ändern weder Klassendefinitionen noch Zuordnungen.

`taxonomy-animal-models.js` lädt die lokalen GLBs bei Bedarf und verwendet
den vorhandenen Atlas-Renderer. Höchstens drei sichtbare Modelle bewegen sich
gleichzeitig. Klone besitzen eigene Skelette und Mixer; Geometrien,
Materialien und Texturen werden wiederverwendet.

**Tiermodelle** und **Animationen** können getrennt ausgeschaltet werden.
Bei reduzierter Bewegung bleiben Standbilder sichtbar. Verborgene Ansichten
pausieren; fehlende Modelle beeinträchtigen Filter und Quellenaktionen nicht.

## Prüfung und weitere Quellen

Die Tests prüfen Zuordnungen und Vererbung, GLB-Struktur, lokale Ressourcen,
Skin, Idle-Clip, Lizenzen und Prüfsummen. Für die tatsächliche Darstellung bei
laufender Anwendung:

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
