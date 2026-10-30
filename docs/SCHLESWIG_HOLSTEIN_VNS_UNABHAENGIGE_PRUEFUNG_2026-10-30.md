# Schleswig-Holstein: unabhängige Originalprüfung der fünf GAK-Vertragsmuster

Prüfdatum: **30.10.2026**. Grundlage: SCE-Request `5fddf99af7d04a4da96f80c827bd7668`, Projekt `a8ebfc51160ca009dd2890d791f45ba6`. Die tatsächlich exportierten Bytes wurden vor Änderungen gegen sämtliche 1.385 Hash- und Größenangaben des Requests geprüft; keine Abweichung. Kein Commit, kein Push, keine Veröffentlichung. Keine menschliche oder behördliche Freigabe.

## 1. Ergebnis und Eingriff

Die unabhängige Prüfung bestätigt **fünf Befundgruppen mit insgesamt 14 betroffenen Fällen**: drei verlorene Weidezeit-Ausnahmen in bestehenden Regelbäumen, sieben falsche JRC-Zuordnungen von Mahdpflichten, zwei zu enge Ansaatnormalisierungen und zwei abgeschnittene Quellenabsätze. Der Patch ändert **sieben bestehende Anforderungen, sieben Klassifikationsaussagen und zwei Quellenanker**. Drei belegte Ausnahmeprädikate ergänzen die Fakten; alle bestehenden IDs bleiben erhalten.

Die fünf Maßnahmen selbst und sämtliche **20 Zahlungsdatensätze bleiben bytegleich**. Es entstehen keine neuen Maßnahmen. Der Bestand bleibt teilweise formalisiert. Die drei dokumentierten Hallig-Konflikte sind durch die öffentlich auffindbaren amtlichen Originale nicht aufgelöst. Weitere Quellen- und Abbildungsgrenzen werden unten ausdrücklich von bestätigten Fehlern getrennt.

| Vertragsmuster | Maßnahmen-ID | Ergebnis im geprüften Bestand |
| --- | --- | --- |
| FP 6137 Wertgrünland | `sh-2023-vns-6137-2026` | Weideausnahme, drei Mahdklassifikationen und abgeschnittene Standorteignungsbedingung korrigiert |
| FP 6147 Grünlandlebensräume | `sh-2023-vns-6147-2026` | Weideausnahme und drei Mahdklassifikationen korrigiert; gemeinsame Quellenanforderung ergänzt, deren ergänzter Absatz nur Wertgrünland-Entwicklung betrifft |
| FP 6157 Umwandlung | `sh-2023-vns-6157-2026` | Weideausnahme, eine Mahdklassifikation und zwei Verfahrensnormalisierungen korrigiert |
| FP 6167 Halligprogramm | `sh-2023-vns-6167-2026` | Abgeschnittene Nachweisliste ergänzt; Zahlen, Bausteine und offene Konflikte erhalten |
| FP 6177 Rastplätze | `sh-2023-vns-6177-2026` | Keine bestätigte Datenkorrektur; konkrete offene Abbildungsgrenze dokumentiert |

Das [Prüfinventar](audits/sh-vns-2026-10-30/audit-inventory.json) nennt sämtliche geprüften Anforderungs-, Fakten-, Regel-, Zahlungs- und Klassifikations-IDs einschließlich der Originalstellen und Einzelurteile. [Validierungsnachweise](audits/sh-vns-2026-10-30/validation.json) und [Unverändertheitsnachweise](audits/sh-vns-2026-10-30/unchanged-data.json) gehören zur Lieferung.

## 2. Verfügbarkeit, Integrität und tatsächliche Prüfdeckung

### Amtliche Programmoriginale

