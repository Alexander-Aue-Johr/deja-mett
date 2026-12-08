# Embedding-Prüfung, Runde 1

Die Quellenprüfung der ersten Kandidatenserie ergänzt einen historischen
Ackerflächenbezug für H20. Das ist eine LLM-Prüfung, keine menschliche Freigabe.

## Änderung

`cla-embedding-e2237c15da29ba4f` verbindet den Fakt
`fact-1094f65abfa1f802` mit `capri:landuse_aggregate:ARAC` für
`by-2014-h20-2015`. Gemeint ist ausschließlich die Acker-Hauptnutzung in beiden
Vorjahren als Teilnahmevoraussetzung. Ab dem ersten Verpflichtungsjahr verlangt
die Quelle Wiese oder Mähweide. Die Ergänzung erzeugt kein positives Standardlabel
und behauptet keine aktuelle Ackernutzung.

Beleg: `sources/pdf/doc-04.pdf`, physische Seite 36, Abschnitt H20, erste zwei
Aufzählungspunkte. CAPRI-Begriff: Annex, Tabelle 8, ARAC; Datenbankkapitel,
`coco1_landuse.gms`, `LEVAgriProd` (arable land).

## Prüfumfang und Grenzen

50 Kandidatenpaare zu nur zwei Fakten: 40 Vorschläge zur N12/H11-Kombinationsregel
wurden abgelehnt; beim H20-Vornutzungsfakt wurden neun abgelehnt und einer belegt.
Die stabile Auswahl nach Anfrage und Klasse ist keine repräsentative Stichprobe.
Die Ablehnungen betreffen konkrete Fakt/Klasse-Paare, nicht ganze Maßnahmen.

Alle 7.189 bestehenden Assertions bleiben unverändert; der Bestand wächst auf
7.190. Die Entscheidungen wurden vor dem Patch in die lokale Queue importiert.
Danach: 49 `rejected`, ein `recorded`. Die Queue ist bewusst nicht in Git.
Die [Entscheidungsübersicht](audits/embedding-review-round1-decisions-2026-12-07.json)
sichert IDs, Gründe, Belege und die Bindung an den damaligen Kontext; sie ist
kein importierbares Ersatzformat für die vollständigen lokalen Prüfpakete.

## Lokale Verifikation

- Rückgabe gegen alle 50 geschützten Eingabekontexte und Fingerabdrücke geprüft.
- Patch und Dateiprüfsummen geprüft; Originalstelle im PDF lokal gegengelesen.
- `ClassificationAssertionsV8Tests.test_complete_index_validates` vor und nach
  der Integration erfolgreich; `git diff --check` ohne Befund.
- Kein vollständiger Build behauptet.

## Herkunft

Eingangspaket SHA-256:
`c9676757d390b9b459e28b15eaad62fde5a0621623a3491310d9c63495afb98b`.
Assertionsdatei vorher:
`fa28aab152dfa6856679e7600730ded956703054afe871adcb87af030309dd71`;
nachher:
`0fdbea407a2a623abdfb27375dbab1b2e85f3c7084238165ff00b86582e26f71`.
