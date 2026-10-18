# Deja METT – Änderungen in Version 5

Version 5 trennt Auflagen nach ihrem tatsächlichen Geltungsbereich, ergänzt die erneut geprüften PDF-Zuordnungen und behebt den Windows-Starttask. Die vorhandenen PDF-/JSON-Panes, die feststehende Kopfzeile und das bereitgestellte Sidebarbild bleiben Bestandteil des Projekts.

## Drei getrennte Auflagenlisten

Die Maßnahmendetailseite öffnet zunächst **Diese Maßnahme**. Dort stehen die Bedingungen der konkret ausgewählten Maßnahme oder Variante.

**Direkter Parent** zeigt die Voraussetzungen einer ausdrücklich vorausgesetzten Basismaßnahme oder eines eng abgegrenzten, unmittelbar übergeordneten Quellenabschnitts. Die Überschrift nennt die Herkunft. Ist eine tatsächliche Basismaßnahme angelegt, führt ein Link zu ihr. So übernimmt die NRW-Stoppelbrache-Zusatzoption die sechs eigenen Basisauflagen der Maßnahme G; Paket 5302 übernimmt sieben eigene Voraussetzungen von 5301.

**Gemeinsame Auflagen** enthält programmweite Antrags-, Förder-, Verfahrens- und andere übergreifende Bestimmungen. Sie stehen in einer eigenen Liste und werden nicht als eigene oder unmittelbare Parent-Auflage ausgegeben. Gemeinsame Quellenkontexte bleiben unnummeriert.

Jeder Reiter zählt seine materiellen Auflagen gesondert. Die Aktion **Zuordnung** an einem Eintrag zeigt den konkreten Grund, die PDF-Evidenz und den JSON-Eintrag. Die Tabs sind per Tastatur erreichbar; Pfeiltasten sowie Pos1/Ende wechseln innerhalb der Auswahl. Ein ungeklärter Geltungsbereich würde in einem vierten Reiter **Zuordnung prüfen** erscheinen.

Die Trennung ist ausdrücklich gespeichert. Weder der bisherige Auflagentyp (`kind`) noch eine hohe Zahl von Verwendungen bestimmt automatisch den Geltungsbereich. Ebenso erzeugt eine Kombinationsmöglichkeit keine Vererbung. Ein identischer Auflagentext kann bei der Basismaßnahme direkt gelten und bei ihrer Ergänzung als Parent-Auflage erscheinen.

## PDF-Rücksprünge öffnen den richtigen Reiter

Ein Klick auf ein Detail der PDF führt weiterhin zur konkreten Auflage, zum Fakt oder zur Prämie im Dashboard. Liegt das Ziel in einer ausgeblendeten Auflagenliste, wird diese zuerst geöffnet. Anschließend werden erforderliche Unterbereiche aufgeklappt, das Ziel in den sichtbaren Bereich gescrollt und kurz hervorgehoben.

Die Rücksprünge funktionieren auch für den Geltungsbereich selbst. Dessen JSON-Knopf zeigt die tatsächliche Zuweisung unter `data/requirement_applicability.json#/assignments/…`. Auflagen, Fakten und Regeln behalten ihre eigenen kanonischen JSON-Pfade. Alle Listen bleiben im DOM adressierbar; ein Tabwechsel entfernt keine Quellziele.

## Erneuter PDF-Abgleich

Alle 18 gelieferten PDF-Dateien mit 306 physischen Seiten wurden erneut gelesen. Der Schwerpunkt liegt diesmal auf den noch unmarkierten Textpositionen, den richtigen Eigentümern vorhandener Quellenstellen und der Trennung allgemeiner und spezieller Geltungsbereiche. Die Prüfprotokolle enthalten genaue Seiten, Positionen, Zuordnungsgründe und verbleibende Lücken.

Ergänzt wurden unter anderem bislang fehlende gemeinsame Richtlinienabschnitte, zusammenhängende Verfahrensklauseln, konkrete Maßnahmendetails, zusätzliche Fundstellen in Übersichtstabellen und spiegelbildliche Zellen vorhandener Kombinationsbeziehungen. Mehrfach vorhandene gleiche Formulierungen in der NRW-Anlagekopie sind an ihre tatsächlich zugehörige Paketzeile gebunden. Die Winterbeweidungsregel und ihre Ausnahme besitzen gemeinsame, getrennte Belegregionen.

