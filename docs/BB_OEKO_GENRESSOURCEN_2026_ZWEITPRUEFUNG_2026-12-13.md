# Unabhängige Zweitprüfung BB/BE: Ökolandbau und genetische Ressourcen 2026

**Prüfdatum:** 13.12.2026 · **SCE-Request:** `3a71e7aae0a44c9da431391ebd0b2d31`

## Ergebnis

Alle elf Zielmaßnahmen wurden gegen die gelieferten Originale geprüft: fünf Öko-Nutzungsarten (FP3180), zwei pflanzengenetische Fördergegenstände (FP3160) und vier Tiergruppen (FP3170). Die Prüfung verbindet Original→Daten mit Daten→Original und erfasst alle 200 tatsächlich zugeordneten Requirements, deren Fakten und Regeln sowie Zahlungen, Relationen und Klassifikationsvorschläge.

Bestätigt und korrigiert sind die zu weit wirkende Winterfurchen-Regel, der nur auf Brandenburg begrenzte gemeinsame Flächenscope und die Übertragung einer Schlagskennzeichnung auf H-Tiermaßnahmen. Sieben bestehende Kombinationsrelationen werden anhand der archivierten Matrix nach Nutzungsart, Phase und höherem Fördersatz präzisiert. Fehlende eindeutig belegte Zielbeziehungen kommen hinzu; acht schon vorhandene externe 3182-Kanten erhalten unter unveränderter ID ihr internes Ziel.

Die 21 vorhandenen Zahlungsobjekte und alle 19 vorgeschlagenen Klassifikationen bleiben unverändert. Bei den vollständig geprüften G/H-Anforderungen einschließlich der vier ursprünglichen gemeinsamen Ergänzungen wurde kein weiterer belegter Fachfehler bestätigt. `partial`, `proposed` und `human: not_reviewed` bleiben erhalten. Die vorhandene Mappe erledigt keine individuellen Kulissen-, Nachweis- oder Bescheidvoraussetzungen.

Das zugehörige JSON enthält die vollständigen ID-Prüflisten, alle geprüften relevanten XLSX-Zellen mit Rohwerten/Formatverweisen und die konkreten Nachweise: `BB_OEKO_GENRESSOURCEN_2026_ZWEITPRUEFUNG_2026-12-13.json`.

## 1. Umfang und eindeutig gezählte Datensätze

| Gegenstand | Ausgangsstand | Ergebnis |
|---|---:|---:|
| Zielmaßnahmen | 11 | 11 |
| Eindeutige zugeordnete Requirements | 200 | 200 |
| Fakten im gesamten Prüfbestand | 522 | 523 |
| Regeln im gesamten Prüfbestand | 90 | 91 |
| Zahlungsobjekte | 21 | 21 |
| Vorgeschlagene Assertions | 19 | 19 |
| Zielbezogene Relationen einschließlich acht alter Matrixverweise | 67 | 100 |

200 eindeutige Requirements = 169 neue + 31 vorhandene. Im Ausgangsbestand stehen 479 neue fac-IDs und 43 alte fact-IDs. Davon gehören 409 neue Fakten zu den 169 neuen Requirements und weitere 70 zu den ergänzten gemeinsamen Requirements. Die Zweitprüfung ergänzt genau einen Fakt und eine Regel zur tatsächlichen Wahl der Winterfurchen-Ausnahme. Mehrfach verwendete IDs werden nur einmal gezählt.

Die ursprünglichen vier ergänzten Requirements zu Verfügungsrecht, Verwendungsnachweis, Sanktionsmatrix und RGV/GVE wurden vollständig erneut geprüft. Ihre Beibehaltung ist ein Ergebnis dieser Prüfung. Die zwei jetzt berichtigten alten gemeinsamen Fakten betreffen andere Anforderungen; ihre Wirkung auf die bisherigen Verwendungen ist eng begrenzt.

## 2. Originalquellen, Identität und Fassungen

| Quelle | Umfang/Bytes | SHA-256 |
|---|---|---|
| `sources/pdf/doc-supp-bb-aukm-biodiversitaet-2026.pdf` | 33; 480175 Bytes | `0efda2f85b4604bce3880850d1aad446fba6ddf3846a325cfc4f331bd66afdb7` |
| `sources/pdf/doc-supp-bb-agrarfoerderantrag-2026.pdf` | 120; 1564649 Bytes | `4a49bd67a146b912e800d53a5e374b0226da625c83fa61d8e1a6067d28a97c52` |
| `sources/pdf-viewer/doc-supp-bb-agrarfoerderantrag-2026.pdf` | 120; 2212790 Bytes | `1e32cd347fd0f77581e7360f94156fdf0e7ca3467737fb3958b01a99c5654bc9` |
| `sources/xlsx/doc-supp-bb-kombinationen-2026.xlsx` | 7 Blätter; 96510 Bytes | `408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda` |

Die Richtlinie wurde vollständig über alle 33 physischen Seiten gelesen. Beim 120-seitigen Antrag wurden die einschlägigen allgemeinen Abschnitte, die Zielseiten 88–91 und die konkreten Querbezüge gelesen; eine Vollprüfung aller 120 Seiten wird nicht behauptet. Die unterschiedlichen Leseumfänge und vor dem Datenvergleich geschriebenen Quellenübersichten stehen im JSON.

Arbeits- und Viewer-PDF sind unterschiedliche Dateien. Auf allen 120 Seiten stimmen ausgelesener Text, Wortkoordinaten und Seitengröße überein. Kritische Tabellen wurden zusätzlich visuell kontrolliert; ein visueller Pixelvergleich sämtlicher Seiten wurde nicht vorgenommen. Seiten und Annotationen werden nicht migriert.

Verwendet wurde ausschließlich die gelieferte archivierte XLSX. Die Hauptmatrizen tragen Stand 11.03.2026; das Öko-Spezialblatt trägt 27.03.2025. Im ÖR-Blatt stehen 27.03.2025 und 11.03.2026 nebeneinander. Diese Angaben bleiben getrennt. Es wurde keine spätere Datei von der veränderlichen URL als Ersatz heruntergeladen.

## 3. Bestätigte Korrekturen

### 3.1 Winterfurche: Erlaubnis und tatsächliche Wahl trennen

`req-bb-aukm-2026-f-baseline-gloez5-oeko`, Antrag physisch S. 44: Die Quelle erlaubt im bezeichneten frühen Sommerkulturfall „eine raue Winterfurche“. Die Herstellungs- und Erhaltungsbedingungen beschreiben diese freiwillig gewählte Ausnahme. Der vorherige AST löste sie bereits beim Kultur-/Erosionsfall aus.

Die vorhandene Erlaubnisregel behält ihre ID. Ein neuer Bedingungsfakt zur tatsächlichen Inanspruchnahme und eine gesonderte Folgeregel begrenzen Pflügen im Spätherbst/Winter 2025 sowie Erhaltung bis mindestens 15.02.2026. Ein Betrieb, der die Ausnahme nicht wählt, erhält daraus keine Pflug- oder Erhaltungspflicht. Originaltext, Beleg und benachbarte Reihenkulturregel bleiben erhalten.

### 3.2 Gemeinsame Fakten: Fördergebiet und Flächenreichweite

- **COMMON-01:** `fact-bb-all-eligible-area-2026-fieldblock` hatte `Brandenburg; im Import nur BB erfasst`. RL I 4.1.1, physisch S. 3, nennt ausdrücklich „Brandenburg und Berlin“. Der Fakt wird entsprechend berichtigt; besondere Kulissen bleiben erforderlich. Die Länderzuordnung anderer Maßnahmen wird nicht verändert.
- **COMMON-02:** `fact-bb-all-applications-2026-binding-and-nc` wirkte zuvor auch auf alle vier H-Varianten. III 1.1, physisch S. 26, spricht von „zu fördernden Schläge[n]“. Nur dieser Flächenfakt schließt nun die vier H-IDs aus. Deren allgemeine Antragspflichten bleiben bestehen.

### 3.3 Archivierte Kombinationstabelle

| Bestehende Beziehung | Quellenbefund und Änderung |
|---|---|
| FP40 × Öko-Acker bzw. Stein-/Kernobst bzw. Beeren-/Strauchobst | ▲ gilt nur in Beibehaltung: beide Verpflichtungen, höherer Fördersatz. Einführung ist nach konkret belegten Leerfeldern ausgeschlossen. |
| FP40 × Öko-Gemüse | In beiden Phasen leer: nach Legende nicht zulässig. Keine höhere gemeinsame Prämie aus dem pauschalen PDF-Satz ableiten. |
| 3203 × Öko-Acker | Nur Beibehaltung ▲; Einführung getrennt ausgeschlossen. |
| 3203 × Öko-Gemüse | Einführung und Beibehaltung ausdrücklich nicht zulässig. |
| 3201 × Öko-Dauergrünland | Beide Phasen ▲; `higher_only`, keine Addition. |

Die Leerfeldbedeutung folgt aus ausdrücklichen Legenden: `AUKM_FP 40_Natura2000!C82:D82`, `Mögliche Kombis mit Öko FP 3180!B19:C19` und `AUKM u FP 40_NATURA2000 m ÖR!D85:E85`. Sie gilt nur für die tatsächlich bezeichneten Schnittpunkte. Aus fehlenden Programmnennungen, Gruppenüberschriften oder beliebigem Leerraum wird keine Erlaubnis und kein Verbot konstruiert.

Die neuen positiven Paarbelege betreffen vier Öko-/Genressourcen-Paarungen, 3182 mit 3141/3142, 24Z und 25Z sowie die Beibehaltung 3181 mit 3214. Bei der letzten Beziehung sind die zulässigen Zahlungs-IDs ausdrücklich auf Öko-Acker-Beibehaltung und die vorhandene Zahlung für 3214 begrenzt. Die übrigen Zahlungsvarianten des zusammengefassten FP3210-Datensatzes werden dadurch nicht freigegeben.

Die G-Zeilen wurden auch unabhängig von den Öko-Paarungen gelesen. Eindeutige wesentliche Ausschlussgruppen bleiben auf dieselbe Fläche und die ausdrücklich aufgezählten Bindungen begrenzt. FP3170/3171–3175 wird in der Flächenmappe nicht genannt; daraus folgt keine Aussage über Kombinationen der Tierförderung.

Insgesamt werden 33 Beziehungen ergänzt: acht positive Paarbelege, fünf getrennte Einführungsausschlüsse, 16 G-Ausschlussgruppen und vier weitere F-Ausschlüsse. Letztere betreffen 3182 mit der Grundbindung 3131 beziehungsweise Natura 11Z/30Z/32Z sowie 3184 und 3185 jeweils mit 3151A. Die gesonderten 3131-Aufstockungen und andere Flächen desselben Betriebs bleiben davon unberührt.

34 bestehende Relationen erhalten ergänzende XLSX-Zellprovenienz. Die bisherigen PDF-Belege behalten ihre Bedeutung: insbesondere FP3230 auf Betriebsebene, FP890 mit Haupt-/Nebennutzungsbezug und reine Verfahrensbeziehungen werden nicht auf einen anderen Geltungsbereich umgestellt.

### 3.4 Quellenverfügbarkeit

Die fünf aktuellen Öko-Maßnahmen und die gemeinsame Symbolerläuterung erhalten eine konkrete aktualisierte Verfügbarkeitsnotiz. Die früheren Erfassungsberichte, die das damalige Fehlen der Mappe dokumentieren, bleiben byte-identisch. Der bestehende `source_locator` trägt echte Datei-/Blatt-/Zellbezüge samt Hash und Stand; es werden keine PDF-Seiten oder PDF-Boxen für Tabellenzellen erfunden.

## 4. Beibehaltene Zahlungs- und Klassifikationsentscheidungen

| Maßnahme / Zahlung | Betrag | Einheit/Zeitraum |
|---|---:|---|
| `pay-bb-aukm-2026-g-permanent-base` | 540 | EUR/ha/year |
| `pay-bb-aukm-2026-g-drusch-base` | 158 | EUR/ha/year |
| `pay-bb-aukm-2026-g-small-lot-supplement` | 85 | EUR/variety/year |
| `pay-bb-aukm-2026-h-pferde` | 384 | EUR/gv/year |
| `pay-bb-aukm-2026-h-provision-pferde` | 240 | EUR/gv/year |
| `pay-bb-aukm-2026-h-rinder` | 480 | EUR/gv/year |
| `pay-bb-aukm-2026-h-provision-rinder` | 240 | EUR/gv/year |
| `pay-bb-aukm-2026-h-schafe-ziegen` | 384 | EUR/gv/year |
| `pay-bb-aukm-2026-h-provision-schafe-ziegen` | 240 | EUR/gv/year |
| `pay-bb-aukm-2026-h-schweine` | 480 | EUR/gv/year |
| `pay-bb-aukm-2026-h-provision-schweine` | 240 | EUR/gv/year |
| `pay-bb-2026-f3180-acker-einfuehrung` | 335 | EUR/ha/year |
| `pay-bb-2026-f3180-acker-beibehaltung` | 220 | EUR/ha/year |
| `pay-bb-2026-f3180-beeren-strauchobst-einfuehrung` | 1350 | EUR/ha/year |
| `pay-bb-2026-f3180-beeren-strauchobst-beibehaltung` | 830 | EUR/ha/year |
| `pay-bb-2026-f3180-dgl-einfuehrung` | 210 | EUR/ha/year |
| `pay-bb-2026-f3180-dgl-beibehaltung` | 210 | EUR/ha/year |
| `pay-bb-2026-f3180-gemuese-einfuehrung` | 630 | EUR/ha/year |
| `pay-bb-2026-f3180-gemuese-beibehaltung` | 490 | EUR/ha/year |
| `pay-bb-2026-f3180-stein-kernobst-einfuehrung` | 1553 | EUR/ha/year |
| `pay-bb-2026-f3180-stein-kernobst-beibehaltung` | 994 | EUR/ha/year |

