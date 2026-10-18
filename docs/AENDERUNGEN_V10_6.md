# Deja METT 10.6 – Zuordnungsabgleich und bestehende HTTPS-Route

## Änderungen an der Anwendung

- Der Kommentarclient ruft `fetch` mit dem korrekten globalen Empfänger auf. Das vorherige `Illegal invocation` lässt sich im nativen Chromium-Test mit dem alten Aufruf reproduzieren; der korrigierte Aufruf gelingt.
- Der API-Pfad bleibt relativ zum Dashboard. Bei `/deja-mett/` wird `/deja-mett/api/review/comments` verwendet.
- Die öffentliche Browseradresse kann einen Proxy-Unterpfad enthalten. Schreibanfragen prüfen weiterhin den konfigurierten Ursprung. Keine Freigabe beliebiger Ursprünge, kein Abschalten von TLS-Prüfungen.
- Der Verzeichnisschutz im Starter benötigt kein `Path.is_relative_to()` mehr. Python-3.8-Syntax und die Ersatzprüfung einschließlich Symlinks sind getestet; ein nativer Python-3.8-Lauf war nicht verfügbar.
- Die neue Gruppierung folgt zuerst der ursprünglichen bevorzugten Zuordnung, danach der Abweichungsart und anschließend wie bisher Code und Begründungsmuster.
- Die Umgebungstexte sind neu formuliert. Die ursprünglichen KI-Urteile und Begründungen sind unverändert.
- Weitere Vergleichsfälle sind im methodischen Abschnitt mit Maßnahmenlinks sowie PDF-, Taxonomie- und JSON-Schaltflächen erreichbar.

## Gruppierung

| Ebene 1 | Maßnahmenfassungen | Excel-Zeilen |
|---|---:|---:|
| Bevorzugt: KI-Zuordnung | 42 | 51 |
| Bevorzugt: Handzuordnung | 37 | 47 |
| Beide korrigieren | 9 | 14 |
| Noch offen | 2 | 3 |

In jeder Gruppe folgen „Code fehlt bei Handzuordnung“, „Code fehlt bei Deja METT“ und „Keine Codes stimmen überein“. Noch nicht entscheidbare Fälle werden keiner Seite zugeschlagen. Die 90 ursprünglichen Fälle, 115 zugehörigen Zeilen und ihre JSON-Pointer bleiben erhalten.

Von den bisherigen 108 Cluster-IDs bleiben 107 unverändert. Ein gemischter Cluster wird nach den unterschiedlichen Bewertungen auf zwei Gruppen aufgeteilt; dadurch entstehen 109 sichtbare Kommentargruppen. Vorhandene Kommentare und lokale Entwürfe gehen dabei nicht verloren. Frühere gespeicherte Fassungen bleiben ausschließlich intern erhalten. Die Oberfläche zeigt weiterhin keine Historienansicht und nach erfolgreicher Speicherung nur „Gespeichert“.

## Fachlicher Vergleich

Die Tabelle enthält unterschiedliche Entscheidungen darüber, ob ein Code eine Hauptnutzung, eine erlaubte Alternative, einen Oberbegriff oder einen Verbotsgegenstand bezeichnet. Einige Handlisten sind breiter als der Beleg, andere lassen ausdrücklich genannte Teilbereiche weg. Das betrifft auch alte KI-Zuordnungen. Vor einer pauschalen Übernahme sollten wir die jeweilige Bezugsregel festhalten.

Die Handtabelle nennt keine allgemeine Vergaberegel. Unterschiede belegen daher zunächst unterschiedliche Behandlung, nicht die Absicht oder Fehlerursache. Nicht zugeordnete Vertragsfassungen wurden nicht anhand einer fremden PDF-Fassung abschließend bewertet.

Berücksichtigt wurden alle 759 ursprünglichen Tabellenzeilen. 432 davon sind 333 konkreten Katalogfassungen zugeordnet. Innerhalb mehrfach auf dieselbe Fassung zugeordneter Zeilen wurden keine voneinander abweichenden Hand-CSP-Mengen gefunden. Das ist ein Abgleich der Tabelle, keine nachträgliche Freigabe aller 333 Quellenfälle. Für die vertiefte Darstellung wurden 27 Maßnahmenfassungen mit acht Vergleichsmustern ausgewählt.

### 1. Wanderschaf-Nutzung: Was sich tatsächlich vergleichen lässt

**Beobachtung:** K10 sowie B20/B21 enthalten in der Handzuordnung bereits SHGT. Alle drei nennen sowohl Raufutterfresser als auch Sommerweiden für Wanderschafe. B40 nennt ebenfalls solche Sommerweiden, verlangt im maßnahmenspezifischen Abschnitt aber keinen Raufutterfresserbesatz; die Handliste enthält dort nur GRAS. A27 hat dagegen SHGT und regelt ausdrücklich eine Nutzung durch Schafe und Ziegen.

