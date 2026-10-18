# Deja METT – Daten- und Zuordnungsprüfung V5

Prüfstand: **8. Oktober 2026**. Gegenstand sind die **18 bereitgestellten Original-PDFs mit 306 physischen Seiten** und der vollständig erhaltene V4-Projektstand. Die PDF-Dateien selbst wurden nicht verändert; ihre SHA-256-Prüfsummen sind im Gesamtkatalogbau erneut geprüft.

## Ergebnis und Bedeutung

Alle 306 physischen Seiten sind im neuen Seitenprotokoll genau einmal erfasst. Der erneute Durchgang verwendet den nativen PDF-Text, Wort-/Zeilenpositionen und die aktiven Quellenrechtecke. **70 Seiten** wurden zusätzlich als gerenderte Originalseiten visuell geprüft. **14 physische Seiten** sind nach Text und Raster identische Anlagenwiederholungen und ausdrücklich als Duplikate gekennzeichnet.

V5 ergänzt **433 zusammenhängende Quelleneinheiten**. Bei **62 bestehenden Auflagendatensätzen** wurden Quellen-, Kontext- oder Detailkorrekturen vorgenommen; davon unterscheiden sich **38** in Text oder semantischem Inhalt vom V4-Bestand. Eine neue Fundstelle oder wiederhergestellte Einleitungsprovenienz ist nicht automatisch eine inhaltlich geänderte Förderbedingung. Kein bestehender Maßnahmendatensatz und keine bestehende Auflage wurde durch V5 gelöscht.

**59 neue partielle Übersichtsfassungen** sind ergänzt. **56 vorgeschlagene Fassungsbeziehungen** sind ausdrücklich als abgeleitet gekennzeichnet. Übersichtseinträge werden nicht zu vollständigen Fördermaßnahmen aufgewertet. Die Details ihrer konkreten Ausgabe bleiben von älteren Merkblattauflagen getrennt.

Alle **26.648 vorhandenen Verknüpfungen** zwischen Maßnahme und Auflage beziehungsweise Quellenkontext haben genau einen belegten Geltungsbereich. Die erneute Seitenprüfung und diese vollständige Linkzuordnung sind keine pauschale fachliche Freigabe jeder früheren Einzelfaktauslegung. Die **605 bislang ohne dokumentierte vollständige Einzelprüfung gespeicherten Absätze** behalten ihren offenen Prüfstatus.

## Datenbestand vor und nach der Revision

| Zählgröße | V4 | V5 |
| --- | ---: | ---: |
| Maßnahmen-/Referenzdatensätze | 399 | 458 |
| Regulär sichtbare Fassungen/Referenzen | 394 | 453 |
| Eindeutige Auflagen-/Kontexteinträge | 2.040 | 2.473 |
| Strukturierte Fakten | 3.223 | 3.725 |
| Strukturierte Regeln | 366 | 408 |
| Absätze mit numerischen/zeitlichen Filterfacetten | 682 | 798 |
| Aktive Quellenannotation-Objekte | 9.502 | 11.963 |
| Aktive einzelne Quellenrechtecke | 26.147 | 38.150 |

Von den 2.473 Auflagen-/Kontexteinträgen sind **2.071 materielle Auflagen** und **402 ausdrücklich bezeichnete Quellenkontexte**. Ein Quellenkontext kann strukturierte Behörden-/Verfahrensangaben enthalten; er wird dadurch nicht zur nummerierten Bewirtschaftungspflicht. Die Nettozunahme beträgt **502 Fakten** und **42 Regeln**.

Von den 458 Maßnahme-/Referenzdatensätzen erscheinen 453 im regulären Katalog. Fünf unbesetzte oder unvollständig benannte Einträge bleiben Platzhalter. Die Datensatzarten sind 373 Maßnahmenbausteine, 74 Ausgabereferenzen, zehn externe Programmreferenzen und ein Programmeintrag. Neben den 59 neuen Ausgabereferenzen wurden 14 bestehende Übersichtseinträge entsprechend gekennzeichnet.