Einführung und Beibehaltung sind alternative Phasen. Der Transaktionskostenzuschuss bleibt einmal zentral mit 40 EUR/ha/Jahr und einem gemeinsamen Betriebsjahresdeckel von 600 EUR modelliert. Der Kleinpartienzuschlag, der Bereitstellungszuschlag sowie RGV/GVE-Umrechnungen sind keine neuen Vollmaßnahmen oder frei addierbaren Grundprämien.

| Assertion | Primärklasse | Entscheidung |
|---|---|---|
| `cla-bb-2026-f3180-jrc-organic` | `jrc:O1X` | O1X nennt ausdrücklich die Verordnung (EU) 2018/848. Die betriebsweite Ökopflicht trägt diese Zuordnung; zusätzliche Pestizid-, Mineraldünger- oder Eiweißpflanzenklassen werden daraus nicht abgeleitet. |
| `cla-bb-2026-f3180-jrc-einfuehrung` | `jrc:012` | Die Primärschreibweise 012 bleibt erhalten. Die Zuordnung gilt nur für die Einführung in den ersten beiden Verpflichtungsjahren; daraus folgt keine tatsächliche Umstellung bei allen Zahlungsvarianten. |
| `cla-bb-2026-f3180-jrc-beibehaltung` | `jrc:O11` | O11 entspricht der Beibehaltung. Einführung und Beibehaltung bleiben getrennte alternative Zahlungsphasen. |
| `cla-bb-2026-f3180-jrc-dgl-beweidung` | `jrc:G1X` | G1X passt qualifiziert zur ausdrücklich erlaubten DGL-Beweidung bei 3182. Keine tatsächliche Beweidung, keine G11-Beweidungspflicht und keine G21-Mähpflicht aus dem allgemeinen Erntegebot unterstellt. |
| `cla-bb-2026-f3180-capri-acker` | `capri:regio_row:ARAB` | regio_row:ARAB bezeichnet Ackerland und entspricht F 2.1. Die Zuordnung behauptet keine einzelne Kultur oder konkrete Anbauaktivität. |
| `cla-bb-2026-f3180-capri-dgl` | `capri:regio_row:GRAS` | regio_row:GRAS bezeichnet Dauergrünland. Die Klasse belegt weder tatsächliche Beweidung noch vorübergehendes Grünland. |
| `cla-bb-2026-f3180-capri-gemuese-ackerbindung` | `capri:regio_row:ARAB` | Die qualifizierte ARAB-Zuordnung folgt der ausdrücklichen Ackerbindung 3183. OVEG allein würde Tomaten und den vollständigen Kulturumfang dieser Bindung nicht abdecken. |
| `cla-bb-2026-f3180-capri-stein-kernobst` | `capri:landuse_aggregate:FRUN` | Die breite FRUN-Klasse umfasst Obst- und Baumschulbestände. Die engeren Klassen APPL oder FRCT bilden den Förderumfang nicht vollständig ab; FRUN erweitert die Förderfähigkeit nicht. |
| `cla-bb-2026-f3180-capri-beeren-strauchobst` | `capri:landuse_aggregate:FRUN` | Die qualifizierte FRUN-Zuordnung umfasst Obst und zugehörige Baumschulkulturen. OFRU allein würde den Baumschulanteil auslassen. Der Wildobst-Quellenunterschied bleibt offen. |
| `cla-bb-aukm-2026-g-jrc-drusch-z21` | `jrc:Z21` | Anbau seltener lokaler Sorten plus G-Red-List-Kontext deckt Cultivation and preservation of local rare crops; nur Druschmaßnahme. |
| `cla-bb-aukm-2026-g-jrc-permanent-z21` | `jrc:Z21` | Pflege/Erhaltung pflanzengenetischer Ressourcen in Dauerkulturen plus expliziter Gefährdungs-/Sortenkontext trägt Z21 qualifiziert; nicht jede Dauerkultur genügt. |
| `cla-bb-aukm-2026-g-capri-arable` | `capri:landuse_aggregate:ARAB` | Explizit Ackerfläche im operativen Anbaufakt; keine einzelne Getreidekultur allein aus Beispielen klassifiziert. |
| `cla-bb-aukm-2026-g-capri-permanent` | `capri:landuse_aggregate:PERM` | Dauerkulturpflicht in G 6.2 nur für 3162; pauschale Obstbaumeinzelklasse nicht belegt. |
| `cla-bb-aukm-2026-h-conserve-breeds` | `jrc:Z22` | Erhaltungszucht/Unterhaltung seltener einheimischer Rassen trägt Z22 für alle vier Gruppen; keine züchterische Leistungsselektionsklasse. |
| `cla-bb-aukm-2026-h-catt` | `capri:regio_row:CATT` | Rinderrasse trägt Gesamtgruppe; weder Milch-/Mutterkuhzweck, Alter noch Geschlecht aus Zucht abgeleitet. |
| `cla-bb-aukm-2026-h-shep` | `capri:regio_row:SHEP` | Die vier Schafrassen in der gemeinsamen Rassenliste tragen SHEP; Milchschaf als Rassenname erzeugt keine Produktionspflicht. |
| `cla-bb-aukm-2026-h-goat` | `capri:regio_row:GOAT` | Zwei Ziegenrassen in der gemeinsamen Liste tragen GOAT; gleiche Maßnahme darf beide Gesamtgruppen haben. |
| `cla-bb-aukm-2026-h-pigs` | `capri:regio_row:PIGS` | Fünf Schweinerassen tragen Gesamtgruppe; keine Alters-/Gewichts-/Geschlechts- oder Mast/Zuchtproduktionsklasse aus Förderung erfunden. |
| `cla-bb-aukm-2026-h-euqi` | `capri:regio_row:EUQI` | Pferderasse trägt breitere Equidengruppe qualifiziert; Esel/Ponys dadurch nicht förderfähig. Anhang-3-Kategorien sind keine zusätzlichen Tierhaltungsbelege. |

JRC- und CAPRI-Zuordnungen wurden anhand der gelieferten Primärdefinitionen einschließlich relevanter Eltern, Kinder und Geschwister geprüft. Erlaubte DGL-Beweidung gilt nicht als festgestellte tatsächliche Beweidung. Produktive Obst-/Baumschulbestände werden nicht zu nichtproduktiven Landschaftselementen umgedeutet; breite Tiergruppen erweitern keine Rassenliste. Alle Assertions bleiben vorgeschlagen und menschlich ungeprüft.

## 5. Offene Quellenfragen und Grenzen

- **G:** 85 EUR/Sorte in der Richtlinie gegenüber EUR/ha im Antrag; der Anhang-2-Anerkennungsfall über 1 ha wird nicht mit der Zuschlagsgrenze unter 1 ha harmonisiert.
- **H:** GVE-/Hektarangaben bei Schweinen und Bereitstellung, Tiere gegenüber Embryonen/Sperma sowie Verpflichtungsdurchschnitt gegenüber Kalenderjahresnachweis und Ersatzfrist bleiben getrennt.
- **F:** Zusätzliche Wildobstnennung, Baumschulkulturen gegenüber tragenden Ertragsanlagen und der pauschale ÖR6-Wortlaut rechtfertigen keine erfundene Erweiterung oder betriebsweite ÖR6-Pflicht.
- **Fristen:** Arbeits-/Werktage und widersprüchliche Verspätungsregelungen bleiben als Quellenunterschiede offen.
- **3215B/3181:** Die positive direkte Matrixzelle löst den Widerspruch zur notwendigen Grundbindung 3215 nicht. Keine Freigabe einer vollständigen Mehrfachkombination.
- **3161A/Gemüse:** Hauptmatrix und älteres Öko-Spezialblatt grenzen den getrennten Zuschlag unterschiedlich ab. Die neue Paarbeziehung trägt die förderfähige Grundbindung 3161; keine eigenständige Zuschlagsfreigabe aus der gebündelten Hauptspalte.
- **Quellenschreibweise:** `Übersicht alles !AY4` enthält weiterhin `3161 / 861 a`; die Datei wird nicht berichtigt. Die Zuordnung wird mit den konsistenten Hauptblatt-/Zeilenüberschriften und der dokumentierten Umnummerierung belegt.
- Externe BLE-Liste, Gebiete/Kulissen, Anerkennungen, Programme, Beratung, tatsächliche Bestände und individuelle Bescheide bleiben erforderliche Grundlagen. Anhang 3 enthält für exakt sechs Monate alte Equiden keine von uns ergänzte Kategorie.

Die XLSX-Zellprovenienz bleibt im vorhandenen JSON-Modell nachvollziehbar. Die bestehende relationale Projektion normalisiert weiterhin PDF-Belege; ein eigener typisierter XLSX-Zellviewer wurde nicht entwickelt. Der gezielte Zellabgleich ist vollständig dokumentiert, aber kein vollständiger kanonischer Kombinationsgraph aller fremden Programme.

## 6. Eindeutige Requirement-Prüfliste

Die folgende Liste deckt sämtliche 200 eindeutigen Requirements ab. Die vollständigen Fakt-/Regel-IDs und Scopes je Requirement stehen im JSON; F/R sind hier die jeweiligen Anzahlen im Ergebnis.

