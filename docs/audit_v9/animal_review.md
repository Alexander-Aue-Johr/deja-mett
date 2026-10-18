# Prüfung der Tierfilter und Tierkategorien (V8 → V9)

## Ergebnis und Lesart

Die Ergebnislisten wurden mit der echten Filterengine des Projekts berechnet. Die maßgeblichen Belege wurden zusätzlich aus den Original-PDFs gelesen. Dieses Protokoll dokumentiert die ursprünglichen Abweichungen und die daraus abgeleiteten, inzwischen integrierten Korrekturen. Der abschließende Gesamtbericht enthält die vollständigen Nachher-Listen.

**Endgültiger Gesamtstand V9:** 138 dokumentierte Entscheidungen und 14 gezielt korrigierte Auflagensätze. Diese Gesamtzahlen umfassen die Tier- und Flächenprüfung. Der vorliegende Tierprüfbericht enthält 26 Korrekturgruppen. Die folgenden Vorherzahlen bleiben als historische V8-Ausgangslage erhalten; die letzten Ergänzungen für R05 und H45 verändern die Maßnahmenlisten nicht, sondern präzisieren die Suche nach Tierart und Bedeutung innerhalb desselben Fakts.

Der Tierfilter findet jede belegte Nennung – auch ein Verbot. Eine Tierkategorie setzt einen positiven Anwendungsbereich voraus. Deshalb ist vollständige Gleichheit nur dort fachlich zu erwarten, wo beide Filter dieselbe Frage stellen.

| Vergleich | Tierfilter vorher | Klassencode vorher | Nur Tierfilter | Nur Klasse |
|---|---:|---:|---:|---:|
| jrc_csp SHGT | 18 | 13 | 6 | 1 |
| capri SHEP | 11 | 6 | 6 | 1 |
| capri GOAT | 9 | 9 | 1 | 1 |
| capri CATT | 14 | 13 | 5 | 4 |
| capri EUQI | 5 | 5 | 1 | 1 |
| capri BUFF | 4 | 2 | 2 | 0 |
| capri ANIT | 36 | 2 | 36 | 2 |
| jrc_csp DCOW | 0 | 0 | 0 | 0 |
| jrc_csp OCAT | 4 | 2 | 2 | 0 |
| jrc_csp OANI | 17 | 20 | 8 | 11 |
| jrc_csp PIGS | 0 | 0 | 0 | 0 |
| jrc_csp HENS | 0 | 0 | 0 | 0 |
| jrc_csp OPOU | 0 | 0 | 0 | 0 |

## Konkrete Korrekturen

### animal-class-by-2007-a24-2012

**Maßnahmen:** by-2007-a24-2012

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

**Belege:** BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

- capri: ergänzen capri:regio_row:SHEP
- jrc_csp: ergänzen jrc-csp:SHGT

### animal-class-by-2007-a32-2012

**Maßnahmen:** by-2007-a32-2012

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

**Belege:** BY_07_14v2.pdf · PDF-Seite 8 · a-4406768c45f9acc6

- capri: ergänzen capri:regio_row:SHEP
- jrc_csp: ergänzen jrc-csp:SHGT

### animal-class-by-2014-b30-2015

**Maßnahmen:** by-2014-b30-2015

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

- capri: ergänzen capri:regio_row:SHEP
- jrc_csp: ergänzen jrc-csp:SHGT

### animal-class-by-2023-k18

**Maßnahmen:** by-2023-k18

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

**Belege:** BY23_27.pdf · PDF-Seite 65 · a-d6780947743d64c6

- capri: ergänzen capri:regio_row:SHEP
- jrc_csp: ergänzen jrc-csp:SHGT

### animal-class-by-2023-k10

**Maßnahmen:** by-2023-k10

Die Quelle nennt förderfähige Sommerweiden für Wanderschafe ausdrücklich als zulässige Flächenvariante. Die Zuordnung bezeichnet den belegten Anwendungsbereich; sie behauptet keinen verpflichtenden Schafbestand.

**Belege:** BY23_27.pdf · PDF-Seite 64 · a-559a53d678dc6248

- capri: ergänzen capri:regio_row:SHEP
- jrc_csp: ergänzen jrc-csp:SHGT

### animal-class-by-2007-g31-2012-2016

**Maßnahmen:** by-2007-g31-2012-2016

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

**Belege:** BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

- capri: ergänzen capri:landuse_aggregate:GRAS, capri:regio_row:SHEP, capri:regio_row:GOAT, capri:regio_row:CATT, capri:regio_row:EUQI
- jrc_csp: ergänzen jrc-csp:GRAS, jrc-csp:SHGT, jrc-csp:OANI

### animal-class-by-2007-g32-2012-2016

**Maßnahmen:** by-2007-g32-2012-2016

Die eigene Übersicht belegt Rinderbeweidung auf Almen/Alpen. CATT und GRAS fehlen. Rinder allgemein lassen sich aus dieser Quelle nicht sicher in DCOW oder OCAT aufteilen.

**Belege:** BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-7fab82500ea893aa

- capri: ergänzen capri:landuse_aggregate:GRAS, capri:regio_row:CATT
- jrc_csp: ergänzen jrc-csp:GRAS

### animal-search-by-2007-g31-2012

**Maßnahmen:** by-2007-g31-2012

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

**Belege:** BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

- data/measures/by-2007-g31-2012.json /animal_types: null → ["sheep", "goat", "cattle", "horse"]
- data/measures/by-2007-g31-2012.json /animal_source_refs: {} → {"sheep": ["a-4a7cf63f31e95cd3"], "goat": ["a-4a7cf63f31e95cd3"], "cattle": ["a-4a7cf63f31e95cd3"], "horse": ["a-4a7cf63f31e95cd3"]}

### animal-search-by-2007-g32-2012

**Maßnahmen:** by-2007-g32-2012

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

**Belege:** BY_07_14v2.pdf · PDF-Seite 13 · a-31ac401330b87ff8

- data/measures/by-2007-g32-2012.json /animal_types: null → ["cattle"]
- data/measures/by-2007-g32-2012.json /animal_source_refs: {} → {"cattle": ["a-31ac401330b87ff8"]}

