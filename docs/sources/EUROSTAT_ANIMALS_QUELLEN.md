# Eurostat – Tierkategorien: Quellenfassung und Bedeutungsgrenzen

Stand dieser Integration: 19. Oktober 2026. Technisches Schema `eurostat_animals`,
Klassen-ID zum Beispiel `eurostat:animals:A4100`, amtlicher Code unverändert
`A4100`. Codelistenfassung `ESTAT:ANIMALS(7.0)`, lokales Bedeutungsmodell
`deja-mett-eurostat-animals-semantics-1.0`. Bestehende Maßnahmenversionen und
CAPRI-, JRC- sowie JRC-CSP-Entscheidungen werden dadurch nicht geändert.

## Amtliche Quelle und Aktualität

Die vollständige maschinenlesbare Quelle wurde direkt von der
[Eurostat-SDMX-API](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/ANIMALS)
abgerufen. Die Antwort enthält `agencyID=ESTAT`, `id=ANIMALS`, `version=7.0`,
`isFinal=true`, **213 Codes** und `LAST_UPDATED=2026-06-09T23:00:00+0200`.
Abrufzeitpunkt der XML-Antwort: **2026-10-19T01:43:05.525068+00:00**.
Der [versionierte Endpunkt](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/ANIMALS/7.0)
identifiziert diese Fassung. Die Codeliste ist von `agriprod` abgeleitet, wird
hier aber als die ausdrücklich angeforderte eigenständige Liste `ANIMALS`
integriert. Die [offizielle API-Dokumentation](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-detailed-guidelines/sdmx2-1/structure-queries)
beschreibt die versionierten Artefakte und Sprachformate.

Alle 213 Codes besitzen amtliche englische, deutsche und französische Labels.
Zusätzlich separat abgerufene deutsche und englische TSV-Dateien wurden
codeweise mit der XML verglichen; die Werte sind identisch. Maßgeblich bleiben
die XML-Gesamtdefinition und `EXPLAN_LABEL`, nicht lediglich kurze Labels.

