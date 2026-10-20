# Tiermodelle

Dieses Dokument beschreibt die 19 bereits mitgeführten Tiermodelle und ihre
unveränderten Originalnachweise. Zusätzliche Illustrationen für die vollständigen
Tier-, JRC- und CAPRI-Klassen sowie deren lokale Dateien und Lizenzanzeige sind unter
[3D-Illustrationen](../TAXONOMIE_MODELLE.md) dokumentiert. Ihr aktueller Bestand
steht in `data/taxonomy_model_assets.json`.

Die Modelle stammen von **Gobkit / Alsomind Tech Co., Ltd.** und
**Quaternius** und werden unter **CC0-1.0** mitgeführt. Lizenznachweise
und Dateiprüfsummen liegen neben den Modellen in ihren jeweiligen Ordnern
unter `web/assets/animals/`.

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
| Pferd | A1100 | `quaternius/horse.glb` |
| Kuh | A2300 | `quaternius/cow.glb` |
| Lama als Beispiel der Kamelartigen | A6220 | `quaternius/llama.glb` |
| Hund | A6320 | `quaternius/pug.glb` |

Bezugsquelle: [Gobkit-Manifest](https://gobkit.com/api/free).
`web/assets/animals/gobkit/manifest.json` enthält pro Datei Original-URL,
Autor, Lizenz, SHA-256, Paketnachweis, Clips und Vorschaugrafik. Das zugehörige
abgerufene Manifest bleibt komprimiert unter `tools/asset_sources/` erhalten.
Die Gobkit-Modelle wurden unverändert übernommen. Die PNG-Vorschauen wurden
aus denselben GLBs erzeugt.

Die vier Quaternius-Modelle kommen aus dem
[Farm Animal Pack](https://quaternius.com/packs/farmanimal.html), auch als
[LowPoly Animated Animals](https://quaternius.itch.io/lowpoly-animated-animals)
veröffentlicht. Beide Packseiten nennen ausdrücklich CC0. Die originalen
FBX-Dateien wurden mit Three.js 0.180.0 in eigenständige GLBs umgewandelt;
nur der ursprüngliche Idle-Clip ist enthalten. Die Materialdeckkraft wurde
entsprechend den zugehörigen OBJ/MTL-Dateien wiederhergestellt.
`quaternius/manifest.json` und `quaternius/LICENSE.md` dokumentieren Quellen,
Originaldateien und Konvertierung.

## Darstellung der Bestandsmodelle

Die 19 Bestandsmodelle besitzen ein Skelett und einen eigenen `idle`-Clip.
Die Oberfläche spielt ausschließlich diesen Clip. Ihre bestehenden Deskriptoren
in `web/js/animal-illustrations.js` bleiben erhalten. Die aktuellen expliziten
Darstellungsentscheidungen für alle Klassen stehen gemeinsam in
`data/taxonomy_model_assignments.json`. Bei unveränderten Motiven nutzt die
Oberfläche weiterhin die bestehenden Tiergruppen und Animationsabläufe.
Die Darstellung verändert keine Klassifikation.

Für Jungvieh ersetzt das Kalb das allgemeinere Hausrindmodell; Enten- und
Gänseküken übernehmen ihre jeweilige Art. Hennen erhalten kein Hahnmodell.
Breite Klassen können ausdrücklich gekennzeichnete Beispiele zeigen:
**A2000** ein Hausrind, **A3000** ein Schwein. Weitere Rinderunterklassen zeigen
ebenfalls ein Hausrind als Beispiel, Jungvieh ein Kalb. Die Büffelklasse und
ihre Unterklassen sind davon ausgenommen.
Aggregate lösen ausschließlich ihre belegten Mitgliedschaften und Bestandteile
auf. **A0020** zeigt Rind, Schwein, Schaf und Ziege zusammen. Die Milchkuh
zeigt ein Beispiel für A2300F, das laut Eurostat auch Milchbüffel umfasst.
`animal-display.js` hält diese Darstellung von den Fachdaten getrennt.

`taxonomy-animal-models.js` lädt die lokalen GLBs bei Bedarf und verwendet
den vorhandenen Atlas-Renderer. Beim Heranzoomen erscheinen Modelle an lesbaren
Labels auch ohne Auswahl. Beim Herauszoomen und Verlassen des Bildausschnitts
werden die Instanzen freigegeben. Die ausgewählte Gruppe hat Vorrang;
insgesamt werden bis zu 24 sichtbare Modellkomponenten berücksichtigt. Höchstens acht
Idle-Animationen laufen gleichzeitig. Klone besitzen eigene Skelette und
Mixer; Geometrien, Materialien und Texturen werden wiederverwendet.

Gruppenüberschriften zeigen bis zu drei der innerhalb ihrer Klassen häufigsten
Modelle. Gezählt werden Klassendefinitionen, nicht Maßnahmen. Auch die aktive
Auswahl enthält eine Modellvorschau. Ein gemeinsamer zusätzlicher Renderer
zeichnet diese Vorschauen; Quellen, Geometrien und Texturen bleiben geteilt.

**3D-Modelle** und **Animationen** können getrennt ausgeschaltet werden.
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