### animal-search-by-2014-f32-2015

**Maßnahmen:** by-2014-f32-2015

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 39 · a-391c8a8e1581bb6a

- data/measures/by-2014-f32-2015.json /animal_types: null → ["cattle"]
- data/measures/by-2014-f32-2015.json /animal_source_refs: {} → {"cattle": ["a-391c8a8e1581bb6a"]}

### animal-search-by-2014-h32-2015

**Maßnahmen:** by-2014-h32-2015

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 39 · a-391c8a8e1581bb6a

- data/measures/by-2014-h32-2015.json /animal_types: null → ["cattle"]
- data/measures/by-2014-h32-2015.json /animal_source_refs: {} → {"cattle": ["a-391c8a8e1581bb6a"]}

### animal-buffalo-by-2014-h31-2015

**Maßnahmen:** by-2014-h31-2015

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

- capri: ergänzen capri:regio_row:BUFF
- jrc_csp: ergänzen jrc-csp:OCAT
- data/measures/by-2014-h31-2015.json /animal_source_refs: {"sheep": ["a-e9aa59f145e813fc"], "cattle": ["a-e9aa59f145e813fc"], "horse": ["a-e9aa59f145e813fc"]} → {"sheep": ["a-e9aa59f145e813fc"], "cattle": ["a-e9aa59f145e813fc"], "horse": ["a-e9aa59f145e813fc"], "water_buffalo": ["a-e9aa59f145e813fc"], "donkey": ["a-e9aa59f145e813fc"]}

### animal-buffalo-by-2014-f31-2015

**Maßnahmen:** by-2014-f31-2015

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

- capri: ergänzen capri:regio_row:BUFF
- jrc_csp: ergänzen jrc-csp:OCAT
- data/measures/by-2014-f31-2015.json /animal_source_refs: {"sheep": ["a-e9aa59f145e813fc"], "cattle": ["a-e9aa59f145e813fc"], "horse": ["a-e9aa59f145e813fc"]} → {"sheep": ["a-e9aa59f145e813fc"], "cattle": ["a-e9aa59f145e813fc"], "horse": ["a-e9aa59f145e813fc"], "water_buffalo": ["a-e9aa59f145e813fc"], "donkey": ["a-e9aa59f145e813fc"]}

### animal-k10-source

**Maßnahmen:** by-2023-k10

Das alte Schaf-Suchattribut zeigt auf den Absatz zur gesamten Dauergrünlandfläche, in dem keine Schafe vorkommen. Der passende Beleg ist die eigene Auflage mit förderfähigen Sommerweiden für Wanderschafe. Nur den Quellenverweis berichtigen und die Tierart am vorhandenen kategorialen Fakt ergänzen; dessen Voraussetzung bleibt erhalten.

**Belege:** BY23_27.pdf · PDF-Seite 64 · a-559a53d678dc6248

- data/measures/by-2023-k10.json /animal_source_refs/sheep: ["a-359a1bc5576ffc0b"] → ["a-559a53d678dc6248"]
- data/requirements.json /31/structured/facts/0/animal_types: null → ["sheep"]

### animal-or-req-1db006e0bc072b43

**Maßnahmen:** by-2007-a24-2012

„Zu mähen oder durch Hüteschafhaltung zu beweiden“ ist eine ODER-Pflicht. Bisher wurden zwei unbedingte Tätigkeits-Pflichten gespeichert, ohne ODER-Regel. Vorbild ist die bereits korrekt modellierte K18-Auflage. Ein jährlicher Hauptnutzungstermin gilt für beide Alternativen. Rinder- und Mulchverbote bleiben unverändert.

**Belege:** BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

- data/requirements.json /760/structured/facts/0/modality: "obligation" → "condition"
- data/requirements.json /760/structured/facts/1/modality: "obligation" → "condition"
- data/requirements.json /760/structured/facts/2/subject/label: "Mähen: Häufigkeit" → "Mahd oder Hüteschafhaltung je Jahr"
- data/requirements.json /760/structured/facts/2/context: "Mähen: Häufigkeit" → "Jährliche Hauptnutzung durch Mahd oder Hüteschafhaltung"
- data/requirements.json /760/structured/facts/3/subject/label: "Schnittzeitpunkt" → "Hauptnutzung bis spätestens 15.11."
- data/requirements.json /760/structured/facts/3/context: "Schnittzeitpunkt" → "Hauptnutzung durch Mahd oder Hüteschafhaltung"
- data/requirements.json /760/structured/rules: [] → [{"id": "rule-v9-animal-alternative-1db006e0bc072b43", "kind": "require", "status": "curated", "body": {"op": "all", "args": [{"op": "any", "args": [{"op": "fact", "fact_id": "fact-3fa1d9e8f401e698"}, {"op": "fact", "fact_id": "fact-e75a6bd25e0a6b93"}]}, {"op": "fact", "fact_id": "fact-3ec6ae59a3632691"}, {"op": "fact", "fact_id": "fact-23e028f51d45af3a"}]}, "evidence": {"source_refs": ["fact-a-54346841bafbbb74", "fact-a-0c4df29a4cc099bd"], "quote": "Die Grünlandflächen sind jährlich mindestens einmal während der Vegetationsperiode (Hauptnutzung bis spätestens 15.11.) zu mähen oder durch Hüteschafhaltung zu beweiden."}}]

### animal-or-req-096719a670b79a0b

**Maßnahmen:** by-2014-b30-2015

„Zu mähen oder durch Hüteschafhaltung zu beweiden“ ist eine ODER-Pflicht. Bisher wurden zwei unbedingte Tätigkeits-Pflichten gespeichert, ohne ODER-Regel. Vorbild ist die bereits korrekt modellierte K18-Auflage. Ein jährlicher Hauptnutzungstermin gilt für beide Alternativen. Rinder- und Mulchverbote bleiben unverändert.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