Der [Eionet-Spiegel](https://dd.eionet.europa.eu/vocabulary/eurostat/animals/view)
nennt Freigabe **23.11.2023, 16:03:18**. Sein CSV enthält 202 gültige und 194
historische ungültige Einträge. Alle 202 gültigen Codes sind in der aktuellen
amtlichen Quelle enthalten. Dort sind zusätzlich:

`A0010X1000`, `A2000X2410`, `A2020_2030`, `A2220_2230`, `A3100_ORG`,
`A3105`, `A3110_3130`, `A6011`, `A6012`, `A6013`, `A6019`.

Der Spiegel wird ausschließlich zum nachvollziehbaren Vergleich mitgeführt,
nicht als aktuelle Masterquelle. Ungültige historische Spiegelcodes werden
nicht in die neue Klassifikation übernommen.

## Wichtiger Gesamtumfang

Die amtliche XML-Gesamtdefinition beschränkt nicht domestizierte Tiere auf
Tiere, die in Gefangenschaft gehalten oder aufgezogen werden. Die Liste
umfasst folglich auch *gehaltene* Wildarten; freilebende Naturschutz-Zielarten
sind nicht allein durch gleichnamige Codes exakt abgedeckt.

Das ist für `A6520` (Vögel wilder Arten), `A6210` (Cervidae) und allgemeine
Bienen-/Wildtierbezüge wesentlich. Wiesenbrüter werden weder zu Geflügel noch
zu gehaltenen Wildvögeln umgedeutet. Der belegte Text bleibt mit einer
Abdeckungslücke beziehungsweise ausdrücklich eingeschränkten Abbildung
erhalten. `A6710` bezeichnet Bienen, `A6710R` Bienenstöcke. Die Zähleinheiten
werden nicht vermischt. Fische fehlen; `A6000` und `A6900` schließen Fische,
Krebstiere und Weichtiere in ihren Erklärungen ausdrücklich aus. Ein Angelverbot
oder Fischbesatzverzicht darf deshalb keine positive Fischproduktion und auch
keinen erfundenen Eurostat-Code erzeugen.

Die [IFS-Anleitung 2020](https://ec.europa.eu/eurostat/en/web/products-manuals-and-guidelines/-/KS-GQ-20-009),
DOI [10.2785/03054](https://doi.org/10.2785/03054), erläutert einen bestimmten
Erhebungskontext. Ihre dortigen Produktionsvoraussetzungen, beispielsweise
Fleischerzeugung bei gehaltenen Hirschen, werden nicht pauschal auf alle
Verwendungen der umfassenderen Codeliste übertragen. Die globale Definition
der Codeliste gilt jedoch immer.

## Raufutterfresser und A0011

Das [Glossar zum grazing livestock density index](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:Grazing_livestock_density_index)
nennt Rinder im Sinne von `cattle`, Schafe, Ziegen und Equiden. Die verknüpfte
[Cattle-Definition](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:Cattle)
bezeichnet ausdrücklich `Bos taurus`; Wasserbüffel und cattle bilden dort
zusammen die weitere Gruppe bovines. Daher verbindet der lokale Graph die
belegte Gruppe konservativ mit `A2500`, `A4100`, `A4200` und `A1000`. Er
behauptet keine belegte Mitgliedschaft sämtlicher anderer Rinder, Hirsche oder
Kamelartiger allein aufgrund des Sammelbegriffs.

`Raufutterfresser` ist ein geprüfter **Suchalias**, keine pauschale fachliche
Gleichsetzung. Für jeden Förderkontext bleiben seine Tiergruppen, Altersgrenzen
und Berechnungsvorschriften maßgeblich. Eine Quellengruppe, die etwa gehaltenes
Rot-/Damwild oder andere Tiere einschließt, ist nur mit einer ausdrücklich
qualifizierten Beziehung zu A0011 darstellbar. RGV allein ist eine Einheit;
eine RGV-Tabelle belegt nur bei gesicherter Anwendbarkeit einen
Berechnungsbezug, keine Haltungsverpflichtung und keine automatische Artenliste.
Quellenkonkrete BY-/NRW-Befunde stehen im gemeinsamen Prüfbericht zur
Maßnahmenabdeckung.

## Belegte Beziehungen und sichtbare Grenzen

Die XML enthält **keinen einzigen SDMX-Parent**. Der lokale Graph besitzt
explizite, einzeln benannte Endpunkte; kein Codepräfix erzeugt eine Beziehung.
Amtliche IFS-Abbildungen 30, 31, 32, 33 und 35 wurden auf den physischen Seiten
165, 169, 172, 174 und 180 gerendert und visuell geprüft. Die zugehörigen
Definitionen wurden ebenfalls gelesen. Gedruckte Seitenzahlen sind jeweils
zwei niedriger; beide Angaben stehen in den Evidenzdatensätzen.

| Beziehung | Bedeutung | Erweiterung einer Oberklassensuche |
|---|---|---|
| `subclass_of` | Vollständig enthaltene engere Kategorie | Ja: Eine ausgewählte Oberklasse findet belegte Unterklassen; nicht umgekehrt |
| `member_of` | Ausdrücklich belegte Gruppenzugehörigkeit | Nein; gesondert bezeichnete, navigierbare Atlasbeziehung |
| `component_of` | Bestandteil eines statistischen Aggregats | Nein; gesondert bezeichnete, navigierbare Atlasbeziehung |
| `reporting_unit_of` | Anderes Zählobjekt, etwa Bienenstöcke | Nein |
| `overlaps` | Überlappende oder unterschiedlich definierte Kategorien | Nein |

Alle maschinenlesbaren Beziehungen sind lokale Transkriptionen/Interpretationen
mit amtlicher Belegstelle, Herkunft und eigenem Prüfstatus. Sie stellen keine
von Eurostat veröffentlichte SDMX-Hierarchie dar. Ein vorhandener `parent_id`
dient einer lesbaren Primäransicht; mehrere weitere Beziehungen bleiben im
Graphen erhalten. Die visuellen `animal_family`-Räume sind eine Such-/Atlasansicht
und keine zusätzliche fachliche Wahrheit.

Unmittelbar übernommene Diagrammverbindungen tragen
`official_diagram_transcription`. Acht Verbindungen, die aktuelle Codes oder
Definitionsänderungen mit dem älteren Diagramm zusammenführen, tragen dagegen
`local_definition_interpretation` und verweisen zusätzlich auf die aktuelle
Codeliste. Dazu gehören die breitere Kategorie weiblicher Zuchtbüffel, der
abweichende UND-/ODER-Umfang bei Ziegen und die im alten Geflügeldiagramm noch
ohne Codes bezeichneten Wachteln, Fasane und Tauben.

Die globale Filterpolicy erweitert eine Klassensuche ausschließlich über
`subclass_of`. `hierarchy_eligible` ist deshalb nur für diesen Beziehungstyp
wahr. Ein im Atlas dargestellter Pfad über eine Sammelgruppe oder ein Aggregat
ist kein Nachweis einer taxonomischen Unterklasse und erweitert die Suche nicht.

Die Quellenregistrierung enthält neben `eurostat_animals_7` genau vier
ergänzende Dokumentquellen: `eurostat_ifs2020`,
`eurostat_grazing_definition`, `eurostat_cattle_definition` und
`eurostat_equidae_definition`. Alle Fundstellen desselben Handbuchs verwenden
dieselbe Dokument-ID. Der Aufbau erzeugt diese Quellenkarten aus dem vorhandenen
Downloadmanifest; Abschnitt, Abbildung und Auszug bleiben am jeweiligen
Evidenzdatensatz. Jede Quellenreferenz wird gegen die registrierte Datei,
Prüfsumme und URL geprüft. Es gibt keine zusätzliche PDF-Kopie pro Abschnitt.

Besonders abgesicherte Grenzen:

- Das IFS-Handbuch nennt auf physischer Seite 170 (gedruckt 168) für `A4110K`
  ausdrücklich bereits abgelammte sowie ausgemusterte Mutterschafe. Diese
  zusätzlich gerenderte und visuell geprüfte Definition verlangt keine aktuelle
  Trächtigkeit und keinen fortgesetzten Zuchteinsatz. „Mutterschaf“ kann daher
  fachsprachlich über eine amtlich eingeschlossene Teilgruppe aufgelöst werden;
  ein reiner Alters- oder Geschlechtshinweis reicht weiterhin nicht.
- `A2230_2300` enthält alle Kühe, auch unter zwei Jahren. Es ist keine reine
  Altersklasse. Keine Kante setzt jede Kuh mit mindestens zwei Jahren gleich.
- Das ältere Bild zeigt `A2320`, das in Version 7.0 fehlt. Dieser Code wird
  nicht erfunden oder importiert.
- `A4210K` verwendet in EN/DE aktuell ein UND, im französischen Label und IFS
  ein ODER für gedeckt/bereits gezickelt. Enge Zuordnungen bleiben daher
  prüfbedürftig. Die allgemeinere belegte Klasse plus Qualifikation ist möglich.
- Bei `A4210KA` übersetzt das amtliche deutsche Label *mated* irrtümlich mit
  *gezickelt*. Die lokale Anzeige lautet ausdrücklich gekennzeichnet
  „Erstmals gedeckte Ziegen“; alle amtlichen Originale bleiben erhalten.
- Die amtliche deutsche Kurzbezeichnung von `A2500`, „Lebendvieh“, ist breiter
  als die englische Erklärung `Bos taurus`. Eine gekennzeichnete lokale
  Präzisierung verhindert eine Gleichsetzung mit sämtlichen Nutztieren.
- Kaninchen stehen im alten Bild unter Nagetieren. Dies ist als statistische
  Mitgliedschaft, nicht als zoologische Unterklasse gespeichert.
- Raccoon dogs, Minks und Chinchillas belegen allein keinen Pelzproduktionszweck.
  Ihre Verbindung mit Pelztieren ist eine Überschneidung, keine allgemeine
  Unterklassenbeziehung. Gleichnamige Straußenklassen bleiben getrennt.
- Bei Unterklassen müssen Alter, Gewicht, Geschlecht, Reproduktionsstatus und
  Produktionszweck gemeinsam belegt sein. Eine Heumilch-/Milcherzeugernennung
  allein nennt keine Tierart. Lämmer werden nicht pauschal als Nichtzuchttiere
  eingeordnet.

## Original, lokale Anzeige, Suchalias, Zuordnungsregel

Die kanonischen Quellen bleiben unverändert. `original_labels` und
`original_explanations` bewahren die amtlichen Inhalte. `labels` sind die
Anzeigewerte; `label_origins` markiert jede lokale Änderung je Sprache.
`search_aliases` ist eine geprüfte Suchhilfe mit `kind=search_only`.
`mapping_rule`, `required_evidence` und der gemeinsame `mapping_policy`-
Abschnitt beschreiben fachliche Grenzen und bleiben hiervon getrennt.

Die lokale Datei `editorial.json` enthält nur Ergänzungen und Korrekturen,
keine zweite vollständige Kopie der amtlichen Codeliste. Sie wird von
`tools/taxonomy_sources/eurostat_animals_data.py` mit den offiziellen Quellen
zusammengeführt. Laufzeitdaten in `data/taxonomies.json` und
`data/vocabularies.json` werden durch `python tools/build_taxonomies.py`
reproduzierbar erzeugt. Der normale Aufbau benötigt kein Netzwerk und prüft
vorher alle Quell-Prüfsummen sowie XML-/TSV-Konsistenz. Ein Quellenwechsel
erfordert eine bewusste Versions- und Bedeutungsprüfung.

## Quelldateien und Rechte

Alle folgenden Dateien liegen unter
`tools/taxonomy_sources/eurostat_animals/`. Das zentrale
`download-metadata.json` enthält vollständige Herkunfts-URLs, UTC-Abrufzeiten,
Bytegrößen und SHA-256-Werte. HTTP-Sitzungsdaten werden nicht mitgeführt.

| Datei | SHA-256 |
|---|---|
| `animals.sdmx.xml` | `8963c2cc31a6910ab97a2b1abe1a8fd10ecc3e9ce32e83c810f289184694db75` |
| `animals.en.tsv` | `b4a941cd17f0556e5700e62261ae771596c805456bad5e0379e3588440419ff9` |
| `animals.de.tsv` | `b29cb0403baaf1e884dc8d5595f673a7715f433d2baaa6bb05025e29b683f9f0` |
| `eionet.csv` | `1c08b914ac33674a9af35db16a11143985c231c6e9f8f7281895c54f8554956c` |
| `ifs-2020.pdf` | `c9dad7982160db40fa586176b66d7198bdab455cf403c74f86d45d5c38cebedc` |
| `grazing-glossary.html` | `db0e7c5b54e00904b79a01bcbbe8042fd9dcdd920e878f80fb41a0b243b0fde6` |
| `copyright.html` | `335fce8ae30c0ece85c063c9dd9455c11f3a87bb73d65d76c33eee7c2d2009cd` |
| `eionet-view.html` | `d33a507ff9b384cb935f9bf56c1e62c6569482c02e7dda4f5fd31832960b232d` |
| `cattle-glossary.html` | `19d6b3a154e5e6720efec1882cf7b0b9f732e97d52a6f8ce94af9269c62fc926` |
| `equidae-glossary.html` | `076dcd3f6abbfcae58343bc1eb4e94eee56da6d5f09a55e1bd8fefc019fd2dc1` |

Quelle: Eurostat, *Live animals (ANIMALS)*, Version 7.0, Zugriff 19.10.2026.
© Europäische Union. Eurostat erlaubt die Weiterverwendung von Daten,
Metadaten und Publikationen mit Quellenangabe nach seiner
[Wiederverwendungsregelung](https://ec.europa.eu/eurostat/help/copyright-notice)
und dem Beschluss 2011/833/EU. Redaktionelle EU-Inhalte stehen dort unter
CC BY 4.0; die IFS-Publikation enthält ihren eigenen Rechtehinweis. Die
Publikation wird unverändert mitgeführt. Grafiken werden nicht als eigenständige
Marken-/Logoassets verwendet.

Lokale deutsche Übersetzungen und Präzisierungen: Déjà METT, 2026,
assistentengestützt erstellt. Für Übersetzungen, ergänzte Beziehungen und
Maßnahmenzuordnungen ist Eurostat nicht verantwortlich. Bei Abweichungen von
einer lokalen Übersetzung ist die amtliche Originalquelle maßgeblich; bekannte
Widersprüche zwischen amtlichen Quellen sind ausdrücklich gekennzeichnet.

## Tatsächlich durchgeführte Prüfung

`python -m unittest tests.test_eurostat_animals` prüft den vollständigen Bestand,
Sprach-/Namespaceerhalt, versionierte Herkunft, gerichtete belegte Graphpfade
und die davon getrennte Erweiterung einer Suche ausschließlich über Unterklassen,
Alters-/Produktionsgrenzen, Bienen versus Bienenstöcke, getrennte gleichnamige
Straußenklassen, offene Wildtier-/Fischabdeckung und Graphzyklen. Ein zusätzlich
ausgeführter Katalogquellenaufbau verglich die bisherigen drei Taxonomien und
deren Vokabulare vor/nach der Integration als JSON-Werte: **identisch**.
Assistentengestützte Prüfung ist keine menschliche fachliche Freigabe.
