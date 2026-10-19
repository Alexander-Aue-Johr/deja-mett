# Eurostat-Tierkategorien: Quellen und Bedeutungsgrenzen

## Verwendete Fassung

Importiert ist **ESTAT:ANIMALS(7.0)** mit 213 amtlichen Codes, Quellenstand
9. Juni 2026. Der Vergleich mit der Eionet-Spiegelung vom 23. November 2023
enthält 202 gültige Codes; elf Codes sind in der neueren Fassung hinzugekommen.

| Quelle | Verwendung |
| --- | --- |
| [Eurostat ANIMALS](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/ANIMALS) | Codes, mehrsprachige Bezeichnungen und Gesamtumfang |
| [Eionet-Spiegelung](https://dd.eionet.europa.eu/vocabulary/eurostat/animals/view) | Vergleich mit einer älteren Fassung |
| [Integrated Farm Statistics Manual 2020](https://ec.europa.eu/eurostat/en/web/products-manuals-and-guidelines/-/KS-GQ-20-009) | Definitionen und Diagramme der Tiergruppen |
| [Grazing livestock density index](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:Grazing_livestock_density_index) | Umfang von Grazing livestock |
| Eurostat-Glossare Cattle und Equidae | Abgrenzung von Rindern und Equiden; lokale Snapshots mit Original-URL |

Originaldateien, URLs, Abrufangaben und SHA-256 stehen in
`tools/taxonomy_sources/eurostat_animals/download-metadata.json`.
Das Verzeichnis enthält auch die vollständige Manual-PDF und die verwendeten
Glossare. Sie werden beim normalen Build nicht aus dem Netz geladen.
Rechteangaben werden mit der archivierten Eurostat-Copyright-Seite bewahrt.

## Amtliche Liste und lokale Beziehungen

Die SDMX-Datei enthält keine Elternbeziehungen. Der zusätzliche Graph stammt
aus benannten Definitionen und Diagrammen. Die expliziten Endpunkte und ihre
Quellen stehen in `eurostat_animals_data.py`; `editorial.json` enthält lokale
Übersetzungen, Suchaliase und Abbildungsregeln.

| Beziehung | Bedeutung für Suche und Atlas |
| --- | --- |
| `subclass_of` | Belegte Unterklasse; erweitert eine Oberklassensuche |
| `member_of` | Gruppenzugehörigkeit; keine automatische Unterklassensuche |
| `component_of` | Statistischer Bestandteil; keine Gleichsetzung |
| `reporting_unit_of` | Andere Zähleinheit, etwa Tiere gegenüber Behausungen |
| `overlaps` | Überschneidung oder abweichender Kontext |

Die Darstellung unterscheidet Originalbezeichnungen, lokale Anzeige,
Suchaliase und Zuordnungsregeln. Ein Alias erzeugt keine neue Zuordnung.
Beziehungen aus offizieller Abbildung und lokale Definitionsinterpretationen
behalten ihre jeweilige Kennzeichnung. Codepräfixe begründen keine Hierarchie.

## Fachliche Grenzen

- **Raufutterfresser:** A0011 beschreibt Grazing livestock. Eurostats Glossar
  nennt Rinder, Schafe, Ziegen und Equiden. Förderprogramme können andere
  Gruppen verwenden; der ältere NRW-Umrechnungsschlüssel enthält auch Dam-
  und Rotwild. Deshalb bleibt diese Abbildung qualifiziert. Eine RGV-Einheit
  belegt keine konkrete Einzelart.
- **Spezifische Klassen:** Alter, Geschlecht, Gewicht oder Produktionszweck
  müssen für dieselbe Aussage belegt sein. Milcherzeugung allein nennt keine Art.
- **Freilebende Tiere:** Die Codeliste umfasst nicht domestizierte Tiere nur
  im vorgesehenen Haltungs-/Aufzuchtkontext. Wildvögel oder freilebende Bienen
  werden nicht automatisch zu Geflügel beziehungsweise gehaltenen Bienen.
- **Fische und Aquakulturen:** Es gibt keinen passenden Fischcode. Die
  einschlägigen Restkategorien schließen Fische aus. Solche Nennungen bleiben
  ohne erzwungenen Code erhalten.
- **Fachliche Sammelbegriffe:** Huf- und Klauentiere oder programmspezifische
  Tiergruppen können von Eurostat-Kategorien abweichen. Wortlaut und Kontext
  bleiben dann Bestandteil der Zuordnung.

Der gemeinsame aktuelle Prüfstand `data/classification_review.json` nennt den
tatsächlichen Quellenzugang und die geprüften Originalseiten für alle vier
Klassifikationssysteme. Die 18 Maßnahmen-PDFs mit 306 Seiten behalten ihre
Dokument-IDs und Prüfsummen. `classification_coverage` berechnet die aktuelle
Maßnahmen- und Dokumentabdeckung aus den verwendeten Referenzen.
Gespeicherte Textauszüge, Prüfung des PDF-Texts, Layoutprüfung, taxonomische
Passung und menschliche Freigabe bleiben getrennt. Die einzelnen Entscheidungen
stehen in `assertion.context` und an den zugehörigen Quellenbelegen; offene
Abbildungen werden nicht durch eine andere Taxonomie aufgefüllt.
Weitere Bedienung und Datenpflege: [Tierkategorien](../EUROSTAT_TIERKATEGORIEN.md).