| Requirement-ID | F/R | Originalstellen | Ergebnis/Fokus |
|---|---:|---|---|
| `req-bb-all-adapt-commitment-2026` | 0/0 | RL 5 | Genehmigte Anpassung innerhalb derselben Maßnahme, Umweltziel und Restlaufzeit bleiben zusammen im Kontext. |
| `req-bb-all-applications-2026` | 4/0 | RL 25; RL 26 | COMMON-02: Korrigiert: Nur der einzelne Bindungs-/NC-Fakt für Förderschläge schließt die vier H-Maßnahmen aus. Gemeinsame Förder- und Zahlungsantragspflichten sowie ihre Zuordnungen bleiben bestehen. |
| `req-bb-all-audit-rights-2026` | 0/0 | RL 8 | Benannte Prüfstellen und beauftragte Dritte; keine zusätzliche Bewirtschaftungsauflage abgeleitet. |
| `req-bb-all-award-procedure-2026` | 0/0 | RL 26 | Verwaltungskontrolle, förderunschädlicher Beginn und Einhaltung ab Beginn; kein individueller Bewilligungsanspruch. |
| `req-bb-all-baseline-laws-2026` | 0/0 | RL 7 | Rechtsverweise, Konditionalität und Mindesttätigkeit als externe Voraussetzungen, ohne vollständige Auflösung externer Normen. |
| `req-bb-all-beneficiary-definition-2026` | 0/0 | RL 2; RL 3 | F nur Landwirte, G/H auch andere Begünstigte; Begriffsbestimmung bleibt neben den spezifischen Personenkreisregeln erhalten. |
| `req-bb-all-changes-notification-2026` | 4/2 | RL 7 | Änderungsantrag im Vorjahr und Übergabemeldung spätestens am Wirksamkeitstag sind getrennte bedingte Pflichten. |
| `req-bb-all-combinations-2026` | 2/0 | RL 3 | Nur F/G-Flächenmaßnahmen: zugelassene Kombination und Ausschluss desselben Förderinhalts auf derselben Fläche; keine H-Tierregel. |
| `req-bb-all-commitment-duration-2026` | 6/3 | RL 4 | Fünf/vier/drei Jahre nach Beginn 2023/2024, 2025, 2026; explizite alternative Startbedingungen. |
| `req-bb-all-convert-commitment-2026` | 0/0 | RL 5 | Genehmigte Umwandlung in andere gleich-/höherwertige Verpflichtung mit erheblichem Umweltvorteil und neuer Laufzeit. |
| `req-bb-all-disposal-right-2026` | 5/0 | Antrag 15; Antrag 16 | Verfügung am 15. Mai; Erst-/Wiederaufnahme nach drei Jahren, Beispiele für Nachweise und Flurneuordnungsausnahme korrekt. |
| `req-bb-all-eligible-area-2026` | 1/0 | RL 3 | COMMON-01: Korrigiert: Der Fakt nennt nun Brandenburg und Berlin. Feldblockkataster und maßnahmenspezifische Förderkulissen bleiben zusätzlich erforderlich; bestehende Maßnahmenzuordnungen sind unverändert. |
| `req-bb-all-ermessen-2026` | 1/0 | RL 2 | Ermessen, Haushaltsvorbehalt und fehlender Rechtsanspruch als Definition. |
| `req-bb-all-excluded-area-2026` | 3/0 | RL 3 | 0,3 ha Mindestschlaggröße und adäquate gesetzliche bzw. Ausgleichs-/Ersatzmaßnahmen als getrennte Ausschlüsse. |
| `req-bb-all-extend-area-2026` | 4/1 | RL 5; RL 6 | Restlaufzeiterweiterung nur bei höchstens 20 Prozent, mindestens zwei Jahren und Umwelt-/Kontrollbedingungen; Ersatzfall bleibt im Originalkontext. |
| `req-bb-all-force-majeure-2026` | 2/1 | RL 7; RL 8 | Höhere Gewalt: Nachweis und 15 Arbeitstage ab Mitteilungsmöglichkeit; Antragstext mit Werktagen bleibt separater Konflikt. |
| `req-bb-all-funding-type-2026` | 2/0 | RL 5 | 250 EUR je Unternehmen und Jahr; Projektförderung, Festbetrag und Zuschuss, kein mehrfacher Maßnahmendeckel. |
| `req-bb-all-land-reorganisation-2026` | 0/0 | RL 6 | Flurbereinigung und Bodenordnung mit Anpassung bzw. Ende ohne Rückforderung; Flächenfälle von Tierregisterpflichten getrennt. |
| `req-bb-all-late-application-conflict-2026` | 0/0 | Antrag 12; Antrag 15; RL 25 | Verspätungskonflikt 25 Kalendertage versus Antrag 31. Mai bzw. Arbeitstage bleibt ausdrücklich Quellenkontext. |
| `req-bb-all-payment-after-checks-2026` | 0/0 | RL 27 | Jahreserfüllung, geprüfter Nutzungsnachweis und Kontrollen vor Zahlung; früher Mindestbetrag ist zulässiger Verfahrensfall. |
| `req-bb-all-payment-date-2026-2026` | 1/0 | Antrag 12; Antrag 14 | Elektronische Zahlungsantragsfrist 15.05.2026 gilt auch für die ausdrücklich benannten tierbezogenen Maßnahmen. |
| `req-bb-all-plot-records-2026` | 7/2 | RL 4; RL 5 | Einzelschlagdokumentation nur A–G; Dauer- und Weideangaben bedingt. H-Einzeltierregister separat. |
| `req-bb-all-procedure-laws-2026` | 0/0 | RL 27 | Anwendbares Zuwendungsrecht, Datenverarbeitung und jährliche Veröffentlichung bleiben rechtlicher Kontext. |
| `req-bb-all-rechtsgrundlagen-2026` | 0/0 | RL 1; RL 2 | Rechtsgrundlagen und Förderzwecke als Kontext, keine unzulässig aus Zielen abgeleiteten Handlungen. |
| `req-bb-all-reductions-2026` | 0/0 | RL 27; RL 28 | Fördervoraussetzungen versus Verpflichtungsverstöße; höchstes Einzelkriterium, keine Addition. |
| `req-bb-all-revision-2026` | 0/0 | RL 2 | Revisionsklausel und Ende ohne Rückzahlung bei nicht akzeptierter Anpassung als bedingter Kontext. |
| `req-bb-all-rgv-table-2026` | 31/11 | RL 33 | Anhang 3 vollständig: zwölf Kategorien/Zeilen, beide Recheneinheiten, Alters-/Gewichtsgrenzen und alternative Mastwege; Rückwirkung auf FP3110 nur Rechendefinition und ausdrücklich geregelte Schaf-/Ziegenvarianten. |
| `req-bb-all-sanctions-matrix-2026` | 36/0 | RL 29; RL 30; RL 31 | Alle verbundenen Tabellenintervalle und Stufen 0–VI gegen Darstellung geprüft; höchste Kürzung, frühere Wiederholungen und bedingte zusätzliche Konditionalität getrennt. |
| `req-bb-all-transfer-commitment-2026` | 0/0 | RL 6 | Optionale Übertragung von Flächen oder Gesamtbetrieb; Übernahme/Ende, Laufzeitvergleich und Neuantrag nicht als kumulierte Pflicht. |
| `req-bb-all-utilisation-proof-2026` | 2/0 | RL 27 | Nutzungsnachweis mit jeweils einschlägigen Schlag-/Tieraufzeichnungen; keine Schlagdokumentationspflicht allein wegen H. |
| `req-bb-all-validity-2026` | 2/0 | RL 28 | Inkrafttreten 01.01.2026 und Ende 31.12.2029 als Richtliniengeltung, ohne Individualbewilligungsdauer zu behaupten. |
| `req-bb-aukm-2026-common-active-farmer-evidence` | 6/0 | Antrag 25; Antrag 26 | Alle sieben alternativen Aktivkriterien gegen S25/26 geprüft. Nachweise1–3 einmalig,4/7 jährlich und spätestens30.09.,5 nur bei beschriebener Zuständigkeitskonstellation. Gesellschaft selbst statt bloß Gesellschafter versichert nur beim Versicherungsweg. Sämtliche Fakten tragen Bedingungen; andere G/H-Begünstigte bleiben ausdrücklich zulässig. |
| `req-bb-aukm-2026-common-all-land-declaration` | 1/0 | Antrag 15 | Alle landwirtschaftlich genutzten Flächen, förderfähig oder nicht, auch bei H-Antrag angeben. Daraus entsteht keine H-Flächenprämie oder Verfügbarkeitsbedingung für die Tierförderung. |
| `req-bb-aukm-2026-common-animal-stock-application-2026` | 2/0 | Antrag 100 | Bei Tierhaltung voraussichtlicher Durchschnitt01.01.–31.12.2026 in Stück, Spalte6, inklusive Pensionstiere. Pensionsvertrag ODER Liste bei angegebenen Pensionstieren. Keine H6.2-Durchschnittsberechnung über Verpflichtungszeitraum daraus. |
| `req-bb-aukm-2026-common-applicant-identity` | 2/0 | Antrag 21 | Höchstens eine BNR-ZD je Antragstellerperson; mehrfache Registrierungen/Betriebe können Prüfung und Sanktionen wegen künstlicher Voraussetzungen auslösen. Betriebsstätten werden nicht mit mehreren Antragstellerpersonen verwechselt. |
| `req-bb-aukm-2026-common-application-agripv-area` | 6/1 | Antrag 19; Antrag 20 | GewöhnlichePV ausgeschlossen; AgriPV-Ausnahme nur bei üblicher Landwirtschaft/Beweidung und <=15% Verringerung nach DIN SPEC91434:2021-05 kumulativ. Nicht bewirtschaftbare Teile abgrenzen; Hinweispunkt bei beiden beschriebenen Referenzmängeln; Shape-Datei nur sachverhaltsbezogen. Keine Bau-/Anlagepflicht. |
| `req-bb-aukm-2026-common-application-agroforestry-area` | 12/0 | Antrag 18; Antrag 19 | Nur tatsächlich beantragtes Agroforstsystem. Vorrangiger Rohstoff-/Nahrungszweck, zehn ausgeschlossene Gehölze ab2022, sterile Blauglockenbaumhybride zusätzlich ab2025. Streifen mindestens2/zusammen<=40%, verteilte Gehölze50–200/ha als Alternative. Hauptnutzungs-NC, AF, genaue Streifenzeichnung; NC94 nur mit ÖR3-Antrag sonst83; erstmalig+Luftbild nicht erkennbar kumulativ für Hinweispunkt. |
| `req-bb-aukm-2026-common-application-amendments` | 2/0 | Antrag 27 | Allgemeine Änderungsmöglichkeit bis30.09.2026; Sperre nach angekündigter Vor-Ort-Kontrolle oder für kontrolliert beanstandeten Antragsteil. Nicht mit gekoppelten Mutterkuh/Mutterschaf-Fristen verwechselt. |
| `req-bb-aukm-2026-common-application-declarations` | 2/0 | Antrag 107 | Erläuterungen/rechtliche Hinweise bei Abgabe bestätigen und Transparenz-/Datenschutzhinweise beachten. Keine erfundene individuelle Einwilligung oder bereits erfolgte Unterzeichnung. |
| `req-bb-aukm-2026-common-application-electronic` | 2/0 | Antrag 15 | Onlineeingang bei zuständiger Behörde und ausschließliche authega-Anmeldung als Verfahren, keine Behauptung tatsächlich erfolgter Einreichung. |
| `req-bb-aukm-2026-common-application-elp-definition` | 2/0 | Antrag 34 | Nur FP3180-DGL zugeordneter Begriffs-/Registerkontext, GL-ELP und beweidbare traditionelle Fläche. Tierbeispiele keine Pflicht/Assertion. Ausschluss3182 auf beweidetem NC492 gegen zusätzlich gelesenen Antrag85 bestätigt; Quelle34 erteilt keine Ökoförderzusage. |
| `req-bb-aukm-2026-common-application-grassland-emergence` | 9/0 | Antrag 32; Antrag 33; Antrag 34 | Mindestens fünf Jahre bei beschriebenem GoG-Sachverhalt, sechsmalige Beantragung nicht sechsjährige Mindestdauer. ÖR1a pausiert;424↔422/433 unterbricht seit2023. Pfluganzeige nur wenn GoG-Folgeanlage/Zählberücksichtigung gewünscht, binnen einem Monat mit Lage/Größe/Datum. Originalrechnung hinreichender Nachweis, Nicht-GoG-Folgeausnahme; keine Pflug-/Umwandlungspflicht. |
| `req-bb-aukm-2026-common-application-land-definitions` | 4/0 | Antrag 17 | Acker inklusive nutzbarer Brache; DGL nach fünf Jahren außerhalb Fruchtfolge und Pflugruhe; Dauerkulturen mindestens fünf Jahre mit wiederkehrenden Erträgen einschließlich Reb-/Baumschulen/KUP, ohne Weihnachtsbaumkulturen. Definitionskontext erweitert keine F/G-Förderartenliste. |
| `req-bb-aukm-2026-common-application-landscape-elements` | 5/0 | Antrag 17 | Räumlicher Feldblockbezug; kleine Elemente <=500m² und zusammen <=25% Gesamtparzelle; ganzjährige Verfügung beantragter Elemente. Wiederkehrend ertragende Streuobstbäume landwirtschaftliche Fläche, keine Landschaftselemente. Bedingter Kontext, keine zusätzliche Förderung. |
| `req-bb-aukm-2026-common-application-main-crop-definition` | 4/0 | Antrag 31; Antrag 32 | Längste Verweildauer01.06.–15.07.; bisherige Kultur bis Folgesaat, neue ab Saat. Änderung unverzüglich elektronisch, Kontrollsperren. Allgemeine Definition ersetzt keine besondere durchgehende FP3160-Hauptfruchtzeitraumvorgabe. |
| `req-bb-aukm-2026-common-application-noneligible-geometry` | 3/0 | Antrag 18 | Neue dauerhaft nicht förderfähige Sperrflächen geometrisch aus Gesamtparzelle ausschneiden und Hinweispunkt zur Referenzpflege setzen; nicht jede temporäre Nichtantragsfläche dauerhaft sperren. |
| `req-bb-aukm-2026-common-application-record-details` | 4/0 | Antrag 99 | F/G-Schlagkartei ergänzt Nichtanwendung von Dünger/PSM ausdrücklich. NurFP890-Saatgutbelegliste nicht übertragen. Abweichung RL Bäume UND Abstand gegenüber Antrag UND/ODER bleibt beschreibend; Weideangaben auf betrieblichen Bestandsnachweis bezogen. |
| `req-bb-aukm-2026-common-application-toxic-plants-exception` | 6/1 | Antrag 36 | Massenhafter Befall+notwendige Bekämpfung+Verpflichtungskonflikt lösen Ausnahmeantrag beim Pflanzenschutzdienst aus. Erforderlichkeit und Zustimmung untere Naturschutzbehörde kumulativ. Vorherige schriftliche Zustimmung nur Empfehlung; ÖR1a-Ausnahmeausschluss und eigene ÖR1a-Zahlungsfolge getrennt; Ökorecht bleibt maßgeblich. |
| `req-bb-aukm-2026-common-application-withdrawal` | 2/0 | Antrag 27 | Ganze/teilweise Rücknahme grundsätzlich jederzeit, ausdrückliche Kontrollsperren erhalten. Keine15.08.-Sonderfrist aus gekoppelten Tierzahlungen für H. |
| `req-bb-aukm-2026-common-area-application-amendments` | 1/0 | Antrag 27 | Bei bis15.05.2026 eingereichtem Antrag einzelne Parzellen bis31.05.2026 ohne Kürzung nachmelden dürfen. Permission statt Pflicht; nur F/G, keine nachträgliche H-Tieranmeldung daraus. |
| `req-bb-aukm-2026-common-area-year-round` | 2/1 | Antrag 16 | Nur sieben F/G-Varianten. Maßnahmenspezifische Mindestparzellengröße und ganzjährige Fördervoraussetzungen kumulativ; Verfügbarkeit15.05. im vorhandenen gemeinsamen Fakt wiederverwendet. Keine Direktzahlungs-Mindestgröße importiert. |
| `req-bb-aukm-2026-common-artificial-conditions` | 1/0 | Antrag 26 | Kein Zahlungsanspruch bei künstlicher Schaffung für zweckwidrigen Vorteil; bedingte Konsequenz, kein Vorwurf an Antragstellende. |
| `req-bb-aukm-2026-common-beneficiary-transfer-application` | 4/0 | Antrag 97; Antrag 98 | Möglichst1.01./Herbstantrag ist Soll-Hinweis. Erbfolge/Hofübernahme/Rechtsformwechsel im Mai2026 rückwirkend1.01. möglich. Vollständige Übergabe an Person ohne eigene Verpflichtung; Anzeige durch Übergeber und mögliche Forderungen gegen Übernehmer einschließlich früherer Zahlungen. |
| `req-bb-aukm-2026-common-changes-actual-circumstances` | 3/0 | Antrag 26; Antrag 27 | Angaben müssen Realität entsprechen; Veränderungen tatsächlicher/rechtlicher Verhältnisse umgehend melden; Änderungen elektronisch unter jeweiligen Fristen. Drei getrennte Sachverhalte. |
| `req-bb-aukm-2026-common-combination-symbols` | 3/0 | Antrag 98; Antrag 99 | COMMON-03: Verfügbarkeitsmetadaten aktualisiert: Die archivierte XLSX wurde für die bezeichneten Zielbindungen geprüft. Die ursprünglichen Symbolfakten x, ▲ und x) sowie ihre F/G-Zuordnungen bleiben unverändert; offene Querverweise sind ausdrücklich dokumentiert. |
| `req-bb-aukm-2026-common-corporate-group` | 2/0 | Antrag 25 | Unternehmenszugehörigkeit am Einreichungstag nur sofern vorhanden; alle verbundenen Unternehmen unabhängig Rechtsform/Branche mit Namen und jeweiligen Identifikationsnummern. |
| `req-bb-aukm-2026-common-early-termination` | 4/0 | Antrag 98 | Antragjahr2026 wirkt1.01.2026, schließt Zahlungsantrag2026 aus; akzeptable Gründe keine automatische Genehmigung. Rückforderung möglich; bei Fördernehmerwechsel an Person ohne eigene Verpflichtung kein Vorzeitiges-Beenden-Antrag. |
| `req-bb-aukm-2026-common-f-baseline-links` | 1/0 | RL 7 | I6.7: GAB2/7 nur F; als externer Rechtsrahmen, ohne aus Nummern erfundene operative Einzelpflichten. |
| `req-bb-aukm-2026-common-force-majeure-workday-context` | 1/0 | Antrag 39 | Original AntragS39:15Werktage ab Handlungsfähigkeit. Abweichung zu RL15Arbeitstage ist als Quellenkontext erhalten; keine eigene Kalendertags-/Feiertagsberechnung. |
| `req-bb-aukm-2026-common-g-baseline-links` | 1/0 | RL 7 | I6.7: GAB2/7/8 nur G; beide pflanzengenetischen Gegenstände. |
| `req-bb-aukm-2026-common-h-baseline-links` | 1/0 | RL 7 | I6.7: GAB9/10/11 nur H; vier Tiergruppen. |
| `req-bb-aukm-2026-common-individual-animal-register` | 6/0 | RL 4 | Einzeltierpflicht ausschließlich H. Tiernummer, Geburt/Geschlecht/Rasse, datierter Zugang mit gegebenenfalls Vorbesitzer und datierter Abgang mit gegebenenfalls Übernehmer beziehungsweise Verendung; Abschluss31.12. und Vorhalten. Keine Übernahme der Schlagfelder. |
| `req-bb-aukm-2026-common-individual-cooperative-application` | 2/0 | Antrag 96 | AntragS96 nennt3160/3170/3180 ausdrücklich als einzelbetriebliche Anträge auf Kooperationsflächen. Kein Doppelantrag allein daraus, keine garantierte gemeinsame Prämie. |
| `req-bb-aukm-2026-common-inspection-cooperation` | 5/0 | Antrag 38; Antrag 39 | Zutritt zu Geschäfts-/Betriebszeiten, Unterlagen auf Verlangen, Auskünfte/Proben/erforderliche Unterstützung sowie Tierkontrollsicherheit mit passenden Bedingungen. Kontrollverhinderung führt vorbehaltlich höherer Gewalt zur Ablehnung. |
| `req-bb-aukm-2026-common-maintenance-residue-storage` | 1/0 | Antrag 30 | Schnittgut/Aushub aus Pflege angrenzender Gehölze/Gewässer höchstens90 aufeinanderfolgende Tage im Kalenderjahr; zeitliche Definition gegenüber allgemeiner Erzeugnislagerung getrennt. |
| `req-bb-aukm-2026-common-master-data` | 3/0 | Antrag 23; Antrag 24 | Vollständige Quellliste gespeichert. Rechtsformabhängige Identifikationsnummern und ausdrücklich vorhandene/bedingte Personen-, Standort-, Internet- und Vollmachtsangaben bleiben bedingt; Bankangabe eigene Pflicht. Kategorienliste kein Wahlmenü. |
| `req-bb-aukm-2026-common-master-data-correction-and-representatives` | 3/0 | Antrag 24 | Vordruckfehler korrigieren, alle vorhandenen Betriebsstättenregistrierungen einschließlich außerhalb BB/BE, tatsächliche Bevollmächtigte. Bloße Beratung ohne Vollmacht begründet keine Vertretungsbefugnis. |
| `req-bb-aukm-2026-common-monitoring-photo-proof` | 3/0 | Antrag 37; Antrag 38 | Geofotos nur bei tatsächlicher Anforderung geschuldet; dann profil-App exklusiv und Behördenfrist einhalten. Fristversäumnis betrifft geprüfte Voraussetzung. Präventive Fotos nur Erlaubnis, keine allgemeine ÖR5-Kennartenpflicht. |
| `req-bb-aukm-2026-common-non-agricultural-use` | 5/0 | Antrag 28; Antrag 29; Antrag 30 | F/G-Flächen bleiben nur bei hauptsächlicher Landwirtschaft ohne starke Einschränkung förderfähig. >14 aufeinanderfolgende Tage in Vegetations-/Aussaat-Ernteperiode beziehungsweise >21 Tage/Jahr nur Regelbeispiele, keine pauschale Freigabe bis zur Grenze. Drei Tage vorher schriftlich; vorangemeldete Fälle und bezeichnete Wintersport-/Holz-Ausnahmen erhalten. |
| `req-bb-aukm-2026-common-record-form-and-inspection` | 5/0 | Antrag 99; Antrag 100 | Bestandszahlen bei Tierhaltung; allgemeine Zugangs-/Abgangsdaten im F/G-Tierhaltungsfall mit H-Einzelregister getrennt. Elektronische Form ist Erlaubnis. Unterlagen bei Kontrolle vorlegen und Unvollständiges in ZtP-Frist nachreichen;31.12.-Pflicht aus anderen Fakten nicht verdoppelt. |
| `req-bb-aukm-2026-common-regional-application` | 3/0 | Antrag 22 | Flächenantrag nach Belegenheitsprinzip; auswärtiger Sitz möglich. Angaben zu Tierhaltung/Betriebsstätten gesamter Betrieb inklusive außerhalb BB/BE. Der Flächenfakt hat internen Förderflächenscope, der Betriebsdatenfakt gilt auch H; keine Erweiterung des Fördergebiets. |
| `req-bb-aukm-2026-common-soil-interaction` | 2/0 | Antrag 16 | Abdeckungen/Gewächshäuser für sich kein Ausschluss. Ohne tatsächliche Wechselwirkung mit dem Boden nicht förderfähig; Topfkulturen nicht pauschal ausgeschlossen oder freigegeben. Nur F/G-Fläche. |
| `req-bb-aukm-2026-common-submission-completion-and-corrections` | 2/0 | Antrag 106; Antrag 107 | Speichern und Einreichen getrennt; Einreichvorgang endet mit Bestätigung. Bei antragsrelevanten Fehlern weitere korrigierte Formularversion erforderlich; keine Behauptung eines bereits gestellten Antrags. |
| `req-bb-aukm-2026-common-temporary-storage` | 3/0 | Antrag 30 | Landwirtschaftliche Erzeugnisse: bis90 Kalendertage ohne Anzeige weiterhin förderfähig, ab91 Tage nicht förderfähig und NC994 oder996. Nur diese Lagerung, keine Übertragung auf allgemeine Fremdnutzung. |
| `req-bb-aukm-2026-f-aufgelassene-anlagen` | 4/1 | RL 20 | Aufgelassene Anlagen sind ausgeschlossen. Eine Bestandsdichte unter zwei Dritteln des üblichen Ausgangsbestands und fehlende Nachpflanzung bleiben die im Original genannten Kennzeichen unter weiteren möglichen Merkmalen; daraus wird keine abschließende Definition gebildet. |
| `req-bb-aukm-2026-f-baseline-gloez1` | 3/1 | Antrag 40 | Der bedingte DGL-Umwandlungsfall setzt aktuelle Direktzahlungen für die betreffende Fläche und Konditionalität voraus. Die grundsätzliche Genehmigungspflicht und der schriftliche Antrag beim LELF, Referat L2, bleiben diesem Fall zugeordnet. |
| `req-bb-aukm-2026-f-baseline-gloez1-ersatzflaeche` | 5/2 | Antrag 41 | Stellt ein anderer Betrieb die Ersatzfläche bereit, muss er hinsichtlich dieser Fläche der Konditionalität unterliegen. Eine tatsächliche Öko-Zertifizierung oder höchstens zehn Hektar landwirtschaftliche Fläche schließen diesen anderen Betrieb aus; die Regel wird nicht auf sämtliche eigenen Ersatzflächen übertragen. |
| `req-bb-aukm-2026-f-baseline-gloez5-oeko` | 9/3 | Antrag 44 | FP3180-01: Korrigiert: Die Erlaubnis der rauen Winterfurche ist von den Pflichten bei tatsächlicher Wahl getrennt. Der Reihenkulturfall und die 45-cm-Schwelle bleiben unverändert. |
| `req-bb-aukm-2026-f-baseline-gloez7-oeko` | 2/1 | Antrag 50 | Bei Unternehmen im Öko-Kontrollverfahren gilt die Voraussetzung des jährlichen Fruchtwechsels als erfüllt. Daraus wird keine zusätzliche Pflicht zu einer tatsächlich durchgeführten Fruchtfolge abgeleitet. |
| `req-bb-aukm-2026-f-beguenstigte` | 1/0 | RL 20 | Zuwendungsberechtigt sind aktive Betriebsinhaber nach I 3. Die für G und H zusätzlich genannten anderen Begünstigten werden nicht auf F übertragen. |
| `req-bb-aukm-2026-f-berlin` | 1/0 | Antrag 90 | Der Antrag nennt auf Seite 90 die Berliner Förderfähigkeit ausdrücklich. Die gemeinsame BB/BE-Fassung benötigt keine getrennten Berliner Maßnahmendatensätze. |
| `req-bb-aukm-2026-f-bindungsart-acker` | 2/0 | Antrag 90 | 3181 und 3181EP sind getrennte Antragskennzeichen für Grundbindung und Aufstockung. Die EP-Bindung begründet keinen zweiten vollen Fördersatz. |
| `req-bb-aukm-2026-f-bindungsart-beeren-strauchobst` | 3/0 | Antrag 90 | Die Antragskennzeichen lauten 3185 und 3185EP. Wildobst bleibt als zusätzliche Formulierung des Antrags dokumentiert und wird nicht stillschweigend in den Richtlinienwortlaut übernommen. |
| `req-bb-aukm-2026-f-bindungsart-dgl` | 1/0 | Antrag 90 | Dauergrünland wird in beiden Förderphasen mit Bindung 3182 beantragt. Eine EP-Aufstockung ist nicht vorgesehen. |
| `req-bb-aukm-2026-f-bindungsart-gemuese` | 3/0 | Antrag 90 | Die Antragskennzeichen lauten 3183 und 3183EP. Der Antrag nennt darunter auch Erdbeeren, Spargel, Rhabarber sowie Heil- und Gewürzpflanzen. |
| `req-bb-aukm-2026-f-bindungsart-stein-kernobst` | 2/0 | Antrag 90 | Die Antragskennzeichen lauten 3184 und 3184EP. Die zugehörigen Baumschulkulturen sind ausdrücklich eingeschlossen. |
| `req-bb-aukm-2026-f-bindungswechsel-dauerkultur` | 4/1 | Antrag 90 | Beim Wechsel von den Ackerbindungen 3181 oder 3183 zu den Dauerkulturbindungen 3184 oder 3185 ist die Dauerkultur mindestens fünf Jahre beizubehalten. Ein jährlicher Wechsel ist nicht zulässig. |
| `req-bb-aukm-2026-f-bjs` | 3/1 | Antrag 78 | Bei den Bindungen 3181 und 3183 muss die Kultur zuvor bestellt und der Bestand auf der Blüh- oder Bejagungsschneise frühzeitig beerntet werden. Die für FP3326 genannte Ausnahme wird nicht übertragen. |
| `req-bb-aukm-2026-f-ep-antragsbindung` | 4/1 | Antrag 90 | Die Einführung wird bei Acker, Gemüse und den beiden Obstgruppen über Grundbindung und EP-Aufstockung beantragt. Die Aufstockung gilt höchstens zwei Jahre; für Dauergrünland gibt es keine EP-Aufstockung. |
| `req-bb-aukm-2026-f-ertragsanlagen` | 2/0 | RL 20 | Gefördert werden nur geschlossene, tragende Obstbestände, deren Bäume bei Verpflichtungsbeginn vorhanden sind. Diese Voraussetzung betrifft die Dauerkulturen der Bindungen 3184 und 3185. |
| `req-bb-aukm-2026-f-ertragslose-anlagen` | 2/1 | RL 20 | Dauerkulturen ohne Ertrag während des Verpflichtungszeitraums sind ausgeschlossen. Junganlagen von Walnüssen bleiben das Beispiel der Quelle. |
| `req-bb-aukm-2026-f-fp3200-kombinationspflicht` | 3/1 | Antrag 94 | Der allgemeine PDF-Satz verlangt bei einer Kombination die Einhaltung beider Verpflichtungen und ermöglicht den höheren Fördersatz. Die konkrete Zulässigkeit folgt den korrigierten Matrixrelationen nach Nutzungsart und Phase; daraus entsteht keine eigenständige Freigabe für Gemüse. |
| `req-bb-aukm-2026-f-fp880-uebergang` | 2/0 | Antrag 90 | Alle FP880-Verpflichtungen endeten am 31.12.2024; FP3180 wird seit dem Antragsjahr 2025 verwendet. Historische Maßnahmenfassungen bleiben unverändert. |
| `req-bb-aukm-2026-f-fp890-hauptnutzung` | 3/1 | Antrag 80 | Für Ökobetriebe ist im FP890 ausschließlich Bindung 892 vorgesehen; die Hauptnutzungsfläche trägt Bindung 3181. Hauptnutzungsfläche und Nebennutzungsstreifen bleiben getrennte Flächenbezüge. |
| `req-bb-aukm-2026-f-gegenstand-acker` | 1/0 | RL 20 | Fördergegenstand F 2.1 betrifft Ackerland und ist ausschließlich der Bindung 3181 zugeordnet. |
| `req-bb-aukm-2026-f-gegenstand-beeren-strauchobst` | 1/0 | RL 20 | Fördergegenstand F 2.5 umfasst Beeren- und Strauchobst einschließlich der zugehörigen Baumschulkulturen. Die Zuordnung ist auf Bindung 3185 begrenzt; Wildobst wird dem Richtlinienwortlaut nicht hinzugefügt. |
| `req-bb-aukm-2026-f-gegenstand-dgl` | 1/0 | RL 20 | Fördergegenstand F 2.2 betrifft Dauergrünland und ist ausschließlich der Bindung 3182 zugeordnet. |
| `req-bb-aukm-2026-f-gegenstand-gemuese` | 1/0 | RL 20 | Fördergegenstand F 2.3 betrifft den Gemüseanbau und ist ausschließlich der Bindung 3183 zugeordnet. |
| `req-bb-aukm-2026-f-gegenstand-stein-kernobst` | 1/0 | RL 20 | Fördergegenstand F 2.4 umfasst Stein- und Kernobst einschließlich der zugehörigen Baumschulkulturen. Die Zuordnung ist auf Bindung 3184 begrenzt. |
| `req-bb-aukm-2026-f-gehoelzerhalt` | 6/3 | RL 20; RL 21 | Gehölze dürfen nur entfernt werden, wenn sie abgestorben oder erkrankt sind. Der Ersatz ist im aktuellen oder spätestens im folgenden Kalenderjahr erforderlich; daraus wird keine pauschale Frist von zwölf Monaten gebildet. |
| `req-bb-aukm-2026-f-gesamtbetrieb` | 1/0 | RL 19 | Die ökologische Bewirtschaftung nach Verordnung (EU) 2018/848 gilt für den gesamten Betrieb und nicht nur für einzelne beantragte Flächen. |
| `req-bb-aukm-2026-f-gloez4-kombination` | 2/1 | Antrag 90 | Die Quelle nennt eine pauschale Kürzung im Zusammenhang mit GLÖZ 4. Ein dort nicht bezifferter Kürzungsbetrag wird nicht ergänzt. |
| `req-bb-aukm-2026-f-jaehrliche-beerntung` | 3/1 | RL 20 | Die beantragten Flächen sind jährlich zu beernten; Dauergrünland darf alternativ durch Beweidung genutzt werden. Die Ausnahmeregel knüpft an die tatsächlich gewählte Beweidungsalternative an und unterstellt keine Beweidung eines individuellen Betriebs. |
| `req-bb-aukm-2026-f-kombinationsbeispiel-bindungskonflikt` | 0/0 | Antrag 94; Antrag 99 | Das Beispiel auf Antragsseite 99 nennt im Zusammenhang mit FP3210 die Bindung 3114; die Programmliste auf Seite 94 nennt 3214. Beide Originalformulierungen bleiben erhalten, ohne einen vermuteten Druckfehler zu korrigieren. |
| `req-bb-aukm-2026-f-kontrollverfahren` | 2/1 | RL 20 | Das Kontrollverfahren umfasst alle Produktionseinheiten des Betriebs. Die ausdrücklichen Ausnahmen für Algen- und Aquakulturerzeugnisse sowie Imkerei bleiben erhalten. |
| `req-bb-aukm-2026-f-oe1-keine-zahlung` | 4/2 | Antrag 90; Antrag 91; RL 21 | Der Ausschluss der Ökoförderung bei ÖR 1a oder 1b betrifft die jeweiligen Flächen und nicht den gesamten Betrieb. Die ausdrücklich genannten Verpflichtungsbindungen 3181* beziehungsweise 3181EP* bleiben ohne Ökozahlung bestehen. |
| `req-bb-aukm-2026-f-oe1c-kombination` | 2/1 | Antrag 91 | Bei ÖR 1c bleibt die volle Ökoprämie auf den betreffenden Dauerkulturflächen bestehen. Diese Aussage wird nicht auf die anders geregelten ÖR 1a und 1b übertragen. |
| `req-bb-aukm-2026-f-oe1d-kombination` | 2/1 | Antrag 91 | Bei ÖR 1d bleibt die volle Ökoprämie auf dem betreffenden Dauergrünland bestehen. |
| `req-bb-aukm-2026-f-oe2-kombination` | 2/1 | Antrag 91 | Bei ÖR 2 bleibt die volle Ökoprämie auf den betreffenden Ackerflächen bestehen. Eine Zuordnung zu Dauergrünland oder Dauerkulturen wird daraus nicht abgeleitet. |
| `req-bb-aukm-2026-f-oe3-kombination` | 2/1 | Antrag 91 | Bei ÖR 3 bleibt die volle Ökoprämie auf den einschlägigen Acker- oder Dauergrünlandflächen bestehen. Ein pauschaler Dauerkulturbezug wird nicht ergänzt. |
| `req-bb-aukm-2026-f-oe4-abzug` | 2/1 | RL 22 | Die Kürzung um 50 EUR je Hektar und Jahr betrifft ausschließlich das geförderte Dauergrünland der Bindung 3182. Sie wird nicht auf andere Nutzungsarten übertragen. |
| `req-bb-aukm-2026-f-oe5-kombination` | 2/1 | Antrag 91 | Bei ÖR 5 bleibt die volle Ökoprämie auf dem betreffenden Dauergrünland bestehen. |
| `req-bb-aukm-2026-f-oe6-abzug` | 5/2 | Antrag 70; Antrag 71; RL 22 | Abgezogen wird der jeweils einschlägige, tatsächlich gezahlte ÖR-6-Betrag auf den betreffenden Acker- oder Dauerkulturflächen. Kann ÖR 6 nicht gezahlt werden, bleibt die volle FP3180-Prämie erhalten. |
| `req-bb-aukm-2026-f-oe6-geplante-stufen` | 2/0 | Antrag 71 | Die geplanten ÖR-6-Sätze betragen 150 EUR je Hektar für die bezeichneten Sommerkulturen, Feldgemüse und alle Dauerkulturen sowie 50 EUR je Hektar für Gras, andere Grünfutterpflanzen und die bezeichneten Ackerfutterleguminosen. Dies sind keine garantierten FP3180-Grundzahlungen. |
| `req-bb-aukm-2026-f-oe6-scope-hinweis` | 0/0 | Antrag 70; Antrag 91 | Die pauschale Formulierung zum gesamten Betrieb auf Antragsseite 91 bleibt gegenüber den detaillierten Einzelflächenregelungen auf den Seiten 70 und 71 abgegrenzt. Daraus wird keine zusätzliche gesamtbetriebliche Pflicht zur Teilnahme an ÖR 6 abgeleitet. |
| `req-bb-aukm-2026-f-oe7-kombination` | 2/1 | Antrag 91 | Bei ÖR 7 bleibt die volle Ökoprämie auf den betreffenden förderfähigen Flächen bestehen. |
| `req-bb-aukm-2026-f-schnitt` | 2/1 | RL 20 | Der Schnitt erfolgt nach Erfordernis jährlich, mindestens aber jedes zweite Jahr. Die Verpflichtung gilt für die bezeichneten geschlossenen Obstbestände der Dauerkulturen. |
| `req-bb-aukm-2026-f-schnittqualifikation` | 1/0 | Antrag 91; RL 22 | Für die Personen, die den Pflegeschnitt ausführen, ist fachliche Qualifikation nachzuweisen. Berufsausbildung und Schnittkurs sind Beispiele und keine kumulativ verlangten Nachweise. |
| `req-bb-aukm-2026-f-tk-antragsbezug` | 1/0 | Antrag 91 | 3180TK ist die Antragsbindung für den Transaktionskostenzuschuss bei Einführung und Beibehaltung. Daraus entsteht kein zusätzlicher zweiter Höchstbetrag. |
| `req-bb-aukm-2026-f-transaktionskosten` | 3/1 | RL 20; RL 21 | Der Zuschuss beträgt 40 EUR je Hektar und Jahr mit einem gemeinsamen gesamtbetrieblichen Höchstbetrag von 600 EUR je Unternehmen und Jahr. Die genannten Arbeitszeitbereiche begründen keine zusätzliche Schulungspflicht. |
| `req-bb-aukm-2026-f-umstellungsnachweis-antrag` | 5/1 | Antrag 91 | In der Umstellung kann der Kontrollvertrag oder ein vorhandenes Auswerteschreiben verwendet werden. Die Nachweise werden nicht kumulativ verlangt; der im Antrag bezeichnete Berichtszeitraum ist der 01.01. bis 31.12.2026. |
| `req-bb-aukm-2026-f-vns-keine-zahlung` | 7/3 | Antrag 100; Antrag 101 | Für die bezeichneten Vertragsnaturschutzflächen mit NC560 auf Ackerland beziehungsweise NC886 auf Dauergrünland wird keine Ökoprämie gezahlt. Die jeweiligen Verpflichtungsbindungen 3181*, 3181EP* oder 3182* bleiben bestehen; der Ausschluss wird nicht auf den gesamten Betrieb erweitert. |
| `req-bb-aukm-2026-f-zahlung-beibehaltung` | 6/5 | RL 21 | Die Beibehaltungssätze von 220, 210, 490, 994 und 830 EUR je Hektar und Jahr bleiben den fünf Nutzungsarten zugeordnet. Die Formulierung nach den ersten beiden Verpflichtungsjahren folgt der Richtlinie; keine zusätzliche volle Einführungsprämie wird addiert. |
| `req-bb-aukm-2026-f-zahlung-einfuehrung` | 7/5 | RL 21 | Die fünf kulturbezogenen Einführungssätze gelten jährlich in den ersten beiden Verpflichtungsjahren. Die Betragsfakten sind über applies_to jeweils auf die passende Bindung 3181 bis 3185 begrenzt. |
| `req-bb-aukm-2026-f-zertifikat` | 7/3 | RL 20 | Die Zertifikate müssen den Verpflichtungszeitraum lückenlos abdecken. Für Unternehmen in Umstellung bleibt der zulässige anderweitige Teilnahmenachweis berücksichtigt; seine Verwendung wird nicht als förderschädliche Zertifikatsunterbrechung behandelt. |
| `req-bb-aukm-2026-f-zweck` | 0/0 | RL 19 | Die beschriebenen Ziele und Wirkungen bleiben Quellenkontext. Daraus werden keine zusätzlichen Klima-, Wasser- oder Tierwohlpflichten abgeleitet. |
| `req-bb-aukm-2026-g-advice-proof-once` | 4/0 | Antrag 89 | Beratungsbestätigung einmalig im ersten Verpflichtungsjahr für dreijährigen Verpflichtungszeitraum; beide G-Maßnahmen, nicht jährlich. |
| `req-bb-aukm-2026-g-ann2-contacts` | 0/0 | RL 32 | Anhang-2-Ansprechpartner als Quellenkontext, keine private Teilnahmebedingung daraus abgeleitet. |
| `req-bb-aukm-2026-g-ann2-cross-pollination` | 1/0 | RL 32 | Andere Fremdbefruchter: analoge Abstände der Saatgutverordnung als externe Norm, keine erfundenen kulturspezifischen Werte. |
| `req-bb-aukm-2026-g-ann2-distance-area` | 3/1 | RL 32 | Anerkennungsanforderung auf beantragter Fläche; bei Flächen über 1 ha genügen spezifische Abstände auf mindestens 1 ha. Dieser Anerkennungsfall bleibt neben der gesonderten <1-ha-je-Sorte-Zuschlagsschwelle bestehen. |
| `req-bb-aukm-2026-g-ann2-distance-barley` | 2/1 | RL 32 | Gerste: 20 m zu anderen Zeiligkeiten; nicht pauschal jede andere Gerstensorte. |
| `req-bb-aukm-2026-g-ann2-distance-emmer` | 2/1 | RL 32 | Emmer: 20 m zu Weizen und Dinkel. |
| `req-bb-aukm-2026-g-ann2-distance-rye` | 2/1 | RL 32 | Roggen: 250 m zu anderen Roggensorten; Bedingung auf passende Kultur und Zuschlagsanerkennung begrenzt. |
| `req-bb-aukm-2026-g-ann2-distance-spelt` | 2/1 | RL 32 | Dinkel: 20 m zu Weizen und Emmer. |
| `req-bb-aukm-2026-g-ann2-distance-wheat` | 2/1 | RL 32 | Weizen: 20 m zu Dinkel und Emmer. |
| `req-bb-aukm-2026-g-ann2-quality-ergot` | 1/0 | RL 32 | Mutterkorn je 150 m²: höchstens 20 befallene Ähren. |
| `req-bb-aukm-2026-g-ann2-quality-hard-to-separate` | 1/0 | RL 32 | Hirse/Phacelia/Kornblume/Rettich zusammen höchstens 90 schwer trennbare Pflanzen, kein Einzelhöchstwert je Art. |
| `req-bb-aukm-2026-g-ann2-quality-knotweed` | 1/0 | RL 32 | Buchweizen: höchstens 50 Knöterichpflanzen je Prüffläche nach Anhang 2. |
| `req-bb-aukm-2026-g-ann2-quality-other-cereals` | 1/0 | RL 32 | Feldbestandsprüfung je 150 m²: höchstens 10 Pflanzen anderer Getreidearten. |
| `req-bb-aukm-2026-g-ann2-quality-smut` | 1/0 | RL 32 | Brandkrankheiten je 150 m²: höchstens 5 befallene Ähren. |
| `req-bb-aukm-2026-g-ann2-quality-wild-oats` | 3/2 | RL 32 | Flughafer je 150 m²: höchstens 2 Pflanzen, in Haferbeständen 0; Kulturbedingung über zwei if-Regeln korrekt. |
| `req-bb-aukm-2026-g-ann2-self-pollination` | 2/0 | RL 32 | Sonstige Selbstbefruchter: durchgehender Trennstreifen 40 cm genügt; keine strengere Ausschlussregel erfunden. |
| `req-bb-aukm-2026-g-application-supporting-documents` | 5/0 | Antrag 89 | Rechnungen, Beratungsbestätigungen, Baumschullieferscheine/Pflanzpläne und Kulturangaben mit jeweiligem Fallbezug erfasst; keine pauschale jährliche Beratungspflicht. |
| `req-bb-aukm-2026-g-beneficiaries` | 2/1 | RL 22 | Aktive Betriebsinhaber nach I3 oder andere Begünstigte mit freiwilligen Bewirtschaftungsverpflichtungen als echte Alternativen geprüft; any-Regel, keine universelle Aktivlandwirtpflicht. Öffentliche Beteiligung im gesonderten gemeinsamen G/H-Requirement. |
| `req-bb-aukm-2026-g-berlin` | 1/0 | RL 22 | Explizite Geltung auch für Berlin; keine getrennte Berliner Maßnahme erzeugt. |
| `req-bb-aukm-2026-g-binding-3161` | 3/0 | Antrag 88 | Bindung 3161, 158 Euro/ha und Saat-/Pflanzgut einschließlich Mischungen konsistent. |
| `req-bb-aukm-2026-g-binding-3161a` | 4/0 | Antrag 88 | Bindung 3161A mit originalem 85 Euro/Hektar-Wortlaut als Quellenabweichung; normierter Satz bleibt 85 Euro/Sorte. Zweck- und Arbeitsaufwandbeschreibungen nicht als zusätzliche Zahlung. |
| `req-bb-aukm-2026-g-binding-3162` | 1/0 | Antrag 88 | Bindung 3162 für Pflege und Unterhaltung der Ressourcen in Dauerkulturen. |
| `req-bb-aukm-2026-g-drusch-cultivation` | 2/0 | RL 22 | Anbau von Saat-/Pflanzgut einschließlich Mischungen; Bindung auf Ackerfläche getrennt erfasst. |
| `req-bb-aukm-2026-g-drusch-payment` | 1/0 | RL 23 | 158 Euro je Hektar/Jahr nach G 5 a; Bezugsfläche, Zeitraum und Grundprämie geprüft. |
| `req-bb-aukm-2026-g-field-inspection` | 2/0 | RL 23 | Druschkulturen: Feldbestandsprüfung LELF Referat L3 in Anlehnung an Saatgutverkehrsgesetz; keine Pflicht bei Dauerkulturen erfunden. |
| `req-bb-aukm-2026-g-funded-area-caps` | 3/2 | RL 23 | 10 ha je Sorte/Betrieb, bei Getreide 20 ha; Förderhöchstfläche, keine Mindestfläche oder Anbauverbotsgrenze; zwei bedingte Regeln. |
| `req-bb-aukm-2026-g-harvestable-stand` | 2/0 | Antrag 89 | Begutachtung erntefähiger Feldbestand; Druschkontext mit Bewertungsbedingung erhalten. |
| `req-bb-aukm-2026-g-land-use` | 2/0 | RL 23 | Ackerland 3161/3161A und Dauerkulturen 3162 über faktinterne applies_to getrennt. |
| `req-bb-aukm-2026-g-main-crop-period` | 2/0 | Antrag 89 | Hauptkulturzeit 1. Juni bis 15. Juli für den Drusch-Feldbestand; zeitlicher Scope kontrolliert. |
| `req-bb-aukm-2026-g-muencheberg-advice` | 2/0 | RL 23 | Beratung der Lehr- und Versuchsanstalt für Gartenbau und Arboristik, Müncheberg, für Dauerkulturen; empfohlene Maßnahmen erhalten. |
| `req-bb-aukm-2026-g-payment-application-list` | 4/0 | Antrag 89 | Jährliche Sorten-/Artenliste, Saatgutherkunft, Anbauumfang und Flächenbezug über zusätzliche Angaben FP3160; unabhängig vom nur einmaligen Beratungsnachweis. |
| `req-bb-aukm-2026-g-permanent-maintenance` | 1/0 | RL 22 | Pflege/Unterhaltung pflanzengenetischer Ressourcen in Dauerkulturen; keine Neuanlage- oder traditionelle-Streuobst-Pflicht hinzugefügt. |
| `req-bb-aukm-2026-g-permanent-payment` | 1/0 | RL 23 | 540 Euro je Hektar/Jahr nach G 5 c; nur Dauerkulturen. |
| `req-bb-aukm-2026-g-permanent-planting-plan` | 2/0 | RL 23 | Pflanzplan mit genauem Standort der Sorten sowie Beschriftung der Pflanzen/Bestände; nur Dauerkulturen. |
| `req-bb-aukm-2026-g-purpose` | 0/0 | RL 22 | Förderzweck und BLE-Kontext als source_context; keine eigenständige Handlung aus dem Zweck konstruiert. |
| `req-bb-aukm-2026-g-red-list` | 1/0 | RL 22; RL 23 | Rote Liste der gefährdeten einheimischen Nutzpflanzen als externe Sortenabgrenzung erhalten; keine eigene vollständige Sortenliste behauptet. |
| `req-bb-aukm-2026-g-small-lot-bonus-recovery` | 2/1 | RL 23 | Ausbleibender Bonus bei nicht erfülltem Abstandskriterium im Einzeljahr und Rückforderungsverzicht für Vorjahre; nicht auf alle Förderverstöße erweitert. |
| `req-bb-aukm-2026-g-small-lot-distance-approval` | 3/1 | RL 23 | Zuschlag setzt Einhaltung der spezifischen Mindestabstände und Anerkennung L3 voraus; bedingte Geltung auf Zuschlagsfall begrenzt. |
| `req-bb-aukm-2026-g-small-lot-limits` | 2/0 | RL 23 | Anbaufläche je Sorte kleiner 1 ha, maximal 400 Euro je Betrieb/Jahr; keine Umdeutung zu 400 Euro je Sorte. |
| `req-bb-aukm-2026-g-small-lot-payment` | 1/0 | RL 23 | 85 Euro je Sorte/Jahr nach G 5 b; die Hektarabweichung des Antragshefts bleibt separat. |
| `req-bb-aukm-2026-g-small-lot-purpose` | 0/0 | RL 22 | Mehraufwand kleiner Partien als Zweck des Zuschlags, keine zusätzliche eigenständige Maßnahme. |
| `req-bb-aukm-2026-g-support-crops` | 1/0 | Antrag 89 | Stützfrüchte nur sofern erforderlich, kein universeller Anbauzwang. |
| `req-bb-aukm-2026-g-unavoidable-reduction` | 4/1 | RL 23; RL 24 | Unverschuldete Flächen-/Sortenunterschreitung aus Saatgutmangel oder anderen Gründen in G 2.1: tatsächlich bewirtschaftete Flächen/Sorten als Zahlungsgrundlage und Verzicht auf Rückforderung zuvor erbrachter Leistungen; nicht auf G 2.3 ausgedehnt. |
| `req-bb-aukm-2026-g-variety-origin` | 2/0 | RL 23 | Nachweis der Sortenherkunft und Bestätigung durch zuständige Behörde getrennt; nur Drusch. |
| `req-bb-aukm-2026-g-vern-advice` | 2/0 | RL 23 | VERN-Beratung und empfohlene Maßnahmen für Druschkulturen; keine Übertragung auf die Dauerkulturenberatung. |
| `req-bb-aukm-2026-gh-public-participation` | 2/0 | RL 23; RL 24 | Wortgleiche G3.2/H3.2 gemeinsam gespeichert: öffentlich-rechtliche juristische Personen ausgeschlossen; Grenze >25 Prozent nur bei juristischen Personen des Privatrechts/Personengesellschaften. Zwei Fakten mit getrenntem Unternehmensscope; alle sechs Maßnahmen, keine FP3180-Zuordnung. |
| `req-bb-aukm-2026-h-beneficiaries` | 2/1 | RL 24 | Aktive Betriebsinhaber nach I3 oder andere Tierhalter, soweit Landbewirtschafter, als Alternativen geprüft; keine Pflicht beide Rollen zugleich zu erfüllen. Öffentliche Beteiligung im gesonderten gemeinsamen G/H-Requirement. |
| `req-bb-aukm-2026-h-binding-pferde` | 1/0 | Antrag 89 | 3174 = Pferde, 384 Euro/GVE. |
| `req-bb-aukm-2026-h-binding-provision` | 3/0 | Antrag 89 | 3175 unselbständiger Zuschlag; Original 240 Euro/Hektar und Bereitstellung von Embryonen/Sperma als zwei gesonderte Abweichungen zur RL dokumentiert. |
| `req-bb-aukm-2026-h-binding-rinder` | 1/0 | Antrag 89 | 3171 = Rinder, 480 Euro/GVE; Bestandsgruppenidentität geprüft. |
| `req-bb-aukm-2026-h-binding-schafe-ziegen` | 1/0 | Antrag 89 | 3172 = Schafe/Ziegen, 384 Euro/GVE; keine zusätzliche Alters-/Geschlechtsklasse. |
| `req-bb-aukm-2026-h-binding-schweine` | 2/0 | Antrag 89 | 3173 = Schweine; 480 Euro/Hektar bleibt originaler Quellenkonflikt und wird nicht in normierte Zahlung übernommen. |
| `req-bb-aukm-2026-h-breed-setting` | 1/0 | Antrag 89; RL 24 | Förderfähige Rassen durch zuständiges Ministerium festgelegt; keine Erweiterung aus Anhang 3. |
| `req-bb-aukm-2026-h-breeds-pferde` | 1/0 | Antrag 89; RL 24; RL 25 | Rheinisch Deutsches Kaltblut, keine Esel/Ponys aus Umrechnungstabelle als zusätzlich förderfähig abgeleitet. |
| `req-bb-aukm-2026-h-breeds-rinder` | 1/0 | Antrag 89; RL 24; RL 25 | Einzige Rinderrasse Deutsches Schwarzbuntes Niederungsrind in RL und Antrag übereinstimmend. |
| `req-bb-aukm-2026-h-breeds-schafe-ziegen` | 1/0 | Antrag 89; RL 24; RL 25 | Sechs Rassen einzeln geprüft: Skudden, Merinofleischschaf, Ostfriesisches Milchschaf, Deutsche Weiße Edelziege, Thüringer Waldziege, Pommersches Landschaf. |
| `req-bb-aukm-2026-h-breeds-schweine` | 1/0 | Antrag 89; RL 24; RL 25 | Fünf Rassen einzeln geprüft: Deutsches Edelschwein, Deutsche Landrasse, Deutsches Sattelschwein, Rotbuntes Husumer Schwein, Leicoma. |
| `req-bb-aukm-2026-h-death-notice` | 1/0 | Antrag 90 | Natürlicher dauerhafter Abgang durch Krankheit oder unverschuldeten Unfall der Bewilligungsbehörde mitteilen; keine erfundene Zehntagesfrist. |
| `req-bb-aukm-2026-h-genbank-readiness` | 1/0 | RL 25 | Bereitschaft auf Anfrage für nationale Genbank; abweichend vom tatsächlichen Bereitstellungstatbestand für Zuschlag. |
| `req-bb-aukm-2026-h-herdbook` | 3/0 | Antrag 89; RL 24; RL 25 | Zuchtbucheintrag, jährlicher Nachweis und Bestätigung anerkannter Züchtervereinigung getrennt kontrolliert. |
| `req-bb-aukm-2026-h-object` | 1/0 | Antrag 89; RL 24 | Zucht und Haltung im Erhaltungszuchtprogramm; nicht allein Zuchtbuch oder Tierhaltung ohne Programm. |
| `req-bb-aukm-2026-h-payment-basis` | 1/0 | RL 25 | Anzahl gehaltener förderfähiger Tiere, Umrechnung nach Anhang 3; keine Förderfähigkeit sämtlicher Tabellenkategorien. |
| `req-bb-aukm-2026-h-payment-pferde` | 1/0 | RL 25 | 384 Euro/GVE/Jahr nur förderfähige gehaltene Pferde. |
| `req-bb-aukm-2026-h-payment-provision` | 2/1 | RL 25 | 240 Euro/GVE zusätzlich ausschließlich für tatsächliche Bereitstellung von Tieren zur Gewinnung von Sperma und/oder Embryonen für das Zuchtprogramm. Keine automatische Zahlung aus Genbankbereitschaft und keine Verdopplung bei beiden Materialien. |
| `req-bb-aukm-2026-h-payment-rinder` | 1/0 | RL 25 | 480 Euro/GVE/Jahr nur förderfähige gehaltene Rinder; Einheit im kombinierten Faktwert und Scope kontrolliert. |
| `req-bb-aukm-2026-h-payment-schafe-ziegen` | 1/0 | RL 25 | 384 Euro/GVE/Jahr nur förderfähige gehaltene Schafe/Ziegen. |
| `req-bb-aukm-2026-h-payment-schweine` | 1/0 | RL 25 | 480 Euro/GVE/Jahr nach RL; Antragsheft 480 Euro/Hektar separat dokumentiert. |
| `req-bb-aukm-2026-h-programme-conditions` | 1/0 | Antrag 90; RL 25 | Einhaltung der Bestimmungen des Erhaltungszuchtprogramms als externe Bedingung erhalten. |
| `req-bb-aukm-2026-h-programme-proof` | 1/0 | Antrag 90; RL 25 | Jährliche Bestätigung Teilnahme am Erhaltungszuchtprogramm, auch Antragsheft S90. |
| `req-bb-aukm-2026-h-purpose` | 2/0 | RL 24 | Zweck Erhaltung genetischer Vielfalt/gefährdeter Rassen als Definitionen ohne zusätzliche Leistungsvoraussetzung. |
| `req-bb-aukm-2026-h-regions` | 1/0 | Antrag 89; RL 24 | Für Brandenburg festgelegte Rassen ausdrücklich ebenfalls in Berlin förderfähig. |
| `req-bb-aukm-2026-h-replacement-limit` | 2/1 | Antrag 90 | Kein Ersatz innerhalb eines halben Jahres nach Abgang: keine Förderung für Tier/Ersatztier; keine Harmonisierung mit Verpflichtungsdurchschnitt. |
| `req-bb-aukm-2026-h-replacement-notice` | 1/0 | Antrag 90 | Ersatztiere gesondert melden; nicht aus der bloßen Abgangsmeldung abgeleitet. |
| `req-bb-aukm-2026-h-stock-reduction` | 3/1 | RL 25 | Unverschuldete Verringerung gegenüber bewilligtem Tierbestand: Durchschnitt während Verpflichtungszeitraum und Rückforderungsverzicht für erbrachte Leistungen; eigenständige if-Regel. |