- data/requirements.json /1113/structured/facts/0/modality: "obligation" → "condition"
- data/requirements.json /1113/structured/facts/1/modality: "obligation" → "condition"
- data/requirements.json /1113/structured/facts/2/subject/label: "Mähen: Häufigkeit" → "Mahd oder Hüteschafhaltung je Jahr"
- data/requirements.json /1113/structured/facts/2/context: "Mähen: Häufigkeit" → "Jährliche Hauptnutzung durch Mahd oder Hüteschafhaltung"
- data/requirements.json /1113/structured/facts/3/subject/label: "Schnittzeitpunkt" → "Hauptnutzung bis spätestens 15.11."
- data/requirements.json /1113/structured/facts/3/context: "Schnittzeitpunkt" → "Hauptnutzung durch Mahd oder Hüteschafhaltung"
- data/requirements.json /1113/structured/rules: [] → [{"id": "rule-v9-animal-alternative-096719a670b79a0b", "kind": "require", "status": "curated", "body": {"op": "all", "args": [{"op": "any", "args": [{"op": "fact", "fact_id": "fact-bdc0497bff25a8d6"}, {"op": "fact", "fact_id": "fact-f03141af117d9513"}]}, {"op": "fact", "fact_id": "fact-00a488478fa7e380"}, {"op": "fact", "fact_id": "fact-9621fceef2028b7b"}]}, "evidence": {"source_refs": ["fact-a-cdceb4c0af23d09c", "fact-a-6d5e59d5b438ee89"], "quote": "Die Grünlandflächen sind jährlich mind. einmal während der Vegetationsperiode (Hauptnutzung bis spätestens 15.11.) zu mähen oder durch Hüteschafhaltung zu beweiden."}}]

### animal-fish-req-ee9ebd1a477851d8

**Maßnahmen:** by-2007-g41-2012, by-2007-g42-2012, by-2007-g43-2012

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

**Belege:** BY_07_14v2.pdf · PDF-Seite 13 · a-ed13610bf0cd7977

- data/requirements.json /998/structured/facts/0/animal_types: null → ["fish"]

### animal-fish-req-v5-byh-overview-43-g41

**Maßnahmen:** by-2007-g41-2012-2016

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

**Belege:** BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-e0541f8a63071b68

- data/requirements.json /2270/structured/facts/1/animal_types: null → ["fish"]

### animal-fish-req-v5-byh-overview-43-g42

**Maßnahmen:** by-2007-g42-2012-2016

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

**Belege:** BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-60724b9f6a87f9cf

- data/requirements.json /2271/structured/facts/1/animal_types: null → ["fish"]

### animal-fish-req-v5-byh-overview-43-g43

**Maßnahmen:** by-2007-g43-2012-2016

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

**Belege:** BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-d4c41450ede6260f

- data/requirements.json /2272/structured/facts/1/animal_types: null → ["fish"]

### animal-fish-req-dfa8fdb2b20254dd

**Maßnahmen:** by-2014-h41-2015, by-2014-h42-2015, by-2014-h43-2015, by-2014-h44-2015

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 40 · a-51916a4c5512a68f

- data/requirements.json /1509/structured/facts/0/animal_types: null → ["fish"]
- data/requirements.json /1509/structured/facts/1/animal_types: null → ["fish"]

### animal-fish-class-by-2023-r04

**Maßnahmen:** by-2023-r04

Die Nebenbestimmung betrifft das Abfischen des bewirtschafteten Bestands und ist in derselben Ausgabe ausdrücklich nur mit G41/G43 kombinierbar. OANI/Fisch ist damit ein konkreter Bewirtschaftungsbezug. Datum bzw. Aussetzfrequenz bewahren; keine Übernahme beliebiger Auflagen der kombinierbaren Maßnahmen.

**Belege:** BY23_27.pdf · PDF-Seite 84 · a-a2b011a5ac86b8ad; BY23_27.pdf · PDF-Seite 84 · a-94029a56150b5bbc

- jrc_csp: ergänzen jrc-csp:OANI
- data/requirements.json /540/structured/facts/0/animal_types: null → ["fish"]

### animal-fish-class-by-2023-r06

**Maßnahmen:** by-2023-r06

Die Nebenbestimmung betrifft das Abfischen des bewirtschafteten Bestands und ist in derselben Ausgabe ausdrücklich nur mit G41/G43 kombinierbar. OANI/Fisch ist damit ein konkreter Bewirtschaftungsbezug. Datum bzw. Aussetzfrequenz bewahren; keine Übernahme beliebiger Auflagen der kombinierbaren Maßnahmen.

**Belege:** BY23_27.pdf · PDF-Seite 84 · a-f1f61f2474fe7a94; BY23_27.pdf · PDF-Seite 84 · a-afb10a8e10c43bf8

- jrc_csp: ergänzen jrc-csp:OANI
- data/requirements.json /543/structured/facts/0/animal_types: null → ["fish"]

### animal-camel-facets

**Maßnahmen:** by-2023-g31, by-2023-d31

Beide Ergebnislisten stimmen für Pferde/Wasserbüffel bereits überein. Die geprüfte Tierartenliste enthält zusätzlich Esel und Kamelartige, doch die V8-Klassifikationsfacetten übernahmen aus EUQI nur Pferde. Dieselben zulässigen Tiergruppen am bestehenden Faktenpaar strukturieren, camel im Suchvokabular zu camelid im Klassifikationsvokabular normalisieren. OANI bleibt bestehen; keine erfundene CAPRI-Kamelklasse.

**Belege:** BY23_27.pdf · PDF-Seite 82 · a-b3471690db511f6f

- data/requirements.json /478/structured/facts/0/animal_types: null → ["sheep", "cattle", "water_buffalo", "horse", "donkey", "camel"]
- data/requirements.json /478/structured/facts/1/animal_types: null → ["sheep", "cattle", "water_buffalo", "horse", "donkey", "camel"]

### animal-fish-prohibition-r05

**Maßnahmen:** by-2023-r05

**Entscheidung:** change_fact

Der vorhandene geprüfte Fakt verbietet Angelfischerei ausdrücklich. Die Maßnahme war über das allgemeine Fisch-Suchattribut auffindbar, der gleiche Bezug fehlte aber am Verbotsfakt. animal_types am identischen Fakt ergänzen, damit Tierart Fisch UND Bedeutung Verbot zutrifft. Das Verbot begründet weiterhin keine positive OANI-Haltungszuordnung.

