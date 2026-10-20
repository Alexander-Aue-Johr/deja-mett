# 3D-Illustrationen der Klassifikationen

Die Illustrationen ergänzen die bestehenden Ansichten von **CAPRI**, **JRC**
und **Eurostat – Tierkategorien**. **JRC-CSP bleibt in 2D.** Eine Illustration
ändert weder eine Klasse noch eine Maßnahmenzuordnung, Filterbedingung,
Treffermenge, Matrix oder CSV-Ausgabe.

## Aktueller Umfang

| System | Fachliche Klassen | Mit Illustration oder Symbol | Ohne geeignetes verifiziertes Modell |
| --- | ---: | ---: | ---: |
| CAPRI | 435 | 434 | 1 |
| JRC | 365 | 365 | 0 |
| Eurostat – Tierkategorien | 213 | 187 | 26 |
| **Gesamt** | **1.013** | **986** | **27** |

Zusätzlich sind 58 Strukturknoten ausdrücklich ohne eigenes Motiv erfasst.
524 wiederverwendbare Kompositionen verwenden 73 zusätzliche Modelle und die
19 vorhandenen Tiermodelle. Jedes registrierte Modell wird tatsächlich verwendet.
Die zusätzlichen Dateien benötigen insgesamt rund 32,9 MB; der Projektpatch
enthält nur Metadaten, Code und Dokumentation.

Die 27 Klassen ohne Modell betreffen unter anderem Büffel, Maultiere/Maulesel,
Perlhühner, bestimmte Pelztiere und Primatengruppen sowie einzelne genau
abgegrenzte Arten oder Restklassen. Die jeweilige Begründung ist bei der Klasse
sichtbar. Ein fehlendes Modell ist keine offene Klassifikationsentscheidung.

## Installation und Nutzung

Nach dem Einspielen des Projektpatches im Projektordner ausführen:

```sh
python download_taxonomy_models.py
python download_taxonomy_models.py --check
python start.py
```

Das Skript benötigt Python 3.10 oder neuer und keine zusätzlichen Pakete.
Es liest `data/taxonomy_model_assets.json` und installiert die neuen Dateien
unter `web/assets/taxonomy-models/`. Die Binärdateien gehören nicht zum SCE-Patch.
Der Browser lädt sie anschließend lokal und nur bei Bedarf. Während des
Dashboardbetriebs gibt es keine Nachladeanfrage an die externen Modellanbieter.

```sh
python download_taxonomy_models.py --list
python download_taxonomy_models.py --asset wheat --asset watering-can
```

Bereits vorhandene identische Dateien werden geprüft und übersprungen.
Abweichende Dateien werden nicht überschrieben. Ändert ein Anbieter seine
Dateien, bricht deren Installation mit einer konkreten Meldung ab; eine neue
Prüfsumme muss erst nach erneuter Quellenprüfung übernommen werden. Ein Download
mit HTML-Inhalt statt GLB wird abgelehnt. Bei Modellen mit Texturen werden alle
zugehörigen Ressourcen geprüft, bevor die Modelldatei sichtbar wird.

Das kostenlose Farm-Paket von heyheythere verwendet kurz gültige Downloadlinks.
Das Skript ruft dafür den öffentlichen Download mit einer anonymen Sitzung ab,
prüft den vollständigen ZIP-Hash und entnimmt nur die deklarierten GLB- und
Texturdateien. Es meldet sich nicht an und kauft nichts. Das Archiv wird nicht
im Projekt abgelegt. Die kostenpflichtige Vollversion wird nicht verwendet.

Die 19 bereits im Projekt geführten Gobkit-/Quaternius-Tiermodelle behalten
ihre bisherigen Pfade und Dateien. Sie werden standardmäßig nicht heruntergeladen.
`--include-legacy --check` kann sie zusätzlich lokal prüfen. Die vier früher aus
FBX konvertierten Quaternius-Dateien besitzen keinen identischen öffentlichen
GLB-Download; sie werden nicht stillschweigend durch andere Dateien ersetzt.

Im Taxonomiefenster schaltet **3D-Modelle** die Illustrationen ein oder aus;
**Animationen** steuert vorhandene Animationsclips separat. Statische Objekte
benötigen keine künstliche Animation. Die Präferenzen verwenden die vorhandenen
Speicherschlüssel. Bei reduzierter Bewegung, verborgenem Fenster oder geschlossenem
Dialog werden Animationen angehalten. Fehlende Modelldateien werden angezeigt,
ohne die Klasse oder ihre Quellenaktionen zu entfernen.

## Bedeutung der Motive

