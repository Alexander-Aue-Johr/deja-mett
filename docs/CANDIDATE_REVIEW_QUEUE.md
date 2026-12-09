# Klassifikationskandidaten dauerhaft sichten

## Prioritäten für neue Prüfpakete

Die verbindliche Themenpriorität für künftig zusammengestellte Prüfpakete steht
in `tools/candidate_review_priorities.json`. Seit 08.12.2026 werden auf Nutzerwunsch
`pond_management` (Teiche und Fischbesatz) und `water_management` (Gewässer und
Wasserhaushalt) nach anderen Themen eingeordnet, für alle Regionen.

Die Zuordnung erfolgt über `subject.normalized.topic` des ausgewählten Fakts.
Unbekannte Themen bleiben normal priorisiert. Innerhalb beider Prioritätsstufen
bleiben Scorepriorisierung und stabile Reihenfolge erhalten. Paketgeneratoren
müssen die Richtlinie einlesen, die angewandte Stufe in der Arbeitsliste ausweisen
und die Richtlinie im Paket dokumentieren.

Es werden keine Kandidaten gelöscht oder als abgelehnt markiert. Gezielte
Nachprüfungen bereits entschiedener, veralteter Kontexte bleiben davon ausgenommen.
Katalog und Dashboard sowie bereits ausgegebene ZIPs werden nicht verändert.

Die separate SQLite-Pruefliste ergaenzt die Kandidatensuche. Sie speichert
Vorschlaege und begruendete Entscheidungen, niemals kanonische Assertions.
Es gibt keine automatische LLM-Auswertung und keinen Vollstaendigkeitsnachweis.

## Start

Im Projektverzeichnis, mit der Python-Umgebung der bisherigen Suche:

```powershell
# Zunaechst 20 Kandidaten dieses Fakts behalten:
python -B -m tools.candidate_review_queue sync `
  --fact fact-he-d-1-b-fertiliser-solid-manure-2026 --system jrc --top-k 20

# Noch offene/veraltete/unklare oder belegte, nicht erfasste Kandidaten:
python -B -m tools.candidate_review_queue list --format text

# Vollstaendiger aktueller Kontext und Fingerabdruecke fuer ein LLM:
python -B -m tools.candidate_review_queue list --limit 10 > checklist.json

# Nur zur Ergaenzung begruendete, noch nicht kanonisch erfasste Paare:
python -B -m tools.candidate_review_queue list --status supported_missing
```

`--fact` und `--requirement` sind wiederholbar. Eine Auflage erzeugt die
Suchanfragen der vorhandenen Kandidatensuche: pro Fakt, sonst pro Textfenster.
`sync` startet keine Komplettsuche; dafuer gibt es unten `batch`. `--top-k` reicht von 1 bis 50 pro System.
Spaetere Laeufe mit mehr Treffern erweitern den Bestand, ohne alte Paare oder
Entscheidungen zu loeschen. Die Suchhistorie in der Tabelle `searches` nennt
Snapshot, Suchtextfingerabdruecke, Verfahren, Klassenbestand, Systeme und top-k.
Diese Abdeckung beschreibt nur die ausgefuehrten Suchen.

Standarddatei: `var/classification-candidates/reviews.sqlite3`. Sie ist lokal
persistent, aber absichtlich von Git und ueblichen SCE-Exporten ausgeschlossen.
Fuer mehrere Arbeitsplaetze muss sie ausdruecklich uebertragen/gesichert werden.
Bei aktiven Schreibern SQLite-Backup verwenden, statt eine laufende Datenbank
blind zu kopieren. Eine lesende JSON-Ausgabe ist ein Pruefpaket, kein vollstaendiges
Datenbankbackup oder automatischer Import.

Anderen Speicher explizit vor dem Unterbefehl waehlen:

```powershell
python -B -m tools.candidate_review_queue --store C:\Pruefung\reviews.sqlite3 list
```

Innerhalb des Projekts sind nur Ziele unter `var/` erlaubt. Keine neuen Pakete,
kein Server, kein Netzwerk im Standardbetrieb. Bei Embedding/Hybrid gelten die
expliziten Vorbereitungen der bestehenden Suche. Diese Modi koennen bei `sync`
mit `--backend`, `--model-dir`, `--cache-dir`, `--threads`, `--batch-size` gewaehlt
werden; ohne Modell kein stiller Fallback.

## Entscheidungen

Nach fachlicher Pruefung die volle Paar-ID und den aktuellen
`current_review_fingerprint` aus `list` uebernehmen:

```powershell
python -B -m tools.candidate_review_queue decide `
  --pair PAAR_ID --expected-fingerprint AKTUELLER_FINGERABDRUCK `
  --verdict rejected `
  --reason "Die Quelle verlangt keine Einarbeitung innerhalb von sechs Stunden." `
  --evidence "Quellenanker und konkrete Seite/Absatz hier angeben" `
  --reviewer "Name oder nachvollziehbare Agentenkennung" --reviewer-kind llm
```