**Quellenwortlaut:** „Angelfischerei ist nicht zulässig.“

**Belege:** BY23_27.pdf · PDF-Seite 84 · a-31b2af08d95eeecd

**Auflage / Fakt:** `req-6378859adbf4bb80` / `fact-9a7e68d2f6a73df8`

- data/requirements.json /542/structured/facts/0/animal_types: null → ["fish"]

### animal-fish-feeding-prohibition-h45

**Maßnahmen:** by-2014-h45-2015

**Entscheidung:** change_fact

Das Fütterungsverbot steht im unmittelbaren, ausschließlich H45 zugeordneten Abschnitt zum vollständigen Nutzungsverzicht in Teichen. Der vorhandene geprüfte Fakt bezeichnet bereits „Fische füttern“, hatte aber kein strukturiertes Tierattribut. fish und der konkrete Abschnittsbeleg werden ergänzt, damit Tierart Fisch UND Verbot UND Bezug Fische füttern genau diesen Fakt findet. Das einzelne Verbotszitat wiederholt die Tierart nicht; die Zuordnung beruht ausdrücklich auf diesem unmittelbaren Teichkontext. Die bestehende Nichtzuordnung zu positivem OANI bleibt erhalten.

**Kennzeichnung der Schlussfolgerung:** Der Fischbezug ist aus der eigenen Abschnittsüberschrift „Vollständiger Nutzungsverzicht in Teichen – H45“ und dem unmittelbar zugehörigen Fütterungsverbot abgeleitet. Das einzelne Verbotszitat „Düngung, Einbringung von Stroh oder Heu und Fütterung ist nicht erlaubt“ nennt keine Tierart. Der eigene Teichkontext ist deshalb zusätzlich in `evidence.context_source_refs` festgehalten.

**Belege:** BY_14_20_v3.pdf · PDF-Seite 40 · a-0647139cfa0f1af4; BY_14_20_v3.pdf · PDF-Seite 40 · a-0720255c983fb14b

**Auflage / Fakt:** `req-f83b951b081c079f` / `fact-40cdb0d3e82625f5`

- data/requirements.json /1532/structured/facts/2/animal_types: null → ["fish"]
- data/requirements.json /1532/structured/facts/2/evidence/context_source_refs: null → ["a-0720255c983fb14b"]

## Jede ursprüngliche Abweichung mit Einzelentscheidung

### jrc_csp SHGT

**by-2007-a24-2012 · Extensive Grünlandnutzung entlang von Gewässern und sonstigen sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

**by-2007-a32-2012 · Winterbegrünung** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_07_14v2.pdf · PDF-Seite 8 · a-4406768c45f9acc6

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2014-b30-2015 · Extensive Grünlandnutzung entlang von Gewässern und in sonstigen sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

**by-2023-k10 · Extensive Grünlandnutzung (max. 1,00 GV/ha HFF)** — change_classification

Die Quelle nennt förderfähige Sommerweiden für Wanderschafe ausdrücklich als zulässige Flächenvariante. Die Zuordnung bezeichnet den belegten Anwendungsbereich; sie behauptet keinen verpflichtenden Schafbestand.

Beleg: BY23_27.pdf · PDF-Seite 64 · a-559a53d678dc6248

**by-2023-k18 · Extensive Grünlandnutzung in sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY23_27.pdf · PDF-Seite 65 · a-d6780947743d64c6; BY23_27.pdf · PDF-Seite 65 · a-eeff3b19c37f83bc

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

### capri SHEP

**by-2007-a24-2012 · Extensive Grünlandnutzung entlang von Gewässern und sonstigen sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

**by-2007-a32-2012 · Winterbegrünung** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_07_14v2.pdf · PDF-Seite 8 · a-4406768c45f9acc6

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2014-b30-2015 · Extensive Grünlandnutzung entlang von Gewässern und in sonstigen sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

**by-2023-k10 · Extensive Grünlandnutzung (max. 1,00 GV/ha HFF)** — change_classification

Die Quelle nennt förderfähige Sommerweiden für Wanderschafe ausdrücklich als zulässige Flächenvariante. Die Zuordnung bezeichnet den belegten Anwendungsbereich; sie behauptet keinen verpflichtenden Schafbestand.

Beleg: BY23_27.pdf · PDF-Seite 64 · a-559a53d678dc6248

**by-2023-k18 · Extensive Grünlandnutzung in sensiblen Gebieten** — change_classification

Die Quelle erlaubt Hüteschafhaltung ausdrücklich, bei A24/B30/K18 als Alternative zur Mahd. SHEP/SHGT fehlen, obwohl der entsprechende Schafbezug zutreffend durch den Tierfilter gefunden wird. Modalität Erlaubnis bzw. alternative Erfüllung bewahren.

Beleg: BY23_27.pdf · PDF-Seite 65 · a-d6780947743d64c6; BY23_27.pdf · PDF-Seite 65 · a-eeff3b19c37f83bc

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

### capri GOAT

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

### capri CATT

**by-2007-a24-2012 · Extensive Grünlandnutzung entlang von Gewässern und sonstigen sensiblen Gebieten** — keep

Die betreffende Auflage verbietet sonstige Beweidung, ausdrücklich etwa mit Rindern. Der Tierfilter sucht die erwähnte Tierart unabhängig von der Modalität und findet den Beleg korrekt. Eine positive Rinder-Kategorie CATT würde die verbotene Nutzung als Anwendungsbereich ausgeben. Das Verbot bleibt auffindbar; CATT wird nicht ergänzt. Bei K18 genannte behördliche Einzelfallausnahmen sind keine pauschale Rinderzulassung.

Beleg: BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2007-g32-2012-2016 · Extensive Weidenutzung durch Rinder im alpinen Bereich** — change_classification

Die eigene Übersicht belegt Rinderbeweidung auf Almen/Alpen. CATT und GRAS fehlen. Rinder allgemein lassen sich aus dieser Quelle nicht sicher in DCOW oder OCAT aufteilen.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-7fab82500ea893aa

