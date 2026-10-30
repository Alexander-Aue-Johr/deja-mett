# Hessen HALM 2 D.1: unabhängige Quellenprüfung

Prüfdatum: **30.10.2026**. Ausgangsbasis: SCE-Request `cec69ad00be3495d96378a65b4e977ad`.

## 1. Ergebnis und Reichweite

Die Prüfung bestätigt **drei eng begrenzte Fehler**: einen abgebrochenen Originalsatz einschließlich seines Belegs bei D.1 E, eine unzutreffende JRC-Entwässerungsklasse und einen unpassenden Zweckbeleg. Der Patch ändert dafür **ein Anforderungsobjekt, eine vorhandene Quellenannotation und zwei Klassifikationsassertions**. Alle bestehenden IDs bleiben erhalten. Die sechs Maßnahmen, ihre Zahlungen, Regelbäume und Anwendbarkeitszuordnungen bleiben unverändert.

Die zunächst erwogene Entfernung der Festmistklasse F421 wurde nach einer unabhängigen Gegenprüfung verworfen. Der bestehende Projektvertrag erlaubt ausdrücklich modalitätsgebundene Detailreferenzen. Bei B/E ist F421 bereits als Ausnahme, ohne Pflichtcharakter und ohne prägendes Standardlabel gespeichert. Eine Entfernung wäre keine belegte Fehlerkorrektur gewesen.

Die Aussagen zu D.1 und A–E wurden am Original verglichen. **Eine vollständige automatische Förderfähigkeits- oder Erfüllungsentscheidung wurde weder implementiert noch bestätigt.** Insbesondere Teilflächenausnahmen, individuelle Genehmigungen und einige Übergangs-/Kombinationsregeln sind weiterhin nur teilweise formalisiert. Ein erfolgreicher Strukturtest ersetzt diese fachlichen Grenzen nicht. Es wird keine menschliche oder behördliche Freigabe behauptet.

### Ermitteltes Bestandsinventar

| Gegenstand | Tatsächlich ermittelt und geprüft |
|---|---:|
| Maßnahmen | 6: Basis D.1 sowie A–E |
| Eindeutige zugeordnete Anforderungen | 38: 8 D.1-Basisanforderungen, 5 Variantenanforderungen, 25 gemeinsame Anforderungen |
| Verknüpfungen Maßnahme–Anforderung | 198; jeweils 33 pro Datensatz |
| Strukturierte Fakten | 87, davon 63 in den 13 D.1-eigenen Anforderungen |
| Regelbäume | 13 |
| Zahlungsobjekte | 5 |
| Fachliche Parent-Beziehungen | 5 vorhandene `extends`-Beziehungen |
| Bestehende Klassifikationsassertions | 24: 22 JRC, 1 CAPRI, 1 JRC-CSP; keine Eurostat-Tierassertion |
| Erreichbare Quellenanker im ermittelten Scope | 60 vorhandene Annotations-IDs |

Die Maßnahmen-IDs sind `he-2023-halm2-d-1-2026` sowie `he-2023-halm2-d-1-a-2026`, `he-2023-halm2-d-1-b-2026`, `he-2023-halm2-d-1-c-2026`, `he-2023-halm2-d-1-d-2026` und `he-2023-halm2-d-1-e-2026`.

Das vollständige maschinenlesbare [Prüfinventar](audits/he-halm2-d1-2026-10-30/audit-inventory.json) enthält die konkreten Anforderungen, Fakten, Regeln, Assertions, Quellenverweise, Zahlungen, Beziehungen und geprüften Zuordnungen. Es wurde aus den tatsächlichen Exportobjekten gewonnen, nicht aus früheren Berichts- oder Test-Sollwerten.

## 2. Quellen, Integrität und Geltungsstände

Die drei maßgeblichen HALM-Originale liegen im Export vor und sind ohne Reparatur lesbar. Ihre tatsächlichen Größen, SHA-256-Werte und Seitenzahlen stimmen mit dem Dokumentregister überein. Zusätzlich wurden die amtlichen HTTPS-Adressen abgerufen: jeweils HTTP 200, PDF-Inhalt und **byteidentischer Inhalt zum Export**. Diese Livebytes wurden im Speicher verglichen; es wurden keine PDF-Doppelkopien angelegt.

| Dokument-ID | Ausgabe im Dokument | Physische Seiten | Tatsächliche Bytes |
|---|---|---:|---:|
| `doc-supp-he-halm2-richtlinie-2025` | 02.06.2025; Inkrafttreten 10.06.2025 | 67 | 858040 |
| `doc-supp-he-halm2-uebersicht-2026` | 10.08.2026 | 25 | 357527 |
| `doc-supp-he-halm2-nutzcodes-2026` | März 2026 | 3 | 241979 |
| JRC133862, neu geprüftes Taxonomieoriginal | 2024 | 76 | 1276665 |

