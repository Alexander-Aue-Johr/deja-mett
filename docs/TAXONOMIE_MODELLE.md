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
Die zusätzlichen Dateien benötigen insgesamt rund 32,9 MB und sind im
Projekt unter `web/assets/taxonomy-models/` enthalten.

Die 27 Klassen ohne Modell betreffen unter anderem Büffel, Maultiere/Maulesel,
Perlhühner, bestimmte Pelztiere und Primatengruppen sowie einzelne genau
abgegrenzte Arten oder Restklassen. Die jeweilige Begründung ist bei der Klasse
sichtbar. Ein fehlendes Modell ist keine offene Klassifikationsentscheidung.

## Lokale Dateien und Nutzung

Alle 73 zusätzlichen Modelle und ihre benötigten Texturen liegen unter
`web/assets/taxonomy-models/`. Die 19 bisherigen Tiermodelle behalten ihre
Pfade unter `web/assets/animals/`. Der Browser lädt die Dateien lokal bei Bedarf;
es gibt keine Laufzeitanfragen an die Modellanbieter.

`data/taxonomy_model_assets.json` enthält Herkunft, Lizenz, Änderungen, Dateigröße
und SHA-256 jeder Ressource. Die dauerhaften Modelltests prüfen die gebündelten
Dateien gegen dieses Manifest. Fehlende oder beschädigte Dateien aus dem
Projektbestand wiederherstellen. Der einmalige Downloadhelfer und seine reinen
Installertests stehen im früheren Git-Commit.

Im Taxonomiefenster schaltet **3D-Modelle** die Illustrationen ein oder aus;
**Animationen** steuert vorhandene Animationsclips separat. Reduzierte Bewegung
wird berücksichtigt. Fehlende Dateien verhindern keine Klassen- oder Quellenaktionen.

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
python -m unittest discover -s tests
npm test
```

Die optionalen Modelldateien blockieren keinen normalen Katalogbau. Tests der
ursprünglich mitgelieferten Tiermodelle und PDF-Navigation benötigen dagegen die
jeweiligen Originaldateien. Ein SCE-Export ohne Binärdateien ersetzt diese nicht.