Jeder Knoten der drei Systeme hat eine ausdrückliche Darstellungsentscheidung.
Das gilt auch für bisher ungenutzte Klassen. Strukturknoten sind von fachlichen
Klassen getrennt. Ein Motiv kann sein:

| Entscheidung | Bedeutung |
| --- | --- |
| Illustration | Der dargestellte Gegenstand passt unmittelbar zur Klassenbezeichnung. |
| Beispiel | Ein ausdrücklich bezeichneter Vertreter einer Gruppe; keine Behauptung über alle Arten, Unterklassen oder Produktionsformen. |
| Symbolische Komposition | Gegenstände und geometrische Zeichen erklären eine Tätigkeit, Einschränkung, Kennzahl oder einen anderen abstrakten Bezug. |
| Kein geeignetes Modell | Die Klasse bleibt mit ihrer Definition sichtbar; ein unpassendes Tier oder eine ungesicherte Quelle wird nicht eingesetzt. |
| Struktur | Wurzel, Kapitel oder Gliederungsknoten ohne eigenständige Gegenstandsillustration. |

Die konkrete Erläuterung steht bei der ausgewählten Klasse. Beispiele:

- Weizen und Mais verwenden die ausgewählten Pflanzen-/Erzeugnismodelle;
  Wachstum, Erzeugnis und Kennzahl bleiben durch ihre Komposition unterscheidbar.
- Fester Wirtschaftsdünger und flüssige Gülle erhalten unterschiedliche Motive.
  Braune Flüssigkeit beziehungsweise Tank und Traktor veranschaulichen Gülle;
  das Kotsymbol bestimmt keine Tierart.
- Sprühgerät und Pflanze oder Insekt kennzeichnen den fachlichen Bezug.
  Ein rotes X kennzeichnet einen Verzicht. Einschränkung, Kontrolle und allgemeine
  Behandlung erhalten andere Zeichen; ein Verbot erscheint nicht als positive Anwendung.
- Das ausgewählte leichte Rübenmodell ist ein stilisiertes Rübensymbol. Es wird
  nicht als botanisch genaue Zuckerrübe ausgegeben.
- Henne, Hahn und Küken sind unterscheidbar. Ein generisches Tiermodell belegt
  keine konkrete Rasse, Altersgrenze, Geschlechts-, Bio- oder Produktionskategorie.
- Für ökonomische CAPRI-Klassen sind Diagramme, Dokumente, Gewichte und
  Zahlungszeichen verständlicher als ein erfundenes Tier- oder Pflanzenmodell.

Die Zuordnung nutzt vollständige Klassen-IDs. Gleiche Kürzel in verschiedenen
Systemen bleiben unabhängig. Die Darstellung erzeugt keine neuen taxonomischen
Beziehungen und übernimmt keine Maßnahmenhierarchie aus einem Modell.

## Quellen und Lizenzen

Die Auswahl verwendet Modelle von Poly Pizza, Quaternius, Kenney, Gobkit,
heyheythere und Innerscene. Maßgeblich ist jeweils die Lizenz des einzelnen
Modells beziehungsweise des ausdrücklich bezeichneten kostenlosen Pakets.
Unterstützt werden **CC0 1.0**, **CC BY 3.0** und **CC BY 4.0**.

Die rechte Detailansicht enthält unter **Modelle, Quellen und Lizenzen**:

- Originaltitel und Urheber jedes verwendeten Modells;
- Link zur Modellquelle und zur konkreten Lizenz;
- die erforderliche Namensnennung;
- vorgenommene Materialänderungen und die Anordnung in der Komposition.

Ein mehrfach verwendetes Modell erhält innerhalb des Motivs nur einen
Quelleneintrag. Eigene geometrische Symbole werden als Projektkomposition
gekennzeichnet. Materialvarianten verändern nur Instanzkopien: Braune Gülle
färbt beispielsweise nicht den gemeinsam verwendeten blauen Wassertropfen um.

Die vollständigen aktuellen Quellen, Downloadadressen und Prüfsummen stehen
in `data/taxonomy_model_assets.json`. Die ursprünglichen Tiernachweise bleiben
unter [Tierassets](sources/ANIMAL_ASSETS.md) zugänglich. Die Lizenz der
Taxonomiedefinitionen ist davon unabhängig.

## Datenpflege und Prüfung

Es gibt zwei kanonische Tabellen:

| Datei | Inhalt |
| --- | --- |
| `data/taxonomy_model_assets.json` | Modelle, Autoren, Lizenznachweise und prüfsummengebundene Dateien. |
| `data/taxonomy_model_assignments.json` | Wiederverwendbare Kompositionen und ausdrückliche Zuordnung jeder Klasse. |

