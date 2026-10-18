# V6: Quellengetreue Auflagen und nachvollziehbare Ablösung alter Zusammenfassungen

Prüfstand: **8. Oktober 2026**. Grundlage ist der unveränderte V5-Datenstand. Die Änderungen sind im [Revisionsmanifest](data_reconciliation_manifest.json) mit vorherigen Prüfsummen, konkreten Ersatzbeziehungen und PDF-Belegen festgehalten.

## Ergebnis

**65 überholte oder doppelt zugewiesene Auflagen sind aus den aktiven Maßnahmenzuordnungen entfernt. 99 weiterhin aktive Auflagen erhalten einen korrigierten Originalwortlaut, präzisere Belege oder quellengeprüfte semantische Korrekturen.** Alle 2.473 bisherigen Auflagen-Datensätze behalten ihre IDs und ihre Position in `data/requirements.json`. Die alten Fassungen bleiben als ausdrücklich abgelöste Historie nachvollziehbar.

| Kennzahl | V5 | V6 |
| --- | ---: | ---: |
| Maßnahmen | 458 | 458 |
| Auflagen-Datensätze einschließlich Ablösungshistorie | 2.473 | 2.473 |
| Aktiv verwendete Auflagen-Datensätze | 2.473 | 2.408 |
| Ausdrücklich abgelöste Auflagen | 0 | 65 |
| Aktive Verbindungen zwischen Maßnahme und Auflage | 26.648 | 26.339 |
| Quellenannotationen einschließlich Historie | 12.064 | 12.182 |
| Aktive strukturierte Fakten | 3.725 | 3.570 |

Die geringere Zahl aktiver Fakten folgt überwiegend aus der Ablösung doppelter Auflagen. 163 Fakten verbleiben ausschließlich in den abgelösten Datensätzen. Acht neue, konkret belegte Fakten ergänzen die erhaltenen Auflagen; außerdem wurden ausgewählte vorhandene Fakten korrigiert. Die Faktenzahl ist deshalb kein Vollständigkeitsmaß. Entscheidend sind die erhaltenen fachlichen Aussagen, ihre richtige Maßnahmenzuordnung und ihre Belege.

255 Maßnahmen-Dateien wurden hinsichtlich ihrer Auflagenverweise angepasst. Kein Maßnahmen-Code, Förderzeitraum oder Prämiendatensatz wurde zusammengelegt.

## Das gemeldete H33-Beispiel

Die Zahlen 1302 und 1305 bezeichnen hier die bisherigen Positionen im JSON-Array. Die eigentlichen IDs lauten:

| Funktion | JSON-Position | Auflagen-ID |
| --- | ---: | --- |
| Weiterhin aktive Originalformulierung | 1302 | `req-34b3acb45b33fb9d` |
| Abgelöste redaktionelle Zusammenfassung | 1305 | `req-de8697ea62044144` |

Bei H33 ist nur noch die originale Auflage aktiv:

> Förderkriterium ist, dass (K) die Mindestgröße einer Maßnahmenfläche 0,05 ha beträgt,

Der gemeinsame Einleitungssatz und die eigentliche Mindestgrößenzeile behalten ihre getrennten Quellenreferenzen. Beide stammen aus `doc-04`, physische PDF-Seite 35. Die alte Zusammenfassung mit „Trägerkriterien und Teich-Sonderbestimmungen bleiben maßgeblich“ bleibt im abgelösten Datensatz lesbar. Dieser Zusatz war an der belegten Mindestgrößenstelle nicht nachgewiesen und wird daher weder in die aktive Formulierung noch in deren Fakten übernommen.

Auch der bisherige kurze H33/F33-Beweidungstext wird durch den bereits vorhandenen vollständigen Originalabsatz ersetzt. Seine Ausnahmebedingungen bleiben im zusammenhängenden Quelltext erhalten.

## Wie die Ersatzentscheidungen getroffen wurden