## 7. Relationsprüfliste und Zellverzeichnis

100 zielbezogene Ergebnisrelationen sind im JSON einzeln mit Richtung, Typ, Scope, Varianten, Zahlungsmodus und Quellen aufgeführt. Darunter sind alle 59 ursprünglichen neuen Relationen und die acht bereits vorhandenen Zielverweise.

Die sieben Arbeitsblätter wurden für die Zielbindungen über 8172 Rohpositionen untersucht. Das vollständige relevante Verzeichnis enthält **5118 eindeutige Zellpositionen** einschließlich Überschriften, Legenden, Leerfeldern und Formatverweisen. Stile/Legenden werden einmal referenziert; verbundene Zellen und tatsächliche XML-Präsenz bleiben unterscheidbar.

| Relations-ID | Typ / Reichweite | Beleg / Ergebnis |
|---|---|---|
| `rel-bb-2026-f3180-acker-fp3203` | combinable / same_area | Kombi AUKM_AUKM!R56, R61, BB20, BG20; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-fp3203-einfuehrung-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!R56, BB20; ergänzt |
| `rel-bb-2026-f3180-acker-fp3230-betriebsausschluss` | incompatible / same_holding | Kombi AUKM_AUKM!W56, W61, BB25, BG25; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-fp40` | combinable / same_area | AUKM_FP 40_Natura2000!R55, R60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-fp40-einfuehrung-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!R55; ergänzt |
| `rel-bb-2026-f3180-acker-fp880-nachfolge` | successor / program_transition | PDF: a-bb-2026-f3180-39028cb2ce1ebd2e; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-fp890-892` | combinable / main_and_secondary_area | PDF: a-bb-2026-f3180-aab068ccff2683e7; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer1a-zahlungsausschluss` | incompatible / same_area_payment | AUKM u FP 40_NATURA2000 m ÖR!D55, D60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer1b-zahlungsausschluss` | incompatible / same_area_payment | AUKM u FP 40_NATURA2000 m ÖR!E55, E60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer2` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!H55, H60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer3` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!I55, I60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer6` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!L55, L60; geprüft/präzisiert |
| `rel-bb-2026-f3180-acker-oer7` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!M55, M60; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-fp3230-betriebsausschluss` | incompatible / same_holding | Kombi AUKM_AUKM!W60, W65, BF25, BK25; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-fp40` | combinable / same_area | AUKM_FP 40_Natura2000!S59, S64; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-fp40-einfuehrung-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!S59; ergänzt |
| `rel-bb-2026-f3180-beeren-strauchobst-fp880-nachfolge` | successor / program_transition | PDF: a-bb-2026-f3180-39028cb2ce1ebd2e; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-oer1c` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!F59, F64; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-oer6` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!L59, L64; geprüft/präzisiert |
| `rel-bb-2026-f3180-beeren-strauchobst-oer7` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!M59, M64; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-elp-nc492-ausschluss` | incompatible / same_area | PDF: a-bb-2026-5b081acf7ff1bc9ae6; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3050-12z13z14z` | incompatible / same_area | AUKM_FP 40_Natura2000!E56:G56, E61:G61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3050-spaete-mahd` | combinable / same_area | AUKM_FP 40_Natura2000!H56:I56, H61:I61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3110-3111a3111c-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AA57, AC57, AA62, AC62, BC29, BC31, BH29, BH31; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3110-erlaubte-aufsattelung` | combinable / same_area | Kombi AUKM_AUKM!AB57, AD57:AH57, AB62, AD62:AH62, BC30, BC32:BC36, BH30, BH32:BH36; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3130-aufsattelung` | combinable / same_area | Kombi AUKM_AUKM!H57:L57, N57, H62:L62, N62, BC10:BC14, BC16, BH10:BH14, BH16; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3201` | combinable / same_area | Kombi AUKM_AUKM!P57, P62, BC18, BH18; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3202-aufsattelung` | combinable / same_area | Kombi AUKM_AUKM!Q57, Q62, BC19, BH19; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp3230-betriebsausschluss` | incompatible / same_holding | Kombi AUKM_AUKM!W57, W62, BC25, BH25; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-fp880-nachfolge` | successor / program_transition | PDF: a-bb-2026-f3180-39028cb2ce1ebd2e; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-oer1d` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!G56, G61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-oer3` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!I56, I61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-oer4` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!J56, J61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-oer5` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!K56, K61; geprüft/präzisiert |
| `rel-bb-2026-f3180-dgl-oer7` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!M56, M61; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-fp3203` | incompatible / same_area | Kombi AUKM_AUKM!R58, R63, BD20, BI20; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-fp3230-betriebsausschluss` | incompatible / same_holding | Kombi AUKM_AUKM!W58, W63, BD25, BI25; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-fp40` | incompatible / same_area | AUKM_FP 40_Natura2000!R57, R62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-fp880-nachfolge` | successor / program_transition | PDF: a-bb-2026-f3180-39028cb2ce1ebd2e; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer1a-zahlungsausschluss` | incompatible / same_area_payment | AUKM u FP 40_NATURA2000 m ÖR!D57, D62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer1b-zahlungsausschluss` | incompatible / same_area_payment | AUKM u FP 40_NATURA2000 m ÖR!E57, E62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer2` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!H57, H62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer3` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!I57, I62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer6` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!L57, L62; geprüft/präzisiert |
| `rel-bb-2026-f3180-gemuese-oer7` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!M57, M62; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-fp3230-betriebsausschluss` | incompatible / same_holding | Kombi AUKM_AUKM!W59, W64, BE25, BJ25; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-fp40` | combinable / same_area | AUKM_FP 40_Natura2000!S58, S63; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-fp40-einfuehrung-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!S58; ergänzt |
| `rel-bb-2026-f3180-stein-kernobst-fp880-nachfolge` | successor / program_transition | PDF: a-bb-2026-f3180-39028cb2ce1ebd2e; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-oer1c` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!F58, F63; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-oer6` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!L58, L63; geprüft/präzisiert |
| `rel-bb-2026-f3180-stein-kernobst-oer7` | combinable / same_area | AUKM u FP 40_NATURA2000 m ÖR!M58, M63; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3160-dauerkulturen-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3160-druschkulturen-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3170-pferde-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3170-rinder-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3170-schafe-ziegen-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3170-schweine-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3180-acker-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3180-beeren-strauchobst-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3180-dgl-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3180-gemuese-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-2026-cooperative-3180-stein-kernobst-2026` | combinable / same_operation | PDF: a-bb-fgh-2026-4e9edb31ca1c16fa5978; geprüft/präzisiert |
| `rel-bb-fgh-xlsx-2026-3161-fp3050-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!D52:P52; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp3110-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!Z53:AH53, AY28:AY36; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp3120-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AJ53:AM53, AY38:AY41; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp3150-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AW53, AY51; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp3210-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AO53:AU53, AY43:AY49; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp3230-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!W53, AY25; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-fp40-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!R52:S52; ergänzt |
| `rel-bb-fgh-xlsx-2026-3161-oer-ausschluss` | incompatible / same_area | AUKM u FP 40_NATURA2000 m ÖR!D52:M52; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3050-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!D53:P53; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3110-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!Z54:AH54, AZ28:AZ36; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3120-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AJ54:AM54, AZ38:AZ41; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3150-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AW54, AZ51; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3210-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AO54:AU54, AZ43:AZ49; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp3230-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!W54, AZ25; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-fp40-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!R53:S53; ergänzt |
| `rel-bb-fgh-xlsx-2026-3162-oer-ausschluss` | incompatible / same_area | AUKM u FP 40_NATURA2000 m ÖR!D53:M53; ergänzt |
| `rel-bb-fgh-xlsx-2026-3181-3161` | combinable / same_area | Kombi AUKM_AUKM!AY56, AY61, BB53, BG53; ergänzt |
| `rel-bb-fgh-xlsx-2026-3181-3214` | combinable / same_area | Kombi AUKM_AUKM!AQ61, BG45, AQ56, BB45; ergänzt |
| `rel-bb-fgh-xlsx-2026-3181-3214-einfuehrung-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AQ56, BB45; ergänzt |
| `rel-bb-fgh-xlsx-2026-3182-3131-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!G57, G62, BC9, BH9; ergänzt |
| `rel-bb-fgh-xlsx-2026-3182-3141-3142` | combinable / same_area | Kombi AUKM_AUKM!E57, E62, BC7, BH7; ergänzt |
| `rel-bb-fgh-xlsx-2026-3182-natura-11z30z32z-ausschluss` | incompatible / same_area | AUKM_FP 40_Natura2000!D56, L56:M56, D61, L61:M61; ergänzt |
| `rel-bb-fgh-xlsx-2026-3182-natura-24z` | combinable / same_area | AUKM_FP 40_Natura2000!J56, J61; ergänzt |
| `rel-bb-fgh-xlsx-2026-3182-natura-25z` | combinable / same_area | AUKM_FP 40_Natura2000!K56, K61; ergänzt |
| `rel-bb-fgh-xlsx-2026-3183-3161` | combinable / same_area | Kombi AUKM_AUKM!AY58, AY63, BD53, BI53; ergänzt |
| `rel-bb-fgh-xlsx-2026-3184-3151a-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AW59, AW64, BE51, BJ51; ergänzt |
| `rel-bb-fgh-xlsx-2026-3184-3162` | combinable / same_area | Kombi AUKM_AUKM!AZ59, AZ64, BE54, BJ54; ergänzt |
| `rel-bb-fgh-xlsx-2026-3185-3151a-ausschluss` | incompatible / same_area | Kombi AUKM_AUKM!AW60, AW65, BF51, BK51; ergänzt |
| `rel-bb-fgh-xlsx-2026-3185-3162` | combinable / same_area | Kombi AUKM_AUKM!AZ60, AZ65, BF54, BK54; ergänzt |
| `rel-bb-matrix-2026-0c42fe68ec714164` | incompatible / same_area | Kombi AUKM_AUKM!BC25, BH25; geprüft/präzisiert |
| `rel-bb-matrix-2026-118cd4bd8f5b22c9` | incompatible / same_area | Kombi AUKM_AUKM!BC28:BC29, BC31, BH28:BH29, BH31; geprüft/präzisiert |
| `rel-bb-matrix-2026-40ad6a1316e4e3ca` | combinable / same_area | Kombi AUKM_AUKM!BC38, BC40, BH38, BH40; geprüft/präzisiert |
| `rel-bb-matrix-2026-40b018f4b53dbdb8` | incompatible / same_area | Kombi AUKM_AUKM!BC39, BC41, BH39, BH41; geprüft/präzisiert |
| `rel-bb-matrix-2026-4e189276eff56478` | incompatible / same_area | Kombi AUKM_AUKM!BC51, BH51; geprüft/präzisiert |
| `rel-bb-matrix-2026-56d40b88230bc891` | combinable / same_area | Kombi AUKM_AUKM!BC46, BH46; geprüft/präzisiert |
| `rel-bb-matrix-2026-9fbcd70087f736c7` | incompatible / same_area | Kombi AUKM_AUKM!BC43:BC45, BC47:BC49, BH43:BH45, BH47:BH49; geprüft/präzisiert |
| `rel-bb-matrix-2026-c04b79b11e1854d9` | combinable / same_area | Kombi AUKM_AUKM!BC30, BC32:BC36, BH30, BH32:BH36; geprüft/präzisiert |

