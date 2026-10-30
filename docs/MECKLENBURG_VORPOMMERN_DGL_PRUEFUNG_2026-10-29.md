# Mecklenburg-Vorpommern: unabhängige Prüfung des DGL-Bestands

**Prüfdatum: 29.10.2026.** Geprüft werden ausschließlich die sieben vorhandenen Verpflichtungsvarianten 6.2–6.8 in `data/measures/mv-2023-dgl-6-*-2026.json`, ihre Anforderungen, Fakten, Regeln, Zahlungen, Anwendbarkeiten, vorhandenen Klassifikationen und Quellenbelege. Der Ausgangsstand ist der SCE-Export `6f49a586fc2b451894da5b5246c8d35b`. Alte Berichte und Tests wurden als Hinweise verwendet; die folgenden fachlichen Ergebnisse beruhen auf der erneuten Originallektüre.

## 1. Ergebnis und Reichweite

Bestätigte Fehler betreffen konkurrierende Abzugs- und Ausnahmeregeln, die Verknüpfung alternativer Grundlagezweige, falsch interpretierte Sperrfenster und normalisierte Tätigkeiten, die den Quelleninhalt verändern. Die Korrekturen bleiben auf MV-Objekte beschränkt. Die Zuschläge nach 6.9 und 6.10 bleiben in den sieben Maßnahmen. Es entstehen keine neuen Vollmaßnahmen, keine neuen gemeinsamen Klassendefinitionen und keine Änderungen an der Auswertungssoftware.

Die Berichtigung vom 04.03.2024 und der amtliche Fassungsnachweis mit Stand 26.10.2026 wurden als Original-PDFs beschafft und integriert. Beide Kombinationstabellen wurden im amtlichen Landesrechtsportal vollständig visuell gelesen. Ihre Originalbytes konnten trotz regulärer Abruf- und Downloadversuche nicht übertragen werden. Deshalb werden die Tabellenbefunde nachfolgend dokumentiert, aber nicht mit erfundenen Originaldateien, PDF-Koordinaten oder Prüfsummen in den Katalog eingebaut. Die vollständige FP-/Bindungstabelle für 2026 und die Anwendbarkeit des historischen Merkblatts bleiben offen.

Der Patch ergänzt acht Beziehungen aus tatsächlich verfügbaren Original-PDFs: einen Flächenausschluss ÖR 1d/FP 525 für 6.2 und sieben bedingte Beziehungen zur gleichzeitigen Teilnahme am Ökolandbauprogramm. Die letzteren beziehen sich auf denselben Betrieb; sie erteilen keine zusätzliche Freigabe für dieselbe Fläche. Kein Gesamtbetrag wird daraus berechnet.

Alle sieben Maßnahmen und ihre strukturierten Anforderungen bleiben `partial`. Klassifikationen bleiben `proposed`, menschliche Prüfung bleibt `not_reviewed`. Die Prüfung ist weder eine menschliche oder behördliche Freigabe noch eine Entscheidung für eine bestimmte Fläche oder einen Betrieb.

### Befundklassen

| Klasse | Bedeutung und Behandlung |
|---|---|
| A | Bestätigter Datenfehler: Quelle und strukturierte Aussage stimmen nicht überein; gezielt korrigiert. |
| B | Echter, nach Fassungs- und Geltungsprüfung bestätigter Quellenwiderspruch. In dieser Prüfung wurde kein zusätzlicher Widerspruch abschließend so eingestuft. |
| C | Fehlende oder unzureichende Originalquelle beziehungsweise Vollzugsklarstellung; konkret offen gehalten. |
| D | Bewusst oder bisher unvollständig formalisierter, aber nicht falsch behaupteter Kontext; nur bei ausreichendem Beleg ergänzt. |
| E | Am Original bestätigte Aussage; kein Anlass zur Änderung. |

## 2. Originalquellen und Fassungsprüfung

Alle Seitenangaben in diesem Bericht sind **physische PDF-Seiten**, sofern eine gedruckte Nummer nicht ausdrücklich zusätzlich genannt wird. Die drei vorhandenen MV-PDFs wurden in ihren Originalbytes erhalten und am 29.10.2026 gegen Dateigröße und SHA-256 geprüft. Ihr im Bestand dokumentierter Abruf vom 21.10.2026 wurde nicht nachträglich umdatiert.

| Quellenkürzel | Dokument und Fassung | Umfang / tatsächliche Bytes | Behandlung |
|---|---|---:|---|
| RL | `doc-supp-mv-dgl-richtlinie-2023`, VV 14.12.2023, Gl.-Nr. 630-467, AmtsBl. 2024 S. 79, ber. S. 202 | 25 S.; 100630 | Vorhandenes Original unverändert. |
| FAQ | `doc-supp-mv-agrarantrag-faq-2026`, Stand 24.04.2026 | 5 S.; 211146 | Vorhandenes Original unverändert. |
| Vortrag | `doc-supp-mv-agrarantrag-praesentation-2026`, Veranstaltung 22./23.04.2026 | 64 S.; 2240120 | Vorhandenes Original unverändert; neuer Anker FP 528 auf S. 57. |
| Berichtigung | `doc-supp-mv-dgl-berichtigung-2024`, Rechtsakt 04.03.2024, AmtsBl. 12/2024 vom 18.03.2024 | 4 S.; 349718 | Neu als Original beschafft; einschlägig S. 2, gedruckt 202. |
| Übersicht | `doc-supp-mv-amtsblatt-uebersicht-2026`, Stand AmtsBl. Nr. 43 vom 26.10.2026 | 265 S.; 1186818 | Neu als Original beschafft; einschlägig Eintrag 630-467 auf S. 204. |

### Herkunft, Abruf und SHA-256