Moegliche Urteile: `supported`, `rejected`, `unclear`. Grund und explizite
Herkunft (`llm` oder `human`) sind erforderlich. Fuer `supported` und `rejected`
sind ausserdem Belegverweise erforderlich; das Werkzeug prueft nicht selbst,
ob diese Begruendung fachlich wahr ist. Keine Freigabe durch einen blossen Score.

Entscheidungen werden angehaengt. Eine spaetere Entscheidung korrigiert die
fruehere, ohne sie zu loeschen. Der damalige Quellen-/Fakten-/Klassenkontext
wird mitgespeichert; ohne Git-Historie bleibt die Entscheidung nachvollziehbar:

```powershell
python -B -m tools.candidate_review_queue history --pair PAAR_ID
```

Der erwartete Fingerabdruck verhindert Entscheidungen auf einer inzwischen
geaenderten Grundlage. Bei Abweichung `list` erneut aufrufen und neu pruefen.

## Zustaende der Checkliste

| Zustand | Bedeutung |
|---|---|
| `open` | Noch keine lokale fachliche Entscheidung |
| `supported_missing` | Als belegbar beurteilt, aber keine exakte kanonische Zuordnung zum Hauptfakt vorhanden |
| `recorded` | Exakte bestehende Assertion zum selben Fakt/Auflagenkontext gefunden; keine neue Richtigkeitsbestaetigung |
| `rejected` | Begruendet verworfen und unveraendert; standardmaessig ausgeblendet |
| `unclear` | Ohne weitere Klaerung nicht entscheidbar |
| `stale` | Fruehere Entscheidung passt nicht mehr zum aktuellen Kontext; neu pruefen |
| `unavailable` | Auflage/Fakt/Klasse entfernt, archiviert oder Textfenster nicht mehr identisch aufloesbar |

`list` zeigt standardmaessig `open`, `supported_missing`, `unclear`, `stale` und
`unavailable`. `--all` zeigt auch erfasste und verworfene Paare; `--status` ist
wiederholbar. `--limit` (1-200) und `--offset` begrenzen die Ausgabe, nicht die
Integritaetspruefung des gespeicherten Bestands. Die Sortierung ist stabil nach
Anfrage, System und Klasse, nicht nach einer behaupteten Fehlerwahrscheinlichkeit.

Eine vorhandene Assertion ist ein Bestandsbefund, kein Qualitaetssiegel. Ihre
Pruefstaende werden nicht aufgewertet. Bei einer bereits vorhandenen, aber
abweichenden frueheren lokalen Entscheidung bleibt der Zustand `stale` sichtbar.
Die Queue ersetzt keine kanonischen Struktur-/Anwendbarkeitsvalidatoren.

## Fingerabdruecke und Auflagenteilung

Suchfingerabdruck: SHA-256 des tatsaechlichen Suchtexts. Eine Aenderung wird
beim Lesen als `search_changed_since_sync` sichtbar; beim naechsten `sync` wird
die Suche neu ausgefuehrt. Keine eigenen dauerhaft gespeicherten Faktenvektoren.