**by-2014-b30-2015 · Extensive Grünlandnutzung entlang von Gewässern und in sonstigen sensiblen Gebieten** — keep

Die betreffende Auflage verbietet sonstige Beweidung, ausdrücklich etwa mit Rindern. Der Tierfilter sucht die erwähnte Tierart unabhängig von der Modalität und findet den Beleg korrekt. Eine positive Rinder-Kategorie CATT würde die verbotene Nutzung als Anwendungsbereich ausgeben. Das Verbot bleibt auffindbar; CATT wird nicht ergänzt. Bei K18 genannte behördliche Einzelfallausnahmen sind keine pauschale Rinderzulassung.

Beleg: BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

**by-2023-k18 · Extensive Grünlandnutzung in sensiblen Gebieten** — keep

Die betreffende Auflage verbietet sonstige Beweidung, ausdrücklich etwa mit Rindern. Der Tierfilter sucht die erwähnte Tierart unabhängig von der Modalität und findet den Beleg korrekt. Eine positive Rinder-Kategorie CATT würde die verbotene Nutzung als Anwendungsbereich ausgeben. Das Verbot bleibt auffindbar; CATT wird nicht ergänzt. Bei K18 genannte behördliche Einzelfallausnahmen sind keine pauschale Rinderzulassung.

Beleg: BY23_27.pdf · PDF-Seite 65 · a-762a94584c387b55

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

**by-2007-g32-2012 · Extensive Weidenutzung durch Rinder im alpinen Bereich** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-31ac401330b87ff8

**by-2014-f32-2015 · Beweidung durch Rinder auf Almen/Alpen (Erschwernisausgleich)** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-391c8a8e1581bb6a

**by-2014-h32-2015 · Beweidung durch Rinder auf Almen/Alpen** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-391c8a8e1581bb6a

### capri EUQI

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

### capri BUFF

**by-2014-f31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde (Erschwernisausgleich)** — change_classification

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4; BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

**by-2014-h31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde** — change_classification

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4; BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

### capri ANIT

**by-2007-a24-2012 · Extensive Grünlandnutzung entlang von Gewässern und sonstigen sensiblen Gebieten** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY_07_14v2.pdf · PDF-Seite 6 · a-8143b808ef048e0d; BY_07_14v2.pdf · PDF-Seite 6 · a-cf19ae098db0dcf3

**by-2007-a27-2012 · Extensive Weidenutzung durch Schafe und Ziegen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes SHEP, GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_07_14v2.pdf · PDF-Seite 6 · a-840058164e469d42

**by-2007-a32-2012 · Winterbegrünung** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY_07_14v2.pdf · PDF-Seite 8 · a-4406768c45f9acc6

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2007-g32-2012-2016 · Extensive Weidenutzung durch Rinder im alpinen Bereich** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-7fab82500ea893aa

**by-2007-g44-2012 · Vollständiger Nutzungsverzicht in Teichen** — keep

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche.

Beleg: BY_07_14v2.pdf · PDF-Seite 14 · a-da0df5fde8e718a0

**by-2014-b30-2015 · Extensive Grünlandnutzung entlang von Gewässern und in sonstigen sensiblen Gebieten** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY_14_20_v3.pdf · PDF-Seite 30 · a-2756655193389913

**by-2014-b58-2015 · Extensive Teichwirtschaft** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY_14_20_v3.pdf · PDF-Seite 47 · audit-v4-byh-a-0f9ccbf0bd8762e1; BY_14_20_v3.pdf · PDF-Seite 47 · audit-v4-byh-a-4375b3a50fdf16b5; BY_14_20_v3.pdf · PDF-Seite 47 · audit-v4-byh-a-2342156ce99258d0

**by-2014-b60-2015 · Sommerweidehaltung (Weideprämie)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes CATT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 44 · a-6ce68b22c84a0dcd; BY_14_20_v3.pdf · PDF-Seite 44 · a-cedb8250b0feb9b2

**by-2014-b60-2022 · Sommerweidehaltung (Weideprämie)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes CATT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20.pdf · PDF-Seite 28 · audit-v4-byh-a-eabbb8598fee39a5

**by-2014-f31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde (Erschwernisausgleich)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes SHEP, CATT, EUQI gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc; BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4

**by-2014-f33-2015 · Beweidung durch Ziegen (Erschwernisausgleich)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-00ef16b963c64d46

**by-2014-h31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes SHEP, CATT, EUQI gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc; BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4

**by-2014-h33-2015 · Beweidung durch Ziegen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-00ef16b963c64d46

**by-2014-h45-2015 · Vollständiger Nutzungsverzicht in Teichen** — change_fact

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche. Zusätzlich ist der bereits modellierte Fütterungsverbotsfakt anhand seines unmittelbaren Teichkontexts als Fischbezug suchbar gemacht; die Maßnahmenlisten und ihre fachliche Klassifikationsabweichung ändern sich dadurch nicht.

Der Fischbezug des Fütterungsverbots ist eine Schlussfolgerung aus der eigenen H45-Teichüberschrift; das Einzelzitat nennt die Tierart nicht. Die getrennten Belege und die genaue Faktenänderung stehen unter `animal-fish-feeding-prohibition-h45`.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-d58d9fadbf8d8af2

**by-2014-w18-2015 · Mitführen von Ziegen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-195fe7a2829de7d7

**by-2023-d31 · Beweidung durch Schafe, Rinder einschl. Wasserbüffel, Pferde einschl. Esel oder Kamelartige (Erschwernisausgleich D)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes SHEP, CATT, BUFF, EUQI gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-b3471690db511f6f; BY23_27.pdf · PDF-Seite 82 · a-4e3ef5128c927e8b

**by-2023-d32 · Beweidung durch Rinder auf Almen/Alpen (Erschwernisausgleich D)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes CATT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-dd62b78f28ab2513

**by-2023-d33 · Beweidung durch Ziegen (Erschwernisausgleich D)** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-30135fb55ea65b25

