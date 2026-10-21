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

Zusätzlich sind 58 Strukturknoten ausdrücklich ohne eigene Klassenillustration
erfasst. 637 wiederverwendbare Kompositionen verwenden 106 Modelle. Daneben
haben alle 31 Übersichtsebenen ein eigenes, ausdrücklich als Übersicht
bezeichnetes Motiv: 18 JRC-Abschnitte, sechs CAPRI-Ansichten und sieben
Eurostat-Tieransichten. Diese Darstellung erzeugt keine taxonomischen Eltern.

Der Quellenbestand enthält 112 Modelle, einschließlich der 19 ursprünglichen
Tiermodelle. Sechs inzwischen ersetzte Motive werden nicht mehr dargestellt;
ihre vorhandenen Dateien und Lizenznachweise bleiben erhalten. Die 20 neu
ausgewählten Modelle benötigen zusammen rund 5,6 MB. Ihre Binärdateien werden
öffentlich nachgeladen und sind nicht im SCE-Patch eingebettet.

Die 27 Klassen ohne Modell betreffen unter anderem Büffel, Maultiere/Maulesel,
Perlhühner, bestimmte Pelztiere und Primatengruppen sowie einzelne genau
abgegrenzte Arten oder Restklassen. Die jeweilige Begründung ist bei der Klasse
sichtbar. Ein fehlendes Modell ist keine offene Klassifikationsentscheidung.

## Lokale Dateien und Nutzung

Zusätzliche Modelle und ihre benötigten Texturen liegen unter
`web/assets/taxonomy-models/`. Die 19 bisherigen Tiermodelle behalten ihre
Pfade unter `web/assets/animals/`. Der Browser lädt die Dateien lokal bei Bedarf;
es gibt keine Laufzeitanfragen an die Modellanbieter.

`data/taxonomy_model_assets.json` enthält Herkunft, Lizenz, Änderungen, Dateigröße
und SHA-256 jeder Ressource. Neue öffentlich verfügbare Modelle werden über die
Downloadangaben des SCE-Patches oder mit dem Python-Helfer installiert:

```sh
python download_taxonomy_models.py
python download_taxonomy_models.py --check
```

Der Helfer benötigt nur die Python-Standardbibliothek. Er prüft vorhandene
Dateien und lädt ausschließlich fehlende Dateien von den im Manifest genannten
öffentlichen Quellen. Abweichende vorhandene Dateien überschreibt er nicht.
`--asset heart` beschränkt den Aufruf auf ein Modell; `--list` zeigt die Auswahl.
Die bisherigen Tiermodelle sind standardmäßig ausgenommen. Für die Grasparzelle
aus dem kostenlosen Farm-Paket lädt er das geprüfte Archiv, entnimmt das Modell
und seinen Texturatlas und verwirft die temporäre Archivkopie. Ein Archiv wird
nicht als GLB-Datei ausgegeben.

Dateigröße, SHA-256, glTF-Ressourcen und deklarierte Animationsclips werden vor
der Installation geprüft. `--check` bleibt vollständig offline. Die dauerhaften
Modelltests prüfen die lokalen Dateien gegen dasselbe Manifest. Ersetzte Motive
verwenden neue Assetpfade; vorhandene Originaldateien werden dadurch weder
umgeschrieben noch entfernt.

Im Taxonomiefenster schaltet **3D-Modelle** die Illustrationen ein oder aus;
**Animationen** steuert vorhandene Animationsclips und die im Projekt ergänzte
aufsteigende Herzbewegung separat. Reduzierte Bewegung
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

## Tierfamilien, Mengenzeichen und Grundflächen

Sau und mehrere Ferkel illustrieren die Klassen nach dem ersten Abferkeln.
Zuchteber, Zuchtfärsen und Schweinezucht erhalten Familienmotive mit aufsteigenden
Herzen. Bei Färsen veranschaulicht die Familie den Zuchtzweck; sie behauptet kein
bereits erfolgtes Kalben. Milchkühe stehen neben einer Milchflasche. Fleisch- und
Mastklassen kombinieren die passende Tierart mit einem allgemeinen Fleischsymbol;
Geflügel verwendet das ausgewählte Geflügelgericht. Dieses Gericht bestimmt
keine Tierart der Klasse.

Alters- und Gewichtsklassen haben eine sichtbare Legende bei der Vorschau:
**eine Uhr steht für ein Jahr, ein Gewicht für 10 kg**. Bei einer Spanne zeigt
die volle Symbolzahl die Untergrenze; zusätzliche halbtransparente Symbole
ergänzen die Obergrenze. So stehen bei 20 bis unter 50 kg zwei volle und drei
halbtransparente Gewichte neben dem Ferkel. Untergrenzen, ausschließende
Obergrenzen und Klassen wie „unter einem Jahr“ ergeben sich weiterhin aus der
genauen Klassenbezeichnung. Die Illustration ersetzt diese Abgrenzung nicht.