Prueffingerabdruck: Version der Fingerabdruckbildung, Auflage, ausgewaehlter Fakt,
Regeln und zugehoeriger Kontext, Massnahmen/Anwendbarkeit, gespeicherte
Quellenanker und Dokumentmetadaten sowie Klassenbeschreibung und Version.
Diese konservative Bindung kann auch redaktionelle Aenderungen zur erneuten
Pruefung vorlegen. Ein neuer Suchrang, ein anderer Backend-Score oder eine
hinzugefuegte kanonische Assertion machen allein keine Fachentscheidung ungueltig.
Lokale Dateipfade und optionale PDF-Extraktionen werden nicht als Inhalt gehasht.
Ein Hashvergleich beweist Aenderungen, nicht fachliche Richtigkeit. Die Queue
validiert nicht bei jedem Aufruf alle PDF-Bytes neu.

Beim Lesen werden aktuelle Fingerabdruecke berechnet; kein erneuter Suchlauf
ist noetig, um eine veraltete Entscheidung zu erkennen. Nach einer Auflagenteilung
werden Entscheidungen nicht automatisch auf Nachfolger uebertragen. Alte Paare
bleiben nachvollziehbar, neue Nachfolger muessen explizit gesucht und geprueft
werden. Eine geaenderte Klassendefinition macht betroffene Entscheidungen ebenfalls
veraltet. Vektorcache-Pruefungen der bestehenden Suche bleiben unveraendert;
inkrementelle Wiederverwendung einzelner Klassenvektoren ist nicht Teil dieser
Erweiterung.

Kein Schwellenwert garantiert, dass ausserhalb der Kandidatenliste nur falsche
Treffer liegen. `supported_missing` ist eine menschliche/LLM-begruendete
Arbeitsliste. Ihre Eintraege benoetigen vor einer kanonischen Ergaenzung weiterhin
die regulaere Quellen- und Datenpruefung.

## Verifikation dieser Erweiterung

Am 30.10.2026 bestanden 96 ausgefuehrte Tests der Kandidatensuche, Evaluation,
Pruefliste und des JSONL-Austauschs. Geprueft wurden unter anderem veraltete
Kontexte, zwischenzeitliche Entscheidungen, atomarer Import, wiederholter Import,
Archivwiederherstellung und Fortsetzung nach unterbrochenem Batchlauf.
Ein temporaerer CLI-Probelauf mit dem echten Festmist-Fakt exportierte drei
Pruefpakete mit vollstaendigem Text; unbewertete Eintraege wurden beim Import
ignoriert. Fruehere Queue-Proben bestaetigten den Erhalt von Entscheidungen
bei erneutem Sync. Die Testspeicher wurden entfernt; kanonische Daten wurden
nicht geaendert. Die optionalen echten Embedding-Modelllaeufe wurden nicht
erneut ausgefuehrt; die bestehende Suchimplementierung blieb unveraendert.

## Nachtlauf und JSONL-Austausch

Die kanonischen Daten bleiben JSON. SQLite speichert die lokale Arbeitsqueue;
JSONL transportiert lesbare Pruefpakete und sichert fachliche Entscheidungen.
Keine automatische LLM-Anbindung und keine automatische kanonische Zuordnung.