**Einordnung:** In den sicher zugeordneten und mit PDF belegbaren Zeilen fand sich kein eindeutiger Fall, bei dem SHGT nur über einen Schaf-Nutzungscode begründet wäre, während eine allgemeine Raufutterfresserregel fehlt. B40 spricht eher für eine Unterscheidung zwischen Nutzungsoption und Tierhaltungsbezug. Bei A27 sind die Schafe nicht nur eine beiläufige Flächennennung. Die alte KI-Begründung zu B20/B21 liest die Sommerweiden zudem irrtümlich als ausgeschlossen; ausgeschlossen werden in der Quelle Streuwiesen.

**Offene Frage:** Welche Rolle soll ein förderfähiger Nutzungscode spielen? Und begründet der zusätzliche Raufutterfresserbesatz die Aufnahme sämtlicher möglicher Tiergruppen?

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| K10 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 19) | DCOW, GRAS, OANI, OCAT, SHGT | doc-01 S. 64 |
| B20 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 299) | DCOW, GRAS, OANI, OCAT, SHGT | doc-04 S. 28 |
| B21 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 256, 300) | DCOW, GRAS, OANI, OCAT, SHGT | doc-04 S. 28 |
| B40 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 332) | GRAS | doc-04 S. 32 |
| A27 · 20.12.2011 · Verlängerung 2007–2011 bis 2013 (Excel 263) | GRAS, SHGT | doc-02 S. 6 |

### 2. Ausdrückliche Hüteschafhaltung ohne SHGT in der Handliste

**Beobachtung:** K18, A24 und B30 nennen Hüteschafhaltung als Alternative zur Mahd. A32 erlaubt sie ausdrücklich trotz des sonstigen Nutzungsverzichts. Die Handlisten enthalten GRAS beziehungsweise ARAB, aber kein SHGT. Bei K10 und B20/B21 steht SHGT hingegen neben den Raufutterfresser- und Flächennutzungsregeln.

**Einordnung:** Unter einem einheitlichen Themenkriterium wäre eine ausdrücklich geregelte Hüteschafnutzung mindestens ebenso relevant wie eine mögliche Schafnutzung. Eine Trennung zwischen gesamtbetrieblichem Tierbesatz und einer einzelnen Flächenauflage könnte die Unterschiede erklären. Diese Regel ist in der Tabelle selbst aber nicht festgehalten.

**Offene Frage:** Zählen erlaubte Alternativen und Ausnahmen für die Klassifikation der Maßnahme mit, oder nur für den jeweiligen Unterfall?

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| K18 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 24, 315) | GRAS | doc-01 S. 65 |
| A24 · 20.12.2011 · Verlängerung 2007–2011 bis 2013 (Excel 260) | GRAS | doc-02 S. 6 |
| B30 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 261, 314) | GRAS | doc-04 S. 30 |
| A32 · 20.12.2011 · Verlängerung 2007–2011 bis 2013 (Excel 269) | ARAB | doc-02 S. 8; doc-02 S. 7 |

### 3. B60: zusätzliche Tiercodes trotz Rinderbeschränkung in der Referenz

**Beobachtung:** In Excel-Datensatz 365 stehen GRAS, DCOW, OCAT, SHGT und OANI. Die ausgewählte B60-Referenz von 2022 sagt ausdrücklich: Zuwendungen werden nur für Rinder gewährt. Die alte KI-Liste war zugleich leer. Beide Seiten ließen sich für diese Referenz nicht unverändert übernehmen.

**Einordnung:** SHGT und OANI sind in der geprüften Fassung nicht durch den Fördergegenstand gedeckt. Allerdings erwähnt die Excel-Beschreibung die Antragstellung 2018. Ohne diese Fassung ist damit kein abschließender Fehler der damaligen Handbewertung nachgewiesen. Der andere B60-Excel-Eintrag für 2023–2027 hat nur GRAS/DCOW/OCAT und ist keiner aktuellen Referenz zugeordnet.

**Offene Frage:** Welche Vertragsfassung liegt Datensatz 365 zugrunde? Bei einer Rinderbeschränkung sollten die übrigen Tiercodes nicht ohne weiteren Beleg übernommen werden.

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| B60 · 23.12.2021 · Richtlinie ab 01.01.2022 (Excel 365) | DCOW, GRAS, OANI, OCAT, SHGT | doc-03 S. 28; doc-03 S. 27 |

### 4. Milcherzeugung: Tierarten abgeleitet, Ackerfutter nicht mitgeführt

