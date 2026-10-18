# Git-Historie und Datenpflege

Die Projektstände v1 bis v10.7 liegen als lineare Git-Commits vor. Der erste
Repo-Commit bleibt davor erhalten. Die Commit-Zeitpunkte bezeichnen den Import,
nicht die ursprüngliche Veröffentlichung der Projektstände.

## Projekt starten

Nach einem Checkout im Projektordner ausführen:

```sh
python tools/build_catalog.py --verify-pdfs
python start.py
```

`data/` enthält die bearbeitbaren Quellen. Der Build erzeugt den Browserkatalog
und seine JSON-Lesekopien unter `web/data/`. Diese Ausgaben, lokale Kommentare
unter `var/`, Caches und Testprotokolle werden nicht versioniert.

Auditberichte und einmalige Prüfwerkzeuge bleiben in ihrem Erzeugungsstand
erhalten und werden nach ihrer letzten Verwendung aus späteren Arbeitsständen
entfernt. Allgemeine Datenregeln und Regressionstests werden dauerhaft gepflegt.
Abgelöste Auflagen, alte Fakten, frühere Quellenrechtecke und Änderungssnapshots
stehen in den früheren Git-Commits. Die kanonischen Dateien enthalten den
aktuellen Bestand samt Quellenbelegen, Prüfstatus und offenen fachlichen Fragen.
Ein historischer Förderzeitraum ist weiterhin eine eigenständige fachliche Fassung
und bleibt im aktuellen Katalog erhalten.

Der Zuordnungsabgleich ist in v10.5/v10.6 als eigenständiger Zwischenstand
erreichbar und ab v10.7 entfernt. Ursprüngliche Handlisten werden nicht mitgeliefert.
Protokolle lassen sich über `git log --all -- <Dateipfad>` finden.

## Ältere Projektstände bearbeiten

Mit sauberem Arbeitsverzeichnis starten und vor dem Umbau eine lokale Sicherung
außerhalb des öffentlichen Repos anlegen:

```sh
git bundle create ../deja-mett-backup.bundle main
git log --oneline --reverse
git rebase -i --keep-empty --empty=keep $(git rev-list --max-parents=0 HEAD)
```

Im Editor bei dem zu ändernden Commit `pick` durch `edit` ersetzen. Beim Stopp
die gewünschten Dateien bearbeiten, gezielt mit `git add` vormerken und dann:

```sh
git commit --amend --no-edit
git rebase --continue
```

Konflikte prüfen und auflösen; `git rebase --abort` bricht den Umbau ab.
Nach einem Rebase ändern sich die IDs der betroffenen Commits und ihrer
Nachfolger. Bereits veröffentlichte Umschreibungen mit Mitwirkenden abstimmen.
Sicherungsdateien enthalten frühere Stände und gehören nicht ins öffentliche Repo.

## Gemeinsame Basis der Versionsstände

Deja METT, Sidebarbild, Schiefertextur, blaue Akzente, Favicon und direkter
Dashboardstart gelten ab v1. Auch die Windows-/Linux-Starttasks und die
systemd-Tasks sind ab v1 enthalten; der Entwicklungsport ist mit 8766 vorbelegt.
Die Tasks setzen einen bereits eingerichteten Benutzerdienst voraus.

V10.2 enthält nach der Vereinheitlichung des Direktstarts die Bereinigung
des vorherigen Audits. Einige spätere Dokumentationscommits können leer sein. Die funktionalen Versionsänderungen bleiben getrennt bearbeitbar.

Das v4-Archiv war abgeschnitten. Die vollständig lesbaren Einträge wurden per
CRC geprüft; drei fehlende PDF.js-Dateien wurden aus v3 ergänzt und gegen v5
verglichen. Fachliche Quellen wurden dabei nicht aus einer anderen Version ersetzt.