## 8. Textheuristik: fachliche Entscheidungen

Das unveränderte vorhandene Werkzeug kalibrierte sein Profil vor dem Scopefilter auf allen 8.253 aktiven Requirements. Die Auswahl lieferte 24 Verdachtsfälle (12 P2, 12 P3). Länge oder Listenstruktur allein begründen keine fachliche Aufteilung.

| Requirement | Fachliche Entscheidung |
|---|---|
| `req-bb-aukm-2026-common-application-agroforestry-area` | Der Quellabschnitt auf S18–19 verbindet die Anerkennung eines tatsächlich vorhandenen Agroforstsystems mit dessen Antragscodierung und Referenzpflege. Die Fakten begrenzen Streifenform und verteilte Gehölze als unterschiedliche Fälle, trennen NC94 mit ÖR3 von NC83 ohne ÖR3 und erzeugen keine allgemeine Anlagepflicht; aus Länge und Listenstruktur folgt kein Korrektur- oder Aufteilungsbedarf. |
| `req-bb-aukm-2026-common-master-data` | Die Liste auf S23–24 gehört zusammen zum Stammdatenformular und enthält grundsätzlich kumulative Angaben mit ausdrücklich rechtsform- oder sachverhaltsabhängigen Zweigen. Diese Bedingungen und die Ersatzreihenfolge der Identifikationsnummern bleiben im Quelltext und in den faktinternen Scopes erhalten, sodass keine pauschale Pflicht zu sämtlichen Listenalternativen entsteht. |
| `req-bb-aukm-2026-common-application-agripv-area` | Der Abschnitt auf S19–20 erläutert zusammenhängend den Ausschluss gewöhnlicher PV-Flächen, die bedingte Agri-PV-Ausnahme und die zugehörige Flächenabgrenzung. Die beiden Anerkennungskriterien sind als all-Regel verbunden und die Antrags-/Referenzpflichten auf den tatsächlichen Anlagenfall begrenzt; kein fachlicher Trennungsbedarf. |
| `req-bb-aukm-2026-common-inspection-cooperation` | Die Aufzählung auf S38–39 konkretisiert dieselbe Kontrollmitwirkung einschließlich ihrer Folge bei Kontrollverhinderung. Verlangen der Behörde, tatsächliche Tierkontrollen sowie die Ausnahme höherer Gewalt sind getrennt berücksichtigt; die Liste erzwingt keine sachfremden Tier-, Foto- oder DGL-Handlungen. |
| `req-bb-aukm-2026-common-application-toxic-plants-exception` | Der Absatz auf S36 beschreibt einen zusammenhängenden Ausnahmegenehmigungsfall mit Anlass, Genehmigungsvoraussetzungen und ÖR1a-Grenze. Massenbefall, notwendige Bekämpfung und Verpflichtungskonflikt begrenzen die Antragspflicht; fachliche Notwendigkeit und Naturschutzzustimmung sind kumulativ, während die vorherige schriftliche Zustimmung Empfehlung bleibt. |
| `req-bb-all-force-majeure-2026` | Höhere Gewalt: Nachweis und 15 Arbeitstage ab Mitteilungsmöglichkeit; Antragstext mit Werktagen bleibt separater Konflikt. |
| `req-bb-all-reductions-2026` | Fördervoraussetzungen versus Verpflichtungsverstöße; höchstes Einzelkriterium, keine Addition. |
| `req-bb-aukm-2026-common-non-agricultural-use` | Die Auszüge auf S28–30 behandeln denselben Fremdnutzungsfall von der verbleibenden Flächenförderfähigkeit bis zur erforderlichen Anzeige. Die 14-/21-Tage-Grenzen bleiben Regelbeispiele starker Einschränkung und die Dreitagesanzeige berücksichtigt bereits gemeldete Nutzungen sowie die bezeichneten Wintersport-/Holzlagerausnahmen; keine unbelegte allgemeine Grenzwertfreigabe. |
| `req-bb-all-extend-area-2026` | Restlaufzeiterweiterung nur bei höchstens 20 Prozent, mindestens zwei Jahren und Umwelt-/Kontrollbedingungen; Ersatzfall bleibt im Originalkontext. |
| `req-bb-all-land-reorganisation-2026` | Flurbereinigung und Bodenordnung mit Anpassung bzw. Ende ohne Rückforderung; Flächenfälle von Tierregisterpflichten getrennt. |
| `req-bb-aukm-2026-f-oe6-abzug` | Zusammenhängender ÖR6-Kürzungsfall: Flächengrenze, tatsächlich einschlägiger Betrag und Ausnahme bei ausbleibender ÖR6-Zahlung gehören zusammen. Unterschiedliche Fakt-Themen begründen keinen eigenständigen Quelltextfehler. |
| `req-bb-aukm-2026-h-binding-pferde` | Antrag, physische Seite 89: Die vollständige 3174-Zeile endet im Original mit „und“ und verbindet den nächsten Listenpunkt 3175. Dieser Zuschlag ist separat erfasst; kein Textabbruch. |
| `req-bb-aukm-2026-common-active-farmer-evidence` | Die sieben Alternativen und ihre unterschiedlichen Nachweisrhythmen auf S25–26 müssen gemeinsam lesbar bleiben, damit einmalige, jährliche und nur bei Behördenwechsel verlangte Unterlagen nicht kumulativ verlangt werden. Sämtliche sechs Fakten sind bedingt und lassen andere zulässige G/H-Begünstigte ausdrücklich bestehen; der Längentreffer belegt keine unzulässige allgemeine Aktivlandwirtpflicht. |
| `req-bb-aukm-2026-common-monitoring-photo-proof` | Der zusammenhängende Abschnitt auf S37–38 erklärt die behördliche Fotoanforderung, den zulässigen Einreichweg und die Folge eines Fristversäumnisses. Angeforderte Fotos sind bedingte Pflichten, vorbeugende Fotos eine Erlaubnis; die ÖR5-spezifische Kennartenpflicht wird nicht übertragen. |
| `req-bb-all-applications-2026` | Förderantrag, jährlicher Zahlungsantrag und Zuständigkeit gelten gemeinsam; der einzelne Bindungs-/NC-Fakt muss auf Förderschläge begrenzt werden. |
| `req-bb-aukm-2026-common-master-data-correction-and-representatives` | Die Abschnitte auf S24 konkretisieren zusammen die Prüfung und Ergänzung der Stammdaten einschließlich Betriebsstätten und Vertretung. Vorhandene Registriernummern und tatsächliche Vollmacht begrenzen die entsprechenden Fakten, während bloß beratende Mitwirkung ausdrücklich keine Vertretungsbefugnis erzeugt; kein Korrekturbedarf aus der Länge. |
| `req-bb-all-plot-records-2026` | Einzelschlagdokumentation nur A–G; Dauer- und Weideangaben bedingt. H-Einzeltierregister separat. |
| `req-bb-all-disposal-right-2026` | Verfügung am 15. Mai; Erst-/Wiederaufnahme nach drei Jahren, Beispiele für Nachweise und Flurneuordnungsausnahme korrekt. |
| `req-bb-all-combinations-2026` | Nur F/G-Flächenmaßnahmen: zugelassene Kombination und Ausschluss desselben Förderinhalts auf derselben Fläche; keine H-Tierregel. |
| `req-bb-all-utilisation-proof-2026` | Nutzungsnachweis mit jeweils einschlägigen Schlag-/Tieraufzeichnungen; keine Schlagdokumentationspflicht allein wegen H. |
| `req-bb-aukm-2026-common-regional-application` | Der Absatz auf S22 verbindet folgerichtig das Belegenheitsprinzip der ELER-Flächenanträge mit den trotzdem betriebsweiten Angaben zu Tierhaltung und Betriebsstätten. Der Flächenfakt hat einen internen Förderflächenscope, der Betriebsdatenfakt umfasst auch auswärtige Betriebsteile; daraus entsteht weder ein erweitertes Fördergebiet noch eine H-Flächenprämie. |
| `req-bb-aukm-2026-common-soil-interaction` | Die beiden Absätze auf S16 gehören fachlich zusammen: Abdeckungen allein schließen eine Fläche nicht aus, fehlende Wechselwirkung der Kultur mit dem Boden dagegen schon. Der Topfkultur-/Baumschulfall ist bedingt erfasst und begründet weder einen pauschalen Topfkulturausschluss noch eine allgemeine Förderzusage. |
| `req-bb-aukm-2026-common-early-termination` | Der Absatz auf S98 behandelt geschlossen die Jahreswirkung des vorzeitigen Endes, den Ausschluss eines gleichjährigen Zahlungsantrags und die Folgen beziehungsweise Übergabefälle. Die Beispielsgründe sind keine automatische Genehmigung und der Fördernehmerwechsel an eine Person ohne eigene Verpflichtung bleibt als ausdrücklicher Gegenfall erhalten. |
| `req-bb-aukm-2026-common-submission-completion-and-corrections` | Die Auszüge auf S106–107 bilden den zusammengehörigen Ablauf aus abgeschlossener elektronischer Einreichung und erforderlicher Fehlerkorrektur durch eine weitere Formularversion ab. Einreichbestätigung ist Verfahrensdefinition und Fehlerkorrektur eine bedingte Pflicht; die Satzanzahl rechtfertigt keine künstliche Aufteilung. |