**by-2023-g31 · Beweidung durch Schafe, Rinder einschl. Wasserbüffel, Pferde einschl. Esel oder Kamelartige** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes SHEP, CATT, BUFF, EUQI gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-b3471690db511f6f; BY23_27.pdf · PDF-Seite 82 · a-4e3ef5128c927e8b

**by-2023-g32 · Beweidung durch Rinder auf Almen/Alpen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes CATT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-dd62b78f28ab2513

**by-2023-g33 · Beweidung durch Ziegen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 82 · a-30135fb55ea65b25

**by-2023-g41 · Ökologisch wertvolle Teiche – bis 25 % Verlandungszone, Variante 1 mit Besatzvorgaben und Zufütterung** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 83 · a-ab01f4c6b69a0121

**by-2023-g42 · Ökologisch wertvolle Teiche – bis 25 % Verlandungszone, Variante 2 ohne Zufütterung und Besatzvorgaben** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 83 · a-ab01f4c6b69a0121

**by-2023-g43 · Ökologisch wertvolle Teiche – über 25 % Verlandungszone, Variante 1 mit Besatzvorgaben und Zufütterung** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 83 · a-ab01f4c6b69a0121

**by-2023-g44 · Ökologisch wertvolle Teiche – über 25 % Verlandungszone, Variante 2 ohne Zufütterung und Besatzvorgaben** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 83 · a-ab01f4c6b69a0121

**by-2023-g45 · Vollständiger Nutzungsverzicht in Teichen** — keep

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-b8413109495d724e

**by-2023-k10 · Extensive Grünlandnutzung (max. 1,00 GV/ha HFF)** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY23_27.pdf · PDF-Seite 64 · a-559a53d678dc6248

**by-2023-k18 · Extensive Grünlandnutzung in sensiblen Gebieten** — keep

Der Tierbezug bezeichnet eine ausdrücklich zulässige Nutzungsvariante bzw. Pflegealternative innerhalb einer flächenbezogenen Maßnahme. Die konkrete Tierkategorie wird soweit belegt ergänzt; daraus wird nicht pauschal ein allgemeiner tierischer Produktionsschwerpunkt ANIT. ANIT ist in der bestehenden Suche ein expliziter Code und keine automatische ODER-Erweiterung über alle Tierarten.

Beleg: BY23_27.pdf · PDF-Seite 65 · a-d6780947743d64c6; BY23_27.pdf · PDF-Seite 65 · a-eeff3b19c37f83bc; BY23_27.pdf · PDF-Seite 65 · a-762a94584c387b55

**by-2023-k56 · Mehrjährige Blühflächen** — keep

Die Bienen sind Begünstigte von Wirts-, Nahrungs- oder Schutzpflanzen auf einer Blühfläche. Die Quelle nennt keine Bienenhaltung oder tierische Produktion. Der Tierfilter findet den ökologischen Bezug, während ARAB/L211 den geförderten Flächen- und Praxisbezug beschreiben; weder OANI noch ANIT ergänzen.

Beleg: BY23_27.pdf · PDF-Seite 71 · a-4de1c5e3fc5a4f34

**by-2023-q18 · Mitführen von Ziegen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 83 · a-a9f11389b3ffa9b2

**by-2023-r04 · Aussetzen des Abfischens in 2 von 5 Jahren** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-a2b011a5ac86b8ad

**by-2023-r05 · Angelfischerei ist nicht zulässig** — change_fact

Angelfischerei ist ausdrücklich verboten. Die Nennung erlaubt keine positive Tierhaltungskategorie und begründet keine tierische Erzeugung. Der Tierfilter bleibt für dieses Verbot richtig; OANI/ANIT wird dafür nicht ergänzt. Zusätzlich ist der Fischbezug nun direkt am vorhandenen Angelfischerei-Verbotsfakt ergänzt; die fachlich begründete Klassifikationsabweichung bleibt bestehen.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-31b2af08d95eeecd

**by-2023-r06 · Abfischen bis 31.12.** — keep

Die Tiernennung betrifft Bewirtschaftung, Besatz oder Entnahme in einem Teich. CAPRI INLW beschreibt diesen Flächen-/Gewässerbezug; die in der beigefügten CSP-Liste mögliche OANI-Zuordnung ist ein anderes Klassifikationssystem. ANIT wird weder aus dem Wort Fisch noch durch einen ungesicherten Crosswalk ergänzt. Der exakte ANIT-Filter und die OR-Tierartensuche sind hierfür nicht gleichbedeutend.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-f1f61f2474fe7a94

**by-2023-t10 · Tierwohl-Sommerweidehaltung** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes CATT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: BY23_27.pdf · PDF-Seite 50 · a-1003f583729b666d

**nw-2023-vns-5500 · Einsatz von Ziegen aus naturschutzfachlichen Gründen** — keep

Die Quelle benennt konkrete Weide-/Haltungs-Tierarten; dafür sind die spezifischen CAPRI-Codes GOAT gespeichert. Die bestehende Codesuche sucht explizite Codes und erweitert ANIT nicht automatisch auf sämtliche Einzelkategorien. Der OR-Tierfilter ist außerdem modalitätsunabhängig. Diese unterschiedliche Abstraktion ist kein widersprüchlicher Quellenfakt; ohne Änderung der Taxonomiehierarchie bleibt der exakte ANIT-Vergleich verschieden.

Beleg: Anlage_1_Massnahmen.pdf · PDF-Seite 9 · a-63b9f6fe3fc75f26; NW_VNS_2023_2027_Stand_2022-12-12.pdf · PDF-Seite 21 · a-0b57a345c2a5f8ff

**by-2014-b50-2015 · Heumilch – Extensive Futtergewinnung** — keep

Die Quelle beschränkt die Förderung auf Milcherzeuger, benennt jedoch keine konkrete Tierart. ANIT bildet den tierischen Produktionszweig ab. Eine OR-Liste konkreter Tierarten deckt diesen unspezifizierten Sachverhalt nicht ab. Aus „Milch“ werden keine Milchkühe, Rinder, Schafe oder Ziegen erfunden; DCOW bleibt ohne belegte Zuordnung.

