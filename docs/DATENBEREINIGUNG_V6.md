# Quellennahe Auflagen statt doppelter Zusammenfassungen

## Ergebnis und Umfang

Diese Überarbeitung prüft das vom Nutzer beobachtete Muster: Neben einer neueren, vollständig am Original belegten Auflage existiert noch eine ältere Zusammenfassung derselben Aussage. Solche Zusammenfassungen können sowohl die Anzeige verdoppeln als auch zusätzliche, nicht an dieser Fundstelle belegte Einschränkungen enthalten. Das Alter eines Datensatzes allein entscheidet deshalb nicht über seine Ablösung.

Ausgangspunkt sind die 2.473 Auflagen-/Kontexteinträge des beigefügten V5-Projekts. **65 Einträge** wurden nach Einzelprüfung abgelöst. **99 aktive Einträge** wurden anhand ihrer tatsächlichen Quellenformulierungen präzisiert: **40 BY-Einträge und 59 NW-Einträge**. **255 Maßnahmen-Dateien** ändern sich durch die bereinigten Verknüpfungen. Das bedeutet nicht, dass 255 Maßnahmen inhaltlich falsch waren; eine gemeinsame Auflage kann viele Maßnahmenbesitzer haben.

Im aktiven Bestand bleiben **2.408 Einträge**, davon **2.006 eigentliche Auflagen und 402 Quellenkontexte**. Es gibt **26.339 aktive Maßnahmen-Auflagen-Verbindungen**. Die 65 historischen Einträge bleiben mit ihren ursprünglichen Texten, IDs und Arraypositionen erhalten. Die Original-PDFs werden nicht verändert.

Die gesamte Bestandsprüfung auf identische Geometriesätze mit gemeinsamen Maßnahmenbesitzern ergibt **30 Kandidatengruppen**. Alle sind durch die expliziten Ersetzungsentscheidungen abgedeckt. Hinzu kommen Teilüberlappungen wie beim H33-Beispiel und ältere Zusammenfassungen, die auf mehrere heute getrennt erfasste Quellenabsätze verweisen. Die Aussage „alle Kandidatengruppen geprüft“ bezieht sich auf diesen beschriebenen geometrischen Vergleich; sie ist kein Beweis, dass keine weitere semantische Dopplung mit anderer Quellengeometrie existiert.

## Das konkrete H33-Beispiel

Die Zahlen 1302 und 1305 bezeichnen im gezeigten JSON-Viewer die Positionen in `data/requirements.json`. Die Datensätze besitzen zusätzlich stabile IDs.

| JSON-Position | Stabile ID | Behandlung in V6 |
| --- | --- | --- |
| `/1302` | `req-34b3acb45b33fb9d` | Bleibt als aktive Quellenfassung erhalten. |
| `/1305` | `req-de8697ea62044144` | Wird als abgelöste Zusammenfassung archiviert und verweist auf den aktiven Nachfolger. |

Die aktive Formulierung lautet: „Förderkriterium ist, dass (K) die Mindestgröße einer Maßnahmenfläche 0,05 ha beträgt,“.

Die ältere Zusammenfassung wiederholt dieselbe Mindestfläche und fügt die Aussage „Trägerkriterien und Teich-Sonderbestimmungen bleiben maßgeblich“ hinzu. Diese Erweiterung ist an der zugeordneten Mindestflächen-Fundstelle nicht belegt. Sie gehört daher nicht in deren scheinbar quellengetreuen Auflagentext. Die Prüfung erfolgt anhand von `doc-04`, physischer Seite 35, dem konkreten Satz und der gemeinsamen Annotation `a-81d79a168a561dea`.

Bei H33 steht die Mindestfläche jetzt einmal unter **Gemeinsame Auflagen**. Ihre Einleitung und der eigentliche Punkt bleiben gemeinsam belegt. Eine Datenhistorie an der aktuellen Auflage öffnet auf Wunsch die alte Fassung im JSON. Die archivierte Fassung erzeugt weder einen zweiten Filtertreffer noch eine weitere aktive PDF-Detailzuordnung.

## So wurden Ablösungen entschieden

Für jeden angewendeten Fall werden die Fundstelle, die vollständige Aussage und der Geltungsbereich zusammen betrachtet:

1. **Fundstelle prüfen.** Stimmen Dokument und physische Seite überein? Sind die Textzeilen gleich oder überschneiden sich die belegten Aussagen tatsächlich? Eine kleine Zahlenzelle kann zu mehreren unterschiedlichen Aussagen gehören.
2. **Text und fachliche Bedeutung vergleichen.** Enthält der Nachfolger die vollständige originale Aussage, ihre Einschränkungen und Ausnahmen? Fügt die alte Zusammenfassung etwas hinzu, das dort nicht steht? Enthält sie einen eigenständigen, belegten Rest, muss dieser erhalten bleiben.
3. **Maßnahmen und Fassung prüfen.** Gleicher Code oder gleiche Geometrie reicht nicht, wenn sich Förderfassung, Variante, Bezugsfläche oder unmittelbarer Parent unterscheiden.
4. **Fakten und Filter prüfen.** Belegte Einzelbedingungen dürfen nicht nur deshalb verschwinden, weil der bevorzugte Text neuer ist. Vorhandene Fakten werden mit ihren Wertebereichen, Modalitäten und Belegen am Nachfolger überprüft; nachgewiesene Fehler werden dort korrigiert.
5. **Explizite Ablösung speichern.** Jede Entscheidung nennt den alten Eintrag, seine aktiven Nachfolger, den Grund, Belegreferenzen und die zuvor betroffenen Maßnahmen. Ein Sammeltext kann auf mehrere Nachfolger verweisen; jede Maßnahme erhält nur die tatsächlich zu ihr gehörenden Nachfolger.