Die vollständigen ID-Listen und Vorher-/Nachherzahlen stehen in `audit_v5/comparison_v4_v5.json`. Geänderte Maßnahmen enthalten häufig nur eine neue gemeinsame Quellenverknüpfung; die Zahl geänderter Dateien zählt keine materiellen Fehler.

## Eigene, unmittelbare Parent- und gemeinsame Auflagen

Die Detailseite hat drei getrennte Reiter. Standardmäßig erscheint **Diese Maßnahme**. **Direkter Parent** nennt die ausdrücklich vorausgesetzte Basismaßnahme oder den unmittelbar übergeordneten engen Quellenabschnitt. **Gemeinsame Auflagen** enthält programmweite oder andere breit geltende Bestimmungen in einer eigenen Liste. Quellenkontexte bleiben unnummeriert.

| Geltungsbereich | Maßnahme-Auflage-Verknüpfungen | Zuordnung |
| --- | ---: | --- |
| Diese Maßnahme | 1.658 | Eigene konkrete Maßnahme oder Variante |
| Direkter Parent | 1.667 | Belegte unmittelbare Basis oder enger Quellenabschnitt |
| Gemeinsame Auflagen | 23.323 | Übergreifende Voraussetzungen, Programm- und Verfahrensregeln |

Diese Zahlen zählen Verwendungen einer Auflage bei Maßnahmen, einschließlich Quellenkontexten, keine verschiedenen Quelltexte. Die 2486 Zuweisungsdatensätze und 443 Quellgruppen stehen in `data/requirement_applicability.json`. Jede Zuweisung enthält Auflagen-ID, Maßnahmen-IDs, Bereich, Begründung, Methode und aktive PDF-Evidenz.

Die Zuordnung richtet sich nach dem Inhalt und Aufbau der Originalquelle. Ein `kind` wie Bewirtschaftung oder Förderfähigkeit ist kein Nachweis einer eigenen Maßnahmeauflage. Die Anzahl der Besitzer ist ebenfalls kein Parent-Nachweis. Eine Kombinationsmöglichkeit erzeugt keine Vererbung.

Die vom Nutzer genannten VNP-Antragsvoraussetzungen, das Flächenkriterium Bayern und die Mindestgröße von 0,05 ha erscheinen bei allen 63 tatsächlichen Besitzern im gemeinsamen Reiter. Die NRW-Stoppelbrache-Zusatzoption erhält sechs eigene Auflagen ihrer Basis G im Parent-Reiter; Paket 5302 erhält sieben eigene Voraussetzungen von 5301. Allgemeine Programmregeln bleiben gemeinsam. Der PDF-Rücksprung öffnet bei Bedarf automatisch den richtigen Reiter; der JSON-Knopf zur Zuordnung zeigt den echten gespeicherten Zuweisungseintrag.

## Wesentliche Ergänzungen und Reparaturen

### Bayern, aktuelle Zusammenstellung – doc-01

**106 neue** und **11 vervollständigte** Auflagen-/Kontexteinträge schließen vor allem Lücken in den gemeinsamen Richtlinienabschnitten. Erfasst sind unter anderem Antrags- und Zahlungsregeln, Flächen-/Betriebsbegriffe, Degression, besondere Investitions- und Tiermaßnahmenteile sowie fehlende konkrete Nutzungscode-Bedingungen. Die vollständige Degressionsstaffel hält Richtlinie und Merkblatt als getrennte Belege zusammen.

**18 zusätzliche Prämienfundstellen** verbinden Varianten mit ihren gedruckten Bedingungen. Die Hang-, EMZ- und Größenstaffelungen sind an den passenden Tabellenzeilen belegt. Die letzten fünf zuvor unmarkierten Prämiensätze standen bereits richtig im JSON; ergänzt wurden die zusätzlichen Originalstellen für G24 und E24 auf Seite 78, Q03 und Q04 auf Seite 79 sowie Q07 auf Seite 83. Es handelt sich hier um Quellenkorrekturen, nicht um geänderte Zahlbeträge.