```powershell
# Alle aktiven Auflagen, pro Fakt bzw. Textfenster; Fortschritt nach jeder Suche:
python -B -m tools.candidate_review_exchange batch --system jrc --system capri --top-k 20

# Derselbe Befehl setzt nach Abbruch fort und ueberspringt unveraenderte Suchen.
# Modell/Verfahren, Klassenbestand, Kontext oder top-k geaendert: erneut suchen.
# Lexikalisch ist Standard. Embedding/Hybrid braucht das vorbereitete lokale Modell.

# Neues SCE-Pruefpaket, maximal 100 Kandidatenpaare:
python -B -m tools.candidate_review_exchange export --file review-001.jsonl --limit 100
python -B -m tools.candidate_review_exchange export --file review-002.jsonl --offset 100 --limit 100

# Nur review.verdict/reason/evidence/reviewer/reviewer_kind bearbeiten lassen:
python -B -m tools.candidate_review_exchange import --file review-001.jsonl

# Fachliche Historie ausserhalb des ignorierten var/ sichern und mit Git versionieren:
python -B -m tools.candidate_review_exchange archive --file decisions-2026-10-30.jsonl

# In einer neuen Datenbank wiederherstellen, auch ohne die damaligen Quelldaten:
python -B -m tools.candidate_review_exchange --store C:\Pruefung\restored.sqlite3 restore --file decisions-2026-10-30.jsonl
```

Globale Optionen `--root` und `--store` stehen vor dem Unterbefehl.
Exporte ueberschreiben keine bestehenden Dateien. JSONL ist UTF-8 mit einem
JSON-Objekt pro Zeile. Der vollstaendige Auflagentext, Faktkontext, Quellenanker
und die Klassendefinition stehen direkt im Pruefpaket. Die kanonischen Dateien
bleiben die massgebliche Quelle. Leer gelassene Bewertungen werden ignoriert.

Importiert wird atomar: Ein ungueltiger bearbeiteter Eintrag verwirft den ganzen
Import. Unveraenderter Kontext, begruendete Entscheidung und explizite
Prueferkennung sind erforderlich. supported/rejected brauchen Belegreferenzen.
Ein erneuter identischer Import erzeugt keine Duplikate. Zwischenzeitliche
andere Entscheidungen werden nicht ueberschrieben. Belegtexte und Urteile
werden technisch validiert, aber nicht automatisch fachlich verifiziert.

Das Archiv enthaelt alle Entscheidungen mit Originalkontext und Herkunft,
nicht nur die derzeit sichtbaren. Es ist fuer Git und SCE geeignet; die SQLite-
Datei bleibt ignoriert. Das Archiv ist kein Backup des Suchfortschritts oder
aller unbewerteten Treffer. Neue historische Ereignisse duerfen nur in einen
Store ohne Entscheidungen restauriert werden, damit alte Ereignisse niemals
neuere Entscheidungen verdraengen. Exakter erneuter Restore ist erlaubt.
Veraltete Inhalte bleiben nach Wiederherstellung als solche erkennbar.

Waehrend mehrere SCE-Pakete per Offset exportiert werden, keine Entscheidungen
importieren oder Quelldaten aendern: Das wuerde die aktuelle Auswahl verschieben.
Der Nachtlauf behaelt auch fruehere Treffer; top-k ist kein Vollstaendigkeitsbeleg.
Es wird kein Nachtlauf automatisch gestartet und kein Modell heruntergeladen.

## Start als VS-Code-Task

Der Task verwendet direkt die projektlokale `.venv`; eine Python-Erweiterung
oder Interpreterauswahl ist dafuer nicht erforderlich. Ueber
`Tasks: Run Task` den Task
`Deja METT: Klassifikationskandidaten suchen (Nachtlauf)` starten.
Er verwendet JRC und CAPRI, lexical und top-k 20. Fortschritt erscheint
im eigenen Terminal. `Tasks: Terminate Task` beendet den Lauf; erneuter
Start setzt fort. Der Rechner muss wach bleiben. Der Task startet nicht
automatisch beim Oeffnen von VS Code.

Die lokale Umgebung ist von Git ausgeschlossen. Fuer eine neue Windows-Kopie:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pymupdf==1.28.2
```

Lexikalische Suche und SQLite verwenden ansonsten die Python-Standardbibliothek.
Embedding-Abhaengigkeiten sind optional und werden hier nicht mitinstalliert.

Bei den obigen Konsolenbeispielen `python` durch `.\.venv\Scripts\python.exe`
ersetzen, falls die Umgebung nicht aktiviert ist. Unter Linux entsprechend
`.venv/bin/python` verwenden.