**Beobachtung:** K12 und B50 nennen Milcherzeuger ohne bestimmte Tierart sowie Grünland und Ackerfutter als Förderflächen. Die Handliste ergänzt DCOW und SHGT, führt bei den Flächen aber nur GRAS. Die damalige KI-Liste ließ sogar die ausdrücklich benannten Flächen offen.

**Einordnung:** Hier werden Tierklassen aus einem allgemeinen Produktbezug abgeleitet, während eine ausdrücklich genannte Flächenkategorie fehlt. Wenn nur wörtlich belegte Kategorien zulässig sein sollen, passt das nicht zum gleichen Maßstab. Fachwissen über die in Frage kommenden Milcherzeuger kann eine Ergänzung rechtfertigen, sollte aber als Ableitung erkennbar sein.

**Offene Frage:** Welche Ableitungen aus „Milcherzeuger“ sind gewollt? ARAB und GRAS sind im Wortlaut vorhanden; die Auswahl der Milchtiere braucht eine eigene Begründung.

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| K12 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 20, 350) | DCOW, GRAS, SHGT | doc-01 S. 64 |
| B50 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 351) | DCOW, GRAS, SHGT | doc-04 S. 34 |

### 5. Streuobst: einmal Bäume und Unterfläche, einmal nur die Unterfläche

**Beobachtung:** Z24 führt in der Handliste GRAS und ORCH. Bei Z14 und der ausgewählten W07-Fassung steht dagegen nur ARAB. Auch diese beiden fördern ausdrücklich den Erhalt von Streuobstbäumen und binden ihn an eine Acker-Grundleistung. Die damalige KI führte dort umgekehrt nur ORCH.

**Einordnung:** Die unterschiedlichen Unterflächen erklären GRAS gegenüber ARAB, nicht jedoch das Weglassen der ausdrücklich erhaltenen Bäume. Wenn Baumkomponente und Unternutzung beide zählen sollen, müssten sie bei beiden Ausprägungen erkennbar sein. W07 wird hier ausschließlich in der belegten Acker-Fassung verglichen.

**Offene Frage:** Sollen Baumkomponente und Unterfläche stets getrennt mitgeführt werden? Dann reicht weder die reine Hand- noch die reine alte KI-Zuordnung für Z14/W07.

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| Z24 · 20.12.2011 · Verlängerung 2007–2011 bis 2013 (Excel 3, 93, 94, 217, 218) | GRAS, ORCH | doc-02 S. 12 |
| Z14 · 20.12.2011 · Verlängerung 2007–2011 bis 2013 (Excel 206) | ARAB | doc-02 S. 11 |
| W07 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 113, 160, 161) | ARAB | doc-04 S. 36 |

### 6. Konkrete Kulturvarianten und breite Kulturgruppen

**Beobachtung:** K46 sowie B37/B38 nennen Feldgemüse unter den förderfähigen Reihenkulturen. B37 nennt zusätzlich Hopfen, Wein und Erwerbsobst. Die Handlisten führen ARAB; bei B37 steht zusätzlich das Originaltoken OPRMo, aber kein HORT, ORCH oder VINE. Beim Ökolandbau B10/O10 werden aus Kultur- und Prämiengruppen dagegen mehrere Flächenklassen geführt.

**Einordnung:** Ein Detailcode kann als zusätzliche Rolle neben ARAB gewollt sein oder bewusst nicht. Die Tabelle lässt jedoch keine durchgängige Regel erkennen, nach der explizite Kulturvarianten anders als breite Kulturgruppen behandelt werden. Das Suffix o wird dabei nicht stillschweigend entfernt.

**Offene Frage:** Wann sollen zulässige Unterkulturen zusätzliche Codes erhalten? Sollte dieselbe Regel bei konkreten und allgemeinen Förderbereichen gelten?

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| K46 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 35) | ARAB | doc-01 S. 69 |
| B37 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 272, 324) | ARAB | doc-04 S. 31 |
| B38 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 326) | ARAB | doc-04 S. 31 |
| B10 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 252, 291) | ARAB, GRAS, HORT, OPRM, ORCH, VINE | doc-04 S. 28 |
| O10 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 101) | ARAB, GRAS, HORT, OPRM, ORCH, VINE | doc-01 S. 64; doc-01 S. 63 |

### 7. Beweidung und GVE werden in NRW sehr weit in Tiercodes übersetzt

**Beobachtung:** Die aktuellen NRW-Pakete 5131–5146, 5121/5123, 5170 und 5200 erhalten per Hand sämtliche sieben CSP-Tiergruppen, einschließlich Schweinen und Geflügel. Die geprüften Abschnitte nennen Beweidung und Besatzgrenzen; bei 5200 wird die Weidetierart sogar ausdrücklich erst im Einzelfall festgelegt.