**216 Übersicht-/Matrixzeilenbelege**, **762 spiegelbildliche Matrixzellen** und **drei Prämientabellenfußnoten** sind zusätzlich verknüpft. Spiegelzellen liefern zweite Belege zu vorhandenen Beziehungen. Sie erzeugen keine doppelten Kombinationsbeziehungen.

In der Integration wurden bei drei Kostenausschlüssen die bereits geprüften V3-Einleitungskontexte wieder ausdrücklich mitgeführt. Einleitung und Kostenposition bleiben gemeinsam belegt; identische Einleitungsrechtecke werden dedupliziert. Die strukturierten Fakten benennen die konkrete ausgeschlossene Kostenposition. Vorzustände und Nachtrag stehen in `audit_v5/integration_context_fixes.json`.

### Bayern, historische PDFs – doc-02 bis doc-04

**276 neue Quelleneinheiten** ergänzen bislang unzugeordnete gemeinsame Sach-, Verfahrens-, Kontroll- und Veröffentlichungsabschnitte. Mehrseitige Sätze und Worttrennungen bleiben zusammen. Unterschiedliche Fristen verschiedener Ausgaben werden nicht vereinheitlicht.

Die Übersichtstabellen in doc-03 auf den physischen Seiten 43 und 44 liefern **32 VNP/EA-Referenzen für 2012–2016** und **27 KULAP-Referenzen ab 2018**. Jede dieser 59 Teilfassungen enthält nur dort belegte Angaben. Frühere Detailauflagen oder Klassifikationen wurden nicht hineinkopiert; ein nicht genannter Zahlungsrhythmus bleibt unbekannt. Die Gruppen ZC1–ZC4, ZW1–ZW9 und ZE1–ZE4 besitzen lediglich die gedruckten Prämienspannen, keine erfundenen Einzelsätze.

Der Richtlinienanfang von doc-04 ist ausdrücklich ein Auszug für Teichmaßnahmen. Seine zusätzlichen Regeln werden entsprechend begrenzt zugeordnet. **300 zuvor unmarkierte Spiegelzellen** der KULAP-Kombinationstabelle stimmen mit den vorhandenen Symbolen überein; **429 Beziehungen** erhalten zusätzliche Quellenbelege.

### Nordrhein-Westfalen – doc-05 bis doc-18

**51 neue** und **51 korrigierte** Auflagendatensätze ergänzen gemeinsame Grundsatz-, Verfahrens- und Kontrollbestimmungen und stellen zusammengehörige Einleitungen wieder her. Der abgeschnittene Satz in doc-10, Seite 18, Nummern 12.1.2/12.1.3 enthält wieder seine letzte Textzeile. Das Winterbeweidungsverbot der Pakete 5121–5124 ist mit seiner behördlichen Ausnahme in Fußnote 6 verbunden und wird nicht als ausnahmsloses Verbot ausgegeben.

Die sechs Beispiele besonderen Aufwands unter Paket 5560 tragen den gemeinsamen Kontext. Daraus entstehen keine sechs gleichzeitig zwingenden Pflichten. **13 zusätzliche echte Basisverknüpfungen** sind im Parent-Reiter gesondert sichtbar.

**66 Feld-Quellverweise** der identischen Anlagenkopie zeigen nun auf die tatsächlich zugehörige Paketzeile oder Spalte. Wiederholter Wortlaut war teilweise an einer fachlich anderen Stelle verankert. **18 Matrixannotation-Objekte** umfassen wieder sämtliche Zeichen mehrteiliger Symbole einschließlich getrennt gesetzter Abzugspfeile. Diese Zähler beschreiben Fundstellen, keine 66 geänderten Prämien oder 18 neuen Kombinationsregeln.

## Was bewusst offen oder unmarkiert bleibt

Der Durchgang hat keine ungeklärt kategorisierten normativen Fließtextreste oder ungeklärten gefundenen Prämienzeilen im abgeschlossenen Prüfprotokoll zurückgelassen. Das ist ein Ergebnis des dokumentierten Quellenabgleichs, keine Garantie einer vollständigen atomaren Formalisierung aller bestehenden Texte. Folgende Grenzen bleiben konkret bestehen:

| Quelle | Offener beziehungsweise begrenzter Bereich | Grund |
| --- | --- | --- |
| doc-01, physische Seite 54 | H-/F-VNP-Altmaßnahmen × O10 | Die alte Verpflichtungsfassung ist nicht eindeutig bezeichnet. |
| doc-01, physische Seite 94 | KULAP-Alt B58/B59 × neue K-/M-/O-Codes | Die Zuordnung zu einem konkreten alten Verpflichtungsjahrgang ist nicht belegt. |
| doc-01, Verweise auf Spezialmerkblätter | I80/I82/I84/I86/I88, T10, K76/K77 | Die gesonderten Vollmerkblätter gehören nicht zu den gelieferten Dateien. |
| NW-Kombinationsmatrizen doc-09/14/17 und Wiederholung doc-18 | 39 unterschiedliche externe Matrixzellen, 63 physische Symbolzeilen | Beide Endpunkte betreffen externe Programme/Programmteile ohne passenden Einzelmaßnahmendatensatz. |
| Historische Übersichtsfassungen | Nicht in der Tabelle genannte Detailauflagen und Zahlungszeiträume | Fehlende Belege werden nicht aus einer anderen Ausgabe ergänzt. |

Die bestehenden H-/F-Altzuordnungen auf doc-01, Seite 96, bleiben erhalten; diese Seite ist eine andere Tabelle als der neue offene Bereich auf Seite 94. Die konkreten Positionen der Editionsreste und die 39 externen NW-Zellen sind in den regionalen Ledgers beziehungsweise `audit_v5/nw_residual_cells.json` aufgeführt.

Unmarkiert bleiben außerdem einzeln erklärte Überschriften, Herausgeber-/Seitenangaben, Tabellenlegenden, reine Verknüpfungszeichen und bestimmte dokumentierte Wiederholungen. Solche Positionen werden nicht als künstliche Auflagen angelegt. Alle nicht zugeordneten Restzeilen behalten ihren Wortlaut, ihre PDF-Position und einen Grund im jeweiligen Detailprotokoll.

## Geometrischer Abgleich

Der zusätzliche übergreifende Kontrolllauf betrachtet alle **107.936 nicht leeren nativen PDF-Wörter**, einschließlich Überschriften, Fußzeilen und Metadaten. Vorher lagen die Mittelpunkte von 64.305 Wörtern in aktiven Quellenrechtecken, nachher 96.974. 10.962 Wortmittelpunkte liegen außerhalb aktiver Rechtecke.

Diese Kennzahl ist eine Orientierung zur Suche nach Reststellen. Sie misst weder juristische Vollständigkeit noch die Richtigkeit jedes Eigentümers. Ein markierter Absatz kann nur teilweise formalisiert sein. Ein nicht markierter Herausgeberhinweis ist kein fehlendes Förderkriterium. Die positionsgenauen Einzelfallgründe sind aussagekräftiger als eine pauschale Prozentquote.

Nach dem Faktenanker-Neubau besitzen 3.434 der 3.725 Fakten einen spezifischen Zeilenanker. Bei 291 Fakten bleibt der belegte vollständige Quellenabschnitt das sichere Sprungziel. Es werden keine vermeintlich genauen Faktboxen aus einem unsicheren Textabgleich erzeugt. Historische, nicht mehr aktive Geometrie bleibt getrennt erhalten und zählt nicht zur aktiven Abdeckung.

## Seitenübersicht

Die Seitennummern sind physische PDF-Seiten ab 1. Der zentrale Index `audit_v5/page_ledger.json` verweist pro Seite auf den genauen regionalen Detaildatensatz. Frühere V4-Prüfprotokolle bleiben als Versionsnachweis erhalten und werden nicht als frische V5-Sichtprüfung gezählt.