## 9. Validierung und Vorbefunde

Die unabhängige Ausgangsprüfung kontrollierte 200 Texthashes, 522 Fakten, 90 Regeln, 612 Evidenzspans und 314 eindeutige Anker mit 8.800 Original-PDF-Textläufen. Es gab keine fehlenden Referenzen, unpassenden Wortkästen, ungültigen Spans oder mechanischen direkten/Applicability-Abweichungen. Diese Integrität ersetzt keine semantische Prüfung; die oben erläuterten Reichweitenfehler wurden im fachlichen Abgleich gefunden.

Die Abschlussprüfung kontrolliert die geänderten Fakt-/Regel-/Relationsobjekte, echte XLSX-Zellen, Zahlungsvariantengrenzen und die Isolation des Diffs. Ergebnis: Keine neuen Ziel-Schema-, Beleg-, Referenz- oder Scopeintegritätsfehler; korrigierte Ausnahme und Zahlungsvariantengrenzen mit produktiven Funktionen geprüft.

Ein zusätzlicher unabhängiger Vergleich der bereits angewendeten Änderungen prüfte vier Requirements, 20 neue Ausschlussrelationen und acht intern verknüpfte 3182-Relationen anhand von 200 Originalzellen und den einschlägigen PDF-Stellen. Er ergab keinen weiteren Korrekturbedarf innerhalb dieses engen Umfangs.

