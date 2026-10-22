# Brandenburg und Berlin: KULAP 2007, Fassung 20. November 2007

Grundlage ist die unveränderte, 22 physische Seiten umfassende PDF
`doc-bb-kulap-2007-fassung-2007.pdf` aus dem bereitgestellten Projektbestand.
Der sichtbare Druckzeitpunkt **28.01.2026, 12:39** ist keine Richtlinienfassung;
ein tatsächlicher Abrufzeitpunkt dieser Kopie ist nicht belegt. Die Richtlinie
vom **20.11.2007** gehört zur Förderperiode **2007–2013** (III.1.5), gilt nach
III.2 vom **01.01.2007 bis 31.12.2010** und trägt im Archiv den Hinweis auf die
Aufhebungsbekanntmachung vom **06.01.2011**. Spätere Fassungen wurden nicht
zur Ergänzung ihrer Förderbedingungen verwendet.

## Maßnahmen und Varianten

Die Quelle enthält zehn eigenständige Maßnahmen. Teil A, B und C sind
Gliederungen, keine zusätzlich angelegten Maßnahmen-Parents.

| Code | Fördergegenstand | Länder | Behandlung der Varianten |
| --- | --- | --- | --- |
| A1 | Gesamtbetriebliche extensive Grünlandnutzung | BB, BE | Eine Maßnahme; Ausnahmen zu Pflanzenschutz und Nachpflege lokal gebunden. |
| A2 | Einzelflächenbezogene extensive Bewirtschaftung bestimmter Grünlandstandorte | BB, BE | Standort- und Kennartenalternativen innerhalb der Maßnahme; belegter Ausschluss mit A1 und B2. |
| A3 | Späte und eingeschränkte Grünlandnutzung gemäß Nutzungsplan | BB, BE | Grundprämie und Mähwerkszuschlag; konkrete Nutzungsplanvarianten im Regelbaum. |
| A4 | Pflege von Heiden und Trockenrasen mittels Beweidung | BB, BE | Zwei Prämiensätze nach Betriebsprämien-Beihilfefähigkeit. |
| A5 | Pflege von Streuobstwiesen | BB, BE | Unterwuchs, zwei Altersstufen der Baumpflege, einmalige Nachpflanzung und gemeinsame Obergrenze. |
| B1 | Kontrolliert-integrierter Gartenbau | BB | Drei Anbauvarianten und lokal begrenzter Herbizidverzichtszuschlag. |
| B2 | Ökologischer Landbau | BB, BE | Vier Flächen-/Kulturvarianten; GVE-Düngeäquivalent und RGV-Besatz getrennt. |
| B3 | Kleinkörnige Leguminosen auf Kippenrekultivierungsflächen | BB | Arten-/Gemengeoptionen und vierjährige Anbaupflicht innerhalb einer Maßnahme. |
| C1 | Gefährdete lokale Nutztierrassen | BB, BE | Vier Rassenoptionen, fünf Prämiensätze; Wurf, Tier und GVE bleiben verschiedene Nenner. |
| C2 | Regionaltypische Kulturpflanzenarten und -sorten | BB | Grundprämie, Zuschlag je Sorte/Art und Hektar und betrieblicher Zuschlagsdeckel. |

`region_ids` bildet den ausdrücklich belegten Länderumfang derselben
Maßnahmenfassung ab. Brandenburg und Berlin erzeugen somit keine doppelten
Maßnahmen. Die drei ausschließlich brandenburgischen Maßnahmen erscheinen
nicht im Berliner Bestand. Aus Ähnlichkeit zu neueren Programmen wurden keine
Nachfolgebeziehungen abgeleitet.

## Gemeinsame Regeln, Anlagen und Klassifikation

Allgemeine Regelungen und Verfahren sind einmal kanonisch gespeichert und
über `requirement_applicability` gezielt zugeordnet. Flächenbezogene Regeln
werden nicht auf C1 übertragen; dessen besondere Bestands- und
Verwendungsnachweise bleiben C1 zugeordnet. Mögliche behördliche Ausnahmen
sind von tatsächlich bestätigten oder gewährten Ausnahmen getrennt.

Alle fünf Anlagen sind erfasst: Definitionen, schlagbezogene Dokumentation,
16 RGV- und 23 GVE-Umrechnungswerte sowie 27 Sorten-/Sortengruppen in acht
Kultur-/Saisongruppen. Die Mastschweinetabelle enthält alternative
Berechnungsweisen. Bekannte historische Anbauumfänge der Sorten sind keine
Förderobergrenzen. Die abschließende Fußnote zu den Publizitätspflichten ist
als Quellenkontext eingebunden.

CAPRI, JRC, JRC-CSP und Eurostat-Tierkategorien verwenden den bestehenden
gemeinsamen Klassifikationskontext. Umrechnungstabellen, botanische
Nachweislisten, Prämienoptionen und Betriebsmittelherkunft begründen keine
universellen Haltungs- oder Anbauzuordnungen. Bei Streuobstwiesen sind
Baumbestand und Unterfläche getrennt. Nichtzuordnungen und qualifizierte
Zuordnungen bleiben begründet; der Prüfstand behauptet keine menschliche
Freigabe.

## Ergänzende Quelle und Grenzen

Der amtliche MLUV-Flyer **„Honorierung von artenreichem Grünland außerhalb von
Natura-2000-Gebieten – KULAP 2007“, 1. Auflage 2007**, ergänzt ausschließlich
die referenzierte A2-Kennartenoption. Beide physischen Seiten enthalten den
Katalog mit 27 Kennarten/-gruppen, Gruppenfußnote, Transektmethode und
Dokumentation. Die Angabe „ab 2008“ ist als ergänzende Einführungsaussage
geführt und ersetzt die Richtliniengültigkeit nicht. Original- und tatsächlich
verwendete archivierte Download-URL, Fassung und Prüfsumme stehen im
Dokumentregister; die Quelle ist auch in `source_supplements.json` verknüpft.

Nicht abgedruckte historische B1-Produktrichtlinien, Kontrollordnung und
benannte Fachlisten konnten nicht fassungssicher ergänzt werden. Für A3 ist
der externe Kriterienkatalog über die abgedruckten Kriterien hinaus nicht
belegt. Individuelle Nutzungspläne, Genehmigungen, Flächenauswahlen und die
je Sorte/Betrieb festzulegende C2-Flächenobergrenze erfordern weiterhin
fallbezogene Unterlagen. Referenzierte historische Rechtsvorschriften sind
als Verweise erhalten; ihre externen Volltexte wurden nicht als Inhalt dieser
PDF ausgegeben.

Die dauerhaften Tests `test_bb_kulap_2007_*.py` sichern wesentliche
Quellenentscheidungen; `test_measure_regions.py` und
`measure-regions.test.mjs` sichern die Länderabbildung ohne Doppelzählung.
Technische Validierung ersetzt keine Prüfung der individuellen Förderfähigkeit.