- **RL:** [amtlicher Download](https://service.mvnet.de/download?id=1671453); [Landesrechtseintrag](https://www.landesrecht-mv.de/bsmv/document/VVMV-VVMV000011574). SHA-256: `6a8358ef2f07cfef83dd181cc54377417243d4eaf30417cc0fa0e148579d62df`.
- **FAQ:** [amtlicher Download, StALU Vorpommern](https://www.stalu-mv.de/static/STALU/STALU%20VP/Dateien/Landwirtschaft/StALU%20VP%20Agrarantrag%202026%20Fragen%20und%20Antworten.pdf). SHA-256: `b88641246678e42ae59b3f1db828aba052551b7b76b258daa22a92a9e119ebb5`.
- **Vortrag:** [amtlicher Download, StALU Vorpommern](https://www.stalu-mv.de/static/STALU/STALU%20VP/Dateien/Landwirtschaft/StALU%20VP%20Agrarantrag%202026%20Pr%C3%A4sentation.pdf). SHA-256: `ceab7cc5fe283fd07563b37619667aecb2ef165f52452e0d6ea33700293941c4`. Veröffentlichung der beiden 2026-Dokumente auf der [Landwirtschaftsseite](https://www.stalu-mv.de/vp/Themen/Landwirtschaft/).
- **Berichtigung:** [amtliches Original beim LAiV](https://www.laiv-mv.de/static/LAIV/Wahlen/L-Bekanntmachungen/EuW%202024/KW%202024%20Sitzung%20LW-Ausschu%C3%9F%20-%20Amtsbl.%20M-V%20S.%20202.pdf). Abruf `2026-10-29T20:10:54.225355+00:00`. SHA-256: `7e6364a35f2b4d4a8a79483291f1c92b3be1c33e1c7655ac5de8b37bc6470014`.
- **Übersicht:** [amtliches Original des Justizministeriums](https://mecklenburg-vorpommern.de/sites/default/files/2026-10/01%20Systematische%20%C3%9Cbersicht%20Stand_43_2026.pdf), zugänglich über die [Amtsblattseite](https://mecklenburg-vorpommern.de/landesregierung/jm/amtsblaetter). Abruf `2026-10-29T20:13:00.070956+00:00`. SHA-256: `7c51f3e5b91bc74a340c84e05ae53b35b6420457d45641c505f8419ea048a53b`.

Die Berichtigung betrifft die Gliederung **6.6.2 bis 6.7.3**. Die zweispaltige Seite wurde visuell gelesen: 6.6.2 enthält a–c, 6.6.3 das Vogelmonitoring; die rechte Spalte beginnt mit 6.7 und den Regeln 6.7.1–6.7.3. Der bestehende Richtlinientext hat diese berichtigte Gliederung bereits. Es wird keine zusätzliche materielle Pflicht aus der Berichtigung konstruiert. Fünf präzise Anker ergänzen die entsprechenden Anforderungen.

Die Übersicht nennt für **630-467** nur die VV 14.12.2023 und die Berichtigung 12/2024. Bis zu ihrem Stand 26.10.2026 ist dort keine spätere Änderung eingetragen. Dies belegt den recherchierten Veröffentlichungsstand, nicht das Nichtvorhandensein jedes denkbaren Vollzugshinweises. Änderungen 2025/2026 unter **630-464** betreffen Ökolandbau und wurden nicht auf DGL übertragen. Kein Richtlinienentwurf wurde verwendet.

Für die JRC-Klassendefinitionen wurde das [Original JRC 133862](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf), Ausgabe 2024, erneut bezogen. Es ist byteidentisch mit `sources/pdf/doc-supp-csp-methodology.pdf`: 76 Seiten, 1276665 Bytes, SHA-256 `b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35`. Es wird keine zweite kanonische Kopie angelegt. CAPRI-Original-HTML und Eurostat-Original-SDMX-XML aus dem Bestand wurden als Definitionen verwendet. Die aktuelle GAMS-Workbook-Codezeile Version 3/23.09.2025 war dagegen nicht als Original vorhanden.

## 3. Priorisierte fachliche Befunde

### P01 — A, hoch: Abzüge wurden durch parallele Regelpfade erneut ausgelöst

**Datensatz:** `req-mv-dgl-abzuege-2026`; Regeln `rule-mv-dgl-abzuege-2026-organic-reduction` und `...-protected-reduction` sowie die korrespondierenden UNLESS-Regeln. **Quelle:** RL 5.3–5.5, S. 5–6.

Die Beschriftungen enthielten bereits die Natura-Ausnahme und den Entfall des Ökoabzugs bei wirksamer Schutzgebietskürzung. Die IF-Pfade verlangten die jeweiligen 30 Euro jedoch allein bei Ökoteilnahme beziehungsweise Schutzgebietslage. Die parallelen UNLESS-Regeln verhinderten die erneute Auslösung nicht. Dies ist ein bestätigter logischer Fehler trotz quellentreuer Texte und `partial`-Status.

Die IF-Prämissen berücksichtigen nun jeweils das Fehlen der einschlägigen Ausnahme. Die UNLESS-Ausdrücke berücksichtigen außerdem die Nichtanwendbarkeit des Grundtatbestands. Es werden weder neue Kürzungssätze noch eine numerische Kombination mit fremden Programmprämien erzeugt.

| Öko | Qualifiziertes Schutzgebiet | Natura 2000 | Wirksamer DGL-Abzug je ha/Jahr |
|---|---|---|---:|
| Nein | Nein | Nein oder Ja | 0 Euro |
| Nein | Ja | Nein | 30 Euro Schutzgebiet |
| Nein | Ja | Ja | 0 Euro |
| Ja | Nein | Nein oder Ja | 30 Euro Öko |
| Ja | Ja | Nein | 30 Euro Schutzgebiet; Ökoabzug entfällt |
| Ja | Ja | Ja | 30 Euro Öko; Schutzgebietsabzug entfällt |

Die Tests decken alle acht Einzelkombinationen ab. `protected` setzt tatsächlich eine der qualifizierten Situationen nach 5.4 voraus, nicht beliebige Schutzgebietslage. Der zusammengesetzte Tatsachenfakt zum Entfall des Ökoabzugs wird weiterhin mit seiner belegten Bedeutung vorausgesetzt; die AST ermittelt ihn nicht selbst aus Geodaten oder Bewilligungen. Damit wird keine vollständige automatische Zahlbetragsberechnung behauptet.

### P02 — A, hoch: Genehmigter Minderbesatz und Pflegeausnahmen wurden übersteuert

**Besatz:** `req-mv-dgl-6-3-12-2026` und `req-mv-dgl-6-6-inherits-6-3-12-2026`, jeweils Regeln `...-selected-standard-density` / `...-lower-approved-for-minimum`. **Quelle:** RL 6.3.12 S. 10, Grundlage 6.6.1 S. 12, Wahl 7.1.3 S. 19. Der alte IF-Pfad verlangte 1,3 RGV/ha auch bei tatsächlich genehmigter Absenkung. Er gilt jetzt nur bei gewähltem Zweig ohne Absenkungsgenehmigung. Die Ausnahme berücksichtigt Nichtwahl und beim 6.6-Erben die nicht gewählte Grundlage. Der 0,8-Fakt erhält den Parzellen- und Zeitraumbezug. Eine Genehmigungsbefugnis oder ein Antrag allein gilt weiterhin nicht als Genehmigung.

**Pflege:** `req-mv-dgl-6-2-4-6-2026`, Regeln `...-care-ban-window` / `...-care-exception-for-care`. **Quelle:** RL 6.2.4.6 S. 8. Das reguläre Pflegeverbot 01.03.–30.09. wird bei einer tatsächlich zugelassenen Ausnahme nicht durch einen parallelen IF erneut auferlegt. Außerhalb des Sperrzeitraums erzwingt die UNLESS-Regel das Verbot ebenfalls nicht. Der unvollständig beschaffte Hinweis auf eine 2026-Allgemeinregel wird nicht in die dauerhaft dokumentierte Richtlinienfassung hineingelesen.

### P03 — A, hoch: Selbständige Mahdterminausnahmen wirkten wie eine UND-Bedingung

**Datensätze:** `req-mv-dgl-6-5-2-2026` und `req-mv-dgl-6-6-inherits-6-5-2-2026`, Fakt `...-first-mow-end`. **Quelle:** RL 6.5.2 S. 11; 6.6.1–6.6.2 S. 12.

Je eine eigene UNLESS-Regel für Freimähen und genehmigte spätere Mahd zwang den 31. August erneut auf, wenn nur die andere Ausnahme vorlag. Nun bilden **Freimähen ODER tatsächlich zugelassene spätere Mahd** einen gemeinsamen Ausnahmeausdruck. Ein lokaler Mähnutzungstatbestand begrenzt Start- und Endterminregeln: reine Weide erzeugt daraus keine Mahdpflicht. Der 6.6-Erbe bleibt an seine Grundlage und gegebenenfalls konkrete Terminabstimmung gebunden.

Die alten Regeln `...-later-approved-for-first-mow-end` werden jeweils durch die erhaltenen `...-fence-clear-for-first-mow-end` ersetzt; Klassifikationskontexte und Regelreferenzen wurden synchronisiert.

### P04 — A, mittel: Der 1. Juli war im Ein-Schnitt-Fall zu weit verknüpft

**Datensatz:** `req-mv-dgl-6-2-5-2026`, Fakt `fact-mv-dgl-6-2-5-2026-single-cut-date`, Regel `rule-mv-dgl-6-2-5-2026-single-cut`; Assertion `cla-mv-e16a996e0866519578`. **Quelle:** RL 6.2.5c S. 8.

Der alte IF machte aus jedem Ein-Schnitt-Fall eine Schnittgrenze 1. Juli. Die Quelle knüpft diese Grenze an die **Anerkennung der gesamten Fläche als Schonfläche**. Die korrigierte notwendige Bedingung lautet: Anerkennung der ganzen Fläche ⇒ ein Schnitt im Jahr UND Schnitt frühestens 1. Juli. Die Faktmodalität und der Klassifikationskontext wechseln von `obligation` zu `condition`; G221 bleibt erhalten. Daraus wird keine allgemeine Freigabe früherer Schnitte oder Bewilligung abgeleitet.

### P05 — A, mittel: Sechs ausgeschlossene Datumsfenster wurden positiv gefiltert

Betroffen sind die `care-window`-Fakten in 6.2.4.6, 6.3.4 und dessen 6.6-Erben sowie `repair-window-exclusion` in 6.4.2, 6.5.6 und dessen 6.6-Erben. **Quellen:** RL 6.2.4.6 S. 8; 6.3.4 S. 9; 6.4.2 S. 10; 6.5.6 S. 12.

Die Zeitwerte waren richtig, die für den vorhandenen Erfüllungsfilter notwendige Rolle `predicate_role: prohibited_window` fehlte. Dadurch galten innerhalb des gesperrten Fensters liegende Daten als Treffer. Die sechs Faktrollen sind korrigiert; die betreffenden kanonischen Constraint-Listen sind leer und bleiben unverändert. Tests mit dem tatsächlichen `valueSatisfies` prüfen beide Grenztage und die Nachbartage. Die reine Datumssuche ersetzt weiterhin keine Ausnahmeentscheidung.

### P06 — A, mittel: Eine inklusive Auswahl ließ beide alternativen Regime zu

**Datensätze:** `req-mv-dgl-6-6-1-2026`, `req-mv-dgl-salz-variante-antrag-2026`, `req-mv-dgl-6-6-inherits-salz-variante-antrag-2026`. **Quelle:** RL 6.6.1 S. 12 und 7.1.3 S. 19.

Die bisherige ODER-Regel verlangte nicht beide Grundlagen, akzeptierte aber deren gleichzeitige Aktivierung. Ein zusätzlicher Ausschluss gleichzeitiger Wahl begrenzt die Auswahl auf genau einen Grundlage-/Besatzzweig **pro Verpflichtungsfläche und Verpflichtungsjahr**. Unterschiedliche Parzellen können unterschiedliche Varianten haben. Mahd/Beweidung im ausdrücklich erlaubten Wechsel wird nicht zu einer exklusiven Betriebswahl umgedeutet.

### P07 — D, ergänzt: Tatsächlich abweichende Wiesenbrütertermine waren nur im Scope beschrieben

**Datensätze:** 6.6-Erben von 6.3.1, 6.3.8, 6.3.14, 6.5.2 und 6.5.4; fünf neue lokale `...-agreed-use-date-deviation`-Fakten. **Quelle:** RL 6.6.2 Einleitung/a, S. 12; Berichtigung S. 2 links.

Der vorherige Vorbehalt zusätzlicher/abweichender Bestimmungen war quellentreu, aber nicht am einzelnen Datum formalisiert. Die neuen Bedingungen setzen eine **tatsächliche, für den konkreten Termin geltende Abstimmung** voraus. Es wird kein Ersatzdatum erfunden. Beim bestehenden 6.3.14-IF ersetzt sie nur die Standardterminbedingung; Besatz, zusätzliche Mahd und 21-Tage-Beräumung bleiben. Für optionale Nachmahd werden keine neuen Pflichtregeln erzeugt. Pflege-/Bodenschadensverbote werden nicht pauschal als Nutzungstermine aufgehoben.

### P08 — A, hoch bis mittel: 31 falsche normalisierte Handlungs-/Gegenstandsfelder

Das kontrollierte Verb `maintain` bedeutet im bestehenden Vokabular eine ausdrückliche Erhaltung. Es war 25-mal bei anderen Tätigkeiten gesetzt, darunter Duldung, Variantenwechsel, Flächentauschverbot, Begrenzung des Maschinenbodendrucks und Prädatorenzäune. So erzeugte etwa `maintain` + Verbot beim Flächentausch eine sachlich falsche Aussage gegen Grünlanderhaltung. Vier ungemähte 20%-Schonflächen waren als positive Mahdanteile mit `action=mow` normalisiert. Bei zwei Fakten war der Gegenstand falsch oder zu weit.

Entfernt werden ausschließlich die unbelegten kontrollierten Unterfelder; präzise Originallabel, Quelle, Modalität, Datum, Wert und Bedingungszweig bleiben erhalten. Für den tatsächlich gemeinten Schonstreifen wird der bereits vorhandene Gegenstand `grass_strip` verwendet. Es werden keine neuen Vokabularklassen eingeführt. Der folgende vollständige Befundindex nennt jede Operation; exakte Zitate, Textspannen und Vorwerte stehen zusätzlich im maschinenlesbaren Prüfinventar.

| Befund | Fakt | Bisher → Behandlung | Originalstelle |
|---|---|---|---|
| MV-NORM-01 | `fact-mv-dgl-6-2-3-2026-switch` | `subject.normalized.action=maintain` → entfernt; Jährlicher Wechsel der Bewirtschaftungsvariante möglich | RL S. 7 |
| MV-NORM-02 | `fact-mv-dgl-6-2-4-1-2026-existing` | `subject.normalized.object=permanent_grassland` → entfernt; Bestehende Meliorationsanlagen weiter nutzen und unterhalten | RL S. 7 |
| MV-NORM-03 | `fact-mv-dgl-6-2-4-6-2026-care` | `subject.normalized.action=maintain` → entfernt; Pflegemaßnahmen wie Schleppen, Walzen, Striegeln verboten | RL S. 8 |
| MV-NORM-04 | `fact-mv-dgl-6-2-5-2026-refuge` | `subject.normalized.action=mow` → entfernt; Ungemähte Schonfläche bis zum nächsten Schnitt | RL S. 8 |
| MV-NORM-05 | `fact-mv-dgl-6-2-5-2026-refuge-next-year` | `subject.normalized.object=permanent_grassland` → 'grass_strip'; Nach erfüllter jährlicher Nutzung darf Schonstreifen bis Folgejahr stehen bleiben | RL S. 8 |
| MV-NORM-06 | `fact-mv-dgl-6-3-4-2026-care` | `subject.normalized.action=maintain` → entfernt; Schleppen und Walzen vom 15. März bis 15. Juli verboten | RL S. 9 |
| MV-NORM-07 | `fact-mv-dgl-6-3-6-2026-tolerate` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung, Funktionsunterhaltung des Wasseraustauschs und Prädatorenmanagement dulden | RL S. 9 |
| MV-NORM-08 | `fact-mv-dgl-6-4-2-2026-avoid-damage` | `subject.normalized.action=maintain` → entfernt; Maschinenbodendruck begrenzen und erhebliche Bodenverwundung/Narbenschäden vermeiden | RL S. 10 |
| MV-NORM-09 | `fact-mv-dgl-6-4-3-2026-rolling` | `subject.normalized.action=maintain` → entfernt; Walzen und Schleppen nur entsprechend der Regelung 6.4.2 | RL S. 10 |
| MV-NORM-10 | `fact-mv-dgl-6-4-6-2026-refuge` | `subject.normalized.action=mow` → entfernt; Ungemähte Schonfläche bis zum nächsten Schnitt | RL S. 11 |
| MV-NORM-11 | `fact-mv-dgl-6-4-8-2026-tolerate-flood` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung ansonsten bewirtschaftbarer Flächen dulden | RL S. 11 |
| MV-NORM-12 | `fact-mv-dgl-6-5-5-2026-refuge` | `subject.normalized.action=mow` → entfernt; Ungemähte Schonfläche bis zum nächsten Schnitt | RL S. 12 |
| MV-NORM-13 | `fact-mv-dgl-6-5-6-2026-avoid-damage` | `subject.normalized.action=maintain` → entfernt; Maschinenbodendruck begrenzen und erhebliche Bodenverwundung/Narbenschäden vermeiden | RL S. 12 |
| MV-NORM-14 | `fact-mv-dgl-6-5-9-2026-tolerate-flood` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung ansonsten bewirtschaftbarer Flächen dulden | RL S. 12 |
| MV-NORM-15 | `fact-mv-dgl-6-6-2-2026-nest-protection` | `subject.normalized.action=maintain` → entfernt; Gelegeschutzmaßnahmen einschließlich Ausmähen von Zäunen dulden | RL S. 12 |
| MV-NORM-16 | `fact-mv-dgl-6-6-2-2026-local-irrigation` | `subject.normalized.action=maintain` → entfernt; Lokale Beregnung zur Schaffung von Nahrungshabitaten dulden | RL S. 12 |
| MV-NORM-17 | `fact-mv-dgl-6-6-3-2026-bird-monitoring` | `subject.normalized.action=maintain` → entfernt; Monitoring wildlebender Vogelbestände dulden | RL S. 12 |
| MV-NORM-18 | `fact-mv-dgl-6-7-9-2026-tolerate-disturbance` | `subject.normalized.action=maintain` → entfernt; Bodenverwundung zur Schaffung von Initial-/Pionierstadien dulden | RL S. 13; RL S. 14 |
| MV-NORM-19 | `fact-mv-dgl-6-7-9-2026-tolerate-fire` | `subject.normalized.action=maintain` → entfernt; Kontrolliertes Feuer auf Heide-/ähnlichen Standorten dulden | RL S. 13; RL S. 14 |
| MV-NORM-20 | `fact-mv-dgl-6-8-7-2026-tolerate-flood` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung ansonsten bewirtschaftbarer Flächen dulden | RL S. 14 |
| MV-NORM-21 | `fact-mv-dgl-praedatorenzuschlag-2026-exclosure` | `subject.normalized.action=maintain` → entfernt; Nachweisliche Auszäunung gegen Prädatoren einschließlich Freihalten und Umsetzen der Zäune | RL S. 15 |
| MV-NORM-22 | `fact-mv-dgl-praedatorenzuschlag-2026-nest-fence` | `subject.normalized.action=maintain` → entfernt; Nachweisliche Umzäunung von Parzellen oder Teilparzellen zum Gelegeschutz von Wiesenbrütern | RL S. 15 |
| MV-NORM-23 | `fact-mv-dgl-flaechentausch-2026-no-exchange` | `subject.normalized.action=maintain` → entfernt; Kein Austausch der Verpflichtungsflächen während des Verpflichtungszeitraums | RL S. 15 |
| MV-NORM-24 | `fact-mv-dgl-konditionalitaet-2026-conditionality` | `subject.normalized.action=maintain` → entfernt; GAB und einschlägige GLÖZ-Standards während des Verpflichtungszeitraums einhalten | RL S. 16 |
| MV-NORM-25 | `fact-mv-dgl-salz-variante-antrag-2026-switch` | `subject.normalized.action=maintain` → entfernt; Jährlicher Wechsel zwischen Besatzvarianten möglich | RL S. 19 |
| MV-NORM-26 | `fact-mv-dgl-6-6-inherits-6-3-4-2026-care` | `subject.normalized.action=maintain` → entfernt; Schleppen und Walzen vom 15. März bis 15. Juli verboten | RL S. 9 |
| MV-NORM-27 | `fact-mv-dgl-6-6-inherits-6-3-6-2026-tolerate` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung, Funktionsunterhaltung des Wasseraustauschs und Prädatorenmanagement dulden | RL S. 9 |
| MV-NORM-28 | `fact-mv-dgl-6-6-inherits-6-5-5-2026-refuge` | `subject.normalized.action=mow` → entfernt; Ungemähte Schonfläche bis zum nächsten Schnitt | RL S. 12 |
| MV-NORM-29 | `fact-mv-dgl-6-6-inherits-6-5-6-2026-avoid-damage` | `subject.normalized.action=maintain` → entfernt; Maschinenbodendruck begrenzen und erhebliche Bodenverwundung/Narbenschäden vermeiden | RL S. 12 |
| MV-NORM-30 | `fact-mv-dgl-6-6-inherits-6-5-9-2026-tolerate-flood` | `subject.normalized.action=maintain` → entfernt; Zeitweise Überflutung ansonsten bewirtschaftbarer Flächen dulden | RL S. 12 |
| MV-NORM-31 | `fact-mv-dgl-6-6-inherits-salz-variante-antrag-2026-switch` | `subject.normalized.action=maintain` → entfernt; Jährlicher Wechsel zwischen Besatzvarianten möglich | RL S. 19 |

### P09 — A, mittel: Gemeinsame Regeln waren als unmittelbare Variantenherkunft bezeichnet

31 gemeinsame Anwendungszuordnungen (27 Richtlinienanforderungen, vier Vollzugshinweise) wechseln von `direct` zu `common`. Zwei ausschließlich MV betreffende `shared_source`-Gruppen tragen die Herkunft. In der vorhandenen Projektion unterscheidet dies `measure` von `shared_rule`; die Änderung ist deshalb semantisch relevant. **Die bisherigen Zielmaßnahmen, Ausnahmen und fachlichen Bedingungen bleiben exakt gleich.** Die 25 bedingten 6.6-Kopien bleiben `direct`. Es wird keine Elternvererbung aus bloßer Kombinierbarkeit erzeugt.

### P10 — D, ergänzt: Belegte Kombinationen waren noch nicht als Beziehungen erfasst

Der FAQ-Ausschluss und die gemeinsame Ökoteilnahme standen bereits als Quelltexte/Fakten im Bestand. Sie werden jetzt im vorhandenen Beziehungsmodell erfasst. Details, Reichweite und Grenzen stehen in Abschnitt 5. Das Fehlen dieser Beziehungen war für sich genommen kein falscher Fachfakt.

## 4. Am Original bestätigte Aussagen ohne neue fachliche Korrektur

### Zahlungen, räumliche und administrative Voraussetzungen

Die sieben Grundbeträge sind nach RL 5.2 S. 4–5 jährlich je Hektar: 6.2 **220 Euro**, 6.3 **360 Euro**, 6.4 **470 Euro**, 6.5/6.6/6.7 jeweils **360 Euro**, 6.8 **430 Euro**. Zahlungseinträge und Einheiten bleiben unverändert. Der 80-Euro-Zuschlag verlangt tatsächliche lagebedingte Erschwernis (RL 6.9 S. 14); der 50-Euro-Zuschlag Verpflichtung gegenüber der Naturschutzfachbehörde, eine der Schutzmaßnahmen nach 6.10.2, Parzellenbestätigung beim Antrag und Behördennachweis nach dem Verpflichtungsjahr (RL 6.10 S. 14–15 und 7.3.5c S. 20). Es werden keine pauschalen Bruttogesamtsummen erzeugt.

RL 4.1 S. 4 verlangt MV-Lage, mindestens 0,1 ha und keine gleichzeitigen landwirtschaftsbezogenen Ausgleichs-/Ersatzmaßnahmen nach §§ 15/16 BNatSchG. Die besondere Förderkulisse bleibt für 6.3–6.8 erhalten; die ausdrücklich genannte Außenkulissenmöglichkeit von 6.2.1 S. 7 bleibt bestehen. Ob eine konkrete Fläche darunter fällt, ist offen. Die Wasserschutzgebiets-Zonen aus dem nicht beschafften Merkblatt werden nicht geraten.

RL 5.6 S. 6 bezieht die Zahlung auf entsprechend gekennzeichnete Sammelantragsparzellen einschließlich zugehöriger Landschaftselemente. Die Bagatellgrenze 5.10 S. 6 ist **unter 250 Euro je Antrag und Jahr**; 250 Euro wird nicht als darunter behandelt. Die Fünfjahresbindung und das Kalenderjahr nach 6.1 bleiben. RL 6.16 S. 16 verlangt für die Erweiterung höchstens 20 % Fläche **und** mindestens zwei Jahre Restlaufzeit; neue fünfjährige Verpflichtung und Übertragungsfälle 6.17 S. 17 bleiben getrennt. Die 15 **Werktage** nach 6.18 S. 17–18 werden nicht in Kalender-/Arbeitstage umgedeutet. Erfasste Prüfrechte 7.6 S. 21, Kontrollen 8.1 und Sanktionen 8.2 S. 22–25 wurden an ihren Richtlinienabschnitten geprüft; der zusätzlich genannte unveröffentlichte Sanktionserlass wurde nicht vollständig geprüft oder ersetzt.

Tagebuchführung nach 6.12 S. 15 und Einreichung nach 7.3.5 S. 20 bleiben unterschiedliche Pflichten. Für DGL gilt der **31. Januar des Folgejahres**. Der programmübergreifende Vortrag S. 60 nennt auch 31. März; dieser Termin wird nicht auf DGL übertragen. Die Richtlinie nennt Maßnahmetagebuch nach Vor-Ort-Kontrolle **oder** Anforderung, der StALU-Vortrag nur auf schriftliche Aufforderung. Eine konkrete Vollzugsklarstellung fehlt: beide Quellen bleiben sichtbar, keine stillschweigende Aufhebung oder Erfindung eines Verfahrens. Die Empfehlung auf Vortrag S. 58, Ausnahmen möglichst vor dem regulären Verbotsbeginn zu beantragen, wird nicht zur harten Ausschlussfrist.

### Bewirtschaftung je Variante

| Variante | Unabhängig am Original bestätigte Kernpunkte |
|---|---|
| 6.2 | Außenkulissenmöglichkeit nach 6.2.1; Mahd/Mähweide/Weide als Alternativen; jährlicher Wechsel mit vorheriger Anzeige; wendende/lockernde Bodenbearbeitung, neue Melioration und Beregnung verboten, bestehende Anlagen weiter nutzbar; Festmistausnahme nur zum N-Düngemittelverbot; Mangelnachweis, vorgelegte höchstens zweijährige Bodenuntersuchung und tatsächliche schriftliche Zustimmung konjunktiv; jährliche Nutzung; Ruhe ohne Mahd/Nachsaat nach erster Mahd, aber begrenzte Mähweide zulässig; 20 % Schonfläche bis zum nächsten Schnitt mit Letztschnittausnahme; 21 Tage Beräumung mit begrenztem Witterungsausnahmeverfahren; zwei Monate Höchstbesatz **innerhalb** 15.03.–30.07., nicht die ganze Spanne; keine Portionsweide. |
| 6.3 | Weidepflicht; Nachmahd erst nach Abtrieb, frühestens **ab 31.08.**; Frühjahrspflegeverbot; Ausbringungs-/Bodenbearbeitungs-/Mulch-/Zufütterungsverbote; Duldung von Überflutung, Wasseraustauschunterhaltung und Prädatorenmanagement; 20.06.–31.08. durchgängige Beweidung; Ganzjahresbeweidung als Erlaubnis; Rinder einschließlich Wasserbüffel und Pferde; Schafe nur außerhalb des Sommerzeitraums zusammen mit Rindern/Pferden; Zählregel über sechs Monate; 1,0–1,3-RGV-Alternative mit Mahd ab 01.09. und 21-Tage-Beräumung. |
| 6.4 | Mindestens eine Mahd je zwei Jahre, keine erfundene jährliche Mahdpflicht; Bodendruck/Narbe; Dünge-, Saat-, Pflanzenschutz- und sonstiges Bodenbearbeitungsverbot; Walzen/Schleppen nur im Zusammenhang der Regel 6.4.2; Mahdfenster 15.06.–31.08. mit tatsächlich zugelassener späterer Mahd; 21 Tage Beräumung; 20 % Schonfläche mit Letztschnittausnahme; Überflutung nur dulden. |
| 6.5 | Mahd oder Beweidung, auch im Wechsel; frühe/späte Mahdgrenzen und Ausnahmen; Nachmahd strikt **nach** 15.07., nicht am 15.07.; Ende 14.03. Folgejahr; 20 % Schonfläche; Bodendruck/Narbe; Höchstbesatz 1,5 **RGV/ha** nur bei Weidenutzung; Dünge-/Saat-/Pflanzenschutz-/Mulchverbote; Überflutung dulden. |
| 6.6 | Keine kumulative Pflicht zur Bewirtschaftung nach beiden Grundlagen; lokale Grundlagebedingungen an allen Erben erhalten; Gelegeschutz einschließlich Ausmähen von Zäunen, lokale Beregnung und Vogelmonitoring sind Duldungspflichten; keine aus dem Schutzgegenstand erfundene Nutzgeflügelhaltung. |
| 6.7 | Beweidung; spätester jährlicher Auftrieb 01.07.; keine feste erfundene Besatzzahl; zwei Weidegänge jährlich, grundsätzlich mindestens 60 Tage Abstand mit nachzuweisender Ausnahme; Nachmahd Herbst/Winter und nur bei beschriebenem Bedarf ohne GAPDZV-Ausnahme verpflichtend; Düngung/Saat/Pflanzenschutz/Mulchen verboten; Eingriffe außerhalb Vegetationsperiode 01.10.–**28.02.**, höchstens 20 %, mindestens eine Woche vorherige Information; Duldung, keine eigene Durchführungspflicht. |
| 6.8 | Abgeschlossenes Renaturierungsvorhaben mit wiederhergestellten natürlichen Wasserverhältnissen; Mahd/Beweidung auch wechselnd; Mulch-, Dünge-, Saat- und Pflanzenschutzverbote; 21 Tage Beräumung mit begrenztem Ausnahmeverfahren; Nachmahd bedarfsabhängig zulässig bzw. bei benannten großen Resten/Aufwuchs erforderlich; Überflutung dulden. |

Fundstellen: RL 6.2 S. 7–9; 6.3 S. 9–10; 6.4 S. 10–11; 6.5 S. 11–12; 6.6 S. 12; 6.7 S. 12–14; 6.8 S. 14. Der Variantenvergleich betrifft die vollständigen genannten Abschnitte.

### Klassifikationen

Alle 118 vorhandenen Assertions wurden im jeweiligen konkreten Fakten- und Regelkontext geprüft. Es wurde keine generell falsche zusätzliche Tierart oder JRC-Klassen-ID bestätigt. Die falsche Modalität eines konkreten Kontextes ist P04; vier Assertions benötigen wegen der Regeländerungen aktualisierte Kontexte. Alle behalten den Statusvorschlag ohne menschliche Freigabe.

F1X bleibt bei erlaubter Beweidung konservativ; F11X ist auf die reine Mahdvariante 6.4 beschränkt (JRC S. 20). Ausbringungsverbote schließen Exkremente weidender Tiere nicht automatisch aus. G21 beschreibt Pflichtmahd, G221 reine Terminrestriktionen (JRC S. 46–47). Die Nutzungsruhe 6.2 ist kein vollständiges G23-Ruheregime, weil unter Bedingungen Mähweide zulässig bleibt (JRC S. 48; RL 6.2.5 S. 8). Grünlandbearbeitungsverbote werden nicht zu S12-Direktsaat (JRC S. 28/48). GVE/RGV liefern keine Tierart; allgemeine Rinder werden nicht zu Milch-/sonstigen Produktionsgruppen zerlegt; Wildvögel nicht zu Nutzgeflügel. G28/G223-Überlappung rechtfertigt ohne eindeutige definitorische Widerlegung keinen Klassenwechsel.

Die semantische JRC-CSP-GRAS-Einordnung ist in der Methodik S. 63 geprüft. Die konkrete Codebuchzeile des neueren GAMS-Workbooks fehlt als Original: deshalb bleibt dieser Teil der aktuellen Codebuchprüfung **teilweise geprüft**, nicht vollständig abgeschlossen. Die vollständige Assertionliste enthält die jeweilige Grenze.

## 5. Kombinationen und FP-Zuordnung

### Neu im kanonischen Beziehungsmodell

| Beziehungen | Quelle | Scope und Bedingung | Zahlungsmodell |
|---|---|---|---|
| `rel-mv-dgl-6-2-oer1d-2026` | FAQ 24.04.2026 S. 5; Vortrag S. 56 Programmname; RL 6.2 S. 6 | `incompatible`, `same_area`; nur FP 525/6.2. Die Integration in den 20%-Schonanteil hilft nicht. | Keine Zahlung; dokumentierter Flächenausschluss. |
| `rel-mv-dgl-6-2-fp528-teilnahme-2026` bis `...-6-8-...` (7 Beziehungen) | RL 5.3–5.5 S. 5–6 und 5.7–5.9 S. 6; Vortrag S. 57 Zeile 528 | `combinable`, `same_operation`, `conditional:true`; gemeinsame Programmteilnahme. Der 30-Euro-Ökoabzug auf DGL-Grundbeträge entfällt bei tatsächlich wirksamer Schutzgebietskürzung. Keine Freigabe derselben Fläche aus diesen Abschnitten. | `not_determined`; kein Ökoprämiensatz, keine `sum`-/numerische `deduction`-Regel. |

ÖR 1d verwendet die bereits vorhandene **bundesweite externe Programmreferenz** `by-2023-oer1d-reference`. Deren BY-Herkunftsdatensatz bleibt unverändert; es werden keine bayerischen Konditionen auf MV übertragen. FP 528 wird mit dem vorhandenen Modell `target_external` geführt. Keine vollständige Ökolandbaumaßnahme wird neu aufgenommen.

### Vollständig visuell gelesene Anlagen — Originaldateien weiterhin offen

Die tatsächlichen Links stammen aus der geladenen [amtlichen Landesrechtsseite](https://www.landesrecht-mv.de/bsmv/document/VVMV-VVMV000011574): [Anlage 1](https://www.landesrecht-mv.de/jportal/docs/anlage/vvmv/pdf/VVMV-630000-LM-20231214-04-SF-A001.pdf) und [Anlage 2](https://www.landesrecht-mv.de/jportal/docs/anlage/vvmv/pdf/VVMV-630000-LM-20231214-04-SF-A002.pdf). Der Viewer zeigte jeweils 1/1; die gesamte Seite einschließlich Kopf und Ende wurde gelesen. Beide Tabellen führen „Kombination möglich Ja/Nein“. Es gibt auf diesen Seiten keine Fußnoten oder zusätzliche Zeichenlegende. Schraffierte Trennzeilen enthalten keine Sachregel; die Striche in den Programmdiagonalen sind keine Freigabe oder Sperre einzelner Binnenvarianten.

Die folgenden Tabellen sind **Prüfabschriften der Browserbeobachtung vom 29.10.2026**, keine amtlichen Ersatzdateien. Öffentliche HTTPS-Abrufe lieferten 404, regulärer Linkdownload keinen vorhandenen Dateipfad und der PDF-Viewer einen fehlgeschlagenen Download. Es wurde keine Zugriffssperre umgangen. Dateigröße, SHA-256, Textläufe und PDF-Rechtecke dieser Anlagen bleiben unbekannt. Sie sind nicht Teil des SCE-Downloadmanifests und nicht als neue PDF-Annotationen modelliert.

#### Anlage 1 — zweite Säule, dieselbe Fläche

| Zeile | Bezeichnung | 6.2 | 6.3–6.8 |
|---|---|---|---|
| 530 | Dauerhafte Umwandlung von Ackerland in Dauergrünland | Ja | Nein |
| 531 | Moorschonende Stauhaltung | Ja, mit Absenkung des Zuwendungssatzes um 30 Euro/ha bei FP 531 | Nein |
| 535 | Anbau von Paludikulturen | Nein | Nein |
| 521 | Gewässerschutzstreifen | Nein | Nein |
| 527 | Umweltschonender Obst- und Gemüsebau | Nein | Nein |
| 532 | Erosionsschutzflächen | Nein | Nein |
| 533 | Strip-Till-Verfahren oder Direktsaatverfahren | Nein | Nein |
| 520 | Vielfältige Kulturen im Ackerbau | Nein | Nein |
| 525 | Extensive Dauergrünlandbewirtschaftung | Striche | Nein |
| 526 | Naturschutzgerechte Dauergrünlandbewirtschaftung | Nein | Striche |
| 523 | Getreide mit doppeltem Reihenabstand | Nein | Nein |
| 522 | Mehrjährige Blühflächen | Nein | Nein |
| 524 | Pufferstreifen an gesetzlich geschützten Biotopen, Alleen und Waldrändern | Nein | Nein |
| 528 | Einführung und Beibehaltung des ökologisch/biologischen Landbaus | Ja, mit Absenkung des Zuwendungssatzes um 30 Euro/ha | Ja, mit Absenkung des Zuwendungssatzes um 30 Euro/ha |
| 534 | Natura 2000-Gebiete-Ausgleich | Nein | Nein |
| 536 | Erschwernisausgleich PSM | Nein | Nein |

#### Anlage 2 — Öko-Regelungen

| Zeile | Bezeichnung | 6.2 | 6.3–6.8 |
|---|---|---|---|
| ÖR 1a | Nichtproduktive Flächen auf Ackerland | Nein | Nein |
| ÖR 1b | Anlage von Blühstreifen oder -flächen auf Ackerland | Nein | Nein |
| ÖR 1c | Anlage von Blühstreifen oder -flächen in Dauerkulturen | Nein | Nein |
| ÖR 1d | Altgrasstreifen oder -flächen in Dauergrünland | Nein | Nein |
| ÖR 2 | Anbau vielfältiger Kulturen mit mindestens fünf Hauptfruchtarten im Ackerbau einschließlich des Anbaus von Leguminosen mit einem Mindestanteil von 10 Prozent | Nein | Nein |
| ÖR 3 | Beibehaltung einer agroforstlichen Bewirtschaftungsweise auf Ackerland und Dauergrünland | Ja | Nein |
| ÖR 4 | Extensivierung des gesamten Dauergrünlandes des Betriebes | Ja | Ja |
| ÖR 5 | Ergebnisorientierte extensive Bewirtschaftung von Dauergrünlandflächen mit Nachweis von mindestens vier regionalen Kennarten | Ja | Ja |
| ÖR 6 | Bewirtschaftung von Acker- oder Dauerkulturflächen des Betriebes ohne Verwendung von chemisch-synthetischen Pflanzenschutzmitteln | Nein | Nein |
| ÖR 7 | Anwendung von durch die Schutzziele bestimmten Landbewirtschaftungsmethoden auf landwirtschaftlichen Flächen in Natura-2000-Gebieten | Ja | Ja |


Der Kürzungsempfänger bei FP 531 ist ausdrücklich **FP 531**. Beim Ökolandbau konkretisiert RL 5.3 die DGL-Kürzung; 5.5 bleibt zusätzlich maßgeblich. Ein positives Zeichen belegt deshalb keine pauschale additive Auszahlung. ÖR 4 verlangt bereits nach seiner Zeilenbezeichnung eine gesamtbetriebliche DGL-Extensivierung; eine Flächenkombination ersetzt diese Betriebsvoraussetzung nicht.

Die **FAQ stimmt für FP 525/6.2 mit der ersten Anlage 2-Spalte überein**. Das Nein bei 6.3–6.8 ist ein eigener Anlagebefund und keine Erweiterung der FAQ. Die 6.3–6.8/ÖR 1d-Beziehungen werden angesichts der offenen Original- und Editionsfrage nicht mit FAQ-Ankern vorgetäuscht.

Die Programmzuordnung **6.2→FP 525 und 6.3–6.8→FP 526** wird durch die sichtbaren Variantenköpfe und identisch benannten Programmzeilen 525/526 in Anlage 1 gestützt. Die FP-Nummern stehen nicht wörtlich im Spaltenkopf. Dies ist noch keine 2026-Bindungstabelle; genaue Bindungscodes bleiben offen. Die kanonischen Variantencodes 6.2–6.8 werden nicht ersetzt oder zu neuen Programmen vervielfältigt.

**Editionsgrenze:** Anlage 1 nennt im Kopf 5.6/5.8b, Anlage 2 nennt 5.7/5.8c. Der Haupttext verweist dagegen unter 5.7/5.9b und 5.8/5.9c auf die Anlagen. Der Dokumentfenstertitel enthält 2023_12_04. Aktueller amtlicher Linkzusammenhang, Tabelleninhalt und redaktionelle Differenz sind belegt; daraus wird weder eine unbewiesene materielle Änderung noch ein sicherer Entwurfsstatus abgeleitet. Für eine vollständige kanonische Integration ist die Originaldatei mit verifizierbarem Fassungszusammenhang weiterhin erforderlich.

## 6. Tatsächliche Prüfdeckung

### Mengen und Verfahren

Im Ausgangsbestand wurden alle 127 Anforderungen mit 365 Fakten, 54 Regeln, 21 Zahlungseinträgen und 118 Klassifikationen sowie 127 Anwendungszuordnungen berücksichtigt. Der Bewirtschaftungsteil umfasst 62 direkte Anforderungen und 25 bedingte 6.6-Erben; deren vollständige Abschnitte 6.2–6.8 wurden auf S. 7–14 gelesen und visuell geprüft. Allgemeine Zahlungs-, Förder-, Verwaltungs- und Verfahrensbedingungen wurden gegen die einschlägigen vollständigen Richtlinienabschnitte verglichen. Fremde Rechtsakte und der nicht vorliegende Sanktionserlass wurden dabei nicht vollständig erschlossen.

Alle 169 bestehenden MV-Annotationen mit 849 echten Textläufen/Rechtecken sowie 443 verschachtelten Belegtextspannen wurden technisch gegen Original-PDF und Anforderungstext geprüft: **keine Abweichung**, Geometrietoleranz 0,02 PDF-Punkte. Das ist eine vollständige technische Prüfung dieser vorhandenen Anker, keine vollständige manuelle Sichtprüfung jedes Rechtecks. Neu ergänzte Originalanker werden gesondert technisch und visuell kontrolliert.

Neue visuelle Seitenprüfung: RL S. 5, 6, 7–17,19,20,24, 25. FAQ S. 5; Vortrag S. 56–60; Berichtigung S. 2; Übersicht S. 204. JRC-Definitionen wurden auf S. 18,19,20,28,30,45–48,55,57,63 visuell geprüft. Nicht jede sonstige Seite der drei 2026-/Richtliniendokumente und nicht sämtliche 265 Seiten der Übersicht wurden visuell geprüft.

Der korrigierte Bestand enthält weiterhin **127 Anforderungen**, nun **373 Fakten**, **55 Regeln**, unverändert **21 Zahlungseinträge und 118 Klassifikationsvorschläge**, außerdem **8 Beziehungen und 176 MV-Quellenanker**. Acht zusätzliche lokale Bedingungsfakten präzisieren Anerkennung, Mähnutzung und tatsächliche Terminabweichung. Es gibt keine neue Maßnahme.

Die abschließende erneute technische Belegprüfung umfasst alle **176 Anker**, **884 Textläufe/Rechtecke** und **460 Belegtextspannen** des zusammengeführten Standes; Ergebnis: **0 Abweichungen**. Darin enthalten sind die 7 neuen Anker mit 35 echten Textläufen.

| Variante | Bewirtschaftung | Grundbeträge / Zuschläge / Abzüge | Anwendbarkeit | Klassifikationen | Raum / Verwaltung | Kombinationen / FP | Bindungen 2026 |
|---|---|---|---|---|---|---|---|
| 6.2 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.3 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.4 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.5 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.6 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.7 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |
| 6.8 | geprüft | geprüft | geprüft | teilweise geprüft¹ | teilweise geprüft² | teilweise geprüft³ | offen |

„Geprüft“ bezeichnet den vollständigen Vergleich der vorhandenen Aussagen im jeweiligen Themenbereich mit den einschlägigen verfügbaren Quellabschnitten. Es bedeutet keine parzellenbezogene Förderentscheidung und keine Vollerfassung aller denkbaren externen Bedingungen.

¹ Alle vorhandenen Assertions und ihre konkreten Fakten-/Regelkontexte wurden geprüft; die aktuelle Original-GAMS-Codebuchzeile bleibt offen. Keine Vollständigkeitsbehauptung für bisher nicht klassifizierte Fakten.

² Vorhandene Richtlinienbedingungen sind geprüft. Konkrete Kulissen und Wasserschutzzonen, individuelle Entscheidungen und die Tagebuch-Vollzugsklarstellung fehlen.

³ Beide Tabellen vollständig visuell geprüft; Originalbytes und endgültige Editionszuordnung offen. Kanonisch nur die acht ausdrücklich aufgeführten Beziehungen aus verfügbaren Original-PDFs. Die vollständige 2026-Bindungstabelle fehlt.

## 7. Technische Prüfung und Auswirkungen außerhalb MV

| Tatsächlich ausgeführter Lauf | Ergebnis |
|---|---|
| `python3 -m unittest discover -s tests -p test_mv_dgl*.py -v` | 34 bestanden. |
| `node tests/mv-dgl-review.test.mjs` | 5 bestanden. |
| `node tests/combination-conditions.test.mjs` | 6 bestanden. |
| `python3 -m unittest discover -s tests -p test_applicability.py -v` | 6 bestanden. |
| `python3 -m unittest discover -s tests -p test_classification_assertions.py -v` | 26 bestanden; 1 optionaler Schematest übersprungen (`jsonschema` fehlt). |
| `python3 -m unittest discover -s tests -p test_classification_rules.py -v` | 8 bestanden. |
| `python3 -m unittest discover -s tests -p test_classification_review.py -v` | 7 bestanden; 1 bereits im Ausgangsstand reproduzierter Fehler. |
| `python3 -m unittest discover -s tests -p test_source_references.py -v` | 6 bestanden. |
| `python3 -m unittest discover -s tests -p test_source_supplements.py -v` | 5 bestanden. |
| `python3 -m unittest discover -s tests -p test_subject_model.py -v` | 16 bestanden; 1 bereits im Ausgangsstand reproduzierter Fehler. |
| `python3 -m unittest discover -s tests -p test_pdf_files.py -v` | 8 bestanden. |
| `python3 -m tools.build_catalog --check --verify-pdfs` | Exit 1; exakt dieselben 21 Ausgangsmeldungen, keine zusätzliche Meldung. |

**Gesamt der aufgeführten Testfälle:** 127 bestanden, 2 Fehler bereits im unveränderten Ausgangsexport reproduziert, 1 optionaler Test übersprungen. Darin sind die 17 neuen fachlichen Python-Regressionen und 5 neuen JavaScript-Fälle enthalten. Der Kataloglauf ist zusätzlich aufgeführt und wird wegen der unveränderten Ausgangsfehler nicht als bestanden bezeichnet.

**Katalog und PDF-Verifikation:** `python3 -m tools.build_catalog --check --verify-pdfs` wurde auf Ausgangs- und Patchstand ausgeführt. Jeweils 21 Meldungen: fehlende `web/assets/animals/gobkit/manifest.json` und `web/assets/animals/quaternius/manifest.json` sowie 19 davon abhängige Legacy-Asset-Verweise. Nach Normalisierung ausschließlich des Projektpfads sind beide Meldungslisten identisch. Keine zusätzliche Katalog- oder PDF-Prüfmeldung. Die optional ausgelassenen Dateien wurden nicht fingiert, nicht aus fremden Beständen ergänzt und der Validator nicht abgeschwächt.

**Zwei allgemeine Ausgangsfehler:** Der Review-Inventartest verlangt pauschal physische Prüfung aller Quellen, obwohl bereits 18 unveränderte HH/NI-HH-Dokumente ehrlich als `unreviewed` eingetragen sind. Der Subject-Test scheitert am unveränderten Abgleich von globalem Vokabular und Generator. Beide einzelnen fehlschlagenden Methoden wurden zusätzlich gegen den unveränderten Ausgangsexport ausgeführt und scheitern dort an derselben Assertion. Es wurden keine fremden Prüfstatus oder globalen Vokabularwerte verändert, um diese Tests grün zu machen.

**Nicht ausgeführt:** Der optionale externe JSON-Schema-Test ohne installierte `jsonschema`-Abhängigkeit; vollständige Windows-/PowerShell-/WPF-/WebView2- oder Browser-End-to-End-Integration; vollständige Projektsuite. Die ausgeführten JavaScript-Tests verwenden das tatsächliche Browsermodell, sind aber keine interaktive UI-Prüfung. Die projektspezifischen Katalogvalidatoren einschließlich Quellen, Anwendbarkeit, Klassifikationen und PDF-Integrität wurden im regulären Kataloglauf tatsächlich ausgeführt.

**Regressionswirkung:** Die neuen Abzugsgegenbeispiele scheitern am Ausgangsstand in drei Fällen; die neuen Regeltests dort mit vier fehlgeschlagenen Assertions und drei Fehlern wegen fehlender neuer Bedingungen. Der neue Sperrfenstertest scheitert am Ausgangsstand; die zwei zusätzlich geprüften bestehenden Datumsgrenzen bestehen bereits vorher. Vorhandene Tests wurden nicht als Beweis für die Fachrichtigkeit ihrer bisherigen Sollwerte benutzt. Nur der bestehende MV-Assert, der fälschlich `maintain` für Duldung verlangte, wurde fachlich korrigiert.

**UTF-8:** Alle neuen Python-Testzugriffe auf Text-/JSON-Dateien geben `encoding="utf-8"` ausdrücklich an; JavaScript verwendet `utf8`. Keine zusätzlichen Projektabhängigkeiten.

**Umfangsvergleich:** Alle **754 Nicht-MV-Maßnahmendateien**, darunter **11 HH** und **15 BB**, sind byteidentisch. In den gemeinsamen Dateien wurden 40 ausschließlich MV verwendete Anforderungen, 4 MV-Assertions, 31 MV-Anwendungszuordnungen sowie MV-Reviewnotizen/-Kontexte gezielt geändert. 7 Anker, 2 Originaldokumente, 2 MV-Gruppen und 8 MV-Beziehungen wurden ergänzt. Alle 7695 Anwendungszuordnungen bleiben positionsweise erhalten; bei den 31 geänderten Einträgen bleiben Anforderungs-ID und Zielmaßnahmen exakt gleich. Keine Nicht-MV-Objekte, globalen Taxonomien, Schemata, Auswertungsfunktionen oder Assets geändert. Die bundesweite ÖR-1d-Referenzdatei bleibt byteidentisch. Das ist ein Integritätsvergleich, keine erneute fachliche Prüfung anderer Länder.

Laufzeit-Caches aus Tests/Importen werden nicht verpackt. Für den SCE-Bau wird eine frisch aus dem Nutzerarchiv extrahierte Basis verwendet; jede exportierte Originaldatei wird gegen `request.json` geprüft. Bestehende Textdateien werden als gezielte Unified Diffs, neue Tests und Prüfnachweise als Dateien, die zwei neuen Original-PDFs ausschließlich als Downloadoperationen geliefert.

## 8. Verbleibende Quellenfragen und nicht geprüfte Bereiche

| Klasse | Konkrete Lücke | Konsequenz |
|---|---|---|
| C | Originalbytes und Fassungszuordnung der amtlich angezeigten Anlagen 1/2 | Tabellen vollständig visuell dokumentiert; keine erfundenen Downloads, PDF-Anker oder vollständige kanonische Matrix. |
| C | [Merkblatt FP 525/526](https://www.landwirtschaft-mv.de/static/LFA/Dateien/GAP/MBLT_FP525_526.pdf): Suchindex nennt Stand 10.04.2024/20 Seiten, Originalabruf 404 bzw. 503 | Keine gesicherte Weitergeltung 2026, keine erfundenen Wasserschutzzonen oder Bindungscodes. Auch Fortgeltung 2025 beweist nicht 2026. |
| C | Vollständige amtliche FP-/Bindungstabelle für das Agrarantragsjahr 2026 | Programmzuordnung als beobachteter Quellenbefund; jährliche Bindungen weiterhin offen. |
| C | Amtlicher Hinweis PM 039/2026 vom 19.02.2026 zur möglichen FP 525-Pflegeausnahme bis 15.03.2026; [alter Originaldownload](https://www.regierung-mv.de/serviceassistent/_php/download.php?datei_id=1686477) liefert nur Startseiten-HTML | Keine Änderung wiederkehrender Richtlinientermine allein aus Suchindextext. Falls Original später vorliegt, zeitlich begrenzt separat prüfen. |
| C | Tagebucheinreichung nach VOK gegenüber schriftlicher Aufforderung im regionalen Vortrag | Verfahrensabweichung sichtbar; fehlende Klarstellung nicht durch eigene Rechtsauslegung ersetzen. Kein abschließend bestätigter materieller B-Widerspruch behauptet. |
| C | Individuelle Förderkulisse, Bewilligung, Ausnahmeentscheidung und tatsächlich gewählte 6.6-Grundlage und konkrete Terminabstimmung | Keine flächenbezogene Förderfähigkeitszusage oder automatisch erteilte Genehmigung. |
| C | Unveröffentlichter Sanktionserlass und aktuelle Original-GAMS-Workbook-Codezeile | Richtlinien-Sanktionen beziehungsweise JRC-GRAS-Semantik geprüft; externe Vollständigkeit offen. |
| D | Nicht vollständig atomisierte Rechtsverweise, Jahreswechselkontexte und Verwaltungsdetails | Quellennahe Resttexte/Scopes bleiben; `partial` ist keine Entschuldigung für die korrigierten falschen Fakten. |
| D/E | Keine Nutzgeflügelklassen aus Wildvögeln, keine Produktionsgruppen aus allgemeinen Rindern, keine Tierart aus GVE/RGV | Bewusst konservative Erfassung, kein bestätigter Datenfehler. |

Historische Merkblatt-Indextexte nennen ÖR 3 allgemein; Anlage 2 unterscheidet die Varianten. Wegen fehlender Merkblattoriginaldatei und ungeklärter Fortgeltung wird daraus noch kein echter Quellenwiderspruch konstruiert. Nicht geprüft wurden sämtliche anderen MV-Programme als Vollmaßnahmen, Hamburg/Brandenburg/andere Länder fachlich, sämtliche externen EU-/Bundesrechtsakte, aktuelle Parzellengeodaten, individuelle Bescheide, vollständige Antragsportalabläufe, Windows-/WPF-/WebView2-Integration und eine vollständige Förderfähigkeitsmaschine. Außerhalb MV wird stattdessen die Unverändertheit der gelieferten Daten nachgewiesen.

## 9. SCE-Übergabe

Der Patch enthält ausschließlich gezielte Änderungen vorhandener Exportdateien, neue Regressionstests und diesen aktuellen Prüfnachweis. Öffentlich verfügbare neue Original-PDFs sind als SCE-Downloadoperationen mit exakt `path`, `url`, `sha256`, `size` vereinbart, nicht als nachgebaute oder eingebettete Ersatzquellen. Es gibt keine Löschoperation, keinen Installer, keinen Patch-Ausführungscode im Payload und keine erfundenen optionalen Dateien.

Der maschinenlesbare Prüfanhang `MECKLENBURG_VORPOMMERN_DGL_PRUEFUNG_2026-10-29.json` enthält vollständige Inventare der 118 Assertions und 127 Anwendungszuordnungen, die 31 Normalisierungsbefunde mit Originalzitaten/Textspannen, neue Quellenmetadaten, genaue Tabellenbeobachtungen, tatsächliche Testprotokollzusammenfassungen und den Umfangsvergleich. Er ist ein Prüfnachweis, keine zusätzliche kanonische Fachquelle. Es wurden keine Commits erstellt.
