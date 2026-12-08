# Bayern: vierte Rückgabe, integriert am 09.12.2026

Die Rückgabe vom 08.12. enthält 145 neue Paarentscheidungen: vier `supported`,
131 `rejected`, zehn `unclear`. Dazu kommen 45 Nachprüfungen: vier `supported`,
41 `rejected`. Alle 190 Ereignisse wurden vor der Katalogänderung atomar importiert.
Es handelt sich um LLM-Prüfungen ohne menschliche Freigabe.

## Zwei neue qualifizierte Zuordnungen

- `cla-byq04-fc02729686e63659`: JRC F1X am Fakt `fact-d4396135b0bf110a`.
  Das Beispiel zur förderschädlichen Teilidentität erläutert mineralischen
  Düngeverzicht gegenüber einem vollständigen Düngeverbot. Es ist ein
  Definitionsbezug, keine neue allgemeine Verpflichtung der 93 verknüpften
  historischen Maßnahmen. Quelle: `sources/pdf/doc-04.pdf`, physische Seite 26.
- `cla-byq04-ca5f5d2278ccbef9`: JRC G21 am Fakt
  `fact-v4-byh-37dbf061df946224`.
  Qualifizierter Ausnahmebezug auf den Mahd-/Abfuhrzweig der Mindestpflege:
  eine genehmigte zweijährliche Durchführung. Keine unbedingte Mahdpflicht und
  keine Gleichsetzung der alternativen Zerkleinerung mit Mahd.
  Quelle: `sources/pdf/doc-04.pdf`, physische Seite 41, Abschnitt F.

Der Bestand wächst von 7.222 auf 7.224 Assertions. Alle bestehenden Assertions
bleiben unverändert. Eine Nachprüfung korrigiert CAPRI `regio_row:AGRI` von
abgelehnt auf belegt; daraus entsteht keine zusätzliche Katalogassertion.
Ein belegtes Kandidatenpaar ist nicht automatisch eine neue Katalogzuordnung.

## Auswahl und Fortschritt

Die Prioritätsauswahl umfasst 116 Paare (3 belegt, 106 abgelehnt, 7 unklar).
Acht weitere Paare stammen aus der neuen Niedrigscore-Stichprobe; 21 aus dem
zurückgestellten A32-Bestand (1 belegt, 17 abgelehnt, 3 unklar).
Damit liegen 29 von 145 neuen Prüfungen unter den Prioritätsgrenzen, genau 20 %.
JRC 0,815 und CAPRI 0,830 bleiben Prioritäten, keine Ablehnungsgrenzen.

Vier neue Prioritätsauswahlen sind erledigt, davon drei Originalgruppen vollständig.
Kumulativ sind 55 Originalgruppen vollständig geprüft. 52 Paare bleiben ausdrücklich
ungeprüft: 16 aus A32 und 36 aus der bedingten EA-Fördermöglichkeit F22–F26.
3.252 neue Prioritätsauswahlen bleiben offen. Nächste ursprüngliche Query:
`req-052e52402591fee5/fact-0c9ba4109d211925`.
Frühere Gesamtpaarzahlen haben unterschiedliche Zählmengen; sie werden hier
nicht ungeprüft zu einer kumulativen Gesamtzahl addiert.

## Lokale Prüfung

ZIP-Pfade, CRC und mitgelieferte SHA256SUMS wurden geprüft. Das Eingangsmanifest
wurde an das ursprüngliche Anfrage-ZIP gebunden. Alle geschützten Eingangsobjekte,
die Scoreauswahl, die deterministische Stichprobe und sämtliche 52 zurückgestellten
Paar-IDs wurden gegen die echte lokale Queue reproduziert.

Beide neuen Zuordnungen wurden gegen die Original-PDF-Stellen und Klassendefinitionen
gelesen. Zwölf Ablehnungen wurden nach Rückgabe deterministisch ausgewählt
(SHA-256 von `bayern04-local-sample` plus Paar-ID, zunächst zwei pro Query,
dann Auffüllung) und gegengelesen: kein Widerspruch festgestellt.
Das ist eine Stichprobe, keine Vollprüfung aller Ablehnungen.

Baseline und Patchvorschau bestehen den Assertion-Validator. Nach Integration
bestehen `test_complete_index_validates` und
`test_every_scheme_uses_one_canonical_statement_context`. Alle 190 importierten
Entscheidungen haben weiterhin aktuelle Fingerprints; die 52 zurückgestellten
Paare besitzen keine Entscheidung. Kein vollständiger Projekt-Testlauf.

Die [Entscheidungsübersicht](audits/bayern-embedding-review-04-decisions-2026-12-09.json)
und der [Fortschritt](audits/bayern-embedding-review-04-progress-2026-12-09.json)
bewahren Urteile, Nachprüfungen und offene Paarmengen getrennt.
Die gewünschte niedrigere Themenpriorität für Teiche/Fischbesatz sowie
Gewässer/Wasserhaushalt betrifft künftige Pakete und ist kein Teil dieser Rückgabe.
