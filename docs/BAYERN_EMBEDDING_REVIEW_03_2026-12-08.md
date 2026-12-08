# Bayern: dritter Zwischenstand mit Scorepriorisierung

40 G28-Nachprüfungen sind abgeschlossen: ein `supported`, 38 `rejected`, ein
`unclear`. Dazu kommen 123 neue Paarprüfungen: elf `supported`, 110 `rejected`,
zwei `unclear`. Eine neue qualifizierte Assertion ist integriert. Keine bestehende
Assertion wurde geändert oder entfernt; der Bestand wächst von 7.221 auf 7.222.
Alle fachlichen Urteile sind LLM-Prüfungen, keine menschliche Freigabe.

## Änderung

`cla-byq03-b6d67418dc588a11` verbindet den Fakt
`fact-a5a89d43352e85e4` mit `capri:supply_activity:GRAS`, ausschließlich für
`by-2007-a27-2012`. Belegt ist die jährliche gezielte Beweidung sämtlicher
Förderflächen während der Vegetationsperiode, Hauptnutzung bis spätestens 15.11.,
im Schaf-/Ziegenweiderahmen der historischen Fassung 20.12.2011.

Quelle: `sources/pdf/doc-02.pdf`, physische Seite 6, Abschnitt 2.5 A27.
CAPRI Annex, Tabelle 4 und Activities-Liste: GRAS = „Graze and grazing“ unter
„Fodder production“. Gemeint ist ausschließlich der dort benannte Weidevorgang;
kein bestimmter Ertrag, Futterbedarf, Inputkoeffizient, Tierbestand oder Bilanzwert.
Vorhandene LandUseAgg-GRAS-Zuordnungen bezeichnen die Fläche, JRC G11 die
Weidepflicht; der neue eng qualifizierte Bezug bezeichnet die CAPRI-Aktivitätsrolle.
Andere Klassen am selben Fakt wurden also nicht pauschal als Ausschluss verwendet.

## Auswahl und Fortschritt

Die Auswahl wurde mit dem unveränderten lokalen Exporthelfer gegen die echte
Originalqueue reproduziert. JRC ab 0,815 und CAPRI ab 0,830 sind Arbeitsprioritäten,
keine Ablehnungsregeln. Das SHA-256-Sampling unterhalb der Grenzen ist reproduzierbar.

| Neuer Auswahlweg | Paare | Belegt | Abgelehnt | Unklar | Neue Assertions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Priorität | 122 | 11 | 109 | 2 | 1 |
| Niedrigscore-Stichprobe | 1 | 0 | 1 | 0 | 0 |

Die ersten drei neuen Gruppen hatten je 40 Kandidaten oberhalb der Grenzen,
aber keine darunter. A32 hatte zwei oberhalb und 38 darunter; einer der niedrigen
wurde gezogen. Daher nur 0,81 % Stichprobenanteil dieser Runde. Ein einzelner
Niedrigscorefall validiert weder die Schwellen noch eine erwartete Trefferquote.

Vier Prioritätsauswahlen sind erledigt, aber nur drei Originalgruppen vollständig.
37 A32-Paare bleiben ausdrücklich `deferred_unreviewed`: keine Entscheidung,
keine Ablehnung und keine Anrechnung als vollständig geprüfte Gruppe.
Kumulativ sind 52 Originalgruppen mit 2.081 unterschiedlichen Paarprüfungen
bearbeitet. Die 40 Rechecks sind neue Entscheidungsereignisse, keine neuen Paare.
3.257 Originalgruppen sind noch nicht vollständig geprüft, davon 3.256 mit
noch offener Prioritätsauswahl. Nächste neue Prioritätsquery:
`req-0951192697c00420/fact-d75032eeff179b39`, ursprünglich Position 54.

Die [Fortschrittsdatei](audits/bayern-embedding-review-03-progress-2026-12-08.json)
bewahrt Vollgruppen, Prioritätsabschlüsse, zurückgestellte Paar-IDs und Nachprüfungen
getrennt. Kein blindes Weiterzählen mit einem Offset.

## Lokale Abnahme und Integration

- Rückgabe-ZIP und sämtliche mitgelieferten SHA256SUMS geprüft, an das tatsächliche
  Eingangsmanifest im ZIP gebunden.
- Alle 123 neuen und 40 Recheck-Eingangsobjekte frisch aus Originalqueue und
  aktuellem Katalog erzeugt; geschützte Felder der Rückgabe stimmen exakt überein.
  Score-/Samplingauswahl und die Menge der 37 zurückgestellten Paare reproduziert.
- Die neue Assertion an Original-PDF und CAPRI-Originaltabelle gegengelesen.
- Elf Ablehnungen aus den vier neuen Gruppen nach Rückgabe ausgewählt: bis zu
  drei je Gruppe, sortiert nach SHA-256 von `bayern03-local-sample` plus Paar-ID.
  Originalstellen und Klassengrenzen verglichen; kein Widerspruch festgestellt.
  Das ist eine begrenzte Stichprobe, keine Vollprüfung aller Ablehnungen.
- Patchvorschau enthält exakt eine Ergänzung; alle vorhandenen Assertions und
  übrigen Indexfelder strukturell identisch. Vorher-/Nachher-Dateihashes stimmen.
- Fachvalidator vor dem Patch und gegen die Vorschau ohne Fehler. Nach Integration
  `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` erfolgreich.
- Kein vollständiger grüner Build behauptet. Bestehende Schema-, Abdeckungs- und
  Export-Assetfehler wurden nicht durch Änderungen kaschiert.

Beide Hauptentscheidungsdateien wurden lokal zu einer disjunkten Charge vereinigt
und atomar als 163 Ereignisse gegen den Eingangsstand importiert, danach wurde
der Patch angewendet. Vollständige lokale JSONL-/SQLite-Artefakte bleiben außerhalb
von Git. Die [Entscheidungsübersicht](audits/bayern-embedding-review-03-decisions-2026-12-08.json)
enthält die beiden Auswahlteile und lokale Stichproben-IDs.

## Erneut veränderte Kontexte

Die 40 G28-Rechecks bleiben nach dem Patch aktuell: 38 rejected, ein unclear,
ein recorded. Die Ergänzung zur A27-Beweidung erweitert jedoch den Kontext ihrer
40 neuen Paare; alle werden `stale`. Bei einer ebenfalls gespeicherten
Geschwisterquery derselben Auflage sind weitere fünf zuvor entschiedene Paare
betroffen. Lokal sind alle 45 Fälle als `recheck-45.jsonl` mit frischem Kontext
und leeren Urteilen exportiert. Keine automatische Wiederbestätigung.

Live-Zustände der 123 neuen Paare: 40 stale, 73 rejected, zwei unclear, acht
supported_missing. Die anderen 35 betroffenen Geschwisterpaare hatten noch keine
Entscheidung und brauchen erstmals eine Fachprüfung, keine Wiederbestätigung.
Die übrige unbearbeitete Arbeitsliste wurde nicht vollständig auf Kontextänderungen
untersucht. Für die Fortsetzung aktuelle Snapshots und Exporte erzeugen.

## Herkunft

Eingangspaket ZIP SHA-256:
`9d34c30811f4435931d5523b3db61503b6d76f33ab6e91890d8a1b50ef9093a5`.
Assertionsdatei vorher:
`946b25e8edc4b1f7b12ca787954eccdcaceff0cc17308566d8d0a33b8793a509`;
nachher:
`f825628cf83225ed76fa313a571b2c777ead64558b57551d7441d4d184b1b7a6`.
