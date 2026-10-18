# Faktenprüfung · Nachtrag zu 0.10

Geprüfter Ausgangsstand: Release 10.0.0. 123 aktive Auflagen geändert; 167 redundante Faktobjekte in 159 Gruppen zusammengeführt; 13 zusätzliche Korrekturen an eigenständigen, ähnlich aussehenden Sachverhalten.

Aktive Fakten: 3599 → 3432. Jeder entfernte Fakt ist unverändert in structured.fact_history enthalten und auf die erhaltene Fakt-ID verwiesen.

## Umfang und Methode

Alle JSON-Dateien wurden rekursiv nach facts durchsucht. Aktuelle kanonische Tabellen folgen der Allowlist von build_catalog.canonical_paths. Verschachtelte source_revisions/previous_structured-Vorherstände, bereits abgelöste Auflagen, eingefrorene V3-Importe und erzeugte Kopien werden separat gezählt und nicht als aktuelle Aussagen verändert.

Jedes Binnenpaar erhält im maschinenlesbaren Proposal eine Entscheidung. Ein gleicher Betrag oder eine gemeinsame Bounding Box reicht nie als Löschkriterium. Die endliche Änderungsliste wurde anhand des Auflagentexts, des strukturierten Geltungsbereichs, der logischen Rollen sowie der PDF-Belege geprüft. Unverdächtige Paare werden anhand ihrer unterschiedlichen Typen, Vergleiche, Gegenstände, Werte und Geltungsbereiche ausgeschieden.

| Datenbereich | Facts-Arrays | Davon mindestens zwei Fakten | Binnenpaare |
|---|---:|---:|---:|
| historical_audit_or_support | 1788 | 882 | 5451 |
| active_requirements | 2408 | 801 | 4151 |
| embedded_requirement_history | 233 | 148 | 950 |
| archived_requirements | 65 | 48 | 191 |
| frozen_import | 1191 | 204 | 551 |
| runtime_projection | 5412 | 1994 | 10584 |

### Quellenprüfung

Die Quellen der geänderten Auflagen verteilen sich auf 10 Original-PDFs und 68 physische Seiten. Alle 503 zugehörigen Quellenanker sind auflösbar und liefern Text aus den unveränderten PDFs; SHA256 und Seitenzahlen stimmen mit den Dokumentmetadaten überein. Zwei gezielte visuelle Tabellenprüfungen (Saatmischungen und Mahd-/Pflegefristen) sind gesondert dokumentiert. Dies ist keine Behauptung, alle PDF-Seiten visuell geprüft zu haben.

Dateinamen, physische Seiten, Quellenanker, Textauszüge und die benannten visuellen Prüfungen stehen in [duplicate_review_sources.json](duplicate_review_sources.json).

## Fachliche Abgrenzung

- `plot_area` ersetzt die doppelte Bezeichnung „Beantragtes Feldstück“/„Feldstückgröße“ derselben Mindestgröße von 0,05 ha.
- Vollständige Spannen bleiben als Spannen erhalten; ihre zusätzlich extrahierten Unter-/Obergrenzen werden nicht nochmals als eigenständige Verpflichtungen gezeigt.
- Saatgutarten, Saatmischung A/B, ein-/mehrjährige Leguminosen, erste/zweite Mahd und Pflege-/Düngetermine behalten ihren spezifischen Bezug.
- Tierbesatz je Hauptfutterfläche und Wirtschaftsdüngeraufnahme je LF, Kapital und Stimmrechte, allgemeiner Klärschlammausschluss und das Sonderregime B35–B38 bleiben getrennt.
- Die Greening-Maximalbreiten von Feldrand, Pufferstreifen und Waldrandstreifen sind eigenständige Varianten. Fehlender Bezug und fälschliches `eq` werden berichtigt, die Varianten werden nicht verschmolzen.
- Einzelartenanteil und Gesamtgrasanteil sind verschiedene Grenzen. Das fehlinterpretierte „nicht über 60 %“ wird zu `lte: 60` korrigiert.

## Einzelentscheidungen

### req-6b971d5b237f0813

Nutzungsverbot (inkl. Mulchen) vor dem 15.06.

Originalquelle: BY23_27.pdf, PDF-Seite 65.

- Zusammengeführt: Frühester Nutzungs-/Schnittzeitpunkt → **Nutzung einschließlich Mulchen** (`usage_date`). Der früheste zulässige Nutzungsbeginn und das Verbot vor demselben Datum sind zwei Darstellungen derselben Regel. Die quellentreue Verbotsfassung mit usage_date und prohibited_window bleibt erhalten.

Quellenanker: `fact-a-b641c409565a189b`, `fact-a-d8fa935351331570`

### req-6e68c8dc486a2536

Nutzungsverbot (inkl. Mulchen) vor dem 01.07.

Originalquelle: BY23_27.pdf, PDF-Seite 65.

- Zusammengeführt: Frühester Nutzungs-/Schnittzeitpunkt → **Nutzung einschließlich Mulchen** (`usage_date`). Der früheste zulässige Nutzungsbeginn und das Verbot vor demselben Datum sind zwei Darstellungen derselben Regel. Die quellentreue Verbotsfassung mit usage_date und prohibited_window bleibt erhalten.

Quellenanker: `fact-a-7edb70edf1c1d93c`, `fact-a-ddd02cf2f62789f9`

### req-f783a6f8445898ce

Der jährliche Anbauumfang einer Hauptfruchtart muss mind. 10,00 % der Ackerfläche betragen und darf 30,00 % der Ackerfläche nicht überschreiten.

Originalquelle: BY23_27.pdf, PDF-Seite 66.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.

Quellenanker: `fact-a-0ec700f00fd91183`, `fact-a-c15c871f072b3975`, `fact-a-60dedf653076da27`

### req-ba9bfcbfbe11e813

Der jährliche Anbauumfang einer Hauptfruchtart muss mind. 10,00 % der Ackerfläche betragen und darf 30,00 % der Ackerfläche nicht überschreiten.

Originalquelle: BY23_27.pdf, PDF-Seite 66.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.

Quellenanker: `fact-a-dc95f86e7367f127`, `fact-a-e5761e011779291c`, `fact-a-481617d64164932f`

### req-8447fc6f83c43816

Der jährliche Anbauumfang einer Hauptfruchtart muss mind. 10,00 % der Ackerfläche betragen und darf 30,00 % der Ackerfläche nicht überschreiten.

Originalquelle: BY23_27.pdf, PDF-Seite 67.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.

Quellenanker: `fact-a-f5ae48f085c96163`, `fact-a-b5844cb28d98f919`, `fact-a-65bec96aee79268c`

### req-d909a950aabf9713

Der jährliche Anbauumfang einer Hauptfruchtart muss mind. 10,00 % der Ackerfläche betragen und darf 30,00 % der Ackerfläche nicht überschreiten.

Originalquelle: BY23_27.pdf, PDF-Seite 67.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.

Quellenanker: `fact-a-d72d8613a3caff22`, `fact-a-97ad88068ea89ee0`, `fact-a-c6f7864bab40faea`

### req-caa5ad6bb6544d39

Insgesamt max. 20,00 % der Ackerfläche aus Kartoffeln (NC 601, 602), Mais (NC 171, 411, 412) und Zuckerrüben (NC 603). Sonstige Beschränkungen für eine Hauptfrucht sind einzuhalten.

