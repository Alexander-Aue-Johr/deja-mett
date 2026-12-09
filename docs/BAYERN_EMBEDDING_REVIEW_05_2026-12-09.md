# Bayern: fünfte Rückgabe mit Themenpriorisierung

155 erstmals geprüfte Kandidatenpaare wurden atomar in die lokale Queue
importiert: zehn `supported`, 140 `rejected`, fünf `unclear`. Keine Nachprüfungen
und keine Katalogänderung. Der Bestand bleibt bei 7.224 Assertions.
Die fachlichen Urteile sind LLM-Prüfungen ohne menschliche Freigabe.

## Belegte Bezüge und Bestand

Die zehn belegten Kandidaten wurden einzeln mit konkret benannten bestehenden
Assertions verglichen. Sie betreffen die Zwischenfruchtaussaat B37/B38,
die bedingte Nachweide B51, Streuobsterhalt W07, den EA-Zahlungsfolgefakt
F22–F26 und den Ackerzweig von A32. Zusätzliche allgemeine Klassen wurden
bewusst nicht als weitere Assertions aufgenommen. Das ist keine Gleichsetzung
verschiedener CAPRI-Namensräume und kein pauschales Überspringen bereits
klassifizierter Fakten. Alle 24 in diesen Begründungen genannten Bestands-IDs
existieren im aktuellen Katalog.

## Auswahl und Fortschritt

| Auswahlweg | Paare | Belegt | Abgelehnt | Unklar |
| --- | ---: | ---: | ---: | ---: |
| Scorepriorität | 124 | 8 | 111 | 5 |
| Neue Niedrigscore-Stichprobe | 1 | 0 | 1 | 0 |
| Alter Niedrigscore-Rest | 30 | 2 | 28 | 0 |

31 von 155 Prüfungen lagen unter den Prioritätsgrenzen, genau 20 Prozent.
Die Kontrollen sind keine repräsentative Qualitätsschätzung.
Die ersten vier Auswahlen der thematisch geordneten Arbeitsliste sind erledigt;
normale Themen gingen vor den niederpriorisierten Teich-/Wasserthemen.
Drei neue Originalgruppen sind vollständig, kumulativ 58.
Es bleiben 3.248 neue Prioritätsauswahlen und 57 ungeprüfte Restpaare:
13 im EA-Folgekontext, neun in A32 und 35 in W07.
Ungeprüft ist weder abgelehnt noch fachlich unklar.
Nächste neue Query: `req-0676201099147813/fact-v4-47f497625801fd37`.

## Lokale Abnahme

ZIP-Pfade und CRC sowie alle SHA256SUMS wurden geprüft. Das Rückgabemanifest
bindet das ursprüngliche Anfrage-ZIP. Die ersten vier Auswahlen wurden mit dem
unveränderten lokalen Exporthelfer gegen die echte Queue frisch reproduziert.
Alle 155 geschützten Eingangsobjekte einschließlich des festen 30-Paare-Präfixes
aus dem alten Rest stimmen exakt überein. Die Restmenge von 57 Paaren wurde
reproduziert und besitzt nach Integration weiterhin keine Entscheidung.

Die Original-PDF-Anker aller zehn belegten Paare wurden gegengelesen.
Zwölf Ablehnungen wurden nach Rückgabe deterministisch ausgewählt: zwei pro
betroffener Query, sortiert nach SHA-256 von `bayern05-local-sample` plus Paar-ID.
Originalstellen, Definitionen und Begründungen zeigten keinen Widerspruch.
Das ist eine begrenzte Stichprobe, keine Vollprüfung aller Ablehnungen.

Die beiden bestehenden Tests `test_complete_index_validates` und
`test_every_scheme_uses_one_canonical_statement_context` bestehen lokal.
Kein vollständiger Projekt-Testlauf; die vom externen Prüfer dokumentierten
Baselinefehler werden dadurch nicht als behoben dargestellt.
Der kanonische Datei-Hash bleibt
`3c6265d556c8dd230615700372f60e53b42e49b02a93a17e788b3964f753da83`.

## Offener gesonderter Qualitätsbefund

Die Rückgabe benennt vier gemeinsame H/F22–25-Assertions, deren Formulierung
einer jährlichen Mahdpflicht die EA-Ausnahmen für die F-Varianten möglicherweise
nicht ausreichend erhält. Die G21-Klassenidentität selbst wird nicht bestritten.
Die betroffenen anderen Requirement-/Faktqueries wurden in dieser Runde nicht
als zusätzliche Paarprüfungen gezählt oder korrigiert. Der Befund bleibt
ausdrücklich zur kontextspezifischen Nachprüfung offen, getrennt von den
155 importierten Entscheidungen und den 57 noch nie beurteilten Restpaaren.

Versionierte Belege: [Entscheidungen](audits/bayern-embedding-review-05-decisions-2026-12-09.json),
[Fortschritt](audits/bayern-embedding-review-05-progress-2026-12-09.json),
[vier offene Nachprüfbefunde](audits/bayern-embedding-review-05-followups-2026-12-09.json).
Die vollständige externe Rückgabe und die lokalen Prüfartefakte liegen unter
`var/sce-bayern-review-05-result-2026-12-09/`.
