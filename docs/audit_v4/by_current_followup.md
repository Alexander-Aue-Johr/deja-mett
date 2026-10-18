# Nachtrag zur Quellenprüfung – verfügbare allgemeine Absätze und Ökoregelungen

Geprüft am 7. Oktober 2026. Grundlage ist unverändert die gelieferte 98-seitige Sammlung `web/pdf/doc-01.pdf`, SHA-256 `43836954fb254c0ab40324a41b4143424375b273fe6aef415e760eaf326c1c8d`. Dieser Nachtrag ergänzt die gezielten Korrekturen des Hauptpatches. Er übernimmt keine heutigen Rechtsstände aus dem Internet.

## Erfasster Umfang

| Ergänzung | Umfang |
|---|---:|
| Zusammenhängende Antragsvoraussetzung | 1 Auflage mit 6 Fakten und 1 logischer Regel |
| Allgemeine Quellenkontexte | 2 Absätze bzw. Absatzgruppen |
| Kurzbeschreibungen der Ökoregelungen als Quellenkontext | 10 |
| Ausdrücklich partielle bundesweite ÖR-Referenzdatensätze | 10 |
| Explizite Zeichen aus fünf Kombinationstabellen | 308 |
| Beziehungen nach Auflösung ausdrücklich gedruckter aktueller Codegruppen | 370 |
| Neue Quellannotationen / tatsächliche PDF-Zeilen- und Zellboxen | 476 / 889 |

Die drei allgemeinen Einträge werden 114 tatsächlich vorhandenen laufenden bayerischen AUKM-Datensätzen zugeordnet. Investitionsdatensätze, T10 und Platzhalter erhalten diese AUM-Klauseln nicht automatisch. Neu ergänzte Referenzen erhalten ausschließlich ihren eigenen belegten ÖR-Tabellenkontext.

### Allgemeine Absätze auf S. 84–86

Die Hinweise zur Datenverarbeitung, Weiterleitung und Datenschutzinformation auf S. 84–85 sowie die Veröffentlichungsregeln auf S. 85 sind jeweils als zusammenhängender `source_context` erfasst. Geld- und Zeitwerte in diesen Absätzen betreffen Veröffentlichung oder Datenschutz. Sie werden nicht zu Förderprämien oder landwirtschaftlichen Mengenauflagen gemacht. Im Original steht die unvollständige Rechtsreferenz „VO (EU) Nr. )“; die fehlende Nummer bleibt als dokumentierter Quellenfehler offen.

Der Schwarzarbeits-/Sozialrechtsabsatz beginnt unten auf S. 85 und endet auf S. 86. Er ist eine einzige Antragsvoraussetzung mit zwei Quellenabschnitten und zehn einzelnen Zeilenboxen. Erfasst sind der Fünfjahresrückblick, die Geldbußenschwelle ab 2.500 EUR sowie die Strafschwellen von mehr als drei Monaten Freiheitsstrafe bzw. mehr als 90 Tagessätzen. Die betroffenen Personen und Rechtsverweise bleiben am jeweiligen Sachverhalt erhalten.

Die im Original enthaltene **ODER-Verknüpfung** zwischen den beiden negativen Voraussetzungen wird als `any` wiedergegeben. Die rechtliche Reichweite und die nicht mitgelieferten Normen werden nicht durch Annahmen ersetzt. Der Eintrag trägt deshalb `reviewed_ambiguous`; das bedeutet eine dokumentierte Einzelprüfung mit offener Auslegung. Die Strafschwellen sind ausdrücklich als rechtliche Schwellen definiert, nicht als Förderbeträge. Der Text bleibt vollständig erhalten.

### Zehn partielle bundesweite ÖR-Referenzen