Beleg: BY_14_20_v3.pdf · PDF-Seite 34 · a-2dbc6197a381a694

**by-2023-k12 · Heumilch – Extensive Futtergewinnung** — keep

Die Quelle beschränkt die Förderung auf Milcherzeuger, benennt jedoch keine konkrete Tierart. ANIT bildet den tierischen Produktionszweig ab. Eine OR-Liste konkreter Tierarten deckt diesen unspezifizierten Sachverhalt nicht ab. Aus „Milch“ werden keine Milchkühe, Rinder, Schafe oder Ziegen erfunden; DCOW bleibt ohne belegte Zuordnung.

Beleg: BY23_27.pdf · PDF-Seite 64 · a-0f3341190b419d02

### jrc_csp OCAT

**by-2014-f31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde (Erschwernisausgleich)** — change_classification

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4; BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

**by-2014-h31-2015 · Extensive Weidenutzung durch Schafe, Rinder oder Pferde** — change_classification

Die Hauptleistung nennt Rinder einschließlich Wasserbüffel sowie Pferde einschließlich Esel. Die Tierart Wasserbüffel ist bereits suchbar; BUFF und OCAT fehlen. Quellenverweise für Wasserbüffel und Esel an der vollständigen Originalzeile ergänzen.

Beleg: BY_14_20_v3.pdf · PDF-Seite 39 · a-765f06a802b47db4; BY_14_20_v3.pdf · PDF-Seite 39 · a-e9aa59f145e813fc

### jrc_csp OANI

**by-2007-g31-2012-2016 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_classification

Die eigene Ausgabe benennt Schafe, Ziegen, Rinder oder Pferde ausdrücklich. Vorhandenes fact.animal_types wurde vom V8-Generator übergangen. Grünland und die konkret belegten Tiergruppen ergänzen; keine Vermischung mit der separaten Ausgabe 2012.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-bba64e7edd7c97ce

**by-2007-g44-2012 · Vollständiger Nutzungsverzicht in Teichen** — keep

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche.

Beleg: BY_07_14v2.pdf · PDF-Seite 14 · a-da0df5fde8e718a0

**by-2014-h45-2015 · Vollständiger Nutzungsverzicht in Teichen** — change_fact

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche. Zusätzlich ist der bereits modellierte Fütterungsverbotsfakt anhand seines unmittelbaren Teichkontexts als Fischbezug suchbar gemacht; die Maßnahmenlisten und ihre fachliche Klassifikationsabweichung ändern sich dadurch nicht.

Der Fischbezug des Fütterungsverbots ist eine Schlussfolgerung aus der eigenen H45-Teichüberschrift; das Einzelzitat nennt die Tierart nicht. Die getrennten Belege und die genaue Faktenänderung stehen unter `animal-fish-feeding-prohibition-h45`.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-d58d9fadbf8d8af2

**by-2023-g45 · Vollständiger Nutzungsverzicht in Teichen** — keep

Die Maßnahme verlangt vollständigen Nutzungsverzicht und verbietet ausdrücklich Fischbesatz. Der Tierfilter findet den Gegenstand dieses Verbots. Daraus folgt weder ein positiver Fischhaltungsbereich OANI noch eine geförderte tierische Erzeugung ANIT; INLW beschreibt die Teichfläche.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-b8413109495d724e

**by-2023-k56 · Mehrjährige Blühflächen** — keep

Die Bienen sind Begünstigte von Wirts-, Nahrungs- oder Schutzpflanzen auf einer Blühfläche. Die Quelle nennt keine Bienenhaltung oder tierische Produktion. Der Tierfilter findet den ökologischen Bezug, während ARAB/L211 den geförderten Flächen- und Praxisbezug beschreiben; weder OANI noch ANIT ergänzen.

Beleg: BY23_27.pdf · PDF-Seite 71 · a-4de1c5e3fc5a4f34

**by-2023-r04 · Aussetzen des Abfischens in 2 von 5 Jahren** — change_classification

Die Nebenbestimmung betrifft das Abfischen des bewirtschafteten Bestands und ist in derselben Ausgabe ausdrücklich nur mit G41/G43 kombinierbar. OANI/Fisch ist damit ein konkreter Bewirtschaftungsbezug. Datum bzw. Aussetzfrequenz bewahren; keine Übernahme beliebiger Auflagen der kombinierbaren Maßnahmen.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-a2b011a5ac86b8ad; BY23_27.pdf · PDF-Seite 84 · a-94029a56150b5bbc

**by-2023-r05 · Angelfischerei ist nicht zulässig** — change_fact

Angelfischerei ist ausdrücklich verboten. Die Nennung erlaubt keine positive Tierhaltungskategorie und begründet keine tierische Erzeugung. Der Tierfilter bleibt für dieses Verbot richtig; OANI/ANIT wird dafür nicht ergänzt. Zusätzlich ist der Fischbezug nun direkt am vorhandenen Angelfischerei-Verbotsfakt ergänzt; die fachlich begründete Klassifikationsabweichung bleibt bestehen.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-31b2af08d95eeecd

**by-2023-r06 · Abfischen bis 31.12.** — change_classification

Die Nebenbestimmung betrifft das Abfischen des bewirtschafteten Bestands und ist in derselben Ausgabe ausdrücklich nur mit G41/G43 kombinierbar. OANI/Fisch ist damit ein konkreter Bewirtschaftungsbezug. Datum bzw. Aussetzfrequenz bewahren; keine Übernahme beliebiger Auflagen der kombinierbaren Maßnahmen.

Beleg: BY23_27.pdf · PDF-Seite 84 · a-f1f61f2474fe7a94; BY23_27.pdf · PDF-Seite 84 · a-afb10a8e10c43bf8

**by-2007-g31-2012 · Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde** — change_fact

Die Tierarten stehen bereits ausdrücklich im zugeordneten Maßnahmenkontext und die vorhandenen Klassen stimmen. Der Tierfilter hat jedoch weder einen animal_types-Fakt noch ein Maßnahmen-Suchattribut. Das quellengestützte Suchattribut ergänzen; den Gliederungstext nicht zu einer zusätzlichen Pflicht aufblasen.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-4a7cf63f31e95cd3