Die dokumentierten Entscheidungen stehen in [audit_v6/data_decisions.json](audit_v6/data_decisions.json). Das an Prüfsummen gebundene Migrationsmanifest enthält die zugehörigen Vorher-/Nachher-Zustände: [audit_v6/data_reconciliation_manifest.json](audit_v6/data_reconciliation_manifest.json). Ein erneutes Anwenden auf denselben fertigen Stand verändert nichts; ein davon abweichender Eingabestand wird nicht still überschrieben.

## Weitere wichtige Korrekturen

### Alternative Schnitttermine gehören zu ihren Varianten

Zwei ältere BY-Tabellenzusammenfassungen enthielten sämtliche alternativen Schnitttermine und waren zusätzlich an jeweils neun beziehungsweise elf Einzelmaßnahmen angehängt. Dadurch konnten Filter einen Termin finden, der nur zu einer anderen Tabellenzeile gehört. Die bereits vorhandenen Einzelzeilen enthalten dagegen den jeweiligen konkreten Termin.

Die Sammeltexte `req-624f1ae8d7c96677` und `req-3105e1ea7e8d2f0c` werden deshalb abgelöst. Die Nachfolger werden je nach bestehendem Maßnahmenbesitz verknüpft. Es werden nicht sämtliche Tabellenzeilen an alle früheren Besitzer verteilt. Die Quellen für die vollständigen Tabellen bleiben erhalten, aber die Einzelvarianten erhalten keine fremden Grenzwerte mehr.

### Quellennahe Formulierungen benötigen weiterhin richtige Fakten

Beim Abgleich wurden auch einzelne strukturierte Angaben korrigiert, deren Quelltext bereits vollständig vorlag. Nachgewiesene Beispiele sind eine maximale Baumdichte, die irrtümlich als Gleichheitswert modelliert war, und die Wiederbesetzung innerhalb von sieben Tagen, deren Vergleichsrichtung nicht stimmte. Bei B47 war ein Septembertermin dem falschen Vorgang zugeordnet; eine Erfüllung in drei von fünf Jahren war zu einer bloßen Verpflichtungsdauer verkürzt worden.

Auch die Subjekte bleiben präzise: „großkörnige Leguminosen“ werden nicht zu beliebigen Leguminosen verallgemeinert, und ein Anteil von Frühmahdstreifen/-flächen bleibt ausdrücklich auf diese Flächen bezogen. Eine zufällig angehängte Folgeüberschrift „b) Gebietskulisse“ wurde aus dem erhaltenen Mindestflächensatz entfernt.

Diese Änderungen sind gezielte Quellenkorrekturen. Es wurde kein vollständiger automatischer Extraktionslauf über alle alten Texte gestartet. Frühere Bedeutungs- und Belegstände bleiben in der jeweiligen Revisionsdokumentation erhalten.

### NW-Tabellen bleiben eigenständige belegte Varianten

Die unabhängige NW-Prüfung liefert **45 Tabellenabschriften**, **neun Originalformulierungen** und **fünf zusammengeführte zusammengehörige Quellenformulierungen**. Dabei wurden **24 physische Quellseiten** gelesen, **sieben zusätzlich visuell betrachtet** und **sechs konkrete Überlagerungen** kontrolliert. Alle **274 verwendeten Annotationstexte** wurden im nativen Text der Original-PDFs nachgewiesen.

Die **217 vorhandenen Fakten und 17 Regeln** dieser 59 NW-Einträge behalten ihre Werte, Operatoren, Einheiten, Modalitäten und Geltungsbereiche. Ihre neuen Belegzitate und Textspannen beziehen sich auf die tatsächlichen Tabellenzeilen und Überschriften. **116 neue schmale Annotationen** belegen die dazugehörigen Quellfragmente.

Die Größenregeln **0,1 ha** und **0,01 ha** bleiben verschiedene Aussagen, obwohl ihre frühere grobe Quellenbox gleich aussehen konnte. Auch die **30 Beweidungs- und Mähvarianten** bleiben ihren tatsächlichen Paketen zugeordnet. Bei einem Fakt zur Mindestzahl mehrjähriger Leguminosenarten in Mischung B zeigte der Beleg vorher auf die Gräserzelle; er zeigt nun auf die Leguminosenzelle.