Die verfügbaren Spaltenköpfe belegen ÖR1a, ÖR1b, ÖR1c, ÖR1d und ÖR2 bis ÖR7. Die neuen Datensätze verwenden `record_scope: external_program_reference`, `geographic_scope: federal`, `status: recorded` und `extraction_status: partial`. `region: BY` bezeichnet ausschließlich den Katalogkontext der bayerischen Quelle. Die Datensätze werden dadurch nicht als ausschließlich bayerische Förderung ausgegeben.

Die tatsächlichen Tabellenkurzbeschreibungen auf S. 90 und ergänzende Überschriften auf S. 95 sind als Quellenkontext hinterlegt. Sie liefern keine vollständige gesetzliche Definition der jeweiligen Ökoregelung. Deshalb bleiben `payments` und `classifications` leer. Es werden weder ein ÖR-Prämiensatz noch vollständige Zugangsvoraussetzungen oder Klassifikationen aus fremdem Material ergänzt.

## Kombinationstabellen und Ausnahmen

| Physische PDF-Seite | Explizite Quellzellen | Neue Beziehungen | Zuordnung |
|---|---:|---:|---|
| 90 | 18 | 18 | O10 nach Flächennutzung × ÖR |
| 91 | 144 | 150 | Aktuelle KULAP-/Moor-Codes × ÖR; K16/K17 ausdrücklich aufgelöst |
| 92 | 10 | 10 | Historischer B59-Zeilenbeleg × ÖR |
| 95 | 67 | 123 | Aktuelle VNP-Gruppen × ÖR; gedruckte G/D/E-Gruppen aufgelöst |
| 96 | 69 | 69 | Historische VNP-Codegruppen × ÖR |

Jede Beziehung enthält den tatsächlichen Zellbeleg, den Zeilen- und Spaltenkopf sowie die Tabellenlegende. Gedruckte Fußnotenzeichen erhalten zusätzlich den Fußnotentext. Alle fünf neuen Tabellen-Overlays wurden visuell geprüft. Graue oder leere Zellen werden nicht als ausdrückliche Verbote ausgegeben; die Legenden lassen teilweise nutzungsbezogene Fälle offen.

Auf S. 90 erlaubt Fußnote 2 die Kombination auf Brache, weil diese keine Öko-Begünstigung erhält. Die beiden betreffenden Strichfelder werden deshalb als bedingte Kombinierbarkeit mit ausdrücklichem Ausschluss einer O10-Prämienaddition auf Brache erfasst. Auf S. 91 bleiben Fußnote 1, der Nutzungscode NC591 und die Einschränkung auf die bezeichnete Nutzung erhalten.

Das Zeichen `#` belegt einen Prämienabschlag, aber keinen Abschlagsbetrag. `adjustment` bleibt daher `null`; auf S. 90 ist ausdrücklich die Öko-Prämie als gekürzte Zahlung bezeichnet. Auch ein Pluszeichen liefert ohne ÖR-Prämiensatz keine berechenbare Gesamtprämie. Für G12/G13 wird die Abweichung zwischen den exklusiven EMZ-Grenzzeichen der Tabelle auf S. 95 und den inklusiven Grenzen des Merkblatts auf S. 75 an den neuen Beziehungen dokumentiert.

**Ergänzende Einheitenkorrektur:** Die zuerst angewandte Nachtragsfassung enthielt bei 277 Plus-/Abschlagsbeziehungen pauschal `ha` und `year` als gemeinsame Kombinationseinheit. Diese Einheit ist nicht durch alle Tabellenbezüge gedeckt, beispielsweise beim baumbezogenen Q07. Der gesonderte Mini-Patch `audit_v4_by_current_followup_units.py` entfernt deshalb ausschließlich diese unbelegten Kombinationsfelder und präzisiert den Hinweistext. Die tatsächlichen Maßnahmensätze bleiben unverändert. Die gemeinsame Bezugsgröße ist erst aus zwei belegten, kompatiblen Zahlungsvarianten bestimmbar. Die finale Fassung des Hauptnachtragsskripts erzeugt diese pauschalen Felder von vornherein nicht mehr.