**by-2007-g41-2012-2016 · Ökologisch wertvolle Teiche mit Verlandungszone – Röhrichtanteil bis 25 %** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-e0541f8a63071b68

**by-2007-g41-2012 · Ökologisch wertvolle Teiche mit Verlandungszone – bis 25 % Röhrichtzone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-ed13610bf0cd7977

**by-2007-g42-2012-2016 · Ökologisch wertvolle Teiche mit Verlandungszone – Röhrichtanteil 26–50 %** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-60724b9f6a87f9cf

**by-2007-g42-2012 · Ökologisch wertvolle Teiche mit Verlandungszone – 26–50 % Röhrichtzone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-ed13610bf0cd7977

**by-2007-g43-2012-2016 · Ökologisch wertvolle Teiche mit Verlandungszone – Röhrichtanteil ab 51 %** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20.pdf · PDF-Seite 43 · audit-v5-byh-a-d4c41450ede6260f

**by-2007-g43-2012 · Ökologisch wertvolle Teiche mit Verlandungszone – ab 51 % Röhrichtzone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_07_14v2.pdf · PDF-Seite 13 · a-ed13610bf0cd7977

**by-2014-h41-2015 · Ökologisch wertvolle Teiche mit Verlandungszone – Variante 1, bis 25 % Verlandungszone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-51916a4c5512a68f

**by-2014-h42-2015 · Ökologisch wertvolle Teiche mit Verlandungszone – Variante 2, bis 25 % Verlandungszone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-51916a4c5512a68f

**by-2014-h43-2015 · Ökologisch wertvolle Teiche mit Verlandungszone – Variante 1, über 25 % Verlandungszone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-51916a4c5512a68f

**by-2014-h44-2015 · Ökologisch wertvolle Teiche mit Verlandungszone – Variante 2, über 25 % Verlandungszone** — change_fact

Der vorhandene, geprüfte Originalfakt benennt Fischbesatz ausdrücklich. OANI erkennt die fachliche Kategorie bereits; die Tierart fehlt jedoch im für den normalen Tierfilter vorgesehenen Datenfeld. animal_types am identischen Fakt ergänzen. Bedingte Erlaubnis und Naturschutzziel bleiben unverändert.

Beleg: BY_14_20_v3.pdf · PDF-Seite 40 · a-51916a4c5512a68f

## Geprüfte Übereinstimmungen

- **by-2007-a27-2012**: Mindestens 10 Mutterschafe/-ziegen sind ausdrücklich im Jahresdurchschnitt zu halten. sheep/goat einschließlich Unterarten, SHEP/GOAT und SHGT stimmen fachlich überein; die Zahl wird nicht in eine Tierklasse umgedeutet. Beleg: BY_07_14v2.pdf, PDF-Seite 6.
- **by-2023-g31**: Schafe, Rinder einschließlich Wasserbüffel, Pferde einschließlich Esel oder Kamelartige sind explizite Alternativen. Bestehende Hauptklassen sind richtig, fehlende Esel-/Kamelarten-Facetten werden separat berichtigt. Beleg: BY23_27.pdf, PDF-Seite 82.
- **by-2023-d31**: D-Variante derselben belegten Weidetierliste. Gleiche Tier-/Klassenlogik, eigenständiger Maßnahmen-Datensatz bleibt erhalten. Beleg: BY23_27.pdf, PDF-Seite 82.
- **by-2014-b58-2015**: Karpfenbesatz hat konkrete alters- und regionsabhängige Obergrenzen; Tierart Fisch/Karpfen und OANI haben einen positiven Besatzbezug. Beleg: BY_14_20_v3.pdf, PDF-Seite 47.
- **by-2014-b60-2022**: Zuwendungen werden ausdrücklich nur für Rinder gewährt. Tierfilter Rind und CATT stimmen; die Quelle unterscheidet Milchkuh vs. andere Rinder nicht. Beleg: BY_14_20.pdf, PDF-Seite 28.
- **by-2023-t10**: Der eigene Richtlinienabschnitt gewährt Zuwendungen nur für Rinder. CATT und Rind treffen; kein sicherer DCOW/OCAT-Split aus generischem Rind. Beleg: BY23_27.pdf, PDF-Seite 50.
- **by-2014-w18-2015**: Mitführen von Ziegen ist als Zusatzleistung ausdrücklich benannt; goat, GOAT und SHGT stimmen. Beleg: BY_14_20_v3.pdf, PDF-Seite 40.
- **by-2023-q18**: Die Zusatzleistung nennt das Mitführen von Ziegen; kein versehentlicher Transfer aller Tierarten einer kombinierbaren Grundleistung. Beleg: BY23_27.pdf, PDF-Seite 83.
- **nw-2023-vns-5500**: Der Paketname benennt Ziegeneinsatz aus Naturschutzgründen. goat, GOAT und SHGT sind durch die eigene Quelle gedeckt. Beleg: Anlage_1_Massnahmen.pdf, PDF-Seite 9.

## Leere und nur teilweise gleichbedeutende Vergleiche

DCOW, PIGS, HENS und OPOU liefern in beiden Richtungen keine Treffer. Aus Heumilch wird keine Milchkuh abgeleitet; Geflügelmist ist keine Geflügelhaltung. Generische Rinder können Milchkühe und andere Rinder umfassen, ohne dass die Quelle einen sicheren Split zulässt.

ANIT ist ein Aggregatcode. Die unveränderte exakte Codesuche expandiert ihn nicht auf CATT/SHEP/GOAT/EUQI/BUFF. Eine OR-Suche aller Tierarten ist außerdem weiter als ein Produktionsschwerpunkt: Sie findet beispielsweise Fischbesatzverbote und Bienen als Begünstigte von Blühflächen. Die Einzelbegründungen oben beschreiben diese Restunterschiede.

Die JSON-Datei enthält zusätzlich alte/neue Werte, vollständige JSON-Pfade, Quellen-IDs, aus der PDF gelesene Texte und Dateihashes.