Alle zehn im Register unter `doc-supp-sh-vns-*` geführten PDFs liegen im Export unter `sources/pdf/` vor. Größe, SHA-256 und physische Seitenzahl stimmen jeweils mit dem Register überein. PyMuPDF öffnet sie ohne Reparatur und ohne Kennwort. Alle zehn Dateien wurden erneut über die tatsächlich auf der aktuellen [amtlichen Vertragsnaturschutzseite](https://www.schleswig-holstein.de/DE/landesregierung/themen/umwelt-naturschutz/vertragsnaturschutz) verlinkten Adressen abgerufen: **alle bytegleich**. Fünf erste Abrufe antworteten vorübergehend mit HTTP 503; die einmalige Wiederholung gelang. Die Abrufprotokolle bewahren beide Versuche. Es wurden keine geänderten Fassungen unter alten Quellenkennungen ersetzt.

Die Landesseite nennt als Aktualisierung den 24.08.2026. Ein Aktualisierungsdatum der Internetseite ist kein neues Fassungsdatum der verlinkten Richtlinie. Der tatsächlich verlinkte Hallig-Download verwendet `v=6`; ein zusätzlicher Suchindex-Treffer mit `v=5` ist kein Beleg für eine andere Vertragsfassung.

Alle Seitenangaben dieses Berichts sind **physische PDF-Seiten**.

| Register-ID nach `doc-supp-sh-vns-` | Geprüfte Ausgabe | Seiten vollständig gelesen | Zusätzliche Seitenbildprüfung | Tatsächliche Bytes |
| --- | --- | ---: | --- | ---: |
| `wertgruenland-2026` | Kurzinfo 11.03.2026 | 1–2 | 1–2 | 95.870 |
| `gruenlandlebensraeume-2026` | Kurzinfo 11.03.2026 | 1–2 | 1–2 | 95.907 |
| `umwandlung-2026` | Kurzinfo 11.03.2026 | 1–2 | 1–2 | 90.757 |
| `halligprogramm-2026` | Kurzinfo 11.03.2026 | 1–3 | 3, gesamte Besatztabelle und Fußtext | 112.609 |
| `rastplaetze-2026` | Kurzinfo 11.03.2026 | 1–2 | 2, Zahlungen und Fußnote | 93.506 |
| `rl-wertgruenland-2026` | 13.06.2023, geändert 20.01.2025 | 1–11 | 7, Standorteignung und Prämien | 172.281 |
| `rl-umwandlung-2026` | Neufassung 03.06.2025 | 1–10 | 4 und 9, Ansaat-Ausnahme und Nachbindung | 202.392 |
| `rl-halligprogramm-2026` | 29.07.2022, geändert 13.06.2023 | 1–14 | 4 und 11, Besatzwerte und Nachweisliste | 179.908 |
| `rl-rastplaetze-2026` | 15.02.2023, wirksam 01.03.2023 | 1–12 | Keine zusätzliche vollständige Seitenbildprüfung; Text- und geometrische Belegprüfung | 142.773 |
| `antrag2026-2026` | MEKUN, Bauernblatt 13, 28.03.2026, Druckseite 15 | 1 | 1, Spaltenzusammenhang des VNS-Artikels | 88.523 |
| **Summe** | | **59** | | **1.274.526** |

Der VNS-Artikel auf der letzten Quelle wurde anhand des Seitenbildes vom benachbarten Geflügelgesundheitsartikel abgegrenzt. Dessen Aussagen begründen keine Nutztierklassifikation für diese GAK-Muster.

### Daten- und Belegprüfung

Geprüft wurden die **105 unterschiedlichen Anforderungen**, ihre **169 bestehenden Fakten**, alle **sieben Regelbäume**, **105 Anwendbarkeitszuordnungen** mit zusammen **117 Maßnahme-Anforderung-Beziehungen**, **20 Zahlungen**, **81 Klassifikationsaussagen** und die Normalisierungen sämtlicher bestehender Fakten. Gemeinsame Anforderungen wurden dabei nicht als zusätzliche Maßnahmen gezählt. Nach der Korrektur bestehen 172 Fakten und weiterhin sieben Regelbäume.

Alle **133 vorhandenen Quellenanker mit 1.019 Textläufen** wurden unabhängig gegen die tatsächlichen Textzeilen beziehungsweise zusammengehörigen Schriftspannen und deren Rechtecke in den Original-PDFs geprüft. Bei der Ergänzung kamen fünf tatsächlich gemessene Textläufe hinzu. Die Schlussprüfung umfasst **133 Anker und 1.024 Textläufe**, ohne geometrische oder textliche Abweichung. Diese Prüfung belegt die gespeicherten Fundstellen, nicht automatisch die Vollständigkeit aller Rechtsbedingungen.

### Zusätzlicher Primärbeleg zur Klassifikation

Für die strittige JRC-Abgrenzung wurde der Originalbericht **JRC133862, 2024, „A classification scheme based on farming practices“** abgerufen. Die relevanten Definitionen auf physischen Seiten 18–21, 45–48 und 57 wurden gelesen; die Abgrenzung G221/G21 auf Seiten 46–47 zusätzlich visuell geprüft. Der gesamte 76-seitige Taxonomiebericht wurde nicht vollständig fachlich geprüft.

- Original: <https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf>
- Vorhandenes byteidentisches Original: `sources/pdf/doc-supp-csp-methodology.pdf`
- Tatsächliche Größe: **1.276.665 Bytes**; 76 Seiten.
- SHA-256: `b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35`.
- Lieferung als öffentliches, hashgeprüftes **SCE-Downloadobjekt**, nicht als eingebettete PDF und nicht als neues Förderprogramm.

CAPRI- und Eurostat-Abgrenzungen wurden anhand ihrer im Projekt fixierten Primärquellen gegengeprüft; die fixierte JRC-CSP-Codeliste blieb maßgeblich. Keine globale Taxonomieänderung.

## 3. Bestätigte Datenfehler und gezielte Korrekturen

### SH-01: Abgesprochene Weidezeiten fehlen in drei bestehenden Alternativregeln

**Vorher:** Der Text und der `scope`-Hinweis erlauben Absprachen, der ausführliche Weidezweig verlangt jedoch zwingend `Beweidung UND regulärer Zeitraum 01.05.–31.10.`. Ein Fall mit tatsächlicher Beweidung im eingehaltenen, abgesprochenen abweichenden Zeitraum scheitert damit am vorhandenen Regelbaum. Ein Freitexthinweis ändert die UND-Verknüpfung nicht.

| Betroffene Regel-ID | Betroffene Anforderung | Originalstelle |
| --- | --- | --- |
| `rule-sh-wertgruenland-entwicklung-jahre3bis5-nutzungsalternative-2026` | `req-sh-wertgruenland-entwicklung-jahre3bis5-2026` | Wertgrünland-Kurzinfo S. 1, drittes bis fünftes Vertragsjahr |
| `rule-sh-gruenlandlebensraeume-entwicklung-jahre3bis5-nutzungsalternative-2026` | `req-sh-gruenlandlebensraeume-entwicklung-jahre3bis5-2026` | Grünlandlebensräume-Kurzinfo S. 1, drittes bis fünftes Vertragsjahr |
| `rule-sh-umwandlung-jahre2bis5-nutzungsalternative-2026` | `req-sh-umwandlung-jahre2bis5-2026` | Umwandlung-Kurzinfo S. 2, zweites bis fünftes Vertragsjahr; Richtlinie S. 4 |

**Änderung:** Der vorhandene Weidezweig lautet nun `Beweidung UND (regulärer Zeitraum ODER Einhaltung des abgesprochenen abweichenden Zeitraums)`. Der jeweilige Datumsfakt besitzt eine belegte lokale Ausnahme mit Verweis auf dasselbe Ausnahmeprädikat. Die drei neuen Fakten tragen den Namensschluss `-weidezeit-ausnahme-2026`, Modalität `exception` und tatsächliche Absprache **und** Einhaltung als Bedingung. Sie sind Zustandsprädikate, keine zusätzliche Beweidungsaktion. Es werden keine Ersatztermine erfunden.

**Bewusst vermiedene Verschlechterung:** Eine zusätzliche eigenständige, unbedingte Terminregel könnte einen korrekten Mahdfall erneut blockieren. Deshalb bleibt es bei den bestehenden sieben Hauptregeln. Im Mahdzweig gelten weiterhin Mahd, die dort belegte Abfuhr und das eigene Mahdzeitfenster. Die Ausnahme allein erfüllt keine Nutzungspflicht. Die Regression prüft diese Fälle mit der unveränderten produktiven `evaluateAst()`-Funktion über den gesamten Regelbestand der jeweiligen Auflage.

### SH-02: Sieben verpflichtende Mahdzeitfenster gehören zu JRC:G21

**Vorher:** Folgende Assertions ordnen das Zeitfenster einer vorgeschriebenen Mahd `jrc:G221` zu. Die JRC-Originaldefinition grenzt gerade Zeitvorgaben als Bestandteil einer Mahdpflicht aus G221 aus und verweist auf **G21** (physische S. 46–47, gedruckte S. 42–43).

| Assertion-ID | Fakten-ID | SH-Originalstelle |
| --- | --- | --- |
| `cla-sh-478528f6d4818b62bb` | `fact-sh-wertgruenland-entwicklung-jahr2-2-2026` | Kurzinfo Wertgrünland S. 1 |
| `cla-sh-4325624ea524862813` | `fact-sh-wertgruenland-entwicklung-jahre3bis5-3-2026` | Kurzinfo Wertgrünland S. 1 |
| `cla-sh-2d64d6ac02dbc8a23d` | `fact-sh-wertgruenland-erhaltung-5-2026` | Kurzinfo Wertgrünland S. 2 |
| `cla-sh-6ee702b4494963838c` | `fact-sh-gruenlandlebensraeume-entwicklung-jahr2-2-2026` | Kurzinfo Grünlandlebensräume S. 1 |
| `cla-sh-144ac02401162349c7` | `fact-sh-gruenlandlebensraeume-entwicklung-jahre3bis5-3-2026` | Kurzinfo Grünlandlebensräume S. 1 |
| `cla-sh-56ebb4c690f1163600` | `fact-sh-gruenlandlebensraeume-erhaltung-5-2026` | Kurzinfo Grünlandlebensräume S. 2 |
| `cla-sh-5e5ce1fbe3d842ef96` | `fact-sh-umwandlung-jahre2bis5-4-2026` | Kurzinfo Umwandlung S. 2 |

**Änderung:** Ausschließlich `class_id: jrc:G21` und eine konkrete Begründung der Abgrenzung. IDs, Originalbelege, verpflichtende Bedeutung und bedingte/alternative Geltung bleiben erhalten. Die Änderung macht einen wählbaren Mahdzweig nicht zur unbedingten Mahdpflicht der ganzen Maßnahme.

**Gegenbeispiele:** `cla-sh-35a5ec1b6c490ada03` (Hallig, erste Mahd frühestens 01.07.) und `cla-sh-353503af9f5619b761` (Rastplätze, Mahd ab 21.06. zulässig) bleiben zutreffend **G221**. Die Regression verhindert deren pauschale Umklassifizierung.

### SH-03: Ansaatnormalisierung darf Mahdgutübertragung nicht ausschließen

Betroffen: `fact-sh-umwandlung-ansaat-1-2026` und `fact-sh-umwandlung-spaetansaat-ausnahme-1-2026` in den gleichnamigen Anforderungen `req-sh-umwandlung-ansaat-2026` und `req-sh-umwandlung-spaetansaat-ausnahme-2026`.

**Vorher:** Beide gemeinsamen Verfahrensaussagen enthalten ausdrücklich Regiosaatgutmischung **oder Mahdgutübertragung**, normalisieren den Gegenstand aber vollständig als `seed_mixture`. Die Mahdgutalternative benötigt keine Saatgutmischung. Original: Kurzinfo Umwandlung S. 1; Richtlinie S. 3, letzter Spiegelstrich, und S. 4, erster Spiegelstrich der Ausnahme.

**Änderung:** Gemeinsamer neutraler Gegenstand `land_parcel`, Normalisierungsstand `partial`; keine erfundene zusätzliche Tätigkeit und keine globale Begriffsänderung. Das vorhandene Thema `sowing` bedeutet im Projekt „Aussaat und Begrünung“ und schließt die Herstellung einer Begrünung ein. Es bleibt daher passend. Beide Verfahrenswege stehen weiterhin im belegten Text; ihre detaillierte separate Formalisierung ist nicht Gegenstand dieses Patches.

### SH-04: Standorteignungsbestätigung für Wertgrünland-Entwicklung abgeschnitten

Betroffen: `req-sh-wertgruenland+gruenlandlebensraeume-gebiets-zugang-2026`, Anker `a-sh-2026-2f11e76e8904d3e6`.

**Vorher:** Der erfasste Absatz endet mitten in Nr. 4.1.3 bei „Die Standorteignung ist vorab durch die“. Die fachliche Bedingung ist damit unvollständig, obwohl der Block die Zugangsvoraussetzungen abbilden soll.

**Original:** Gemeinsame Richtlinie, physische S. 7, Nr. 4.1.3: Die Beratung muss die Standorteignung vorab überprüfen und diese mit der Antragstellung bestätigen.

**Änderung:** Fehlende Schlusszeile quellengenau ergänzt. Das bestehende PDF-Rechteck-/Textlaufpaket wird um die tatsächlich gemessene Zeile erweitert; Textsegment, Restspanne und Review-Hash werden konsistent fortgeschrieben. Der gemeinsame Datensatz behält die Unterscheidung der Vertragsvarianten; die Ergänzung wird nicht auf sämtliche Erhaltungsvarianten ausgedehnt. Es wird keine neue Vollmaßnahme und kein zusätzlicher ausführbarer Eligibility-Fakt angelegt.

### SH-05: Hallig-Bewirtschaftungsnachweis endet vor wesentlichen Angaben

Betroffen: `req-sh-halligprogramm-auszahlung-nachweis-2026`, Anker `a-sh-2026-9f459605e7357fe8`.

**Vorher:** Die Nachweisliste endet bei „Benennung der Mähflächen einschl. Nettogrößen und“. Der Mähzeitpunkt und die gegebenenfalls zu benennenden Salzwiesenbracheflächen einschließlich Nettogrößen fehlen. Die vorhandene Coverage-Notiz nennt Salzwiesenflächen bereits.

**Original:** Hallig-Richtlinie, physische S. 11, Ziffer 7.4: Auf die Nettogrößen folgen Mähzeitpunkt sowie gegebenenfalls Salzwiesenbracheflächen einschließlich Nettogrößen.

**Änderung:** Vier reale Textläufe und der fehlende Schluss werden ergänzt; Quellenanker, Spans und Hash werden nachgeführt. Die bestehenden Fristfakten **15. Mai** und **1. September** bleiben inhaltlich unverändert. Die einzelnen Nachweisinhalte bleiben als vollständiger Quellentext erhalten, ohne künstliche neue Einzelfakten.

## 4. Tatsächliche Quellenwidersprüche und notwendige Klarstellungen

### Drei Hallig-Konflikte bleiben offen

| Konflikt | Originalstellen und Geltungsbereich | Ergebnis und fehlender Klärungsbeleg |
| --- | --- | --- |
| Aufhebung/Lockerung Höchstbesatz | Kurzinfo S. 1: Rinder/Schafe ab 16.07.; eigene Anlage S. 3: ab 01.08., Einzelfläche mit Zustimmung ab 15.07.; Richtlinie S. 5, Nr. 2.1.2: 01.08./genehmigt 15.07. | Ein bloßer Fassungsunterschied erklärt den Widerspruch innerhalb der Kurzinfo 2026 nicht. Unterschiedliche Tier-/Flächenbezüge liefern keine belegte Auflösung des gemeinsamen Anwendungsfalls. Individuelle Vertragsklausel oder amtliche Vollzugsklarstellung erforderlich. |
| Pflanzenschutz im Bewirtschaftungsbaustein | Kurzinfo S. 1 erlaubt Einzelpflanzenbehandlung von Ampfer/Disteln; Richtlinie S. 3, Nr. 2.1.1 enthält ein nicht entsprechend differenziertes Verbot. | Beide Aussagen betreffen den Bewirtschaftungsbaustein. Das getrennte strikte Salzwiesenverbot erklärt die Abweichung nicht. Keine pauschale Quellenrangfolge angewendet. |
| Wechsel der Salzwiesenbrache | Kurzinfo S. 2 nennt nach Rücksprache ein bis zwei Jahre; Richtlinie S. 6, Nr. 2.4.1 nennt frühestens zwei Jahre bzw. zweijährigen Wechsel. | Hinweise auf alte Brachen definieren keinen belegten Anwendungsfall für den Einjahreswechsel. Vertragsfassung bzw. amtliche Klarstellung fehlt. |

Betroffene bestehende Kontext-IDs sind im Prüfinventar vollständig genannt. Die drei Anforderungen behalten `reviewed_ambiguous`, leere ausführbare Fakten und die bestehenden offenen Anwendbarkeitskontexte. Der gesicherte Tabellenwert ist vom ungeklärten zeitlichen Anwendungsende getrennt.

Zusätzliche Recherche in Landesseite, LGSH, Transparenzportal sowie mit Amtsblatt-/Landesrecht-Suchbegriffen fand keine öffentlich zugängliche amtliche Auflösung. Das ist **kein Nachweis ihrer Nichtexistenz**. Zusätzlich betrachtete frühere Kurzinfos 2024/2025 zeigen dieselben Abweichungen; diese wurden nicht als neue Programmquellen importiert und ersetzen keine für den individuellen Vertrag geltende Fassung.

### Weitere Wortlautabweichung: Bewässerung / Entwässerung

Die Kurzinfos Wertgrünland und Grünlandlebensräume S. 2 sowie Umwandlung S. 1 nennen eine untersagte Intensivierung der **Entwässerung**. Die gemeinsame Richtlinie Nr. 2.2 auf S. 4 und Nr. 2.4 auf S. 5 sowie die Umwandlungsrichtlinie Nr. 2.1 auf S. 3 nennen dagegen **Bewässerung**. Beide Begriffe beschreiben unterschiedliche Vorgänge.

Die vorhandenen Entwässerungsfakten sind unmittelbar anhand der Kurzinfos belegt. Sie werden nicht stillschweigend in Bewässerungsverbote umgeschrieben. Eine Annahme über einen möglichen Schreibfehler genügt nicht zur Auflösung. Für die individuelle Geltung ist die einschlägige Vertragsklausel beziehungsweise amtliche Klarstellung erforderlich. Die betroffenen Anforderungen und Fakten sind im Inventar als Quellenabweichung markiert.

### Offene Klassifikations-/Normalisierungsgrenzen

1. **Rastplätze und Dauergrünland:** `cla-sh-c5cff89f39313f3f4a` verwendet CAPRI `regio_row:GRAS` (Permanent grassland). Der konkret verknüpfte Regeltext nennt „Nutzung als Grünland“; die Hintergrundbeschreibung bevorzugter Dauergrünlandhabitate beweist keine zwingende Dauergrünlandvoraussetzung jeder Vertragsfläche. Offen bleiben entsprechend `fact-sh-rastplaetze-gruenland-grundauflagen-1-2026`, `-2-2026` und `fact-sh-rastplaetze-maehweide-wahlfreiheit-3-2026` mit `permanent_grassland`. Ohne belastbaren Flächen-/Vertragsbeleg erfolgt keine spekulative Ersatzklassifikation. Diese engere Abbildung ist durch diese Prüfung ausdrücklich **nicht bestätigt**.
2. **Salzwiesenbrache und ganze Parzelle:** `cla-sh-3f88a76c063c7d9b2e` verwendet JRC:G23. Die JRC-Definition, physische S. 48, verlangt Nutzungsruhe auf einer ganzen Grünlandparzelle. Hallig-Richtlinie Nr. 2.4.1 belegt Nutzungsruhe der vereinbarten Flächen, aber nicht deren Identität als ganze Parzellen. Der maximal 20-prozentige Betriebsflächenanteil beweist weder ganze noch geteilte Parzellen. G23 wird deshalb nicht pauschal bestätigt und ebenso wenig unbelegt durch G28 ersetzt.

Diese offenen Abbildungsfragen stehen im Bericht und Inventar. Die bestehenden Daten wurden in diesen nicht abschließend entscheidbaren Fällen nicht geändert.

## 5. Bestätigt korrekte Aussagen und gefährliche Scheinkorrekturen

### Varianten, Bindungen und Antragsjahr

Entwicklung und Erhaltung sowie unterschiedliche Verpflichtungsjahre sind getrennt. Beweidung und Mahd sind echte Alternativen. In den Entwicklungs-/Umwandlungszweigen ist die belegte Abfuhr Bestandteil des Mahdzweigs; im Erhaltungszweig wäre eine zusätzliche allgemeine Abfuhrpflicht unbelegt. Die ausdrücklichen Hauptalternativen bleiben erhalten.

Bei der Umwandlung sind reguläre Ansaat bis 15.05., abgesprochene Spätsommer-/Herbstalternative, deren weitere Bedingungen und Räumung bis 01.08. erhalten. Die drei vorherigen Jahre tatsächlicher Ackerkultur und Ackerlandcodierung stehen im Bestand. Die **0,3 ha** beziehen sich auf die Mindestvertragsfläche; eine zusätzliche Einzelschlaggrenze wird daraus nicht gemacht. Das Rückumwandlungsverbot dauert mindestens **25 Jahre nach dem fünfjährigen Vertragszeitraum**. Eine Verkürzung auf 25 Jahre ab Vertragsbeginn wäre falsch. Belege: Umwandlung-Kurzinfo S. 1–2 und Richtlinie S. 4–5, 9.

Der MEKUN-Artikel vom 28.03.2026 betrifft **Anträge 2026 für Vertragsbeginn ab 2027**. Genau diese fünf GAK-Muster sind von der erläuterten ELER-Verkürzung auf drei Jahre ausgenommen; die fünfjährige Dauer bleibt korrekt. Die Prognose zur voraussichtlich nicht erforderlichen Priorisierung/Begrenzung wird nicht zur Fördergarantie. Dokumentfassung, Antragsrunde und individueller Vertrag sind getrennte Ebenen.

### Zahlungen

| Muster/Variante | Bestätigte Zahlung | Zusätzlich zu beachtender Kontext |
| --- | --- | --- |
| Wertgrünland Entwicklung | 890 ohne N-Düngung / 860 mit Festmist | EUR/ha/Jahr, alternative Varianten |
| Wertgrünland Erhaltung | 420 / 390 | EUR/ha/Jahr, alternative Varianten |
| Grünlandlebensräume Entwicklung | 860 / 830 | EUR/ha/Jahr, alternative Varianten |
| Grünlandlebensräume Erhaltung | 420 / 390 | EUR/ha/Jahr, alternative Varianten |
| Umwandlung | 2.730 / 2.700 | EUR/ha/Jahr, alternative Varianten |
| Hallig | Bewirtschaftungsentgelt 250; Mähzuschuss 170; Gänseduldung 130; Salzwiesen 450 | Eigene Bedingungen und Bezugsflächen; Salzwiesen als eigene Variante |
| Grünlandrastplätze | Mähweide 350; Standweide 320; Wahlfreiheit 320 | EUR/ha/Jahr, keine Addition der Varianten |
| Ackerrastplätze | Winterung 310; Sommerung 450 | EUR/ha/Jahr, eigene Fristen und Nutzungsbedingungen |
| Freiwillige Biotopgestaltung bei Grünlandrastplätzen | 40 EUR/ha Vertragsfläche **je vollem Prozent** betroffener Vertragsfläche | Kein von diesem Anteil unabhängiger pauschaler Hektarzuschlag |

Belege: jeweilige Kurzinfo S. 2, Hallig-Richtlinie S. 8–9 und Rastplätze-Richtlinie S. 5–7. Ökolandbauabzüge bleiben 250 EUR/ha/Jahr bei Wertgrünland, Grünlandlebensräumen und Umwandlung sowie 170 EUR/ha/Jahr beim Hallig-Bewirtschaftungsentgelt und bei Grünlandrastplätzen. Auf Ackerrastplätze wird kein solcher Abzug übertragen. Salzwiesenprämie und Ökolandbauförderung derselben Fläche sind ausgeschlossen.

Die Verweisung des Salzwiesenbausteins auf Voraussetzungen des Bewirtschaftungsbausteins belegt keine Addition zu **700 EUR/ha**. Mäh- und Gänsezuschuss bleiben Zuschläge mit eigenen Bedingungen; ihre Kombination mit der Salzwiesenprämie auf derselben Fläche bleibt ausgeschlossen. Die bestehende Zahlungsmodellierung wird erhalten.

### Hallig-Besatz: vollständig zeilenweise bestätigt

| Hallig | Mindestbesatz GVE/ha | Höchstbesatz GVE/ha |
| --- | ---: | ---: |
| Gröde | 0,28 | 0,7 |
| Hooge | 0,56 | 1,4 |
| Langeneß | 0,44 | 1,1 |
| Nordstrandischmoor | 0,36 | 0,9 |
| Oland | 0,60 | 1,5 |
| Südfall | 0,48 | 1,2 |
| Süderoog | 0,20 | 0,5 |

Beide Originaldarstellungen wurden visuell verglichen: Kurzinfo S. 3 und Richtlinie S. 4. Die Mindestbindung 01.06.–31.08. ist vom ungeklärten Ende der Höchstbindung getrennt. Der Pferde-/Ponyanteil bezieht sich auf höchstens 50 % der tatsächlichen **GVE-Besatzstärke**, nicht der Kopfzahl. Die sechs Umrechnungspositionen sind korrekt; sie begründen keine zusätzliche Haltungspflicht. Abweichungen mit notwendiger Zustimmung bleiben als solche erkennbar.

Bei Rastplätzen gelten im Standweidezweig beide Grenzen gleichzeitig: höchstens **4 RGV/ha** und höchstens **4 Tieräquivalente/ha**. Ein Tieräquivalent entspricht einem Rind, einem Pferd oder drei Mutterschafen einschließlich säugender Lämmer. Der vorhandene `head/ha`-Fakt ist durch genau diese Basis qualifiziert; daraus darf kein Limit von vier tatsächlichen Schafen gemacht werden. Beleg: Rastplätze-Richtlinie S. 3, Nr. 2.1.

### Weitere erhaltene Klassifikationsentscheidungen

Wildvögel sind Naturschutzziele, keine Nutzgeflügelhaltung. Allgemein benannte Rinder bleiben CAPRI CATT/Eurostat A2000 und werden nicht in unbelegte Produktionsrichtungen DCOW/OCAT aufgeteilt. Duldungsfakten tragen keine aktive Bewirtschaftungsaktion. Erlaubte Mähweidenutzung bleibt Erlaubnis.

Ein vermeintlicher Fehler „ungemähter Anteil als gemähter Anteil“ ist hier nicht nachgewiesen: Die 105 Auflagentexte enthalten keine solche ungemähte Anteilsvorgabe. Der Halligbestand bildet den tatsächlich geregelten **Höchstanteil von 50 % Mahdfläche** korrekt ab. Die Prüfung aller zwölf bestehenden `action:mow`-Normalisierungen ergab keine entsprechende Umkehrung.

Das lokale Bezugsmodell definiert `convert_grassland` ausdrücklich als Grünland umbrechen oder umwandeln. Der englische Identifier allein ist deshalb kein Grund, das Rastplatz-Umbruchverbot umzucodieren. Ein belegter Verzicht auf Stickstoffdüngung wird nicht zu einem Verbot sämtlicher Düngemittel erweitert; PK-Düngung bleibt in den jeweiligen Originalbedingungen berücksichtigt.

## 6. Bewusst unvollständige Formalisierung und tatsächliche Grenzen

Alle fünf Maßnahmen behalten `extraction_status: partial`. Ein korrekt zitierter Resttext ist nicht vollständig ausführbare Logik. Insbesondere bleiben zahlreiche Verwaltungs-, Beratungs-, Kulissen-, Unternehmens-, Sanktions- und Einzelfallentscheidungen quellennah, aber nicht vollständig formalisiert. Aus keiner Prüfung folgt eine Förderentscheidung für einen konkreten Betrieb.

Die Ansaatfrist 15.05. samt bedingter Spätansaat sowie die Mahdvorgaben im zweiten Entwicklungsjahr besitzen keinen mit der Weideausnahme vergleichbaren hart widersprechenden Alternativbaum. Ihre belegten Bedingungen sind in `conditional`, `scope`, Quellentext und Abdeckungsnotiz erhalten. Diese bewusst partielle Formalisierung wurde nicht durch neue, scheinbar vollständige Ausführungslogik ersetzt. Auch weitere redaktionell angeschnittene Einleitungen/Folgesätze mit vollständig erhaltener fachlicher Kernaussage wurden nicht pauschal umgebaut.

Nicht geprüft beziehungsweise nicht verfügbar sind individuelle Verträge, konkrete betriebliche Flächenabgrenzungen, Beratungsergebnisse, Zustimmungen, aktuelle Einzelfallkulissen und eine behördliche Auflösung der dokumentierten Widersprüche. Externe Rechtsgrundlagen wurden nicht vollständig eigenständig juristisch neu geprüft. Der vorhandene Bestand wurde gegen die zehn benannten Originale geprüft; es ist keine vollständige Neuerschließung aller SH-Förderprogramme oder jedes denkbaren Vollzugssachverhalts.

## 7. Tests, Ausgangsfehler und Unverändertheit

Die vollständigen Befehle, Laufresultate und Fehlerkennungen stehen in [validation.json](audits/sh-vns-2026-10-30/validation.json). Die bestehenden Tests und Validatoren wurden **nicht abgeschwächt oder verändert**.

- Vor Änderungen bestanden die zehn bestehenden SH-Tests. Die neu geschriebenen Regressionen wurden zusätzlich gegen den unveränderten Datenstand ausgeführt und schlugen bei den bestätigten Fehlern erwartungsgemäß fehl. Die Gegenprobe für die beiden zutreffenden G221-Fälle und die unabhängigen Mahdzweige bestand bereits vorher.
- Nach Änderungen bestehen alle **15 Python-SH-Tests** (zehn bestehende, fünf neue) sowie **neun JavaScript-Regelbaumtests**. Letztere verwenden die tatsächliche `evaluateAst()`-Implementierung und prüfen auch unbekannten Ausnahmestatus, fehlende Abfuhr und Ausnahme ohne Nutzung.
- Die zusätzliche fokussierte Sammlung mit **120 Tests** wurde vor und nach Änderungen ausgeführt. Zwei Fehler bestehen bereits im Ausgangsstand: `test_current_inventory_covers_every_source_and_measure` (pauschale Annahme über sämtliche Dokumentprüfstände) und `test_complete_coverage_vocabularies_and_linked_facets_validate` (bestehende Abweichung/Reihenfolge zwischen gespeichertem und generiertem Vokabular). Die Schlussprüfung enthält dieselben Fehlerkennungen und Fehlermeldungen; neue Fehler sind nicht hinzugekommen. Die Ausgangsfehler werden nicht außerhalb des SH-Auftrags repariert. Ein optionaler Schema-Test war in dieser Sammlung mangels standardmäßig installierter Entwicklungsabhängigkeit übersprungen; die unabhängige nachfolgende Schema-Prüfung prüft den tatsächlich projizierten Gesamtkatalog.
- Das unveränderte JSON-Schema wurde mit einem temporär installierten Prüfer auf den über `tools.build_catalog.load_catalogue()` tatsächlich projizierten Gesamtkatalog **vorher und nachher** angewandt. Beide Stände ergeben dieselben **97 Schemafehler außerhalb SH**: fünf Meldungen wegen doppelter Quellenreferenzen im Hamburger Saatqualitätsbestand und 92 Meldungen wegen `fact_id: null` in Thüringer Klassifikationsaussagen. Fehlerkennungen und Meldungen stimmen überein; **keine neuen Schemafehler und keine SH-Schemafehler**. Keine Änderung am Projektschema oder an Abhängigkeiten im Repository.
- `python3 -m tools.build_catalog --check --verify-pdfs` wurde vor und nach Änderungen ausgeführt. Der vollständige Kataloglauf ist in diesem Export nicht grün: Es fehlen die ausdrücklich nur als Kontext exportierten `web/assets/animals/gobkit/manifest.json` und `web/assets/animals/quaternius/manifest.json`; daraus folgen zusätzlich unbekannte Legacy-Assets. Das sind unveränderte Ausgangs-/Exportfehler. Keine Ersatzmanifeste erfunden und keine Validierungszweige ausgeschaltet. Ein erfolgreicher vollständiger Veröffentlichungsbuild wird nicht behauptet.
- Nach dem SCE-Vertrag bleibt dieser betroffene vollständige Katalogabschluss bis zur Bereitstellung der beiden genannten Originaldateien **mit C aktiviert** offen. Die unabhängige Datenprüfung und der gezielte Patch benötigen diese 3D-Manifeste nicht. Nicht ausgeführt wurden ein Browser-End-to-End-Lauf, WPF/Windows PowerShell, WebView2 oder die Anwendung des Patches auf dem Windows-Zielrechner.

Der Unverändertheitsnachweis vergleicht alle **756 Maßnahmendateien außerhalb SH** byteweise mit den Originalhashes des Requests und zusätzlich alle nicht zu SH gehörenden Objekte in den drei geänderten gemeinsamen JSON-Dateien. Alle stimmen überein. Die fünf SH-Maßnahmendateien, das Dokumentregister, die Anwendbarkeitsdatei, die globalen Taxonomien und vorhandenen Tests/Validatoren bleiben ebenfalls unverändert. Genauere Zähler und aggregierte Prüfsummen stehen in [unchanged-data.json](audits/sh-vns-2026-10-30/unchanged-data.json).

Alle von dieser Bearbeitung geschriebenen Textdateien und sämtliche Textzugriffe der Prüfscripte verwenden ausdrücklich UTF-8. Das SCE-Archiv enthält Daten-/Dokumentänderungen, Regressionstests, Bericht und Prüfmetadaten. Der zusätzliche JRC-Primärbeleg wird mit tatsächlicher Größe und SHA-256 über den Downloadvertrag bezogen; keine Programmoriginale werden ersetzt. Die vorhandene Request-Kompressionsvorgabe bleibt unverändert.

## 8. Gezielte Fortsetzung

Für die Quellenfragen werden die jeweils einschlägige individuelle Vertragsfassung oder eine amtliche Vollzugsklarstellung benötigt: drei Halligkonflikte, Bewässerung/Entwässerung sowie die zwei beschriebenen Flächen-/Parzellenabgrenzungen. Für einen vollständigen Katalogabschluss fehlen im SCE-Export die beiden genannten Originalmanifeste. Bis dahin bleiben diese Punkte ausdrücklich offen; sie sind keine durch den Patch gelösten Datenfehler.

Lokale Integrationsnotiz vom 30.10.2026: Der oben genannte JRC-Beleg wird aus dem bestehenden Quellenbestand wiederverwendet. Historische Abruf-/Testprotokolle bleiben unver?ndert. Siehe auch `SCHLESWIG_HOLSTEIN_VNS_GEGENPRUEFUNG_2026-10-30.md`.