Die Untersuchung erfasste den gesamten bestehenden Auflagenkatalog als Kandidatenbestand. Verglichen wurden Quellenidentität, tatsächliche PDF-Stelle, Geometrie, Maßnahmenbesitzer und Geltungsbereich. Unterschiedliche Formulierungen allein waren kein Löschkriterium. Für jede angewendete Ersatzentscheidung wurde die konkrete Originalstelle herangezogen.

Eine unabhängige Gegenprüfung fand 30 Gruppen, in denen gemeinsame Besitzer und vollständige Quellengeometrie auf doppelte Auflagen hinwiesen. Alle 30 Gruppen sind im geprüften Ersatzplan enthalten. Hinzu kommt das H33-Beispiel mit teilweise gemeinsamem Quellenbeleg und separatem Einleitungskontext. Die insgesamt 65 Ablösungen schließen weitere geprüfte alte Zusammenfassungen, Tabellenaggregate und gemeinsam gedruckte H/F-Zeilen ein.

Das Manifest unterscheidet 56 alte Zusammenfassungen, eine inhaltlich genaue Dublette, zwei Tabellenaggregate mit alternativen Zeilen, einen unbelegten redaktionellen Zusatz und fünf gemeinsam gedruckte Tabellenzeilen. Diese Kategorien dokumentieren den Anlass; die eigentliche Entscheidung enthält immer konkrete alte und neue IDs sowie die betroffenen Maßnahmen.

Besonders relevant war eine fehlerhafte Verteilung alternativer Schnitttermine: Zwei ältere Tabellenaggregate enthielten sämtliche Datumsvarianten und waren dadurch auch Maßnahmen zugeordnet, für die nur eine einzelne Zeile galt. Die Aggregate sind abgelöst. G/E- beziehungsweise H/F-Maßnahmen behalten ihre jeweilige gedruckte Code-, Datums- und Prämienzeile. Ein Filter nach einem Schnitttermin kann ihnen dadurch keine fremde Tabellenalternative mehr zuschreiben. Die ausführlichen Ausnahmen für H26/F26 bleiben beim vollständigen Originaltext erhalten.

## Inhaltliche Korrekturen an Fakten

Beim Wechsel zum Originalwortlaut wurden die vorhandenen Fakten auf ihre tatsächliche Bedeutung geprüft. Alte Zusammenfassungen wurden nicht als zusätzliche fachliche Quelle behandelt. Zu den konkret berichtigten Aussagen gehören:

- **Höchstens 100 Bäume je Hektar:** Der Faktor bleibt `tree/ha`; der Vergleich ist `lte`, nicht eine exakte Gleichheit.
- **Wiederbespannung innerhalb von sieben Tagen:** Der Vergleich lautet höchstens sieben Tage, nicht mindestens sieben Tage.
- **Stoppelbrache in mindestens drei von fünf Jahren:** Häufigkeit und fünfjähriger Bezugszeitraum bleiben gemeinsam modelliert. Fristen zur Erhaltung und zur Meldung werden nach ihrem jeweiligen Zweck unterschieden.
- **Großkörnige Leguminosen und Frühmahdstreifen:** Die konkrete Bezugsgruppe bleibt im Fakt erhalten; ein generischer Flächenanteil würde die Aussage nicht hinreichend wiedergeben.
- **Bearbeitungs-, Nutzungs- und Fütterungsverbote:** Datumsgrenzen werden dem jeweiligen Verbot oder der frühesten erlaubten Handlung zugeordnet. Der Zeitraum eines Zufütterungsverbots wird beispielsweise nicht als Pflicht zu einer durchgehenden Beweidung ausgegeben.
- **Mindestens zehn Mutterschafe oder Mutterziegen:** Der bereits belegte Tierbestand bleibt als Mindestzahl erhalten. Die Entfernung seiner Dublette ändert die Filterbedeutung nicht.

Die gezielten semantischen Änderungen sind durch die Methode `source_reconciliation_v6` erkennbar. Fakten und Bedingungen außerhalb der geprüften Änderungen erhalten dadurch keine automatische neue fachliche Freigabe.