Die historischen Übersichten für VNP/EA 2012–2016 und KULAP ab 2018 liefern 59 zusätzliche **partielle Ausgabereferenzen**. Sie enthalten nur die dort belegten Angaben. Frühere Detailauflagen, Klassifikationen oder nicht ausgewiesene Zahlungszeiträume werden nicht ergänzt. Prämienspannen von Codegruppen bleiben Spannen.

Der vollständige Zahlenstand, konkrete Korrekturen und die verbleibenden Grenzen stehen in [DATENPRUEFUNG_V5.md](DATENPRUEFUNG_V5.md). Ein unmarkierter Bereich bleibt sichtbar; eine Markierung wird nicht allein für eine höhere Abdeckungszahl erzeugt. Fehlende externe Detailmerkblätter und nicht zuordenbare historische beziehungsweise externe Matrixeinträge bleiben ausdrücklich offen.

## Windows-Starttask

Die bisherige Windows-Konfiguration setzte einen direkt ausführbaren `py`-Launcher voraus. Das konnte zu einem nicht vorhandenen Pfad wie `…\deja-mett\py` führen. Der normale VS-Code-Task startet jetzt die systemeigene `cmd.exe` über `${env:SystemRoot}\System32\cmd.exe` und führt `START.bat` im Projektordner aus.

Der Starter prüft nacheinander einen optional ausdrücklich gesetzten Interpreter, die Projektumgebungen `.venv` und `venv`, die tatsächlich über PATH gefundenen Python-Programme sowie übliche benutzerspezifische Installationsordner. Ein Kandidat wird nur gewählt, wenn er Python ab Version 3.10 tatsächlich ausführt. Der verwendete Pfad erscheint im Terminal.

**Start in VS Code:** Den entpackten Ordner `deja-mett` öffnen, **Terminal → Run Task… → Deja METT: Dashboard starten (Port wählen)** auswählen und den Port eingeben. Der normale Task fragt nur nach dem Port. Für einen Interpreter außerhalb der Standardsuche gibt es zusätzlich **Deja METT: Python-Pfad selbst angeben (Port wählen)**.

Der Port wird unter Windows über eine Umgebungsvariable an Python übergeben und dort als Zahl im zulässigen Bereich geprüft. Ein ausdrücklicher `--port`-Parameter hat Vorrang. Projektpfade mit Leerzeichen sind berücksichtigt. Globale VS-Code-Terminalprofile werden nicht verändert.

Der tatsächliche Python-/HTTP-Start und die Portübergabe wurden unter Linux geprüft. Windows-Konfiguration und Interpreter-Suchlogik sind zusätzlich im Code geprüft; eine Ausführung in Windows oder im VS-Code-Eingabedialog konnte in dieser Umgebung nicht erfolgen. Die detaillierten Ergebnisse und der geprüfte Umfang stehen unter `docs/qa/`.

## Datenpflege

`data/requirement_applicability.json` ist neben den Maßnahmen- und Auflagendateien kanonisch. Jede vorhandene Verknüpfung zwischen Maßnahme und Auflage braucht genau eine ausdrückliche Zuweisung. Der Build lehnt fehlende, doppelte oder nicht belegte Zuweisungen ab. Ein benannter Maßnahmenparent muss die Auflage selbst besitzen und durch eine dokumentierte gerichtete Basisbeziehung belegt sein.

Die regionalen V5-Patches und ihre unveränderten Prüfprotokolle liegen in `docs/audit_v5/`. Ihre Generatoren dokumentieren die Revision gegen den V4-Ausgangsbestand; sie sind kein normaler Startschritt. Zum Starten beziehungsweise nach eigenen Datenänderungen genügen die in der README beschriebenen Build-/Prüfbefehle. Eine erneute Anwendung von Revisionspatches auf bereits weiterbearbeitete Daten ist keine Migration auf eine neue Version.