Die zwölf vorhandenen Unsicherheitskennzeichnungen im geprüften NW-Teil bleiben erhalten. Eine präzisere Tabellenabschrift hebt eine fachliche Unsicherheit nicht automatisch auf. Bericht: [audit_v6/independent_nw_report.md](audit_v6/independent_nw_report.md).

## Datenmodell und Darstellung

Eine redaktionelle Ablösung wird als eigener Lebenszyklus gespeichert:

```json
{
  "lifecycle": {
    "status": "superseded",
    "replaced_by": ["req-34b3acb45b33fb9d"],
    "reason": "Geprüfte Ablösung durch die vollständige Quellenfassung.",
    "reviewed_at": "2026-10-08",
    "method": "source_reconciliation_v6",
    "evidence_source_refs": ["a-81d79a168a561dea"],
    "affected_measure_ids": ["by-2014-h33-2015"]
  }
}
```

Das Schema-Beispiel zeigt nur einen Maßnahmenbesitzer. Der tatsächliche Datensatz enthält die vollständige Liste. `superseded` bezeichnet hier die redaktionelle Ablösung eines Katalogeintrags, nicht das Auslaufen einer Förderperiode oder die rechtliche Aufhebung einer Förderauflage.

Die kanonische Anforderungsliste behält ihre ursprüngliche Reihenfolge. Aktive `requirement_ids` der Maßnahmen enthalten ausschließlich aktuelle Einträge. Die entsprechende aktive Scope-Zuordnung bleibt ausdrücklich gespeichert; abgelöste Zuordnungszeilen bleiben an ihren bisherigen Positionen archiviert. JSON-Pointer verweisen daher weiterhin auf die tatsächliche ursprüngliche Datei.

Der Browser trennt die kanonische Gesamtliste und `activeRequirements`. Filtervorschläge, Maßnahmentexte, Fakten und nummerierte Auflagen verwenden die aktive Darstellung. Die separate Datenhistorie verweist auf archivierte JSON-Objekte. Sie wird nicht als zusätzliche Auflage oder als zusätzlicher PDF-Detailtreffer angeboten. Alte Dashboardlinks auf eine abgelöste Auflagen-ID öffnen einen passenden aktiven Nachfolger mit Hinweis auf die Ablösung.

PDF-Anmerkungen können mehrere Besitzer haben. Nur die Besitzer der tatsächlich abgelösten Auflage oder ihrer alten Fakten/Regeln werden aus der aktiven Zuordnung entfernt und historisch erhalten. Eine gemeinsame Fundstelle bleibt aktiv, wenn sie weiterhin einen aktiven Besitzer hat. Vollständig historische Annotationen sind als `historical_only` gekennzeichnet und werden nicht als aktuelle Erfassungsabdeckung eingefärbt.

`source_fidelity` dokumentiert eine geprüfte Original-, Kontext- oder Tabellenabschrift. `review` dokumentiert weiterhin die fachliche Einzelprüfung, und `structured.status` den Grad der Formalisierung. Diese drei Aussagen werden nicht miteinander gleichgesetzt.

## Prüfergebnisse und verbleibende Grenzen

Die unabhängige Kontrolle des integrierten Datenstands prüft die unveränderten 2.473 Positionen, sämtliche 65 Ablösungen, die 26.339 aktiven Scope-Verknüpfungen sowie 791 Quellenbesitzer- und 806 Fakten-/Regelbesitzer-Beziehungen im NW-Teil. Sie ist ohne Fehler abgeschlossen: [audit_v6/independent_applied_review.json](audit_v6/independent_applied_review.json).

Zusätzlich verhindern die Katalogvalidatoren aktive Verweise auf abgelöste Anforderungen, aktive PDF-Besitzer für deren alte Felder, fehlende Nachfolger, unpassende Nachfolger für einen früheren Besitzer und Kreise in den Ersetzungsverweisen. Aktive Anforderungen dürfen nicht ausschließlich historisch gewordene Quellen verwenden. Die projektweiten Tests und der abschließende Paketstand sind in `qa/release-v6.json` dokumentiert.

**507 aktive Einträge** behalten eine noch offene vollständige Einzelprüfung. Die 25 Unsicherheitskennzeichnungen im aktiven Gesamtbestand bleiben sichtbar. Die geometrische Kandidatensuche und die vorgenommenen Quellenkorrekturen ersetzen keine vollständige Formalisierung sämtlicher Auflagen. Ein größerer historischer A-Saatmischungs-Zusammensetzungstext (`req-a227bd5a31f529f6`) bleibt bewusst erhalten; seine verbundenen Tabellenzellen benötigen für eine spätere reine Tabellenabschrift eine eigene Darstellung ihres Zusammenhangs.

Der letzte vollständige Abgleich aller 306 PDF-Seiten bleibt die dokumentierte **V5-Quellenprüfung**. V6 prüft gezielt Dopplungen, ältere Zusammenfassungen, deren Nachfolger und die Herkunft ihrer Fakten. In V5 benannte fehlende externe Merkblätter oder unklare historische Matrixzuordnungen werden durch diese redaktionelle Bereinigung nicht automatisch geklärt.