## Quellenprüfung in Nordrhein-Westfalen

Die unabhängige NW-Prüfung lieferte 59 vollständig geprüfte Ersatzfassungen: 45 Tabellenabschriften, neun Originalformulierungen und fünf Texte aus zusammengehörigen Quellenfragmenten. 217 Fakten und 17 Regeln behalten ihre IDs und fachlichen Werte. Ihre Belegspannen verweisen auf die korrigierten Texte. 116 neue Quellenannotationen lokalisieren unter anderem Tabellenüberschriften, Zellen und genaue Wortgruppen.

Alle 274 für diese Ersatzfassungen verwendeten Annotationstexte wurden erneut gegen den nativen Text der Original-PDFs geprüft. Dabei wurden 24 physische Quellseiten gelesen und sieben Seiten zusätzlich gerendert betrachtet. Sechs konkrete Überlagerungen wurden visuell auf die richtigen Tabellenzellen und engen Rechtecke geprüft. In der BY-Prüfung wurden zusätzlich vier vollständige Seiten visuell kontrolliert, darunter die H33-Mindestgröße, die H/F-Schnittzeittabelle, die H33-Beweidungsabsätze und der Mindesttierbestand in A27. Weitere angewendete BY-Änderungen wurden anhand des nativen Texts und ihrer gespeicherten Beleggeometrie geprüft.

Eine gezielte Belegkorrektur betrifft die mindestens zwei mehrjährigen Leguminosenarten in einer Saatmischung: Der bisherige Faktenbeleg zeigte auf die Gräserpassage. Er verweist nun auf die tatsächlichen Leguminosenzellen; der fachliche Wert bleibt unverändert.

Der [unabhängige NW-Bericht](independent_nw_report.md) beschreibt den genauen Umfang und die einzelnen Quelltypen. Die [Prüfung des angewendeten Datenstands](independent_applied_review.json) bestätigt die 59 Ersatzobjekte, 217 Fakten, 17 Regeln sowie die Quellenbesitzer und Original-Snapshots.

## Was bewusst getrennt bleibt

Gleiche Boxen können unterschiedliche Regeln enthalten. Die NW-Mindestschlaggröße von 0,1 Hektar für bestimmte Maßnahmengruppen und die Grenze von 0,01 Hektar für eine andere Maßnahme lagen zuvor in derselben Box. Beide Auflagen bleiben getrennt und erhalten ihre jeweiligen Original-Sätze und präziseren Belege.

Ebenso bleiben verschiedene Förderperioden, Paketnummern, Höhenlagen, Stufen und Ausgaben erhalten. Die Ablösung einer redaktionellen Datenfassung ist etwas anderes als eine ältere Förderperiode. Eine historische Maßnahme wird nicht allein wegen ihres Alters aus dem aktiven Katalog entfernt.

Zwölf NW-Beweidungsvarianten behalten ausdrücklich den Status `reviewed_ambiguous`: Die gedruckte GVE-Spalte nennt keinen eindeutigen Flächen-Nenner. Die Quellenabschrift erfindet kein `/ha`. Auch bereits bestehende ungeprüfte Datensätze werden durch eine Wortlautkorrektur nicht automatisch zu fachlich geprüften Datensätzen hochgestuft.

Im aktiven Gesamtbestand verbleiben 507 als `unreviewed` und 25 als `reviewed_ambiguous` gekennzeichnete Auflagen. Diese V6-Prüfung ist eine katalogweite Suche nach Quellen-Dubletten und eine gezielte Einzelprüfung ihrer Korrekturen. Sie ist keine erneute vollständige fachliche Freigabe jeder Aussage auf sämtlichen PDF-Seiten.

## Historie und Quellenbesitzer