Vollständige Downloadadressen, Herausgeber, Prüfsummen, tatsächliche Prüfdeckung und die neue Downloadposition stehen im [Quelleninventar](audits/he-halm2-d1-2026-10-30/source-inventory.json). Das JRC-Original wird über den SCE-Downloadmechanismus unter `sources/pdf/doc-supp-csp-methodology.pdf` bereitgestellt. Die bestehenden HALM-Originaldateien werden wiederverwendet. Es werden keine Taxonomien global geändert.

Amtliche Ausgangsseite: [Hessisches Agrarumweltprogramm](https://landwirtschaft.hessen.de/landwirtschaft/foerderung/agrarumweltprogramm). Sie verlinkt die Richtlinie als Ausgabe 2025, den Überblick als Ausgabe 2026 und die Nutzcodematrix. Die historischen URL-Verzeichnisse `2024-02`, `2025-07` und `2025-03` sowie ältere Jahreszahlen in Dateinamen bestimmen die Ausgabe nicht.

### Fassung, Antrag und Verpflichtungsbeginn bleiben getrennt

RL III.5, physische S.32, lässt für Verpflichtungen unter früheren Richtlinien grundsätzlich deren Bestimmungen fortgelten. Die aktuelle Richtlinie ersetzt deshalb nicht automatisch jeden Altbescheid.

RL I.3, S.3, und III.1.1a, S.28, unterscheiden Antragstellung bis 1. Oktober und regulären Verpflichtungsbeginn am 1. Januar des Folgejahres. Ein Antrag 2026 führt nach dieser Regel zum Beginn 2027; daraus wird die Nutzcodematrix März 2026 nicht zu einer belegten Ausgabe 2027. Die bestehenden Editionsangaben bezeichnen Richtlinienfassung und Antragsstand; sie werden nicht in pauschale aktuelle Förderzusagen umgedeutet.

Die gemeinsame Kombinationstabelle enthält ausdrücklich alte D.1-/H.1-Spalten der Richtlinie vom 15.12.2022 sowie neue A–C- und D/E-Spalten. Diese Fassungsgrenze wurde bei der Prüfung der Fußnoten berücksichtigt.

## 3. Bestätigte Fehler und konkrete Änderungen

### F-01: D.1 E – Nachweissatz im gespeicherten Text und Zitat abgebrochen

**Betroffene IDs:** `req-he-d-1-e-fertiliser-2026`, `fact-he-d-1-e-fertiliser-fertiliser-record-2026`, `a-he-2026-27115dd56f621881`.

**Bisher:** Der Anforderungstext und das Quellenzitat endeten nach 739 Zeichen mitten im Satz mit `d. In der Schlagkartei nach Zf.`. Der Dokumentationsfakt hatte bereits die richtige Bezeichnung zu Zeitpunkt, Art und Menge, sein eigenes Zitat enthielt diese Verpflichtung jedoch nicht.

**Originalstelle:** Richtlinie 02.06.2025, physische S.18, D.1.3.1 E d. Dort steht vollständig: „d. In der Schlagkartei nach Zf. D.1.3.2 g ist die Düngung nach Zeitpunkt, Art und Menge zu dokumentieren.“

**Korrektur:** Anforderungstext und `annotation.quote` werden auf 813 Zeichen vervollständigt. Das vorhandene Quellsegment reicht bis zum neuen Textende. Der Beleg des bereits vorhandenen Dokumentationsfakts wird präzise auf den vollständigen Satz, Zeichenintervall `[708,813)`, gesetzt. Andere Fakten und Regeln werden nicht erweitert.

**Geometrie und Identität:** Der letzte bestehende `text_run` und sein Rechteck enthielten bereits die vollständige Originalzeile. Die Zeile wurde zusätzlich direkt aus dem Original-PDF und am Seitenbild kontrolliert. `boxes`, `text_runs`, Anker-ID und sämtliche Fakt-/Regel-IDs bleiben unverändert; es werden keine Koordinaten geschätzt. Der ursprüngliche `review.input_sha256` bleibt gemäß Datenmodell als Bezug der früheren Prüfung erhalten. Die tatsächlich erneuerte Prüfung wird durch Datum, Methode und Begründung dokumentiert.

**Gegenprobe:** Die allgemeine geerbte Schlagkartei-Pflicht ersetzt den verlorenen spezifischen Nachweissatz nicht. Die Ergänzung begründet keine neue Düngungserlaubnis und kein zusätzliches Mineralverbot bei E. Der neue Quellentest scheitert am Ausgangsstand auf drei Belegebenen und besteht nach der Korrektur.

### F-02: Entwässerung – W171 ist zu weitgehend, W172 unmittelbar belegt

**Betroffene Assertion:** `cla-he-d-1-soil-water-2-2026`.

**Bisher:** `class_id: jrc:W171`; der eigene Begründungstext sagte zugleich, dass neue Entwässerung verboten und bestehende Unterhaltung erlaubt sei.

**Originalstellen:** HALM-RL, S.18, D.1.3.2b, erlaubt die ordnungsgemäße Unterhaltung vorhandener Einrichtungen, soweit keine anderen Einschränkungen gelten. JRC133862, Tabelle 11, physische S.56, definiert W171 dagegen als Totalverbot einschließlich Aufgabe der Unterhaltung. Physische S.57 ordnet ein Verbot neuer Entwässerungssysteme ausdrücklich W172 zu.

**Korrektur:** `jrc:W171` wird durch `jrc:W172` ersetzt; die Begründung nennt beide Primärdefinitionen und die HALM-Stelle. ID, zugehöriger Drainagefakt, Modalität, Geltungsbereich und vorhandener HALM-Beleg bleiben erhalten. Die vorhandene echte Parent-Projektion überträgt genau diese korrigierte Assertion auf A–E.

**Gegenprobe:** Keine neue aktive Unterhaltungspflicht und keine zusätzliche Pflichtklasse W173 werden aus der Unterhaltungserlaubnis konstruiert. Es wird keine globale Taxonomie- oder Standardlabel-Policy geändert. Die aktuelle globale Anzeigepolitik behandelt W172 gegebenenfalls als Detailbezug; die korrekte Klasse ist in der produktiven Detail-/SQL-Projektion nachweisbar. Die Regression prüft diese Projektion für alle sechs D.1-Datensätze.

### F-03: Naturschutzzweck Z23 – Klasse korrekt, Originalbeleg unpassend

**Betroffene Assertion:** `cla-he-d-1-funding-object-2-2026`.

**Bisher:** Die Begründung berief sich auf den Zweck auf RL S.16, der gespeicherte `source_refs`-Eintrag verwies aber ausschließlich auf `a-he-2026-c6de3fa073a78af6`, S.17, D.1.1. Dieser Abschnitt nennt den Fördergegenstand Dauergrünland und belegt den spezifischen Zweck nicht vollständig.

**Originalstelle:** RL S.16, Eingang D.1: Erhalt und Förderung artenreicher Grünlandbestände und von Lebensräumen seltener Arten. Die JRC-Definition Z23 steht im Primärbericht in Tabelle 10, physische S.53.

**Korrektur:** Die Assertion verwendet den bereits vorhandenen passenden Zweckanker `a-he-2026-3ea06a7501a7dd66`. Klasse Z23 und Rolle `conservation_target` bleiben bestehen; die Begründung wird präzisiert. Es entsteht keine neue Quellenannotation.

**Gegenprobe:** Die korrekte Naturschutzziel-Zuordnung wird nicht entfernt oder in Tierhaltung umgedeutet. Der neue Test verlangt den tatsächlich einschlägigen Zweckbeleg, nicht lediglich irgendeinen vorhandenen Quellenverweis.

## 4. Bestätigte Anwendbarkeit und Vererbung

Die acht D.1-Basisanforderungen betreffen Fördergegenstand, Kombinationen, Pflanzenschutz, Boden/Wasser, jährliche Nutzung, Mulchen, Schlagkartei/Flächenbindung und weitere Ausnahmen. Sie sind den fünf Varianten jeweils als echte Parent-Anforderungen zugeordnet. Die fünf Düngeanforderungen stehen ausschließlich bei ihrer eigenen Variante. Die fünf gerichteten `extends`-Beziehungen verknüpfen A–E mit der vorhandenen D.1-Basis; eine taxonomische Elternbeziehung wird dafür nicht benutzt.

Die 25 tatsächlich zugeordneten gemeinsamen Anforderungen wurden auf ihren D.1-Bezug geprüft: Fassung, Antrag/Bescheid, hessische Flächen, Verpflichtungsdauer, aktive Betriebsinhaber, große Unternehmen, rechtliche Vorverpflichtungen, Doppelförderung, Konditionalität, Kontrolle, Aufbewahrung, Antragsfristen, Auszahlung, Flächenbindung, höhere Gewalt, Mindest- und Nachzahlungen, Düngemittel-/PSM-Definition, Kombinationstabelle, Nutzcodes und Kulissenkontext. Die vollständige ID-/Seitenliste steht im Prüfinventar.

Keine sachfremde Übertragung einer Schwester- oder Fremdmaßnahme ist für diesen Bestand nachgewiesen. Die PSM-Definition ist nur der Basis direkt zugeordnet; die konkrete PSM-Verpflichtung samt Originalbelegen ist allen Varianten zugeordnet. Dieser begrenzte Verknüpfungsstand wird nicht als erfundene Pflicht behandelt.

Anlage 2, S.37–38, und Anlage 5, S.44–46, unterscheiden die Varianten: Der Ausschluss der Kulisse „Düngesensible Biotope“ betrifft **B/C/E**, nicht A/D. Die gemeinsam erreichbare Kulissenmatrix ist ein `source_context`; ihre verschiedenen Spalten werden dadurch nicht zu gemeinsamen Pflichten. Die konkrete Lage einer individuellen Fläche wurde nicht festgestellt.

## 5. Düngung, Nutzung und Genehmigungen: bestätigte Aussagen

| Variante | Geprüfte Düngungsregel | Grenzen, die erhalten bleiben |
|---|---|---|
| A | Verbot der Düngemittelausbringung einschließlich Kalkung | Kalkung nur nach genehmigtem Einzelfallantrag bei ungünstiger Bestandsentwicklung; CaO/Mischkalk bleiben verboten |
| B | Organische und mineralische Mittel verboten, außer Festmist von Huf-/Klauentieren | Kalkung separat genehmigungsabhängig; 15 kg Ngesamt/ha/Jahr nur auf LRT 6510, 10 nur auf LRT 6520; Dokumentation Zeitpunkt/Art/Menge |
| C | Bedingte Erlaubnis einer Erhaltungsdüngung höchstens einmal innerhalb von fünf Jahren | Nachgewiesene Unterschreitung Klasse C auf der Verpflichtungsfläche; Bodenprobe höchstens 24 Monate; nur genannte P-/K-/Mg-/Mikronährstoffe und Kalkarten; Menge höchstens bis Klasse C; Dokumentation; kein CaO/Mischkalk |
| D | Operativer RL-Absatz verbietet organische Mittel und Kalk | Eigenständige B.1-Bindung und Quellenunterschied zur Übersicht beachten; keine allgemeine Mineralerlaubnis ableiten |
| E | Operativer RL-Absatz wie D, mit Festmistausnahme | LRT-spezifische 15/10-kg-Grenzen wie B; spezifischer Dokumentationssatz jetzt vollständig; Quellenunterschied beachten |

Die A/B-Düngeverbotsfakten tragen ihre konkreten Kalkungsausnahmen. In A/B/D/E bindet jeweils eine `unless`-Regel das Kalkverbot an eine **tatsächlich erteilte** Genehmigung. Es besteht kein zusätzlicher IF-Pfad, der diese spezifische Ausnahme wieder aufhebt. Eine bloße Antragsmöglichkeit oder eine Bodenuntersuchung wird nicht zu einer erteilten Genehmigung. Das separate Verbot von Branntkalk und Mischkalk bleibt wirksam.

Bei C ist die Düngung `permission`/`permitted` und bedingt. `lte 1` schließt null Anwendungen ein. Die IF-Folge enthält die Häufigkeits-, Material- und Mengengrenzen; sie macht aus der Erlaubnis keine Anwendungspflicht. Eine zusätzliche notwendige Gegenrichtung wäre weitere Formalisierung, kein hier nachgewiesener Fehler. Der C-Datensatz ist `curated`; dieser Status bedeutet nach Projektvertrag keine vollständige behördliche Entscheidung.

Die Nutzung lautet korrekt **Beweidung ODER (Mahd UND Mahdgutabfuhr)**. Die Vegetationszeit 01.05.–30.09. betrifft die mindestens einmal jährliche Nutzung, einschließlich beider Grenztage. Die Übersicht S.13 erlaubt zusätzliche Nutzungen auch außerhalb. Die vorhandenen Pflichttermine werden deshalb nicht zu einem allgemeinen Nutzungsverbot außerhalb dieses Fensters umgeschrieben.

Beim Mulchen stehen zwei wörtlich unterschiedliche Grenzen im Original: Verbot **ab** 15. März vor der ersten Nutzung (D.1.3.2f), genehmigungsabhängige Ausnahme **nach** dem 15. März (D.1.5b). Der Bestand speichert einen relativen Handlungszeitbezug, keinen numerischen Datumsfakt mit falsch herum wirkendem Erfüllungsfilter. Ein solcher Filterfehler wurde nicht nachgewiesen. Bei späterer genauerer Formalisierung darf die Ausnahme nicht unbelegt auf den 15. März ausgedehnt werden.

## 6. Zahlungen, Kombinationen und Nutzcodes

| Zahlungs-ID | Variante | Betrag und Bezug |
|---|---|---|
| `pay-he-d-1-a-annual-2026` | A | 150 EUR/ha Dauergrünland/Jahr |
| `pay-he-d-1-b-annual-2026` | B | 120 EUR/ha Dauergrünland/Jahr |
| `pay-he-d-1-c-annual-2026` | C | 120 EUR/ha Dauergrünland/Jahr |
| `pay-he-d-1-d-annual-2026` | D | 60 EUR/ha Dauergrünland/Jahr |
| `pay-he-d-1-e-annual-2026` | E | 50 EUR/ha Dauergrünland/Jahr |

Alle fünf Werte und ihre Einheiten stimmen mit RL D.1.4, S.19, überein. Die Basis besitzt korrekt keine sechste Prämie. D/E werden unter den dort genannten Voraussetzungen zusätzlich zur B.1-Grünlandförderung gezahlt; daraus entsteht keine pauschale Addition aller verfügbaren Förderbeträge.

D.1.1d–f unterscheidet Eintritt und Wegfall von B.1 während einer laufenden Verpflichtung. Bei hinzutretendem B.1 bleiben die A/B/C-Verpflichtungen erhalten, deren Auszahlung ruht im Überschneidungszeitraum. Bei Wegfall B.1 gelten für D die A- und für E die B-Verpflichtungen; der D/E-Betrag bleibt bestehen. Diese Regeln sind im gemeinsamen Originaltext erhalten. Eine allgemeine `incompatible`-Relation ohne Zeitbezug würde den zugelassenen Übergang ohne D.1-Auszahlung fälschlich ausschließen.

Anlage 3, S.42, wurde einschließlich Legende und Fußnoten visuell kontrolliert. Bei einschlägigen Kombinationen stehen beispielsweise Ab = 2.340 EUR/ha für E.2 und AB = 3.000 EUR/ha für H.2. Dies sind Höchstgrenzen, keine zusätzlichen D.1-Zahlungen. Die Matrix bleibt als Quellenkontext erhalten; ein vollständiger maschineller Kombinationsrechner wird nicht behauptet.

### Alle D.1-Nutzcodezeilen

| Nutzcode | Geprüfter Gegenstand | D.1-Zelle |
|---|---|---|
| 444 | DGL-Neueinsaat als Ersatz für genehmigten Umbruch | X |
| 459 | Grünland | X |
| 480 | Streuobstfläche mit Grünlandnutzung | X |
| 492 | Grünland unter etablierten lokalen Praktiken | X |
| 972 | Grünland, nicht DZ- und/oder AGZ-fähig | X |
| 584 | Förderfähige nichtlandwirtschaftliche Fläche infolge Natura 2000 | X |
| 585 | Förderfähige nichtlandwirtschaftliche Fläche infolge Wasserrahmenrichtlinie | X |

`req-he-d-1-common-nc-col-16-x-2026` und sein Nutzcodefakt enthalten exakt diese sieben Zeilen. Die D.1-Spalte unterscheidet keine A–E-Unterspalten; die gemeinsame Zuordnung ist daher belegt. Keine relevante D.1-Zelle trägt `vf`, hochgestelltes `t` oder Fußnote 2. Die Markierung 2 bei NC 480 gehört zur E.2-Spalte, die Markierung 1 zur AGZ-Hauptfutterfläche. Die Legende unterscheidet Verpflichtungserfüllung ohne Auszahlung von auszahlungsberechtigter Nutzung.

NC 592 hat kein D.1-X; 577 gehört zur sicheren Schaf-/Ziegenbeweidung, 822 ist kein D.1-Nutzcode. Diese Codes zu ergänzen wäre unbelegt. Ein passender Nutzcode allein entscheidet weiterhin nicht sämtliche Voraussetzungen einer Auszahlung.

## 7. Klassifikationen und ausdrücklich vermiedene Überkorrekturen

Alle 24 vorhandenen Assertions wurden mit ihren konkreten Fakten, Modalitäten, Regelzweigen, Rollen und Anwendbarkeiten geprüft. Zwei werden korrigiert, 21 bleiben sachlich beziehungsweise als begrenzte Kontextreferenz bestätigt, eine Zuordnung bleibt offen. Das bedeutet keine Vollerfassung aller denkbaren zusätzlichen Klassen.

**F421 bei B/E bleibt erhalten.** Der JRC-Primärbericht beschreibt eine verlangte Festmistausbringung. Der verbindliche Projektvertrag beschreibt Assertions jedoch als Klasse plus konkrete Aussage und getrennte Modalität; er erlaubt ausdrücklich einen negativen oder anderweitig begrenzten Detailbezug unter einer positiven Praxisdefinition, etwa ein Nachsaatverbot unter G24. Die beiden F421-Assertions sind bereits `practice_reference`, `meaning: exception` und `position: exception`. Ihre Begründung sagt ausdrücklich, dass keine Pflicht zur Festmistdüngung vorliegt. Die produktive Kontext-/SQL-Gegenprobe ergibt `characterizing: false` und `default_visible: false`. Deshalb bleiben beide Objekte exakt unverändert. Festmist als Betriebsmittel wird dadurch weder zur vorgeschriebenen Tätigkeit noch zur Haltung seiner Herkunftstierarten.

**G21 für die jährliche Mahdoption bleibt erhalten.** JRC133862, physische S.46–47, unterscheidet eine Mahdverpflichtung mit jährlicher Mindestnutzung von bloßen Zeitbeschränkungen. Der tatsächliche HALM-Mahdzweig verlangt Nutzung und Abfuhr; er ist zugleich eine Alternative zur Beweidung. G21 wird nicht durch eine reine Timingklasse ersetzt. Die Alternative und der tatsächliche Parent-Bezug bleiben in der Projektion erhalten.

**Keine Tierhaltung aus Mist, Beweidungsoption oder GVE-Definitionen.** Im geprüften Assertionbestand gibt es keine Eurostat-Tierassertion; CAPRI und JRC-CSP betreffen hier die vorhandene Grünlandzuordnung. Unbestimmte Beweidung begründet keine Haltung aller denkbaren Tierarten. Die Varianten erhalten auch kein F111/F11X-Verbot, das tierische Einträge aus zulässiger Beweidung unbelegt mitverbieten würde.

**Offene Zuordnungsfrage G221:** `cla-he-d-1-mulching-0-2026` bezieht eine Mahdzeitklasse auf das Mulchverbot. HALM unterscheidet Mulchen vor der ersten Nutzung und Mahd mit Abfuhr. JRC G221 erklärt nicht ausdrücklich, ob das konkrete Mulchmähen eingeschlossen ist. Ein sicherer Fehlcode und eine eindeutige Ersatzklasse sind nicht belegt. Die Assertion bleibt unverändert, wird aber nicht als abschließend bestätigte Zuordnung gezählt.

Die projektseitige JRC-CSP-Codeliste und die zugehörige aktuelle DataM-Versionsangabe wurden geprüft; die gesamte V3-Arbeitsmappe wurde nicht erneut heruntergeladen. JRC133862 S.63 bestätigt die Flächenkategorie unabhängig. Diese Grenze wird im Quelleninventar ausgewiesen; sie begründet keine Änderung der vorhandenen GRAS-Zuordnung. CAPRI GRAS wurde an der primären Annex-Tabelle 1 geprüft.

## 8. Befundklassen und verbleibende Grenzen

| Klasse | Ergebnis dieses Audits |
|---|---|
| 1 – bestätigte Datenfehler | F-01, F-02 und F-03; gezielt korrigiert |
| 2 – tatsächliche Quellenwidersprüche | Eine überprüfte textliche Reichweitendifferenz D/E zwischen Richtlinie und Übersicht bleibt bestehen; eine gelöste materielle Normenkollision wird nicht behauptet |
| 3 – fehlende Quellen/Vollzugsklarstellungen | Amtliche Klärung der D/E-Reichweitendifferenz und eindeutige taxonomische Einordnung des konkreten Mulchens fehlen; individuelle Bescheide/Flächen-/Genehmigungsdaten liegen nicht vor |
| 4 – bewusst unvollständig formalisierte Aussagen | Teilflächenausnahmen, Rotation, konkreter Beweidungsausschluss, Wildschadenumfang, teilweise Kombinationen/Kulissen/Verwaltungsvoraussetzungen |
| 5 – bestätigte korrekte Aussagen | Die in den Abschnitten 4–7 und im Einzelinventar bezeichneten Grundregeln, Zahlungen, Nutzcodes, Modalitäten und begrenzten Klassifikationsbezüge |

### D/E: reale Textdifferenz, keine erfundene Auflösung

Der operative RL-Text D.1.3.1 D a/E a auf S.18 nennt organische Mittel und Kalk, E mit Festmistausnahme. Die Übersicht vom 10.08.2026, S.13, beschreibt D allgemein als Düngeverzicht und E ausdrücklich auch mit mineralischen Düngemitteln. Beide Ausgaben sind aktuell amtlich verlinkt; ein scheinbarer Konflikt nur wegen alter Dateinamen wurde ausgeschlossen. Eine ausdrückliche Änderung des operativen Richtlinientexts ist dadurch nicht nachgewiesen.

Der zusätzliche amtliche [LLH-Beitrag zum HALM-2-Rechner](https://llh.hessen.de/unternehmensfuehrung/agrarpolitik-foerderung/halm-2/halm-2-rechner/) vom 21.03.2026 verwendet ebenfalls eine breite Beschreibung, nennt aber die Richtlinie als Rechtsgrundlage und erläutert die Differenz nicht. Die vorhandenen D/E-Qualitätsnotizen bleiben deshalb bestehen. Es wird weder ein zusätzliches eigenes mineralisches D.1-Verbot noch eine allgemeine Düngeerlaubnis aus dem Schweigen eines Absatzes konstruiert. B.1-Regeln und ein konkreter Bescheid bleiben gesondert zu beachten.

### Grundregel und Einzelfall sind nicht vollständig derselbe AST

`req-he-d-1-annual-use-2026` ist bereits `partial`. Die beiden Grundregeln bilden Nutzungsalternative und jährliche Mindestnutzung ab. Die Möglichkeit eines Beweidungsausschlusses, die Schon-/Altgras-Teilfläche und ihre Rotation sind noch nicht vollständig in tatsächliche Entscheidungsbedingungen und Teilflächen-Scope aufgelöst. Die Ausnahmefakten sind daher nicht bereits in allen Regelpfaden operativ wirksam. Das wird ausdrücklich als bestehende Formalisierungsgrenze ausgewiesen.

Ein pauschales `UNLESS Schonfläche` würde möglicherweise den gesamten Schlag von Nutzung befreien. Ein `NOT` auf den bestehenden Fakt „Ausschluss kann festgelegt werden“ würde eine bloße Möglichkeit mit einem tatsächlich ergangenen Ausschluss verwechseln. Beide scheinbaren Korrekturen wurden verworfen. Die nächste Formalisierungsstufe müsste die betrachtete Teilfläche, tatsächlich geltende Entscheidung und Rotation getrennt modellieren.

Auch die Ausnahme wegen nachgewiesener Wildschäden wird nicht als pauschale Aufhebung aller Verbote bei bloßem Schaden modelliert. Der zulässige Umfang ergibt sich erst aus einer Einzelfallgenehmigung. Die Erlaubnis, markierte Brutplätze auszusparen, gilt nicht automatisch für den ganzen Schlag. Unterhaltung bestehender Einrichtungen bleibt bedingt erlaubt; die Ermessensversagung wegen entgegenstehender Naturschutz-/Wasserziele und der Meliorationsverzicht bleiben im vollständigen Quellenwortlaut erhalten.

`evaluateAst()` verknüpft vorgegebene Wahrheitswerte der gespeicherten Aussagen. Der Einzelwertfilter prüft einzelne Merkmale. Keines dieser produktiven Werkzeuge ist ein vollständiger Bewilligungs- oder Betriebsdatenprüfer. Ein bestandener Gegenprobentest beweist daher nur den jeweils beschriebenen Regelteil.

## 9. Tatsächliche Quellenlektüre

| Quelle | Gelesene einschlägige Bereiche | Zusätzlich visuell geprüft |
|---|---|---|
| HALM-Richtlinie | I.1–I.11 auf S.2–6; D.1 vollständig S.16–19; III.1–III.5 S.28–32; Anlage 2/D S.37–38; Anlage 3 S.42; Anlage 5 S.44–46; relevante Definitionen Anlage 9 S.58–60 | S.17–19, 38, 42, 44 |
| Überblick | Titelseite S.1; D.1 vollständig S.12–14 | S.12–13 |
| Nutzcodematrix | Alle drei Seiten, vollständige D.1-Spalte, Zeilen, Kopf und Fußnoten/Legende | Alle drei Seiten |
| JRC133862 | Einschlägige Definitionen in Tabellen 1, 2, 8, 10, 11, 13 und Zusatzlabels; S.18–20, 24, 45–48, 53, 55–57, 59, 62–63 | S.24, 46–47, 53, 56–57, 59 |
| CAPRI | Annex code lists, Tabelle 1, GRAS | Textuell gelesen; kein visueller Browsercheck |
| JRC-CSP | Projektseitige Primärquellenzuordnung/Codeliste; aktuelle DataM-Versionsangabe; Flächenkategorie zusätzlich JRC133862 S.63 | Kein erneuter Download der vollständigen V3-Arbeitsmappe |

Außerhalb dieser Bereiche wird keine Volllektüre oder unabhängige Abnahme behauptet. Andere HALM-Verfahren wurden nur für einschlägige Verweise/Abgrenzungen herangezogen; andere Länder sind nicht Gegenstand dieses Audits. Ausgelassene Assets wurden nicht als leere Dateien behandelt.

## 10. Verifikation, Patchumfang und Fortsetzung

Die tatsächlich ausgeführten Befehle, Gegenproben und Ergebnisse stehen in [verification.json](audits/he-halm2-d1-2026-10-30/verification.json). Der objektweise Abgleich gemeinsamer Dateien und der Bytevergleich des übrigen Exportbestands stehen in [scope-isolation.json](audits/he-halm2-d1-2026-10-30/scope-isolation.json).

Der Katalog-Gesamtcheck wird ausdrücklich mit dem unveränderten Export verglichen. Bereits dort fehlen die mit `content: omitted` exportierten Dateien `web/assets/animals/gobkit/manifest.json` und `web/assets/animals/quaternius/manifest.json`. Daraus folgen fehlende Legacy-Asset-Zuordnungen. Ein erfolgreicher Gesamtbau wird nicht behauptet, und die Validatoren werden nicht abgeschwächt. Für einen vollständigen Gesamtbau im Export werden diese beiden Dateien mit **C/Inhalt** benötigt. Die fachlichen Prüfungen und direkten produktiven Datenprojektionen benötigen keine erfundenen Ersatz-Assets.

### Tatsächlich ausgeführte Tests und Ausgangsfehler

| Prüfung | Ergebnis |
|---|---|
| Hessen-/D.1-Fokus in Python | **28/28 bestanden**: 22 bestehende und 6 neue Tests |
| Neue Fehlerregressionen gegen unveränderten Stand | Die drei betroffenen Tests schlagen wie erwartet fehl: E auf drei Belegebenen, W171/W172 und Z23-Beleg; drei Schutztests bestehen bereits vorher |
| Neue D.1-Regeltests mit produktiven JavaScript-Funktionen | **4/4 vorher und nachher bestanden**; Schutz zuvor korrekter Regeln |
| Erweiterte Python-Auswahl | 125 verschiedene Tests; konsolidiert **122 bestanden, 3 bereits vorher vorhandene Fehler**; keine verbleibende ungeprüfte Auslassung in dieser Auswahl |
| Erweiterte JavaScript-Auswahl | 4 von 5 Testdateien bestanden; `classification-liming-alias` wird vorher und nachher durch fehlendes `web/data/catalog.json` blockiert |
| Katalogcheck einschließlich PDF-Integrität | Vorher und nachher **dieselben 21 Meldungen**; 2 ausgelassene Asset-Manifeste und 19 daraus folgende unbekannte Legacy-Assets |
| Tatsächlich angestoßener Katalogbau | Durch dieselben Assetfehler abgebrochen; kein fertiger Gesamtkatalog behauptet |

Die drei vorhandenen Fehler der erweiterten Python-Auswahl sind einzeln am Ausgangsstand reproduziert: (1) Ein globaler Abdeckungstest erwartet für jede Quelle eine PDF-Prüfung, während 18 bestehende HH/NI-HH-Quellen noch `unreviewed` tragen. (2) Das gespeicherte globale Subject-Vokabular stimmt nicht vollständig mit seinem Generator überein. (3) Der zunächst wegen fehlendem optionalem `jsonschema` übersprungene Test wurde nach Installation im temporären Prüflauf tatsächlich ausgeführt: **92 unveränderte Thüringer Assertions besitzen `fact_id: null`, das Schema verlangt einen String**. Die 92 Fehlerpfade sind vor und nach dem Patch identisch; keine D.1-Assertion ist betroffen. Weder diese Fremdbestände noch Tests oder Validatoren wurden dafür geändert.

Neue Regressionen prüfen den vollständigen E-Nachweis, die korrigierte Entwässerungsklasse in der echten SQL-/Kontextprojektion und den passenden Z23-Beleg. Die Gegenprobe am unveränderten Ausgangsstand macht die drei Fehler sichtbar. Zusätzliche Schutztests bewahren zuvor korrekte Aussagen, insbesondere F421 als Ausnahme, G21 als Mahdalternative, die ODER-Nutzung, Mindestnutzungs-Grenztage, C-Höchstzahl/Bodenprobenalter und die genehmigungsabhängigen Kalkungspfade. Schutztests, die schon vorher bestehen, werden nicht als Fehlernachweise ausgegeben.

Die SCE-Antwort wird mit dem unveränderten mitgelieferten `build_patch.py` und der unveränderten `request.json` erzeugt: **7z/LZMA2, im Request festgelegte Kompressionsstufe 8**. Die drei großen kanonischen JSON-Dateien werden als kleine UTF-8-Unified-Diffs geliefert; neue Berichts- und Testdateien als vollständige Payloads. Das neue öffentliche JRC-Original ist eine geprüfte Downloadposition mit tatsächlicher Größe und SHA-256. Es gibt keine Löschoperationen, Installer, Patchprogramme oder Commit-/Push-Aktionen.

Nicht durchgeführt: vollständige Projekt-Testsuiten, Browser-/UI-Prüfung, Windows-SCE-Import und menschliche/behördliche Abnahme. Die Fortsetzung ist konkret: zunächst die fehlenden Asset-Manifeste für einen vollständigen Katalogbau bereitstellen; eine fachliche Weiterformalisierung nur mit explizitem Teilflächen-/Entscheidungsmodell ausführen; D/E-Reichweite und Mulchklassifikation ohne belastbare Klarstellung offenlassen. Keine neue Gesamtmaßnahme und keine pauschale Nachprüfung anderer Programme ist dafür Teil dieses Patches.


Lokale Integration am 30.10.2026: Das im SCE-Patch als neuer Download vorgesehene JRC-PDF ist mit dem bereits vorhandenen Original `sources/pdf/doc-supp-csp-methodology.pdf` byteidentisch. Es wurde keine zweite Kopie angelegt; der aktuelle Quellenverweis wurde angepasst. Historische Export-/Testnachweise bleiben unver?ndert und beschreiben den gelieferten Patch, nicht diese lokale Deduplizierung.