Originalquelle: BY23_27.pdf, PDF-Seite 67.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gemeinsamer Anteil Kartoffeln, Mais, Zuckerrüben an der Ackerfläche** (`gemeinsamer_anteil_kartoffeln_mais_zuckerr_ben_an_der_ackerfl_che`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-c52bbc778987477c`, `fact-a-b7ca9cb1502a6821`

### req-8a641e2d5782d06e

Der jährliche Anbauumfang einer Hauptfruchtart muss mind. 10,00 % der Ackerfläche betragen und darf 30,00 % der Ackerfläche nicht überschreiten.

Originalquelle: BY23_27.pdf, PDF-Seite 68.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.

Quellenanker: `fact-a-91fc6074bb36ac66`, `fact-a-606530c5dd14eab7`, `fact-a-b83b3e229c4cf9c9`

### req-932ea047b2ca0915

Insgesamt max. 40,00 % der Ackerfläche aus Kartoffeln (NC 601, 602), Mais (NC 171, 411, 412) und Zuckerrüben (NC 603). Sonstige Beschränkungen für eine Hauptfrucht sind einzuhalten.

Originalquelle: BY23_27.pdf, PDF-Seite 68.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gemeinsamer Anteil Kartoffeln, Mais, Zuckerrüben an der Ackerfläche** (`gemeinsamer_anteil_kartoffeln_mais_zuckerr_ben_an_der_ackerfl_che`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-ba00a556e95ecd36`, `fact-a-961ca9a2792cb771`

### req-aa41b4ce42831ed0

Sowohl eine Nutzung als auch Bearbeitung (wie z. B. Walzen), Einarbeitung bzw. Mulchen des Aufwuchses darf frühestens nach dem 15.02. des Folgejahres erfolgen.

Originalquelle: BY23_27.pdf, PDF-Seite 69.

- Zusammengeführt: Bearbeitungszeitraum → **Nutzung, Bearbeitung, Einarbeitung oder Mulchen** (`management_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt. Die Frist betrifft Nutzung, Bearbeitung, Einarbeitung und Mulchen; die bloße Bezeichnung Bodenbearbeitung war zu eng.

Quellenanker: `fact-a-c6eafc68d64d427c`, `fact-a-aacc4ed7340b809c`

### req-22b44a9a9b4bff37

Eine Kopie der Rechnungsbelege für die Trichogramma sind jährlich bis zum 15.11. am AELF einzureichen. Der Rechnungsbeleg muss eine absolute Anzahl an Nützlingen, Rähmchen oder Kugeln/Kapseln enthalten.

Originalquelle: BY23_27.pdf, PDF-Seite 71.

- Zusammengeführt: Bewirtschaftungszeitpunkt → **Meldetermin** (`reporting_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-62b3818d9e7f0b2f`, `fact-a-fead4c0986743d3e`

### req-496954944bfdd25e

Die absolute Förderobergrenze beträgt 10,0000 ha pro Maßnahme und Betrieb.

Originalquelle: BY23_27.pdf, PDF-Seite 71.

- Zusammengeführt: Flächengröße → **Förderfläche je Maßnahme und Betrieb** (`eligible_area`). Die Förderobergrenze und das allgemeine Flächenmuster sind derselbe Höchstbetrag in ha. eligible_area wird mit dem belegten Bezug je Maßnahme und Betrieb verwendet.

Quellenanker: `fact-a-9042ee94be810dc6`, `fact-a-8e0ddf4810ca0086`

### req-c063f5dc7bfab728

0,5000 bis 2,0000 ha Größe

Originalquelle: BY23_27.pdf, PDF-Seite 71.

- Zusammengeführt: 0,5000 bis 2,0000 ha Größe → **Flächengröße** (`area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-aeb30ab575fbc764`, `fact-a-7639df3b4814a444`

### req-281c88d6427a6201

Bewirtschaftungsruhe vom 15.03. bis zum 30.06.

Originalquelle: BY23_27.pdf, PDF-Seite 71.

- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Das isolierte Ende der Bewirtschaftungsruhe wiederholt die vollständig belegte Zeitspanne. Die vollständige Verbotszeitspanne bleibt erhalten; die gesonderte Tätigkeit ist eine andere Aussageart.

Quellenanker: `fact-a-7eb669c33cea6965`, `fact-a-8ec2554ae242c9f2`, `fact-a-08daf191a8b39448`

### req-e46b8f79dff0275b

Schaffung von Rohboden, z. B. durch Bodenbearbeitung wie Grubbern, Eggen oder Pflügen vor dem 15.03.

Originalquelle: BY23_27.pdf, PDF-Seite 71.

- Zusammengeführt: Bearbeitungszeitraum → **Bodenbearbeitung** (`tillage_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-a9c985be367e1d99`, `fact-a-d10fc635e95c3362`

### req-a183737afeea83ee

Bewirtschaftungsruhe vom 15.03. bis zum 20.05.

Originalquelle: BY23_27.pdf, PDF-Seite 72.

- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Das isolierte Ende der Bewirtschaftungsruhe wiederholt die vollständig belegte Zeitspanne. Die vollständige Verbotszeitspanne bleibt erhalten; die gesonderte Tätigkeit ist eine andere Aussageart.

Quellenanker: `fact-a-832b6ecdf7e97ecf`, `fact-a-1235dad16b014b95`, `fact-a-3aa7f41c958375d1`

### req-2a12114a895cb982

Schaffung von Rohboden z. B. durch Bodenbearbeitung wie Grubbern, Eggen oder Pflügen vor dem 15.03.

Originalquelle: BY23_27.pdf, PDF-Seite 72.

- Zusammengeführt: Bearbeitungszeitraum → **Bodenbearbeitung** (`tillage_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-91c08338ab62863d`, `fact-a-d1c19ba5f8027c67`

### req-4675ab10576733c9

Förderung erfolgt nur mit NC-Bezug Mais; nach dem 20.05. hat eine Maisaussaat zu erfolgen.

Originalquelle: BY23_27.pdf, PDF-Seite 72.

- Zusammengeführt: date → **Aussaat** (`sowing_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-b9dbdb2044ca01ca`, `fact-a-5f6e09f3ba3ede63`

### req-27d2a6e811b282ca

Gefördert werden hochstämmige Obstbaumarten mit einer Stammhöhe von mind. 1,4 m. (gemessen ab Mittelastlinie erster Seitenasttrieb)

Originalquelle: BY23_27.pdf, PDF-Seite 72.

- Zusammengeführt: Länge / Breite → **Stammhöhe** (`trunk_height`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-ae86cd296272aaf1`, `fact-a-b0e8e6aa1bafe68a`

### req-46aa1741d23a4dee

Es werden max. 100 Streuobstbäume pro ha LF des Nutzungsschlags gefördert.

Originalquelle: BY23_27.pdf, PDF-Seite 73.

- Zusammengeführt: Förderfähige Streuobstbäume je ha LF → **Förderfähiger Streuobstbaumbestand** (`tree_count`). Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.

Quellenanker: `fact-a-c10135c3145eed3a`, `fact-a-110403edd161eb8f`

### req-dac2ea91cea7e4f3

[Äcker] Bewirtschaftungsruhe nach der Saat im Frühjahr bzw. bei Winterungen ab 15.03. bis einschl. 30.06. eines Jahres, im Brachejahr bis 31.08. Bei akuter Verunkrautungsgefahr ist mit vorheriger Zustimmung der uNB eine Unkrautbekämpfung auch während der Zeit der Bewirtschaftungsruhe möglich.

Originalquelle: BY23_27.pdf, PDF-Seite 74.

- Zusammengeführt: Bewirtschaftungsruhe; Bewirtschaftungsruhe → **Bewirtschaftungsruhe bei Winterungen** (`management_rest`). Zwei unbedingte Einzelgrenzen wiederholen die Bewirtschaftungsruhe bei Winterungen. Der Zeitraum gilt für Winterungen; die alternative Zeitangabe nach Frühjahrssaat bleibt im Quellentext. Die spätere Unkraut-Ausnahme macht die Regelzeit nicht selbst zur Ausnahme.
- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe im Brachejahr** (`management_rest`). Das Ende 31.08. gehört allein zum Brachejahr und ist kein zweites allgemeines Ende derselben Bewirtschaftungsruhe. Die doppelte Erfassung wird zusammengefasst, der Brachejahr-Bezug bleibt ausdrücklich getrennt.

Quellenanker: `fact-a-ad519b2de3e88393`, `fact-a-cee3b5b3e13ade36`, `fact-a-a02464cccd62f0ea`, `fact-a-624d0f245f7020af`, `fact-a-eefa88393fa97612`

### req-2c36167afed630a5

[Äcker] Nach Ende der Bewirtschaftungsruhe ist ein Mulchen der Fläche erst nach dem 31.08. erlaubt (Ausnahme in Jahren mit den Zusatzleistungen Stoppelbrache (Q05) oder teilweiser Ernteverzicht (Q23). Regelung bei akuter Verunkrautungsgefahr mit Zustimmung der uNB s. o.).

Originalquelle: BY23_27.pdf, PDF-Seite 74; BY23_27.pdf, PDF-Seite 75.

- Zusammengeführt: Bewirtschaftungsruhe → **Mulchzeitpunkt** (`mulching`). Die gleichlautende Frist beschreibt das erlaubte Mulchen nach dem 31.08., keine eigenständige Bodenbearbeitungspflicht. Die Begrenzung wird einmal mit vorhandenem Subject mulching und Terminrolle erhalten.

Quellenanker: `fact-a-077a543f5abaaa74`, `fact-a-8e59eee4721a8b7a`, `fact-a-fa888067a6333e6b`, `fact-a-27c67c6bf6a4ce4c`, `fact-a-84dce6f89bf51ba3`

### req-7628f51a820e0c31

[Äcker] Im Brachejahr ist ein Mulchen der Fläche nach dem 31.08. erlaubt.

Originalquelle: BY23_27.pdf, PDF-Seite 75.

- Zusammengeführt: date → **Mulchzeitpunkt** (`mulching`). Die gleichlautende Frist beschreibt das erlaubte Mulchen nach dem 31.08., keine eigenständige Bodenbearbeitungspflicht. Die Begrenzung wird einmal mit vorhandenem Subject mulching und Terminrolle erhalten.

Quellenanker: `fact-a-46358995c3434d11`, `fact-a-eed8fd8b388f0d9e`

### req-8ee9baf816cd170e

[Äcker] Bewirtschaftungsruhe 16.03. bis einschl. 31.08. eines Jahres. Ein Mulchen der Fläche ist erst nach dem 31.08. erlaubt. Bei akuter Verunkrautungsgefahr ist mit vorheriger Zustimmung der uNB eine Unkrautbekämpfung auch während der Zeit der Bewirtschaftungsruhe möglich.

Originalquelle: BY23_27.pdf, PDF-Seite 75.

- Zusammengeführt: Bewirtschaftungsruhe → **Mulchzeitpunkt** (`mulching`). Die gleichlautende Frist beschreibt das erlaubte Mulchen nach dem 31.08., keine eigenständige Bodenbearbeitungspflicht. Die Begrenzung wird einmal mit vorhandenem Subject mulching und Terminrolle erhalten.
- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Die isolierte Endgrenze wiederholt die vollständige Bewirtschaftungsruhe vom 16.03. bis einschließlich 31.08. Der eigenständige Mulchtermin nach der Ruhe bleibt getrennt.

Quellenanker: `fact-a-ef6c804f35060a41`, `fact-a-17afb76f9c36a56c`, `fact-a-4226a762ea8ca290`, `fact-a-013e7d6e872a76b8`

### req-a60c87d239603f46

[Äcker] Reduzierte Ansaatdichte (Reihenabstand mind. 20 cm).

Originalquelle: BY23_27.pdf, PDF-Seite 75.

- Zusammengeführt: Reduzierte Ansaatdichte (Reihenabstand mind. 20 cm) → **Reihenabstand** (`row_spacing`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-271cfff6460c5d70`, `fact-a-5d161bf0d96b557d`

### req-ae8295e55536f4e7

[Äcker] Bewirtschaftungseinheit max. 0,5000 ha.

Originalquelle: BY23_27.pdf, PDF-Seite 76.

- Zusammengeführt: Bewirtschaftungseinheit max. 0,5000 ha → **Bewirtschaftungseinheit** (`management_unit_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-b14b2baf3f030264`, `fact-a-7660da07abe0543e`

### req-61c1183c6988c072

[Wiesen] Bewirtschaftungseinheit max. 0,5000 ha.

Originalquelle: BY23_27.pdf, PDF-Seite 79.

- Zusammengeführt: Bewirtschaftungseinheit max. 0,5000 ha → **Bewirtschaftungseinheit** (`management_unit_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-fb18654a539dd354`, `fact-a-e579be4c89fd4d20`

### req-88e928457449a172

[Äcker] Bewirtschaftungseinheit max. 0,3000 ha.

Originalquelle: BY23_27.pdf, PDF-Seite 76.

- Zusammengeführt: Bewirtschaftungseinheit max. 0,3000 ha → **Bewirtschaftungseinheit** (`management_unit_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-60acfc95781ad549`, `fact-a-8401f2db64325ecf`

### req-51cfce85e49f4d77

[Wiesen] Bewirtschaftungseinheit max. 0,3000 ha.

Originalquelle: BY23_27.pdf, PDF-Seite 79.

- Zusammengeführt: Bewirtschaftungseinheit max. 0,3000 ha → **Bewirtschaftungseinheit** (`management_unit_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-fe9783b112c738df`, `fact-a-3a6b281d82dc05d0`

### req-92dcb865e8b80d31

[Äcker] Jährlicher Bewirtschaftungsgang zur Bodenbearbeitung (z. B. Grubbern) im Frühjahr bis 15.03.

Originalquelle: BY23_27.pdf, PDF-Seite 76.

- Zusammengeführt: Bearbeitungszeitraum → **Bodenbearbeitung** (`tillage_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-1b9b5c955a1cd80f`, `fact-a-4458060f4d269247`

### req-91d6242a9ff97344

[Äcker] Es können max. 100 Streuobstbäume pro ha LF bzw. ldw. nutzbarer Fläche des Nutzungsschlags gefördert werden.

Originalquelle: BY23_27.pdf, PDF-Seite 76.

- Zusammengeführt: Förderfähige Streuobstbäume je ha LF → **Förderfähiger Streuobstbaumbestand** (`tree_count`). Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.

Quellenanker: `fact-a-4ea18c68336a8847`, `fact-a-c03ccc6f13da2b8d`

### req-48a8c07bebd68112

[Wiesen] Es können max. 100 Streuobstbäume pro ha LF bzw. ldw. nutzbarer Fläche des Nutzungsschlags gefördert werden.

Originalquelle: BY23_27.pdf, PDF-Seite 80.

- Zusammengeführt: Förderfähige Streuobstbäume je ha LF → **Förderfähiger Streuobstbaumbestand** (`tree_count`). Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.

Quellenanker: `fact-a-b06eb1cf0b62b227`, `fact-a-267ed95ed5624256`

### req-7e2a19b8afab168d

[Weiden] Es können max. 100 Streuobstbäume pro ha LF bzw. ldw. nutzbarer Fläche des Nutzungsschlags gefördert werden.

Originalquelle: BY23_27.pdf, PDF-Seite 83.

- Zusammengeführt: Förderfähige Streuobstbäume je ha LF → **Förderfähiger Streuobstbaumbestand** (`tree_count`). Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.

Quellenanker: `fact-a-7c53cb7c8087ec8d`, `fact-a-9fcae11c6583ab42`

### req-7e247be7ea1a663f

[Äcker] Bodenbearbeitung der Fenster bis spätestens 10.04.

Originalquelle: BY23_27.pdf, PDF-Seite 76.

- Zusammengeführt: Bodenbearbeitung der Fenster bis spätestens 10.04 → **Bodenbearbeitung** (`tillage_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-e5c61205daeb6119`, `fact-a-d92caa5c4917773b`

### req-214500bda966929e

[Äcker] Die Grundleistung ist zeitlich auf den ersten Verpflichtungszeitraum bzw. auf max. 5 Jahre begrenzt.

Originalquelle: BY23_27.pdf, PDF-Seite 77.

- Zusammengeführt: Dauer → **Verpflichtungszeitraum** (`commitment_period`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-446444c054245e13`, `fact-a-0fda35d443c7f704`

### req-adb501702c94864a

[Äcker] Hauptnutzung hat jährlich in der Vegetationsperiode bis spätestens 15.11. zu erfolgen.

Originalquelle: BY23_27.pdf, PDF-Seite 77.

- Zusammengeführt: date → **Bewirtschaftungszeitpunkt** (`management_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-9b16aa60166451af`, `fact-a-28e53732b4321b1f`

### req-22534d19f55644e7

Die Grundleistung ist zeitlich auf den ersten Verpflichtungszeitraum bzw. auf max. 5 Jahre begrenzt.

Originalquelle: BY23_27.pdf, PDF-Seite 77.

- Zusammengeführt: Dauer → **Verpflichtungszeitraum** (`commitment_period`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-ccecfb91bf487c23`, `fact-a-c900a20ff3339468`

### req-3c25376a73ed3e29

Bewirtschaftungsruhe 16.03. bis einschl. 01.08.

Originalquelle: BY23_27.pdf, PDF-Seite 78.

- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Das isolierte Ende der Bewirtschaftungsruhe wiederholt die vollständig belegte Zeitspanne. Die vollständige Verbotszeitspanne bleibt erhalten; die gesonderte Tätigkeit ist eine andere Aussageart.

Quellenanker: `fact-a-5ca40a0533a4b9cf`, `fact-a-56868bc41b507a41`, `fact-a-f6c1233c00240546`

### req-4555e53b8effba05

Gefördert wird die extensive Bewirtschaftung bestimmter Dauergrünlandflächen durch Nachweis von mind. sechs Kennarten.

Originalquelle: BY23_27.pdf, PDF-Seite 78.

- Zusammengeführt: Anzahl → **Kennarten** (`indicator_species`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-10a33ff6fdcea1c0`, `fact-a-f4625e264ccc23a9`

### req-b2c67dff861c3ba0

Die Hauptnutzung (Mahd mit Abfuhr des Mähguts) hat jährlich in der Vegetationsperiode bis spätestens 15.11. zu erfolgen.

Originalquelle: BY23_27.pdf, PDF-Seite 78.

- Zusammengeführt: Schnittzeitpunkt → **Hauptnutzung durch Mahd und Abfuhr** (`management_date`). Der Schnittzeitpunkt und der allgemeine Bewirtschaftungstermin beziehen sich auf dieselbe Hauptnutzung aus Mahd und Abfuhr. Ein Termin bleibt, mit beiden bereits getrennt erfassten Tätigkeiten verknüpft.

Quellenanker: `fact-a-48c4efce92a86f1a`, `fact-a-dfc75315ac76d13e`, `fact-a-399e90ee4c221de6`, `fact-a-b88ab0e27b86eb49`

### req-5e472630f213a4e9

Hauptnutzung hat jährlich in der Vegetationsperiode bis spätestens 15.11. zu erfolgen.

Originalquelle: BY23_27.pdf, PDF-Seite 79.

- Zusammengeführt: date → **Bewirtschaftungszeitpunkt** (`management_date`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-da99d08eaef9abae`, `fact-a-0e970b7246193ac6`

### req-40817286ab40985c

Es können max. 100 Streuobstbäume pro ha LF bzw. ldw. nutzbarer Fläche des Nutzungsschlags gefördert werden.

Originalquelle: BY23_27.pdf, PDF-Seite 80.

- Zusammengeführt: Förderfähige Streuobstbäume je ha LF → **Förderfähiger Streuobstbaumbestand** (`tree_count`). Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.

Quellenanker: `fact-a-146d1f713a36920c`, `fact-a-d7d5f15d5449b7e2`

### req-d1a51c63dc405a08

[Wiesen] Erhalt von ganzjährigen Altgrasstreifen/-flächen auf 5 bis 20 % der Fläche.

Originalquelle: BY23_27.pdf, PDF-Seite 81.

- Zusammengeführt: Erhalt von ganzjährigen Altgrasstreifen/-flächen auf 5 bis 20 % der Fläche → **Altgrasanteil** (`grass_strip_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-cf9a2b222e6822a3`, `fact-a-dc6671a2dcd6e0e0`

### req-e6fba1b23e103030

[Wiesen] Erhalt von ganzjährigen Altgrasstreifen/-flächen auf 5 bis 20 % der Fläche im Erschwernisausgleich E (EA/E).

Originalquelle: BY23_27.pdf, PDF-Seite 81.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Altgrasanteil** (`grass_strip_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-094508193fcef52f`, `fact-a-21b165b046db3f56`

### req-06bed4d6aa246ffe

[Wiesen] Bewirtschaftungsruhe ab 16.3. bis zum vereinbarten Schnittzeitpunkt.

Originalquelle: BY23_27.pdf, PDF-Seite 81.

- Zusammengeführt: Schnittzeitpunkt → **Bewirtschaftungsruhe** (`management_rest`). Das Ausgangsdatum gehört zum Beginn der Bewirtschaftungsruhe, nicht zu einem eigenständigen Schnitttermin. Die vollständigere Fassung mit dem vereinbarten Schnitt als Endereignis bleibt einmal erhalten.

Quellenanker: `fact-a-f6cea9c1a7876619`, `fact-a-18d9b92fa7b69b0a`

### req-0dafed66cefae10c

[Wiesen] Bewirtschaftungsruhe ab 1.4. bis zum vereinbarten Schnittzeitpunkt.

Originalquelle: BY23_27.pdf, PDF-Seite 81.

- Zusammengeführt: Schnittzeitpunkt → **Bewirtschaftungsruhe** (`management_rest`). Das Ausgangsdatum gehört zum Beginn der Bewirtschaftungsruhe, nicht zu einem eigenständigen Schnitttermin. Die vollständigere Fassung mit dem vereinbarten Schnitt als Endereignis bleibt einmal erhalten.

Quellenanker: `fact-a-3e4b44b9f113f38b`, `fact-a-ecedae3f8052e9a7`

### req-1a13a171bf1a80ca

Frühmahdstreifen bzw. -flächen auf max. 20 % der Fläche.

Originalquelle: BY23_27.pdf, PDF-Seite 82.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Frühmahdstreifen bzw. -flächen auf max. 20 % der Fläche** (`fr_hmahdstreifen_bzw_fl_chen_auf_max_20_der_fl_che`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-20b66279b510c0ad`, `fact-a-ab0865e799579714`

### req-2395e5c44e0d10f3

Stufe A: bis 25 % Verlandungszone – G41

Originalquelle: BY23_27.pdf, PDF-Seite 84.

- Zusammengeführt: Verlandungszone → **Verlandungsanteil** (`siltation_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-c1a7379d5ed1bc11`

### req-12ef3449befb4c87

Bewirtschafter von Teichen einschließlich zugelassener Zusammenschlüsse sind unabhängig von der Größe der Teichfläche zuwendungsberechtigt; die Größe eines beantragten Feldstücks muss mindestens 0,05 ha betragen. Beschränkung auf KMU und die naturschutzfachliche Gebietskulisse.

Originalquelle: BY23_27.pdf, PDF-Seite 29; BY23_27.pdf, PDF-Seite 30.

- Zusammengeführt: Beantragtes Feldstück → **Feldstückgröße** (`plot_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-28df97d3c3788af2`, `fact-a-dbc2a59fd23a697b`

### req-acdbbcde1af6f1a0

Stufe A: bis 25 % Verlandungszone – G42

Originalquelle: BY23_27.pdf, PDF-Seite 84.

- Zusammengeführt: Verlandungszone → **Verlandungsanteil** (`siltation_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-859fa2ab6afa1f42`

### req-c4fca7f613221755

Stufe B: über 25 % Verlandungszone – G43

Originalquelle: BY23_27.pdf, PDF-Seite 84.

- Zusammengeführt: Verlandungszone → **Verlandungsanteil** (`siltation_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-f2e6a357f2bad256`

### req-3996e321711be54c

Stufe B: über 25 % Verlandungszone – G44

Originalquelle: BY23_27.pdf, PDF-Seite 84.

- Zusammengeführt: Verlandungszone → **Verlandungsanteil** (`siltation_share`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-89ff066dd2d55d75`

### req-12b2f854cccb4bac

Bewirtschaftung von Teichen kleiner 0,5 ha.

Originalquelle: BY23_27.pdf, PDF-Seite 84.

- Zusammengeführt: Bewirtschaftung von Teichen kleiner 0,5 ha → **Teichfläche** (`area`). Das allgemeine Flächenmuster und die ausgeschriebene Teichgröße sind identisch. Die vorhandene Flächengrößenstruktur bleibt einmal mit explizitem Teichbezug erhalten.

Quellenanker: `fact-a-132b6218fdcca0ed`, `fact-a-d41b13b137680f96`

### req-8e74fc8a82759c04

Die Hauptnutzung (Mahd mit Abfuhr des Mähguts) hat jährlich in der Vegetationsperiode bis spätestens 15.11. zu erfolgen. Dies gilt auch bei NC 592.

Originalquelle: BY23_27.pdf, PDF-Seite 77.

- Zusammengeführt: Schnittzeitpunkt → **Hauptnutzung durch Mahd und Abfuhr** (`management_date`). Der Schnittzeitpunkt und der allgemeine Bewirtschaftungstermin beziehen sich auf dieselbe Hauptnutzung aus Mahd und Abfuhr. Ein Termin bleibt, mit beiden bereits getrennt erfassten Tätigkeiten verknüpft.

Quellenanker: `fact-a-005d8992b84d30d2`, `fact-a-2dcf22115951b9dd`, `fact-a-f009e20b85d4a817`, `fact-a-9a4f93837b0ef23c`

### req-ca04abaf4e4a1ee4

Mahd und Abfuhr bis einschl. 14.06., Bewirtschaftungsruhe vom 15.06. bis einschl. 31.08. (aus artenschutzrechtlichen Gründen, z. B. bei Brut gefährdeter Vogelarten auf der Förderfläche, oder wegen Nichtmähbarkeit aufgrund von z. B. Hochwasser sind nach Zustimmung der uNB Ausnahmen möglich). G26/D26 420 €/ha

Originalquelle: BY23_27.pdf, PDF-Seite 78.

- Zusammengeführt: Mahd und Abfuhr → **Mahd und Abfuhr** (`mowing_date`). Die Datumsangabe 14.06. wurde zweimal für dieselbe vollständige Mahd und Abfuhr erfasst. Das kanonische Termin-Subject bleibt mit dem vollständigen Tätigkeitsbezug erhalten.
- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Dieselbe Bewirtschaftungsruhe war als Pflichtdatum und als Verbotszeitraum doppelt erfasst. Die zeitlich vollständige Verbotsfassung bleibt; ein Mahdtermin ist hiervon unabhängig.

Quellenanker: `fact-a-4eb3f15fa603b569`, `a-96ab70777b413530`, `a-4e73bbd35adc4a29`

### req-92f50e9767c1e401

Bewilligungs-/Verpflichtungszeitraum Die Erneuerungsmaßnahmen sind in bis zu fünf aufeinanderfolgenden Erneuerungsperioden (jeweils 1. Oktober bis 28./29. Februar gem. § 39 Bundesnaturschutzgesetz) innerhalb von fünf Jahren (Bewilligungszeitraum) zu leisten. Der Bewilligungszeitraum beginnt dabei erst mit Zugang des Bewilligungsbescheids. Die erneuerte Hecke/das erneuerte Feldgehölz muss nach Ende der letzten Erneuerungsperiode noch mindestens fünf Jahre erhalten bleiben. Diese fünfjährige Zweckbindungsfrist tritt an die Stelle des in F.I.2 genannten Verpflichtungszeitraums.

Originalquelle: BY23_27.pdf, PDF-Seite 31.

- Zusammengeführt: Zweckbindungsfrist/Erhaltung → **Erhaltungsdauer** (`retention_period`). Zweckbindung/Erhaltung und das allgemeine Dauermuster beschreiben dieselben mindestens fünf Jahre nach der letzten Erneuerungsperiode. Der separate fünfjährige Bewilligungszeitraum bleibt unberührt.

Quellenanker: `fact-a-ff9c96f049692eaf`, `fact-a-70c199b9498194e0`, `fact-a-822d60ec583696ac`

### req-6d0a7bff5e02cb20

Die Mindestgröße einer Vorhabenfläche beträgt 0,01 ha. Die Hecken und Feldgehölze müssen auf landwirtschaftlich genutzten oder nutzbaren Flächen liegen oder daran angrenzen. Auf Flächen in der VNP-Förderkulisse gemäß Teil III „zu 3.1 Fördervoraussetzungen“ können Zuwendungen nach Abstimmung mit der zuständigen unteren Naturschutzbehörde gewährt werden. Der Antragsteller muss eine Berechtigung zur Heckenerneuerung besitzen. Es muss ein Konzept zur Erneuerung der Hecke und/oder des Feldgehölzes von einem zertifizierten Konzeptersteller vorliegen, in welchem die notwendigen Erneuerungsmaßnahmen festgelegt sind.

Originalquelle: BY23_27.pdf, PDF-Seite 32.

- Zusammengeführt: Vorhabenfläche Hecke/Feldgehölz → **Vorhabenfläche Hecke/Feldgehölz** (`project_area`). Die Vorhabenfläche für Hecken/Feldgehölze und das allgemeine Flächenmuster belegen dieselbe Mindestgröße. Das bereits vorhandene Subject project_area bezeichnet diese Fläche passend.

Quellenanker: `fact-a-a1e5be906de54619`, `fact-a-ecd61dcc9e5aa12f`

### req-953d57c1385db4f4

Bewilligungs-/Verpflichtungszeitraum Der Bewilligungszeitraum beträgt zwei Jahre ab Zugang des Bewilligungsbescheids. Ein gepflegter Streuobstbaum muss nach dem durchgeführten Pflegeschnitt noch mindestens fünf Jahre erhalten bleiben. Die Zweckbindungsfrist beginnt am 1. Januar des auf den Zahlungsantrag folgenden Kalenderjahres. Diese Zweckbindungsfrist tritt an die Stelle des in F.I.2 genannten Verpflichtungszeitraums.

Originalquelle: BY23_27.pdf, PDF-Seite 35.

- Zusammengeführt: Zweckbindungsfrist/Erhaltung → **Erhaltung des gepflegten Streuobstbaums** (`retention_period`). Die fünfjährige Erhaltung des gepflegten Streuobstbaums war zweifach erfasst. Der zweijährige Bewilligungszeitraum und der eigene Beginn der Zweckbindung bleiben getrennt.

Quellenanker: `fact-a-adeb12b685db933e`, `fact-a-99a8adbe5c263547`, `fact-a-4320be573e52745e`, `fact-a-8fe9bc7be7c0091b`, `fact-a-a908779fcb39c6e0`

### req-0ba2b650f24ab6fd

Bewilligungs-/Verpflichtungszeitraum Der Bewilligungszeitraum beträgt zwei Jahre und wird von der Bewilligungsbehörde individuell festgelegt. Die Zweckbindungsfrist beträgt fünf Jahre ab Auszahlung. Diese fünfjährige Zweckbindungsfrist tritt an die Stelle des in F.I.2 genannten Verpflichtungszeitraums.

Originalquelle: BY23_27.pdf, PDF-Seite 39.

- Zusammengeführt: Zweckbindungsfrist/Erhaltung → **Erhaltungsdauer** (`retention_period`). Die Quelle nennt exakt fünf Jahre Zweckbindung ab Auszahlung. Das zusätzliche mindestens war eine ungenaue Altextraktion derselben Frist; retention_period mit eq bleibt.

Quellenanker: `fact-a-4ad154c3e6d91e43`, `fact-a-b8579323610ebc02`, `fact-a-dddc78a87cfa02ed`

### req-d596591fca2fcf68

Bewilligungs-/Verpflichtungszeitraum Der Bewilligungszeitraum beträgt zwei Jahre und beginnt erst mit Zugang des Bewilligungsbescheids. Die geförderte Steinmauer ist ab Auszahlung für mindestens fünf Jahre zu erhalten. Diese fünfjährige Zweckbindungsfrist tritt an die Stelle des in F.I.2 genannten Verpflichtungszeitraums.

Originalquelle: BY23_27.pdf, PDF-Seite 43.

- Zusammengeführt: Zweckbindungsfrist/Erhaltung → **Erhaltungsdauer** (`retention_period`). Die geförderte Steinmauer ist ab Auszahlung mindestens fünf Jahre zu erhalten. Derselbe Zeitraum war unter zwei Subjects doppelt erfasst.

Quellenanker: `fact-a-2d8aba0851973e7b`, `fact-a-d77cb78cef61803e`, `fact-a-2f3947e582fe3bec`

### req-96d608e4ac15ca4b

Bewilligungs-/Verpflichtungszeitraum Der Bewilligungszeitraum beträgt zwei Jahre und wird von der Bewilligungsbehörde individuell festgelegt. Die Zweckbindungsfrist beträgt fünf Jahre ab Auszahlung. Diese fünfjährige Zweckbindungsfrist tritt an die Stelle des in F.I.2 genannten Verpflichtungszeitraums.

Originalquelle: BY23_27.pdf, PDF-Seite 46.

- Zusammengeführt: Zweckbindungsfrist/Erhaltung → **Erhaltungsdauer** (`retention_period`). Die Quelle nennt exakt fünf Jahre Zweckbindung ab Auszahlung. Das zusätzliche mindestens war eine ungenaue Altextraktion derselben Frist; retention_period mit eq bleibt.

Quellenanker: `fact-a-1fcfff26b55649eb`, `fact-a-f2d2c7693df44c2e`, `fact-a-e42da331e257c218`

### req-7b1e84238b9051b0

Eine förderschädliche Teilidentität liegt vor, wenn eine Überschneidungsrelevante Agrarumweltverpflichtung Teil der entsprechenden Bewirtschaftungsbeschränkung einer Rechtsvorschrift ist. Beispiel: AUM-Verpflichtung ist ein „Verzicht auf mineralische Düngung“ und in der Naturschutzgebietsverordnung ist ein „Verbot jeglicher Düngung“ geregelt. Da die AUM-Verpflichtung „Verzicht auf mineralische Düngung“ nur ein Teil des „Verbots jeglicher Düngung“ ist, liegt eine Teilidentität vor.

Originalquelle: BY_07_14v2.pdf, PDF-Seite 3.

- Eigenständige Datenkorrektur: `fact-ad02c14bc1f8f176`. Dieser Absatz erläutert anhand zweier verschiedener Verbote die förderschädliche Teilidentität. Es ist ein Beispiel einer Definition, keine zusätzliche Düngeverpflichtung jeder zugeordneten Maßnahme. Beide Vergleichsgegenstände bleiben getrennt.
- Eigenständige Datenkorrektur: `fact-dab1cd1674029567`. Dieser Absatz erläutert anhand zweier verschiedener Verbote die förderschädliche Teilidentität. Es ist ein Beispiel einer Definition, keine zusätzliche Düngeverpflichtung jeder zugeordneten Maßnahme. Beide Vergleichsgegenstände bleiben getrennt.

Quellenanker: `fact-a-c8d79423f2f9d3bd`, `fact-a-f1cb2eb42f2ae761`

### req-ad7cc0bb4cdd5027

Bewirtschaftungsruhe 15.03. bis einschließlich 31.08.

Originalquelle: BY_07_14v2.pdf, PDF-Seite 11.

- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Zwei Darstellungen desselben Bewirtschaftungsruhe-Zeitraums werden zu einem vollständigen Verbotsfenster vereinigt.

Quellenanker: `fact-a-26f56527d1745ad5`, `fact-a-e077d698636a3a50`, `fact-a-72f76a285dad3448`

### req-88a6539995dc1405

Bewirtschaftungsruhe 15.03. bis einschließlich 01.08.

Originalquelle: BY_07_14v2.pdf, PDF-Seite 12.

- Zusammengeführt: Bewirtschaftungsruhe → **Bewirtschaftungsruhe** (`management_rest`). Zwei Darstellungen desselben Bewirtschaftungsruhe-Zeitraums werden zu einem vollständigen Verbotsfenster vereinigt.

Quellenanker: `fact-a-c464ea7495f150a4`, `fact-a-eff6064b815a12a9`, `fact-a-57a902aa7a6f7077`

### req-f45e70ad9dcf9a30

Die in die Maßnahme einbezogene Fläche kann im Rahmen des Greenings als ökologische Vorrangfläche mit den Varianten „Feldrand“ (NC: 058), „Pufferstreifen“ (NC: 056), „Ackerstreifen an Waldrändern“ (NC: 054) und „Brachliegende Flächen“ (NC: 062) beantragt werden. Dabei sind zusätzliche Auflagen zu beachten: o Die Maximalbreite beträgt beim „Feldrand“: 20 m, beim „Pufferstreifen“: 20 m und beim „Ackerstreifen an Waldrändern“: 10 m. o Chemischer Pflanzenschutz ist nicht zulässig. Einzelpflanzenbekämpfung ist nach Zustimmung des AELF möglich. o Für die einzelnen Varianten gelten Einschränkungen bei der Nutzung: – „Feldrand“: keinerlei ldw. Erzeugung während des gesamten Antragsjahres möglich. Vom 01.04.-30.06. ist kein Zerkleinern oder Mähen des Aufwuchses zulässig. – „Pufferstreifen“: keine ldw. Erzeugung, aber Schnittnutzung und Beweidung erlaubt, sofern vom angrenzenden Ackerland unterscheidbar. Vom 01.04.-30.06. ist jedoch kein Zerkleinern oder Mähen des Aufwuchses zulässig. – „Ackerstreifen an Waldrändern“: keine ldw. Erzeugung, aber Schnittnutzung und Beweidung erlaubt, sofern vom angrenzenden Ackerland unterscheidbar. Vom 01.04.-30.06. ist jedoch kein Zerkleinern oder Mähen des Aufwuchses zulässig. – „Brachliegende Flächen“: keinerlei ldw. Erzeugung während des gesamten Antragsjahres möglich. Vom 01.04.-30.06. ist kein Zerkleinern oder Mähen des Aufwuchses zulässig.

Originalquelle: BY_14_20_v3.pdf, PDF-Seite 30.

- Eigenständige Datenkorrektur: `fact-1bc670a73f8f219f`. Eigenständige Maximalbreite der Variante Feldrand; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-09219d136cf655f7`. Eigenständige Maximalbreite der Variante Pufferstreifen; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-881860ef6aaf63b4`. Eigenständige Maximalbreite der Variante Ackerstreifen an Waldrändern; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.

Quellenanker: `fact-a-a327c84123568bbb`, `fact-a-03f19d36e59af9bf`, `fact-a-697d1a283d212735`, `fact-a-63c562db287c1168`, `fact-a-b6de2e44da8c33ac`

### req-ff896b306df48a28

Die in die Maßnahme einbezogene Fläche kann im Rahmen des Greenings als ökologische Vorrangfläche mit der Variante „Zwischenfrucht oder Grasuntersaat“ beantragt werden. Dabei sind zusätzliche Auflagen zu beachten: o Die Aussaat der „Zwischenfrucht“ ist frühestens ab dem 16.07. möglich. o Als „Zwischenfrucht“ sind nur Kulturpflanzenmischungen aus mind. 2 Arten zulässig. Der Anteil einer Art darf max. 60 % an den Samen der Mischung betragen. Der Anteil von Gräsern an den Samen darf nicht über 60 % liegen. Es sind nur Arten gemäß Anlage 3 der Direktzahlungen- Durchführungsverordnung zulässig. o Die „Grasuntersaat“ darf nur aus Gräsern bestehen. o Im Antragsjahr ist nach der Vorkultur kein mineralischer N-Dünger zulässig. o Beweiden, Walzen, Schlegeln oder Häckseln ist zulässig.

Originalquelle: BY_14_20_v3.pdf, PDF-Seite 31.

- Eigenständige Datenkorrektur: `fact-1d90f9b419ab3a5a`. Höchstens 60 % für den Anteil jeder einzelnen Art an der Saatmischung; dieser Gegenstand unterscheidet sich vom Gesamtanteil aller Gräser.
- Eigenständige Datenkorrektur: `fact-a4ee83c073f665d7`. Die Quelle sagt nicht über 60 % Gräser. gt war falsch; die Grenze lautet lte. Alle Gräser zusammen und jede Einzelart sind verschiedene Bezugsgrößen und bleiben zwei Fakten.

Quellenanker: `fact-a-b55562c4b954e151`, `fact-a-cdaa2aa01c9cc81e`, `fact-a-e9a0134782dff666`, `fact-a-3034471427abdcaf`, `fact-a-1041cc4325d29d97`, `fact-a-2b5f25d4f7febd4c`

### req-8181ab34cbf7bac5

Die in die Maßnahme einbezogene Fläche kann im Rahmen des Greenings als ökologische Vorrangfläche mit den Varianten „Feldrand“ (NC: 058), „Pufferstreifen“ (NC: 056), „Ackerstreifen an Waldrändern“ (NC: 054) und „Brachliegende Flächen“ (NC: 062) beantragt werden. Dabei sind zusätzliche Auflagen zu beachten: o Die Maximalbreite beträgt beim „Feldrand“: 20 m, beim „Pufferstreifen“: 20 m und beim „Ackerstreifen an Waldrändern“: 10 m. o Chemischer Pflanzenschutz ist nicht zulässig. Einzelpflanzenbekämpfung ist nach Zustimmung des AELF möglich. o Bei „Feldrand“ und „Brachliegende Flächen“ ist keinerlei ldw. Erzeugung während des gesamten Antragsjahres zulässig. o Ab 02.09. ist bei allen Varianten der Anbau einer Folgekultur, die im darauffolgenden Jahr geerntet wird, mit dem erforderlichen Pflanzenschutz zulässig.

Originalquelle: BY_14_20_v3.pdf, PDF-Seite 33.

- Eigenständige Datenkorrektur: `fact-28a5b8c4a71c80fb`. Eigenständige Maximalbreite der Variante Feldrand; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-25d98186da798c37`. Eigenständige Maximalbreite der Variante Pufferstreifen; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-34e2fd3c18282a90`. Eigenständige Maximalbreite der Variante Ackerstreifen an Waldrändern; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.

Quellenanker: `fact-a-79464b3a47be7bd2`, `fact-a-cdcb9d80978889f5`, `fact-a-196851bcc79b5479`, `fact-a-f2c5ace735ab8d24`

### req-5338c08d6ca9830a

Höhe der Zuwendung: In Abhängigkeit von der einzelflächenbezogenen Ertragsmesszahl (EMZ): – bis zu einer EMZ von 5.000 600 €/ha – je weitere 100 EMZ 15 €/ha Die Berechnung der maßgeblichen EMZ für das jeweilige Feldstück wird nach den Flächenangaben des Antragstellers bzw. nach den ermittelten Flächen durchgeführt. Die in die Maßnahme einbezogene Fläche kann im Rahmen des Greenings als ökologische Vorrangfläche mit den Varianten „Feldrand“ (NC: 058), „Pufferstreifen“ (NC: 056), „Ackerstreifen an Waldrändern“ (NC: 054) und „Brachliegende Flächen“ (NC: 062) beantragt werden. Dabei sind zusätzliche Auflagen zu beachten: Die Maximalbreite beträgt beim „Feldrand“: 20 m, beim „Pufferstreifen“: 20 m und beim „Ackerstreifen an Waldrändern“: 10 m.

Originalquelle: BY_14_20_v3.pdf, PDF-Seite 33; BY_14_20_v3.pdf, PDF-Seite 34.

- Eigenständige Datenkorrektur: `fact-ba5f460a9fba3e3b`. Eigenständige Maximalbreite der Variante Feldrand; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-dcfe824965abd23c`. Eigenständige Maximalbreite der Variante Pufferstreifen; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.
- Eigenständige Datenkorrektur: `fact-d777c90266434501`. Eigenständige Maximalbreite der Variante Ackerstreifen an Waldrändern; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.

Quellenanker: `fact-a-33555cccee07b7f9`, `fact-a-ec1cd700a3fca73e`, `fact-a-69a69a09a3054272`

### req-ac09407c99411dd2

Voraussetzung für die Gewährung einer Zuwendung ist, dass die Zuwendungsempfänger sich verpflichten, eine der unter Nummer 2 bezeichneten Agrarumweltmaßnahmen für die Dauer von mindestens 5 Jahren durchzuführen,

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 3.

- Zusammengeführt: Grundverpflichtung (Übergangsregelungen ab 2020 siehe Text) → **Verpflichtungszeitraum** (`commitment_period`). Beide Fakten bezeichnen dieselbe Mindestdauer der Agrarumweltverpflichtung. Der nicht im Absatz belegte Hinweis auf Übergangsregeln wird nicht im Subject fortgeschrieben.

Quellenanker: `fact-a-4b8dbd1fc1bcf7df`, `a-v5-nw-85248dc123259274`, `fact-a-f5069df471d2fe9d`

### req-0dbf4957dcbdbe05

Die Bestimmungen der InVeKoS-Verordnung sind anzuwenden. Dieses gilt insbesondere hinsichtlich Referenzflächensystem (§ 3), landwirtschaftlicher Parzellen (§ 4), elektronischer Kommunikation (§ 6) sowie Duldungs-, Mitwirkungs-, Nachweis- und Meldepflichten (Abschnitt 8). Es gilt abweichend eine Mindestschlaggröße von 0,01 Hektar.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 23.

- Zusammengeführt: Mindestschlaggröße → **Feldstückgröße** (`plot_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-72d33414d040f19e`, `fact-a-2d1e2f979b98e0f6`

### req-74ece950828fcd2f

Auf der Ackerfläche des Betriebes werden jährlich mindestens fünf verschiedene Hauptfruchtarten mit einem Anteil von mindestens 10 Prozent und maximal 30 Prozent der Ackerfläche angebaut. Der Umfang von Flächen mit Raufuttergemengen, die Leguminosen enthalten, kann bis 40 Prozent der Ackerfläche betragen.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 6.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne je Hauptfruchtart wurde zusätzlich als zwei Einzelgrenzen erfasst. Ein main_crop_share-Fakt enthält beide Grenzen und den jährlichen Bezug.
- Zusammengeführt: Leguminosenanteil → **Raufuttergemenge mit Leguminosen** (`fodder_main_crop_share`). 40 % beziehen sich auf die mit leguminosenhaltigen Raufuttergemengen belegte Ackerfläche, nicht auf den Leguminosenanteil innerhalb eines Gemenges. Das fachlich passende vorhandene Futterkultur-Subject erhält den Flächenbezug und das Thema crop_management statt livestock_husbandry.

Quellenanker: `fact-a-6ce398e5dec492c0`, `fact-a-11d81114d1297dd0`, `fact-a-0627c5320ea9018e`, `fact-a-78bf794c68aec5c5`, `fact-a-eb4512e9dc429a8b`, `fact-a-41ee9e17c0205ac9`

### req-23bbf370d5c1d226

Gemüse und andere Gartengewächse dürfen auf maximal 30 Prozent der Ackerflächen angebaut werden.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 6.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gemüse und Gartengewächse** (`gem_se_und_gartengew_chse`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-00037c049b6d8836`, `fact-a-403242ee65946379`

### req-8a9af7c77b639c2b

Auf mindestens 10 Prozent der Ackerfläche sind Leguminosen oder ein Gemenge, das Leguminosen enthält, anzubauen.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 6.

- Zusammengeführt: Leguminosen oder leguminosenhaltige Gemenge → **Leguminosen oder leguminosenhaltige Gemenge** (`legume_share`). Derselbe Anbauflächenanteil war unter allgemeinem und konkretem Leguminosenbegriff doppelt erfasst. legume_share bleibt mit dem belegten Kultur-/Prämienbezug erhalten.

Quellenanker: `fact-a-8cde951658105a25`, `fact-a-f8dac0a83a1ae7e6`

### req-ee59a2b1d1e4851f

Bemessungsgrundlage Die Höhe der jährlichen Zuwendung beträgt je Hektar förderfähiger Ackerfläche 90 Euro, im Fall der gleichzeitigen Förderung ökologischer Produktionsverfahren 65 Euro. Bei mit dem Flächenverzeichnis nachgewiesenem Anbau von großkörnigen Leguminosen in einem Umfang von 10 Prozent oder mehr an der berücksichtigungsfähigen Ackerfläche erhöht sich die Zuwendung je Hektar förderfähiger Ackerfläche auf 125 Euro, im Fall der gleichzeitigen Förderung ökologischer Produktionsverfahren auf 90 Euro. Soweit eine Fläche mit Leguminosen als ökologische Vorrangfläche nach Nummer 10 des Artikels 45 der Delegierten Verordnung (EU) Nr. 639/2014 ausgewiesen ist, wird die Zuwendung um 20 Euro je Hektar förderfähiger Ackerfläche abgesenkt.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 7.

- Zusammengeführt: Großkörnige Leguminosen für erhöhte Prämie → **Großkörnige Leguminosen für erhöhte Prämie** (`legume_share`). Derselbe Anbauflächenanteil war unter allgemeinem und konkretem Leguminosenbegriff doppelt erfasst. legume_share bleibt mit dem belegten Kultur-/Prämienbezug erhalten.

Quellenanker: `fact-a-162766b8e5b619ac`, `fact-a-81d5c9795fcadf05`

### req-fb980ebc5837aee3

Im Gesamtbetrieb ist jährlich durchschnittlich ein Viehbesatz von mindestens 0,60 und höchstens 1,40 raufutterfressenden Großvieheinheiten (RGV) je Hektar Dauergrünland einzuhalten; der Viehbesatz von mindestens 0,60 RGV je Hektar Dauergrünland darf darüber hinaus an nicht mehr als 50 Tagen eines Verpflichtungsjahres unterschritten werden (Ermittlung des Viehbesatzes erfolgt mit dem Umrechnungsschlüssel gemäß Anlage 1).

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 7.

- Zusammengeführt: Raufutterfresserbesatz → **Jährlich durchschnittlicher Viehbesatz** (`annual_stocking_density`). Der jährliche durchschnittliche Raufutterfresserbesatz ist zweimal mit derselben Spanne erfasst. Die bereits ausführlich modellierte Fassung mit Jahresdurchschnitt und Dauergrünlandbezug bleibt.
- Zusammengeführt: Unterschreitung von 0,60 RGV/ha → **Tage mit Unterschreitung des Mindestviehbesatzes** (`stocking_shortfall_days`). Die höchstens 50 Unterschreitungstage im Verpflichtungsjahr wurden doppelt erfasst. Die Fassung stocking_shortfall_days bleibt mit der vorhandenen Bedingungsregel verknüpft; der tägliche Unterschreitungsschwellenwert bleibt getrennt.

Quellenanker: `fact-a-ba9b94255e04215b`, `fact-a-6b29073a86a5128c`, `fact-a-04635ce3e81979fe`, `fact-a-0e6d834b8c986c9f`, `fact-a-db22d28b4a750bdd`

### req-83906200b9a5e593

Das Dauergrünland ist mindestens einmal jährlich zu nutzen.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 9.

- Zusammengeführt: Grünlandnutzung → **Jährliche Dauergrünlandnutzung** (`annual_management_frequency`). Die jährliche Mindestnutzung des Dauergrünlands und das Häufigkeitsmuster sind derselbe Sachverhalt.

Quellenanker: `fact-a-b5123f4157afcbde`, `fact-a-d6a70343a60244a4`

### req-3ba6b8e91c54364e

Es werden auf der Acker- oder Dauerkulturfläche des Betriebs ein- oder mehrjährige - Blüh- und Schonstreifen in einer Breite von mindestens 6 bis höchstens 12 Metern entlang der Schlaggrenze oder innerhalb des Schlages oder - Blüh- und Schonflächen von maximal 0,25 Hektar je Schlag neu angelegt. Vor Aufnahme der Verpflichtung bestehende Blüh- und Schonstreifen oder Blüh- und Schonflächen sind nicht förderfähig. Ausgenommen von der Verpflichtung zur Neuanlage sind die unter Nummer 13.1 geregelten einjährigen Folgeanträge.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 13.

- Zusammengeführt: Flächengröße → **Blüh- oder Schonfläche je Schlag** (`bl_h_oder_schonfl_che_je_schlag`). Die Obergrenze 0,25 ha je Blüh-/Schonfläche und das allgemeine Flächenmuster belegen dieselbe Aussage. Die Alternative Streifenbreite bleibt gesondert erhalten.

Quellenanker: `fact-a-e8260de0358956bb`, `fact-a-e268fb2a6112370c`, `fact-a-311a78276f3239ae`

### req-3992f1180c692e6a

Bemessungsgrundlage Die Höhe der jährlichen Zuwendung beträgt je Hektar Blüh- und Schonstreifen oder Blüh- und Schonflächen 1 200 Euro. Die Bewilligung kann maximal 10 Prozent der zum Zeitpunkt der Grundantragstellung berücksichtigungsfähigen Acker- und Dauerkulturfläche umfassen. Für die jährliche Zuwendung werden Blühstreifen und Blühflächen mit einem Anteil bis zu 20 Prozent des Bezugsschlags berücksichtigt. Je Feldblock kann eine Blühfläche ohne direkten Kontakt zu anderen Blühflächen oder -streifen ohne Bezugsschlag gefördert werden. Die maximal förderfähige Größe einer einzelnen Blüh- oder Schonfläche beträgt in jedem Fall 0,25 Hektar. Soweit Blüh- und Schonstreifen oder Blüh- und Schonflächen als ökologische Vorrangfläche gemäß Artikel 46 der Verordnung (EU) Nr. 1307/2013 ausgewiesen sind, wird ein Betrag von 380 Euro je Hektar abgezogen.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 14; NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 15.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Förderanteil an Acker- und Dauerkulturfläche** (`f_rderanteil_an_acker_und_dauerkulturfl_che`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Blühanteil am Bezugsschlag** (`bl_hanteil_am_bezugsschlag`). Der Anteil von Blühflächen am Bezugsschlag und das generische Prozentmuster erfassen dieselbe 20-%-Grenze; der andere 10-%-Anteil hat einen anderen Nenner und bleibt eigenständig.
- Zusammengeführt: Flächengröße → **Einzelne Blüh- oder Schonfläche** (`einzelne_bl_h_oder_schonfl_che`). Die Einzelgrößenobergrenze der Blüh-/Schonfläche wurde zusätzlich ohne Gegenstand als allgemeine Fläche erfasst. Der konkrete Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-2a02509b4c7dcc13`, `fact-a-96bb71b9558e802e`, `fact-a-ff3035f12c553b30`, `fact-a-06b56041f208d86a`, `fact-a-35823eabc67c8d2b`, `fact-a-d1f301c4c69a9dba`

### req-a227bd5a31f529f6

Mischung A: Zwischenfrüchte 15–70 % und mindestens fünf Arten; Leguminosen einschließlich zugelassenem Rotklee/Esparsette 5–60 % und mindestens vier Arten. Knaulgras und Rohrglanzgras jeweils 0–5 %; nur bei überjähriger und zweijähriger Nutzung.

Originalquelle: NW_AUM_2015_Konsolidiert_Anlage_2.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Zwischenfruchtanteil Saatmischung A** (`zwischenfruchtanteil_saatmischung_a`). Die 15–70 % Zwischenfrüchte in Saatmischung A wurden zusätzlich als allgemeines Prozentmuster erfasst. Der konkrete Saatmischungsbezug bleibt.
- Zusammengeführt: Leguminosenanteil → **Leguminosenanteil Saatmischung A** (`leguminosenanteil_saatmischung_a`). Die 5–60 % Leguminosen in Saatmischung A wurden doppelt erfasst. Das genaue Subject bleibt; der bisher falsch auf die Zwischenfruchtzeile zeigende Textspan wird zur tatsächlich benannten Leguminosenzeile berichtigt.

Quellenanker: `a-1758a78e6cbf0f46`, `a-e9a72ad3600f917e`, `a-579c5728ad289a95`, `a-8244b1783e15cc13`

### req-cda041684b357fec

B; Gräser: 2 - 65 % und mindestens 2 Arten; Zwischenfrüchte: 10 - 25 % und mindestens 4 Arten; Leguminosen, einjährig: 0 - 20 %; Leguminosen, mehrjährig: 5 - 25 % und mindestens 2 Arten

Originalquelle: NW_AUM_2015_Konsolidiert_Anlage_2.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gräseranteil Saatmischung B** (`gr_seranteil_saatmischung_b`). Der artspezifische Anteil der Saatmischung B wurde zusätzlich unter einem allgemeinen Anteil-Subject erfasst. Einjährige und mehrjährige Leguminosen sowie Gräser und Zwischenfrüchte bleiben verschiedene Gegenstände.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Zwischenfruchtanteil Saatmischung B** (`zwischenfruchtanteil_saatmischung_b`). Der artspezifische Anteil der Saatmischung B wurde zusätzlich unter einem allgemeinen Anteil-Subject erfasst. Einjährige und mehrjährige Leguminosen sowie Gräser und Zwischenfrüchte bleiben verschiedene Gegenstände.
- Zusammengeführt: Leguminosenanteil → **Mehrjährige Leguminosen Saatmischung B** (`mehrj_hrige_leguminosen_saatmischung_b`). Der artspezifische Anteil der Saatmischung B wurde zusätzlich unter einem allgemeinen Anteil-Subject erfasst. Einjährige und mehrjährige Leguminosen sowie Gräser und Zwischenfrüchte bleiben verschiedene Gegenstände.
- Zusammengeführt: Einjährige Leguminosen Saatmischung B → **Einjährige Leguminosen Saatmischung B** (`einj_hrige_leguminosen_saatmischung_b`). Die Obergrenze 20 % für einjährige Leguminosen und die Spanne 0–20 % sind dieselbe nichtnegative Saatmischungsgrenze. Die vollständige ausgewiesene Spanne erhält den spezifischen einjährigen Leguminosenbezug.

Quellenanker: `a-v6-nw-ac00b4413d6444f0`, `a-v6-nw-73d26a09769af1a7`, `a-v6-nw-7fab314a574ff381`, `a-v6-nw-4a6e5fbb467fd706`, `a-v6-nw-d67eafb791339640`, `a-v6-nw-c9cdc3af211652df`, `a-v6-nw-752fed4ecc21e156`, `a-v6-nw-29dcbe9dd6e3312e`

### req-0aabd2e6d4dd7d00

In beiden Mischungen: Buchweizen (nicht steril) 0–30 %, Futterkohl 0–3 %, Waldstaudenroggen und Hafer zusammen 0–30 %. Mit Fußnote 1 gekennzeichnete Arten sind in Mischung A nur bei überjähriger oder zweijähriger Nutzung zulässig.

Originalquelle: NW_AUM_2015_Konsolidiert_Anlage_2.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Buchweizenanteil der Saatmischung** (`buchweizenanteil_der_saatmischung`). Das erste 0–30-%-Muster in der Quelle gehört zu Buchweizen und wiederholt dessen Obergrenze. Der gleich hohe gemeinsame Anteil von Waldstaudenroggen und Hafer ist ein anderer Gegenstand und bleibt erhalten.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Futterkohlanteil der Saatmischung** (`futterkohlanteil_der_saatmischung`). Die ausgeschriebene Futterkohl-Obergrenze und das 0–3-%-Muster sind dieselbe Saatmischungsgrenze.

Quellenanker: `a-95ea83e9414c8771`, `a-5b41e82fd16db9eb`

### req-db31019e424313f4

Nach der Ernte der Hauptfrüchte werden zum Zweck der Winterbegrünung Zwischenfrüchte (einschließlich Untersaaten, die nach der Ernte der Hauptfrucht über Winter beibehalten werden) auf mindestens 20 Prozent der Ackerflächen in der Förderkulisse nach Nummer 11.1 angebaut. Der jährliche Mindestumfang für den Zwischenfruchtanbau bemisst sich nach der zum Zeitpunkt der Grundantragstellung in der Förderkulisse bewirtschafteten Ackerfläche.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 15; NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 16.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Zwischenfruchtanteil an der Ackerfläche in der Förderkulisse** (`zwischenfruchtanteil_an_der_ackerfl_che_in_der_f_rderkulisse`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-4eccc1057c52dcb6`, `fact-a-ea98c72b1dda55c9`, `fact-a-b04d14d9f753a3b8`

### req-dc41de4ac2c69d35

Bemessungsgrundlage Die Höhe der jährlichen Zuwendung beträgt je Hektar Zwischenfrucht 97 Euro, im Fall einer gleichzeitigen Förderung eines ökologischen Anbauverfahrens auf Grundlage der Verordnung (EU) Nr. 1305/2013 beträgt die jährliche Zuwendung je Hektar Zwischenfrucht 58 Euro. Die Bewilligung auf den Grundantrag nach Nummer 13.1 hin kann maximal 50 Prozent der zum Zeitpunkt der Grundantragstellung berücksichtigungsfähigen Ackerfläche in der Förderkulisse nach Nummer 11.1 umfassen. Soweit mit Untersaaten oder Zwischenfrüchten bestellte Flächen als ökologische Vorrangfläche gemäß Artikel 46 der Verordnung (EU) Nr. 1307/2013 ausgewiesen sind, wird bei diesen Flächen ein Betrag von 75 Euro je Hektar abgezogen.

Originalquelle: NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 17; NW_AUM_2015_Konsolidiert_bis_2021-11-12.pdf, PDF-Seite 18.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Maximal bewilligter Zwischenfruchtanteil an der Ackerfläche der Kulisse** (`maximal_bewilligter_zwischenfruchtanteil_an_der_ackerfl_che_der_kulisse`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-5c4ebf375697557b`, `fact-a-66ccfaa9cf699bf8`

### req-caf95ef73ef049c5

Auf der Ackerfläche des Betriebes werden jährlich mindestens fünf verschiedene Hauptfruchtarten mit einem Anteil von mindestens 10 Prozent und maximal 30 Prozent der Ackerfläche angebaut. Für die Abgrenzung von Hauptfruchtarten gelten die Regelungen entsprechend der Anlage 5 Nummer 2 der GAP-Direktzahlungen-Verordnung.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 5.

- Zusammengeführt: Anteil einer Hauptfruchtart; Anteil einer Hauptfruchtart → **Anteil einer Hauptfruchtart** (`main_crop_share`). Die vollständige Spanne je Hauptfruchtart wurde zusätzlich als zwei Einzelgrenzen erfasst. Ein main_crop_share-Fakt enthält beide Grenzen und den jährlichen Bezug.

Quellenanker: `fact-a-d2fe4319b71e4fde`, `fact-a-e892c1e76dc2faf5`, `fact-a-3e569897220b4b28`, `fact-a-4aabdf1cdb0b975b`

### req-bd03ea40b83bdee6

Gemüse und andere Gartengewächse werden auf maximal 30 Prozent der Ackerflächen angebaut.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 5.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gemüse und Gartengewächse** (`gem_se_und_gartengew_chse`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-cad7fe8cd3d58039`, `fact-a-26de181dc32fd4dc`

### req-b610ac86e6d07025

Auf mindestens 10 Prozent der Ackerfläche werden großkörnige Leguminosen angebaut.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 6.

- Zusammengeführt: Großkörnige Leguminosen → **Großkörnige Leguminosen** (`legume_share`). Derselbe Anbauflächenanteil war unter allgemeinem und konkretem Leguminosenbegriff doppelt erfasst. legume_share bleibt mit dem belegten Kultur-/Prämienbezug erhalten.

Quellenanker: `fact-a-b7b9a4a4abe1a772`, `fact-a-72ad97350b7a0d46`

### req-beddd986a7bf2d1b

Für die Maßnahmen der Nummer 7, 8, 10, 11, 12 und 13 gilt eine Mindestschlaggröße von 0,1 Hektar.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 20.

- Zusammengeführt: Mindestschlaggröße → **Feldstückgröße** (`plot_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-v6-nw-af938878d6be0a54`

### req-d9cbc793555850bf

Für die Maßnahme der Nummer 9 gilt eine Mindestschlaggröße von 0,01 Hektar.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 20.

- Zusammengeführt: Mindestschlaggröße → **Feldstückgröße** (`plot_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `a-v6-nw-66bbc3fdbe334e66`

### req-03fb73e8bc4cd332

Bemessungsgrundlage Die Höhe der jährlichen Zuwendung beträgt je Hektar Buntbrache 1 620 Euro. Die Bewilligung kann maximal 10 Prozent der zum Zeitpunkt der Grundantragstellung zuwendungsfähigen Acker- und Dauerkulturfläche entsprechend Nummer 4.2 umfassen. Über die Notwendigkeit, darüber hinaus absolute Obergrenzen für die Bewilligung festzulegen, wird jährlich neu entschieden. Für Buntbrachen an Oberflächengewässern kann keine Zuwendung gewährt werden.

Originalquelle: NW_AUM_2023_2027_Stand_2025-04-24.pdf, PDF-Seite 14.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Förderanteil an der Acker- und Dauerkulturfläche** (`f_rderanteil_an_der_acker_und_dauerkulturfl_che`). Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.

Quellenanker: `fact-a-62a039c7a1935d8e`, `fact-a-15bad5491f28b7b8`

### req-e47d51b717da3a83

Gräser: Rohrglanzgras Phalaris arundinacea x 0 - 1 %; Knaulgras Dactylis glomerata x 0 - 1 %; (Glatthafer Arrhenaterum elatius x / Rohrschwingel Festuca arundinacea x / Wiesenschwingel Festuca pratensis x / Wiesenlieschgras Phleum pratense x): 0 - 3 %

Originalquelle: NW_AUM_2023_2027_Anlage_1.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Rohrglanzgras Saatgut** (`rohrglanzgras_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Übrige aufgeführte Gräser Saatgut** (`brige_aufgef_hrte_gr_ser_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `a-v6-nw-eeaf25167d98d78a`, `a-v6-nw-5bed7454fd9129b5`, `a-v6-nw-d4d15ed48b3341cf`, `a-v6-nw-c8f55fd9b527415e`, `a-v6-nw-a35ba16e8305e310`, `a-v6-nw-b917fe3a00c67172`, `a-v6-nw-ab68978d3a6a77e0`

### req-900cdd1c428637a5

Zwischenfrüchte: 10 - 20 %, mind. 3 Arten; Borretsch Borago officinalis 0 - 5 %; Färberdistel Carthamus tinctorius x; Koriander Coriandrum sativum x; Buchweizen (nicht steril) Fagopyrum esculentum u. F. tartaricum ≤ 20 %; Fenchel Foeniculum vulgare x; Ramtillkraut Guizotia abyssinica x; Sonnenblume (Pollen bildend) Helianthus annuus x; Öllein Linum usitatissimum x; Phacelia Phacelia tanacetifolia 0 - 7 %

Originalquelle: NW_AUM_2023_2027_Anlage_1.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Zwischenfrüchte in Buntbrachenmischung** (`zwischenfr_chte_in_buntbrachenmischung`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Borretsch Saatgut** (`borretsch_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Buchweizen Saatgut** (`buchweizen_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Phacelia Saatgut** (`phacelia_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `a-v6-nw-a3b0a96511e93e1e`, `a-v6-nw-40f1eb3558b727a9`, `a-v6-nw-662437599c5088e0`, `a-v6-nw-a56b2349659db074`, `a-v6-nw-eaad9bac636bc32f`

### req-87ca855d1fd87743

Kreuzblütler: 0 - 10 %; Sommerraps Brassica napus x; Winterraps Brassica napus x; Futterkohl (Markstammkohl) Brassica oleracea var. medullosa 0 - 3 %; Winterrübsen Brassica rapa var. silvestris x; Ölrettich Raphanus sativus var. oleiformis x; Gelbsenf Sinapis alba 0 - 5 %

Originalquelle: NW_AUM_2023_2027_Anlage_1.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Futterkohl Saatgut** (`futterkohl_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.
- Zusammengeführt: Flächen- oder Bestandsanteil → **Gelbsenf Saatgut** (`gelbsenf_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `a-v6-nw-2c9788f2403c8bb3`, `a-v6-nw-f1f59307ad0babc2`, `a-v6-nw-8e0fb22fd1190c68`, `a-v6-nw-aa936a45112de8dc`

### req-545f928bc7cb49a7

Leguminosen, mehrjährig: 20 - 40 %, mind. 2 Arten; Hornschotenklee Lotus corniculatus x; Gelbklee Medicago lupulina x; Blaue Luzerne Medicago sativa x; Esparsette Onobrychis viciifolia x; Schwedenklee Trifolium hybridum x; Rotklee Trifolium pratense x; Weißklee Trifolium repens x

Originalquelle: NW_AUM_2023_2027_Anlage_1.pdf, PDF-Seite 1.

- Zusammengeführt: Leguminosenanteil → **Mehrjährige Leguminosen Saatgut** (`mehrj_hrige_leguminosen_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `a-v6-nw-de079993decb43d6`, `a-v6-nw-b6b1bc330a66adc0`

### req-6f468ff7f571f4f4

Getreide: 0 - 25 %; Hafer Avena sativa x; Waldstaudenroggen Secale multicaule 0 - 10 %

Originalquelle: NW_AUM_2023_2027_Anlage_1.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Waldstaudenroggen Saatgut** (`waldstaudenroggen_saatgut`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `a-v6-nw-7b48d218e172e560`, `a-v6-nw-bc6c39684ff7ae9f`, `a-v6-nw-5bb1148f94418d92`, `a-v6-nw-e74c2bc0eb1060c5`

### req-6c8eec6ff506d07e

Für die Anlage von Flächen mit mehrjährigen Wildpflanzenmischungen ist eine Saatgutmischung zu verwenden, die mindestens 12 Arten der folgenden Liste enthält, von denen mindestens zwei als Kulturpflanzenarten eingestuft sind. Eine einzelne Art darf höchstens einen Gewichtsanteil von 15 Prozent der Saatgutmischung ausmachen.

Originalquelle: NW_AUM_2023_2027_Anlage_2.pdf, PDF-Seite 1.

- Zusammengeführt: Flächen- oder Bestandsanteil → **Gewichtsanteil jeder einzelnen Art** (`gewichtsanteil_jeder_einzelnen_art`). Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.

Quellenanker: `fact-a-42b5fad7adc6e927`, `fact-a-b038a712707c015a`, `fact-a-cdcc2a82715ce1e0`, `fact-a-823173872e24b794`

### req-bdb0aad493c9ba95

Antragsverfahren Der Antrag auf Gewährung einer Zuwendung ist bis zum 30. Juni des jeweiligen Jahres vor Beginn des Verpflichtungszeitraumes über das elektronische Antragsverfahren des Landes Nordrhein- Westfalen bei der Bewilligungsbehörde zu stellen.

Originalquelle: NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 11.

- Zusammengeführt: Verpflichtungsbeginn oder -ende → **Grundantragsfrist vor Verpflichtungsbeginn** (`grundantragsfrist_vor_verpflichtungsbeginn`). Der 30. Juni bezeichnet die Grundantragsfrist vor Verpflichtungsbeginn. Die gleiche Datumsangabe unter Verpflichtungsbeginn/-ende war ein falsch benanntes Duplikat; die konkrete Antragsfrist bleibt.

Quellenanker: `fact-a-cdf07c498ded6b0d`, `fact-a-78fcd624648c409e`

### req-b9543cfaca68abc3

Der Verpflichtungszeitraum beginnt am 1. Januar des ersten Verpflichtungsjahres. Verpflichtungsjahr ist das Kalenderjahr.

Originalquelle: NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 11.

- Zusammengeführt: Beginn des Verpflichtungsjahres → **Beginn des Verpflichtungszeitraums** (`commitment_date`). Beide Datumsfakten meinen den Beginn der Verpflichtung am 1. Januar des ersten Verpflichtungsjahres. Die zusätzliche jährliche Wiederholung eines Vertragsbeginns war unpassend.

Quellenanker: `fact-a-402a1939b4120307`, `fact-a-53298b54add99638`

### req-91b4e493cda3e8ef

Zur Umsetzung der Vorschriften zu einem integrierten Verwaltungs- und Kontrollsystemen gemäß Titel IV Kapitel II der Verordnung (EU) 2021/2116, soweit sie sich auf die Umsetzung der Interventionen nach Artikel 70 der Verordnung (EU) 2021/2115 beziehen, sind die Bestimmungen nach GAP-Integriertes Verwaltungs- und Kontrollsystem Gesetz und GAP-Integriertes Verwaltungs- und Kontrollsystem Verordnung anzuwenden. Es gilt eine Mindestschlaggröße zum Grundantragsverfahren von 0,01 Hektar.

Originalquelle: NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 12.

- Zusammengeführt: Mindestschlaggröße bei Grundantrag → **Feldstückgröße** (`plot_area`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-422a5169806c98e7`, `fact-a-83444697313145b8`

### req-4727af3c4732a864

Grubbern und Pflügen bis 30 cm erlaubt

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 1; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 13.

- Zusammengeführt: Maximale Bearbeitungstiefe → **Bearbeitungstiefe** (`cultivation_depth`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-3a1b8cef59cbd5b1`, `fact-a-ed09ee38b734fbb2`

### req-b8b2ec8ee2fe6569

i.d.R. maximal 0,5 ha große Teilschläge

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 2; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 14.

- Zusammengeführt: Flächengröße → **Teilschlaggröße (Regelfall)** (`teilschlaggr_e_regelfall`). Die Teilschlaggröße im Regelfall und das allgemeine Flächenmuster sind identisch. Der Teilschlag-/Regelfallbezug bleibt erhalten.

Quellenanker: `fact-a-e4059df1ac48eeba`, `fact-a-d90aa39453609f01`

### req-84fa35255447d7cc

Grubbern und Pflügen bis 30 cm erlaubt

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 3; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 15.

- Zusammengeführt: Maximale Bearbeitungstiefe → **Bearbeitungstiefe** (`cultivation_depth`). Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.

Quellenanker: `fact-a-dff503db7c32e7d6`, `fact-a-753c89f5c0fb53ed`

### req-c4ea840149a45093

Extensivierungsstufe 1; Paket 5151; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 20.05.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-f2f12f3abc8a3b98`, `a-6e835b22faec6146`

### req-038839d8d7b2ed4c

Extensivierungsstufe 1; Paket 5153; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 01.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-a2149ee5552498e4`, `a-483bf6ccd2b1c1df`

### req-a8014330ed50a4fd

Extensivierungsstufe 1; Paket 5155; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-515f770576e7ca96`, `a-0b0ca52a55adb4e7`

### req-ce531938dfc6b4ac

Extensivierungsstufe 2; Paket 5152; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 20.05.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-e58ebbb111d495e5`, `a-v5-nw-mirror-136b7d34e3e61a`

### req-d6487e640c08fd07

Extensivierungsstufe 2; Paket 5154; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 01.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-249d35cda3bb9b5b`, `a-v5-nw-mirror-5e2944a0545099`

### req-2f446491ac348150

Extensivierungsstufe 2; Paket 5156; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: bis 200 m (15.03.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-ad1bb85a98b628f9`, `a-91bb9f7542d718d6`, `a-fda66309288fced3`, `a-v5-nw-mirror-93e95383f235bf`

### req-04dff0856424b497

Extensivierungsstufe 1; Paket 5157; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 01.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-aface000ef1fed0d`, `a-v5-nw-mirror-2432ec2ec5867f`

### req-3124b8c872257c32

Extensivierungsstufe 1; Paket 5159; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-628ebb56d08c192b`, `a-v5-nw-mirror-47d0f67956488b`

### req-995e9acef697bdfe

Extensivierungsstufe 1; Paket 5161; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 01.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-2b735a794fe56e55`, `a-249b26f1642e188c`

### req-4a59a8f822a2cc79

Extensivierungsstufe 2; Paket 5158; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 01.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-5b3fc4f43f40dabf`, `a-v5-nw-mirror-d263b97896c9b3`

### req-a098e04619dc892f

Extensivierungsstufe 2; Paket 5160; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-e1ef687014c5d397`, `a-v5-nw-mirror-8461dc964ee34b`

### req-5b5cc5f973440af3

Extensivierungsstufe 2; Paket 5162; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: 200 - 400 m (01.04.); ab 01.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Höhenlage über NN → **Höhenlage über NN** (`elevation`). Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.
- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-77ce32ad4af9d194`, `a-93c1493a26cb2d30`, `a-4f7b6c93dc8acd14`, `a-v5-nw-mirror-7697e2dc785e79`

### req-1cf42fc54a4febb7

Extensivierungsstufe 1; Paket 5163; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-f2c854086fa3ee3b`, `a-v5-nw-mirror-7e70ba55a20c12`

### req-af100154057a11d1

Extensivierungsstufe 1; Paket 5165; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 01.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-a2d0b32f59545700`, `a-v5-nw-mirror-d3c6b61dac03d4`

### req-9c6b3fefe3b996e2

Extensivierungsstufe 1; Paket 5167; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 15.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-86f29e5c39122c63`, `a-359e77246ae22a06`

### req-b26c42688b8e17f1

Extensivierungsstufe 2; Paket 5164; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 15.06.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-7408f83d70c6df92`, `a-v5-nw-mirror-95e870ea924fd9`

### req-d5bcc1031c3c6bea

Extensivierungsstufe 2; Paket 5166; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 01.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-8e2c27f83c838b3d`, `a-v5-nw-mirror-d83d2cec291825`

### req-e4645cc64f6ff12f

Extensivierungsstufe 2; Paket 5168; Höhenlage der Fläche m ü. NN und Ende der Frühjahrsbearbeitung: über 400 m (01.04.); ab 15.07.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 7; Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 19; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Erster Schnittzeitpunkt → **Erster Schnittzeitpunkt** (`mowing_date`). Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.
- Zusammengeführt: Bodenbearbeitung → **Abschluss Frühjahrsbearbeitung** (`abschluss_fr_hjahrsbearbeitung`). Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.

Quellenanker: `a-v6-nw-694b6cc5d1bccbc2`, `a-v6-nw-3c75546398de771b`, `a-a2be801790337997`, `a-8e4f54cda240cde1`, `a-bcb91b7d712fffad`, `a-v5-nw-mirror-53fa59dd8fc13e`

### req-f51589bf9210a2cc

mindestens 10 ha durchgängige Beweidungsfläche

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Flächengröße → **Durchgängige Beweidungsfläche** (`durchg_ngige_beweidungsfl_che`). Das allgemeine Flächenmuster wiederholt die mindestens 10 ha durchgängige Beweidungsfläche. Der spezielle Durchgängigkeits-/Beweidungsbezug bleibt erhalten.

Quellenanker: `fact-a-3c2e93e47a28a758`, `fact-a-2e1ee155b7f994c8`

### req-e4f513dc0b79f889

Beweidungsdichte max. 0,6 GVE/ha

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 8; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 20.

- Zusammengeführt: Beweidungsdichte → **Beweidungsdichte** (`stocking_density`). Beweidungsdichte und Besatzdichte sind hier dieselbe maximale GVE/ha-Grenze. stocking_density bleibt mit dem expliziten Beweidungsbezug.

Quellenanker: `fact-a-13f07e5a6e9582c9`, `fact-a-1bd847f3a1a3962d`

### req-8d9d214cffd1f434

Paket 5550 Zweite Mahd ab 15.09.

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 10; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 22.

- Zusammengeführt: Zweiter Schnittzeitpunkt → **Zweiter Schnittzeitpunkt** (`mowing_date`). Die zweite Mahd ab 15.09. war zweimal erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis zweite Mahd erhalten; erste und zweite Mahd werden nicht gleichgesetzt.

Quellenanker: `a-1c60222368be077c`, `a-03f0590b39431cc0`

### req-bfc378ff4c41bf4e

Mindestobstbaumbestand 35 Bäume/ha

Originalquelle: Anlage_1_Massnahmen.pdf, PDF-Seite 11; NW_VNS_2023_2027_Stand_2022-12-12.pdf, PDF-Seite 23.

- Zusammengeführt: Mindestobstbaumbestand je Hektar → **Obstbaumbestand je Hektar** (`tree_count`). Der Mindestobstbaumbestand und das Baumzahlmuster sind dieselbe Dichte von 35 Bäumen/ha. tree_count bleibt mit der originalen Dichte-Einheit und dem Obstbaumbezug.

Quellenanker: `fact-a-44e71f341b80a985`, `fact-a-5c47f5a2b5bcaffe`

## Technische Nachvollziehbarkeit

Das vollständige Vorher-/Nachher-JSON samt IDs, ursprünglichen Indizes, Paarentscheidungen und Dateiinventar steht in [duplicate_review_proposal.json](duplicate_review_proposal.json). Die kompakte Prüfung steht in [duplicate_review.json](duplicate_review.json).

Originaltexte, PDF-Dateien, Bounding Boxes, Anwendungsbereiche der Auflagen und historische Auflagendatensätze wurden bei diesem Schritt nicht geändert. Quellenreferenzen der zusammengeführten Fakten sind im erhaltenen Fakt vereinigt. Verknüpfte Constraints und Regeln zeigen auf die erhaltene Fakt-ID.

## Grenzen

- Paarprüfung innerhalb derselben facts-Liste. Gleiche Aussagen in verschiedenen Förderperioden oder Auflagen werden nicht global verschmolzen.
- Historische Import-/Auditdaten und bereits abgelöste Auflagen behalten ihre ursprüngliche Darstellung.
- Versionslose numerische JSON-Pointer können nach dem Kompaktieren nicht global umgedeutet werden. IDs, Originalindizes und Ursprungsobjekte sind erhalten; aktuelle Navigation ermittelt neue Pointer aus Fakt-IDs.
- Dies ist eine Dubletten-/Abgrenzungsprüfung, keine vollständige Formalisierung aller noch unstrukturierten oder mehrdeutigen Auflagen.