| PDF | Text-/Zuordnungsabgleich | Zusätzlich visuell | Bestätigte Wiederholungen |
| --- | ---: | ---: | ---: |
| doc-01 | 98 | 16 | 0 |
| doc-02 | 14 | 4 | 0 |
| doc-03 | 44 | 4 | 0 |
| doc-04 | 48 | 9 | 0 |
| doc-05 | 1 | 1 | 0 |
| doc-06 | 1 | 1 | 0 |
| doc-07 | 1 | 0 | 0 |
| doc-08 | 4 | 0 | 0 |
| doc-09 | 1 | 1 | 0 |
| doc-10 | 25 | 9 | 0 |
| doc-11 | 1 | 1 | 0 |
| doc-12 | 1 | 1 | 0 |
| doc-13 | 4 | 0 | 0 |
| doc-14 | 1 | 1 | 0 |
| doc-15 | 22 | 6 | 0 |
| doc-16 | 13 | 9 | 0 |
| doc-17 | 1 | 1 | 0 |
| doc-18 | 26 | 6 | 14 |
| **Gesamt** | **306** | **70** | **14** |

## Technische Validierung

Der finale Katalogbau prüft alle IDs, Quellenreferenzen, Seiten-/Rechteckgrenzen, Fakten-/Regelverknüpfungen, expliziten Auflagengeltungsbereiche und die Prüfsummen aller Original-PDFs. Er hat **0 Fehler** gemeldet.

Die Tests des integrierten V5-Bestands bestehen mit **96 JavaScript-Tests** und **50 Python-Tests**. Sie prüfen unter anderem genaue JSON-Zeiger, die Trennung eigener/Parent-/gemeinsamer Auflagen, die realen Basisfälle G/Stoppel und 5301/5302, automatische Tabwechsel, Quellenkontext, vollständige Absätze, Filterlogik, bisherige V3-/V4-Reparaturen und historische Quellenprovenienz. Die drei bei der ersten Python-Prüfung aufgedeckten fehlenden Kontextmetadaten sind korrigiert; der ursprüngliche Test wurde nicht abgeschwächt.

Zusätzlich enthalten die regionalen Prüfberichte risikobezogene Originalabgleiche und die unabhängige UI-/Startcode-Durchsicht. Der historische Verify-Helfer besteht auch nach dem tatsächlichen Faktenanker-Neubau; geänderte Faktenwerte oder Quellenparents werden weiterhin abgelehnt.

Der reale HTTP-/Port-Test steht in `qa/http-runtime-v5.json`. Er startet den wirklichen Python-Starter aus einem Projektpfad mit Leerzeichen, prüft die tatsächliche Portbindung, ungültige Eingaben, UTF-8-Auslieferung, das originale Sidebarbild sowie die bytegleichen kanonischen JSON-Dateien. Unter Windows werden `cmd.exe` und Interpreter-Suche statisch geprüft; eine Ausführung auf Windows oder im VS-Code-Eingabedialog war hier nicht möglich. Die HTML-/DOM-Funktionstests ersetzen keine visuelle Browser- oder Screenreader-Prüfung.

## Prüfdateien und Reproduzierbarkeit

Die regionalen Berichte sind `audit_v5/by_current_report.md`, `audit_v5/by_historical_report.md` und `audit_v5/nw_report.md`. Die jeweiligen Patch-, Scope-, Validierungs- und Seitenprotokolle stehen daneben. `audit_v5/baseline_v4_index.json` und `audit_v5/comparison_v4_v5.json` halten den Ausgangsstand und die Änderungs-IDs fest. `data/documents.json` enthält die Original-PDF-Prüfsummen; `data/metadata.json` den aktuellen Zahlen- und Prüfstand.

Für eine normale Projektprüfung:

```bash
python3 start.py --check
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

Die Revisionserzeuger sind gegen den dokumentierten V4-Ausgangsbestand geschrieben. Sie werden beim normalen Start nicht ausgeführt. Ihre erneute Anwendung auf nachträglich bearbeitete oder neu verankerte Daten ist kein allgemeines Aktualisierungsverfahren. Die Patches bleiben unverändert als Herkunftsnachweis erhalten; Integrationsnachträge sind gesondert protokolliert.