Der Katalogbau verbindet beide unter `taxonomies.model_illustrations`. Die
Originaldatei `data/taxonomies.json`, ihre Codes, Definitionen und Beziehungen
bleiben unverändert. Es gibt keine zweite Pflege der fachlichen Klassifikationen.
Modell- und Rezeptindizes entstehen einmal pro Katalog, nicht in jeder Bildschleife.

Schema und Integritätsprüfung sichern unter anderem vollständige Klassenabdeckung,
gültige Referenzen, zulässige Lizenzen, begrenzte Komponenten/Transformationen,
lokale Ressourcen und den Ausschluss von JRC-CSP. Der Downloader prüft zusätzlich
die tatsächlichen Dateien und deklarierten Animationsclips. Skelettmodelle werden
mit eigenen Skeletten geklont; Instanzmaterialien und Animationen werden beim
Entfernen freigegeben. Die bisherigen Sichtbarkeits- und Animationsbudgets gelten
auch für neue Kompositionen; deren Komponenten zählen einzeln zum Budget.

```sh
python -m tools.build_catalog
python download_taxonomy_models.py --check
python -m unittest discover -s tests
npm test
```

Die optionalen Modelldateien blockieren keinen normalen Katalogbau. Tests der
ursprünglich mitgelieferten Tiermodelle und PDF-Navigation benötigen dagegen die
jeweiligen Originaldateien. Ein SCE-Export ohne Binärdateien ersetzt diese nicht.

## Prüfung dieses Standes

Der Katalogbau mit `--verify-pdfs` besteht für 458 Maßnahmen und die 39 bereits
katalogisierten Maßnahmen-PDFs. Beide neuen Modelltabellen und der vollständige
erzeugte Katalog bestehen die JSON-Schema-Prüfung. Alle 73 neuen Modelle wurden
tatsächlich heruntergeladen, auf Format und Prüfsummen geprüft und im Browser
geladen. Die 29 neuen Backendtests, 21 Zuordnungsregressionen und 20 Tests der
gemeinsamen Darstellung bestehen.

Im tatsächlichen Chromium wurden elf Prüfungen der neuen Darstellung und
15 vorhandene Prüfungen der Tierfilter ausgeführt. Geprüft sind unter anderem
Modelle und Quellenangaben in allen drei Systemen, getrennte blaue/braune
Materialinstanzen, Persistenz, Tastatur, Escape, reduzierte Bewegung und 760 Pixel
Breite. Die Modellschalter erhalten die tatsächlich angezeigten Maßnahmen-IDs
und den URL-Zustand. Die bestehenden Prüfungen bestätigen außerdem die
Filtermengen, Matrix, CSV sowie K10-PDF-Seite 64 mit ihren Markierungen und
die zugehörigen kanonischen JSON-Aktionen. Beide Browserprüfungen melden keine
unbehandelten JavaScript-Fehler und keine externen Laufzeitanfragen.

Die vollständigen Tests wurden ebenfalls ausgeführt. Ihre konkreten Grenzen
in diesem SCE-Export sind:

- Von 306 Python-Tests bestanden 302 sofort. Drei weitere bestanden nach
  Wiederherstellung prüfsummenidentischer CAPRI-Abbildungen in einer gezielten
  Nachprüfung. Der verbleibende vorhandene Nginx-Test benötigt
  `deploy/nginx-static.conf.example` und `deploy/nginx-proxy.conf.example`;
  beide Dateien wurden nicht exportiert. Es wurden keine Ersatzkonfigurationen
  erstellt.
- Im vollständigen JavaScript-Lauf bestanden 44 von 45 Testdateien. Der
  bestehende Test der ursprünglichen Tier-Binärdateien scheitert bereits am
  nicht exportierten `tools/asset_sources/gobkit-free.json.gz`. Zusätzlich fehlen
  neun ursprüngliche GLBs und die 19 ursprünglichen PNG-Vorschauen. Die neuen
  Modelle und die anschließend ergänzten Zuordnungs- und Darstellungsprüfungen
  sind davon unabhängig erfolgreich geprüft.
- Zwei bestehende Gestaltungsbilder, `deja-mett-sidebar.png` und
  `slate-texture.png`, fehlen ebenfalls im Export. Die Browserprüfung verwendet
  Chromium mit Software-WebGL; sie ist kein Nachweis für alle Browser und
  Grafikkarten.

Diese Exportlücken führen zu keiner Löschoperation im Patch. Die vorhandenen
Tests, Tiermodelle, Taxonomien und Serverkonfigurationen wurden dafür nicht
ersetzt oder abgeschwächt. Temporäre Original-PDFs und andere Testkopien sind
nicht Bestandteil der Lieferung.