**Einordnung:** GVE ist eine Besatzeinheit, keine Liste eingesetzter Arten. Die Codes könnten als potenziell zulässiger Bereich gemeint sein; dafür fehlt hier aber eine entsprechende Begrenzungs- oder Ableitungsregel. Ältere, nicht eindeutig zugeordnete NRW-Zeilen verwenden teilweise nur vier Tiergruppen. Ohne passende alte PDF-Fassungen wird daraus kein nachgewiesener Versionswiderspruch gemacht.

**Offene Frage:** Soll die Zuordnung alle denkbaren Vertragsfälle abdecken oder die belegte Tierart? Wo lässt sich ein möglicher Tierkreis verbindlich nachlesen?

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| 5131 · Rahmenrichtlinien vom 12.12.2022, Anlage 1 (Excel 654) | DCOW, GRAS, HENS, OANI, OCAT, OPOU, PIGS, SHGT | doc-16 S. 6; doc-16 S. 7 |
| 5200 · Rahmenrichtlinien vom 12.12.2022, Anlage 1 (Excel 669) | DCOW, GRAS, HENS, OANI, OCAT, OPOU, PIGS, SHGT | doc-16 S. 9 |
| 5170 · Rahmenrichtlinien vom 12.12.2022, Anlage 1 (Excel 670) | DCOW, GRAS, HENS, OANI, OCAT, OPOU, PIGS, SHGT | doc-16 S. 8 |

### 8. Nutzungsverzicht und Umwandlung brauchen eine klare Bezugsrolle

**Beobachtung:** Bei H45/R05 wird OANI in der Handliste trotz Besatz- oder Angelbeschränkung geführt. Bei K18 fehlt SHGT trotz ausdrücklich erlaubter Hüteschafhaltung. Bei K58/M10 steht nur ARAB, obwohl die Maßnahme eine Grünlandnutzung herstellt.

**Einordnung:** Die Fälle betreffen unterschiedliche Dinge: den Gegenstand eines Verbots, eine zulässige Tätigkeit und Ausgangs- beziehungsweise Zielnutzung. Sie sind deshalb kein Beweis für denselben Fehler. Ohne eine gemeinsame Bezugsregel kann eine unveränderte Übernahme aber leicht Verbotsgegenstände als Produktion oder Ausgangsflächen als gesamte Wirkung darstellen.

**Offene Frage:** Welche Rollen sollen in der einfachen Codeliste sichtbar sein, und welche müssen als Zusatzinformation erhalten bleiben?

| Referenz | Hand-CSP | Quelle / physische PDF-Seite |
|---|---|---|
| H45 · Dezember 2014 · Verpflichtungsbeginn 2015 (Excel 16) | OANI | doc-04 S. 40 |
| R05 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 138) | OANI | doc-01 S. 84 |
| K58 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 42, 311) | ARAB | doc-01 S. 71 |
| M10 · Merkblatt Februar 2023; Richtlinie 12.09.2023 (Excel 56) | ARAB | doc-01 S. 73 |

## Unveränderte Originaldaten

Alle Maßnahmen, Versionsfelder, Taxonomien, Klassifikationen, Auflagen, PDF-Anker und Original-PDFs bleiben unverändert. Die neue Analyse liegt ausschließlich im separaten `web/data/canonical/review/assignment-review.json`. Die Quelldatei `PDF-basierte Vergleichsbewertung` wird weder überschrieben noch als neue Klassifikationsquelle übernommen.
.vscode/tasks.json und der systemd-Dienst des Benutzers sind nicht Teil des kleinen Updates.

## Technische Prüfungen

Die Prüfprotokolle stehen unter `docs/qa/` und `docs/audit_v10_6/`. Netzwerk und native Darstellung wurden getrennt geprüft: Ein direkter Browseraufruf des lokalen Testservers wurde von der Umgebung blockiert. Der native Renderer-Test verwendet die wirklichen Anwendungs-Module mit lokalen Daten und einem PDF-Transport-Testdouble. Die API wurde zusätzlich mit einem echten lokalen Apache-Prefix-Proxy, HTTP und zertifikatsgeprüftem HTTPS ausgeführt. Der native `window.fetch`-Bindungsfehler wurde separat ohne Netzwerk an einer Daten-URL reproduziert und als behoben getestet.

Geprüft sind außerdem Autor/Kommentar, Debounce, erneutes Öffnen, interne Revisionssicherung, Aufteilung eines bestehenden Kommentarclusters, Fremd-Origin-Abweisung, Datenschutz des privaten Speichers, Tabletbreite und Quellen-/JSON-/Taxonomiesprünge. Keine Prüfung behauptet einen Zugriff auf den realen Institutsserver.