Roggen, Gerste und Hafer verwenden das gewünschte stilisierte Ährenmodell;
Farbtöne dienen der visuellen Unterscheidung und sind keine botanische
Bestimmung. Rohreis erhält ein bewässertes Feld mit einem ausdrücklich
symbolischen Ährenmotiv, Reis als Erzeugnis die ausgewählte Reisschale.
Für allgemeine Bodenbedeckung steht mangels passendem verifiziertem Spezialmodell
ein Schirm über einer bewachsenen Farmparzelle. Er ist als Schutzsymbol erklärt.

Die Farmplots ersetzen die bisherigen flachen geometrischen Ersatzböden.
Beweidung verwendet die Grasparzelle und Grasbüschel aus dem Gobkit Nature Kit.
Eine mit `placement: ground` bezeichnete Originalgrundfläche ersetzt zugleich
die runde Präsentationsscheibe und bestimmt die Platzierung des Motivs. Das gilt
auch für die ausgewählten Fluss- und Teichmodelle mit eigener Landschaftsbasis.
Mit `placement: surface` stehen Tiere, Gras und Mengenzeichen mit ihrer
tatsächlichen Geometrieunterkante auf der Plotoberfläche beziehungsweise dem
Präsentationsboden. Der Y-Wert ihrer Position bezeichnet einen ausdrücklichen
Abstand darüber. Mehrere Gewichtsreihen stehen hintereinander auf derselben
Bodenhöhe. Frei schwebende Erklärzeichen und aufsteigende Herzen behalten ihre
eigene Position.
Flussmotive werden nur in ausdrücklich passenden Gewässerkontexten eingesetzt;
„außerhalb von Gewässerrändern“ erhält daraus kein Gewässermotiv.

Links neben jeder Übersichtsebene steht ein thematisch breites Motiv, zum
Beispiel mehrere Tierarten oder fester Dünger zusammen mit dem braunen
Gülletropfen. Der reservierte Platz bleibt beim Ausschalten der Modelle gleich.
Die Motive bleiben unabhängig von der Detailstufe der einzelnen Karten sichtbar,
solange ihre Ebene im Ausschnitt liegt. Namensnennung und Lizenzlinks stehen
in der rechten Detailansicht unter **Motiv dieser Ebene · Modelle und Lizenzen**.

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
| `data/taxonomy_model_assignments.json` | Wiederverwendbare Kompositionen, Legenden, ausdrückliche Zuordnung jeder Klasse und getrennte Übersichtsmotive. |

Der Katalogbau verbindet beide unter `taxonomies.model_illustrations`. Die
Originaldatei `data/taxonomies.json`, ihre Codes, Definitionen und Beziehungen
bleiben unverändert. Es gibt keine zweite Pflege der fachlichen Klassifikationen.
Modell- und Rezeptindizes entstehen einmal pro Katalog, nicht in jeder Bildschleife.
Der Zuordnungsvertrag hat Version 1.1; der unveränderte Vertrag für Assetherkunft
und Lizenzen bleibt bei 1.0. Die Taxonomie- und Maßnahmenversionen ändern sich
durch die Darstellung nicht.

Schema und Integritätsprüfung sichern unter anderem vollständige Klassenabdeckung,
gültige Referenzen, zulässige Lizenzen, höchstens 16 Komponenten je Motiv,
genau ein Übersichtsmotiv je Ebene, höchstens eine ausdrücklich bezeichnete
Grundfläche je Komposition, begrenzte Transformationen,
lokale Ressourcen und den Ausschluss von JRC-CSP. Der Downloader prüft zusätzlich
die tatsächlichen Dateien und deklarierten Animationsclips. Skelettmodelle werden
mit eigenen Skeletten geklont; Instanzmaterialien und Animationen werden beim
Entfernen freigegeben. Die bisherigen Sichtbarkeits- und Animationsbudgets gelten
auch für neue Kompositionen und Übersichtsmotive. Die aufsteigenden Herzen
teilen sich das Animationsbudget mit den vorhandenen Tieranimationen.

```sh
python -m tools.build_catalog
python -m unittest discover -s tests
npm test
```

Die optionalen Modelldateien blockieren keinen normalen Katalogbau. Tests der
ursprünglich mitgelieferten Tiermodelle und PDF-Navigation benötigen dagegen die
jeweiligen Originaldateien. Ein SCE-Export ohne Binärdateien ersetzt diese nicht.