| Gate | Ausgang | Abschluss | Einordnung |
|---|---:|---:|---|
| `tools.build_catalog --check --verify-pdfs` | Exit 1 | Exit 1 | 21 identische fehlende Export-Laufzeitasset-Befunde |
| Vollständiges Schema | 97 Fehler | 97 Fehler | Exakte Fehlerliste unverändert: True; fünf alte Hamburger Ref-Dubletten und 92 alte Null-Fakt-IDs |
| 17 bestehende Testmodule / 214 Tests | 6 fehlgeschlagene Tests | 9 fehlgeschlagene Tests | Namen und Ursachen einzeln im JSON |

Bereits am Ausgang scheitern ein Vokabularvergleich, ein Klassifikationsschema-Test und vier ältere BB-Tests mit überholten Annahmen zu fünf Programmen, 93 Relationen und ausschließlich `source_lines`. Nach der internen Anbindung der acht vorhandenen 3182-Verweise scheitern drei weitere Tests im alten Matrix-Modul: einer erwartet zehn interne Paare statt der jetzt 18; zwei suchen über denselben Helper ausdrücklich ein externes 3182-Ziel. Die betroffenen Relationen behalten ihre übrigen semantischen Felder einschließlich beiderseitiger Pflichten und NC492-Ausnahme exakt bei. Die belegte Datenverknüpfung wird nicht durch künstliche IDs oder Dubletten vermieden; Werkzeuge und Tests werden nicht verändert.

Nicht ausgeführt wurden ein Browser-/Endnutzerlauf und ein Import im SCE-Desktop des Nutzers. Keine menschliche oder behördliche Abnahme wird behauptet.

## 10. Patchgrenze

Der Antwortpatch enthält ausschließlich die bestätigten kanonischen Änderungen und diese beiden Berichte. Andere Länder, historische Quellen und Maßnahmen, Original-PDFs/XLSX, Seitenzählungen, allgemeine Werkzeuge, Schemas, Klassifikationen, Zahlungsobjekte, Changelog und Git-Historie bleiben unverändert. Es werden keine generierten Kataloge, Datenbanken, Caches oder Analyse-Skripte geliefert.

**Commit-Vorschlag:** `fix(bb-be): F/G/H 2026 zweitprüfen und archivierte Kombinationsbelege integrieren`