Abgelöste Auflagen erhalten `lifecycle.status = "superseded"`, explizite `replaced_by`-IDs, einen Grund, Prüfdatum und Quellenbelege. Korrigierte aktive Auflagen bewahren ihren vorherigen Text, Quellenreferenzen, Fakten und Prüfstatus in `source_revisions`. Die 59 NW-Snapshots enthalten sowohl `source_refs` als auch die ursprünglichen `original_source_refs` und `source_segments`.

2.423 veraltete Verknüpfungen von Quellen zu Auflagen, Fakten oder Regeln wurden aus `owners` nach `historical_owners` verschoben. Eine Annotation ist nur dann `historical_only`, wenn sie keine aktiven Besitzer mehr hat. Geometrie, die weiterhin Titel, Prämien, Klassifikationen, Beziehungen oder erhaltenen Auflagen dient, bleibt aktiv nutzbar.

Bei 13 aktiven Zuordnungsdatensätzen und 13 Gruppen wurden Quellenverweise angepasst, die sonst ausschließlich auf historische Annotationen gezeigt hätten. Alte Verweise bleiben im Revisionsnachweis; die fachliche Einordnung als unmittelbare, Eltern- oder gemeinsame Auflage wurde dadurch nicht verändert. Der fertige Bestand enthält 26.339 aktive und validierte Geltungsbereichsverbindungen.

## Reproduzierbarkeit und Prüfungen

`tools/reconcile_requirements_v6.py` verwendet einen expliziten, belegten Ersatzplan. Das Manifest enthält vollständige Ausgangs- und Zielprüfsummen. Ein unbekannter oder nur teilweise passender Ausgangsstand wird abgewiesen. Ein erneutes `--apply` auf dem fertigen Stand bestätigt die bereits angewendete Migration und validiert sie ohne erneute Datenänderung. Eine automatische Neuerzeugung aus alten Extraktionsskripten wurde auf dem finalen Bestand nicht ausgeführt.

Auch das optionale Werkzeug `tools/anchor_semantic_facts.py` berücksichtigt nun die Historie. Es bewahrt abgelöste Auflagen, in V6 geprüfte Quellenfassungen und die von Revisionssnapshots benötigten Annotationen. Gewöhnliche aktive, noch ungeprüfte Fakten können weiterhin neue Anker erhalten. Der tatsächliche Schreibpfad wurde auf einer vollständigen isolierten Kopie der aktuellen Auflagen, Annotationen und Maßnahmen getestet: Alle 164 geschützten Auflagenobjekte und 1.284 geschützten Annotationen blieben unverändert. Die finalen kanonischen Dateien wurden dabei nicht beschrieben.

| Prüfung | Ergebnis |
| --- | --- |
| `python3 tools/reconcile_requirements_v6.py --apply` auf dem fertigen Stand | Bereits angewendet; erneute Validierung ohne Mutation; 0 Fehler |
| Lifecycle- und Geltungsbereichsvalidatoren | Jeweils 0 Fehler |
| `python3 -m unittest tests.test_reconciliation_v6 -v` | 6 Tests bestanden |
| Isolierter Lauf des echten Anker-Writers | Historie, geprüfte Belege und alle bestehenden Auflagenpositionen erhalten |
| `python3 tools/build_catalog.py --check --verify-pdfs` | Katalog gültig; alle 18 hinterlegten Original-PDFs verifiziert |
| Unabhängige Prüfung der angewendeten NW-Korrekturen | 0 Fehler; Original-Snapshots stimmen mit V5 überein |

Die Tests prüfen die beobachteten H33-Dubletten, fremde Schnittzeit-Alternativen, konkrete Mengen- und Vergleichsoperatoren, getrennte NW-Mindestgrößen, Unsicherheitsstatus sowie den Schutz der Datenhistorie beim erneuten Ankern. Einzelheiten stehen in [data_validation.json](data_validation.json), [data_root_validation.json](data_root_validation.json) und [data_anchor_compatibility.json](data_anchor_compatibility.json). Der [Entscheidungsnachweis](data_decisions.json) und das Manifest erlauben die Prüfung jeder einzelnen Ablösung.