Die beigefügten ÖR-Tabellen haben keinen eigenen zuverlässigen Datumsstand. Sie erhalten keinen erfundenen Gültigkeitsbeginn. Historische B59- und H-/F-Zeilen werden mit den gedruckten Codes und Titeln als `target_external` erhalten. Sie zeigen nicht ohne Fassungsklärung auf einen beliebigen gleichnamigen historischen Maßnahmendatensatz.

## Prüfung und verbleibende Grenzen

Der Nachtrag wurde in einer getrennten Kopie des nach den historischen Korrekturen bestehenden Katalogs tatsächlich angewandt: **389 auf 399 Maßnahmen**. Der vorhandene Katalogvalidator einschließlich aller Original-PDF-Prüfsummen meldete **keinen Fehler**. Zusätzliche Prüfungen bestätigten die partiellen Referenzfelder, fehlende Beträge, Original-ODER-Struktur, Tabellenzahlen, externe historische Ziele und unveränderte angewandte Berichte bei Wiederholung. Die Live-Daten wurden durch diese Prüfung nicht verändert. Das Protokoll steht in `analysis/v4/by_current/followup/validation.json`; eine zusätzliche JSON-Schema-Engine wurde nicht verwendet.

Die Einheitenkorrektur wurde gesondert in einer isolierten Relationskopie angewandt: 277 ausgewählte Beziehungen, keine weiteren geänderten Felder, kein Katalogvalidatorfehler und unveränderte Berichte/Daten bei Wiederholung. `analysis/v4/by_current/followup/units_validation.json` enthält dieses Protokoll. Der historische angewandte Hauptnachtragsbericht wird dabei nicht überschrieben; Vorher-/Nachher-Werte der Kombinationen stehen im eigenen Einheiten-Patchbericht.

Die Overlays auf S. 84–86, 90–92 und 95–96 wurden angesehen. Dadurch umfasst die doc-01-Prüfung jetzt **98 gelesene und 31 zusätzlich visuell geprüfte Seiten**. Das Seitenprotokoll führt alle 98 Einträge weiter. Die Anwendung des Nachtrags ist dort gesondert markiert; eine Vorschau wird nicht als bereits angewandte Änderung ausgegeben.

Offen bleiben die referenzierten, aber nicht mitgelieferten Einzelmerkblätter, vollständige ÖR-Bedingungen und -Prämien, die editionssichere Auflösung historischer Zielgruppen sowie die noch nicht als eigene Beziehungsmenge umgesetzten Tabellen auf S. 54 und 94. Allgemeine Rechts-, Flächen-, Verfahrens- und Sanktionsabschnitte außerhalb der konkret ergänzten Absätze sind weiterhin nicht vollständig Absatz für Absatz strukturiert. Die Prüfung bestätigt keine vollständige mathematische Rekonstruktion aller Förderfähigkeitsregeln und keine pauschale fachliche Freigabe älterer Fakten.

## Reproduzierbare Anwendung

```bash
python tools/audit_v4_by_current_followup.py
python tools/audit_v4_by_current_followup.py --apply
python tools/audit_v4_by_current_followup_units.py --apply
```

Der erste Aufruf schreibt die Vorschau `by_current_followup_patch_preview.json`. Erst `--apply` schreibt kanonische Daten und den unverändert aufzubewahrenden Bericht `by_current_followup_patch.json`. Der Bericht bewahrt die vollständigen Vorzustände aller ergänzten bestehenden Maßnahmen. Neue Auflagen enthalten Quellenrevisionen mit Originaltext, SHA-256, Quellenreferenzen und Spannen. Eine Wiederholung erkennt die vorhandenen IDs und den angewandten Bericht und verändert diese Daten nicht. Der Hauptpatch wird dabei nicht erneut ausgeführt. Semantische Anker und Browserkatalog werden anschließend gemeinsam durch den übergeordneten V4-Workflow aktualisiert.
