# MV FP 520 – unabhängige fachliche Zweitprüfung

**Stand: 11.12.2026 · Maßnahme `mv-2023-fp520-2023` · Richtlinie vom 14.12.2023**

## Ergebnis

Die vollständige Zweitprüfung bestätigt die vorhandene Erfassung im Wesentlichen. **Zwei eng begrenzte Fehler wurden korrigiert:** ein ausgelassenes Schwerekriterium im kategorischen Wetterereignis-Fakt und eine unbelegte jährliche Erscheinungsweise des externen Merkblatts. Es wurden keine weitere wesentliche Erfassungslücke, falsche Anteils-/Zahlungsschwelle, falsche Frist, falsche Kombination oder unzutreffende der fünf vorhandenen Klassifikationsaussagen festgestellt.

Alle nachfolgenden Zahlen werden aus den eindeutigen IDs der maschinenlesbaren Prüfliste `MV_FP520_ZWEITPRUEFUNG_2026-12-11.json` berechnet. Überschneidungen der Teilprüfungen erhöhen diese Zahlen nicht.

| Prüfgegenstand | Vorhanden | Vollständig geprüft | Ungeprüft |
|---|---:|---:|---:|
| Auflagen und Quellenkontexte | 117 | 117 | 0 |
| Strukturierte Fakten | 157 | 157 | 0 |
| Logische Regeln | 17 | 17 | 0 |
| Kombinationsbeziehungen | 25 | 25 | 0 |
| Klassifikationsaussagen | 5 | 5 | 0 |

Die Bewertung vor Korrektur lautet auf Requirement-Ebene: **97 bestätigt richtig, 18 vertretbare Modellierungsentscheidungen und 2 mit bestätigtem Fehler.** Beide Fehler sind korrigiert und unabhängig nachgeprüft. Keine nicht auflösbare Frage innerhalb des gelieferten Normtextes verhindert den Abschluss. Die unten genannten externen Grundlagen bleiben ausdrücklich offen.

## Quellen und Vorgehen

Maßgeblich waren ausschließlich die unveränderten Originalkomponenten:

- `doc-supp-mv-vielfaeltige-kulturen-2023-haupttext`: 15 physische Seiten;
- `doc-supp-mv-vielfaeltige-kulturen-2023-anlage-1`: eine Seite;
- `doc-supp-mv-vielfaeltige-kulturen-2023-anlage-2`: eine Seite.

Die 17-seitige Lesefassung wurde nicht als unabhängige zusätzliche Normquelle verwendet. Originalprüfsummen und Dateigrößen stehen im JSON-Bericht. Titel, Erlassdatum 14.12.2023, Veröffentlichung AmtsBl. M-V 2024 S. 60, Förderperiode und Wirkung 01.01.2023–31.12.2029 wurden getrennt geprüft. Daraus wird keine heute offene Antragsrunde abgeleitet.

Drei getrennte LLM-Teilprüfungen lasen zunächst jeweils den gesamten Haupttext und beide Anlagen und verfassten eigene Quellenübersichten, bevor sie den kanonischen Bestand verglichen. Anschließend wurden Kernbedingungen/Zahlung, Verwaltung/Sanktionen sowie Kombinationen/Klassifikationen vollständig abgeglichen. Der zentrale Prüfer las ebenfalls alle Quellseiten und prüfte zusätzlich die 17 Regelbäume und die produktiven Datenprojektionen. Frühere Auditbehauptungen, Tests und Qualitätsnotizen waren keine fachlichen Beweise.

Beide Tabellen wurden vollständig visuell geprüft. Die Korrekturstellen auf den Haupttextseiten 6 und 8 wurden zusätzlich unabhängig am Seitenbild nachgelesen. In beiden Richtungen wurde geprüft: Jede Datenbehauptung musste eine passende Quelle besitzen; jede relevante Quellenaussage musste im Datenbestand oder als begründet textgebundener Quellenkontext wiederzufinden sein.

## Bestätigte und korrigierte Befunde

### F01 – Schwere des Wetterereignisses im kategorischen Fakt

**ID:** `req-mv-fp520-2023-force-majeure-a` / `fact-mv-fp520-2023-force-majeure-a`.

**Quelle:** Haupttext, physische Seite 8, Nr. 6.13.2 Buchstabe a:

> schwere Naturkatastrophen oder schwere Wetterereignisse, die den Betrieb erheblich in Mitleidenschaft ziehen

In `subject.label` und `value` stand bisher „Schwere Naturkatastrophe oder Wetterereignis mit erheblicher Betriebsbetroffenheit“. Das zweite Schwerekriterium fehlte damit im eigenständig gespeicherten Kategorienwert. Beide Strings lauten jetzt **„Schwere Naturkatastrophe oder schweres Wetterereignis mit erheblicher Betriebsbetroffenheit“**. Das erhebliche Betroffensein des Betriebs bleibt als zusätzliche Voraussetzung erhalten.

Der originale Auflagentext, das Zitat, alle Belege und die Anker waren korrekt und wurden nicht geändert. Es handelt sich um eine kleine inhaltliche Präzisierung des strukturierten Faktenwerts, nicht um eine neue Fallgruppe höherer Gewalt.

### F02 – Jährliche Erscheinungsweise des Merkblatts unbelegt

**ID:** `req-mv-fp520-2023-conditionality` / `fact-mv-fp520-2023-conditionality`.

**Quelle:** Haupttext, physische Seite 6, Nr. 6.10 Satz 3:

> Die relevanten Standards sind im Merkblatt zu dieser Verwaltungsvorschrift aufgeführt, welches zur Antragstellung bekannt gegeben wird.

Die Quelle bezeichnet den Bekanntgabeanlass, legt jedoch keine jährliche Erscheinungsweise fest. Deshalb wurde „jährliches Merkblatt“ beziehungsweise „Jahresmerkblatt“ durch eine Formulierung mit **Bekanntgabe zur Antragstellung** oder „Merkblatt zu dieser Verwaltungsvorschrift“ ersetzt.

Die Korrektur betrifft die `scope.unresolved`-Notiz des Faktenwerts und fünf abhängige Wiederholungen: eine FP-520-Maßnahmen-Qualitätsnotiz, die ausdrücklich FP 520 betreffende Grenze in `classification_review.json`, zwei Felder des FP-520-Eintrags im bisherigen Aufnahmebericht-JSON und einen Satz im bisherigen Aufnahmebericht-Markdown. Andere Quellen-/Programmzeilen und deren Prüfstatus bleiben unverändert. Die Inhalte des nicht gelieferten Merkblatts wurden nicht ergänzt.

Beide Befunde enthalten im JSON-Bericht die vollständigen alten und neuen Feldwerte, kanonischen IDs, JSON-Pointer, Originalzitate, Seiten und Begründungen. Insgesamt wurden **acht kleine Feld-/Textkorrekturen** vorgenommen; zusätzlich wurde genau eine sachlich begründete FP-520-Qualitätsnotiz zur ausgeführten Zweitprüfung ergänzt.

## Bestätigte wichtige Grenzfälle

| Themenbereich | Geprüftes Ergebnis |
|---|---|
| Bezugsflächen | Produktive Ackerfläche des Betriebs in MV; Flächen außerhalb MV und nichtproduktive Flächen werden nicht in Kulturzahl-/Anteilsbezug hineingezogen. Die Formulierung mindestens 0,1 ha beantragter Ackerflächen wird nicht unbelegt zu einem Einzelparzellenminimum. |
| Hauptfrüchte | Jährlich mindestens fünf Arten; regulär 10–30 % je Art. Zusammenfassung kleiner Anteile nur bei mehr als fünf Arten **und** mindestens einer Unterschreitung, bis die Anteile nach 6.4 erreicht sind. |
| Leguminosen und übrige Anteile | Mindestens 10 % großkörnige Leguminosen einschließlich qualifizierter Gemenge; Überwiegen auf der Fläche mit Saatgutnachweis, ohne erfundene Gewichtseinheit. Getreide höchstens 66 %, Gemüse/Gartengewächse gemeinsam höchstens 30 %. |
| Folgefrucht | Über Winter mindestens bis einschließlich 15. Februar des Folgejahres; Dokumentation im Maßnahmetagebuch. Keine unbelegte Festlegung ausschließlich auf Zwischenfrucht statt Winterhauptfrucht. |
| Zahlung | 60 EUR je zuwendungsfähigem Hektar und Jahr, Berechnung mit gekennzeichneten Parzellen und zugehörigen Landschaftselementen. Entsprechende Absenkung nur bei **Erhöhung** des ÖR-2-Einheitsbetrags. Ablehnung bei unter 250 EUR/Jahr, nicht bei genau 250 EUR. |
| Flächenzugänge | Bewirtschaftung aller zusätzlichen Flächen von ihrer Zusatzförderung getrennt. Für Förderung: Voraussetzungen 4.1 **und** höchstens 20 % Zuwachs **und** mindestens zwei Restjahre. |
| Übertragung/Flurneuordnung | Gesamter Betriebsübergang wird nicht auf bloße Flächenübertragung erweitert. Zweijahresbedingung, Übernahmeantrag und Rückforderungsfolgen erhalten. Bei Flurneuordnung: Erfüllungsverhinderung **und** unmögliche Anpassung; qualifizierter Grund und verminderte Restzahlung bleiben enthalten. |
| Fristen und Nachweise | 15 **Werktage ab Handlungsfähigkeit** für höhere Gewalt. Tagebuchvorlage bis 31. März des Folgejahres nur nach Vor-Ort-Kontrolle im Antragsjahr **oder** behördlicher Anforderung. |
| Sanktionen | Nichtanmeldung über 3 % **oder** über 10 ha; Übererklärung über 3 % **oder** über 2 ha; Nullkürzung erst über 20 %. Denominatoren und Kulturgruppenbezug stimmen. Nach 15. Mai 1 % je **Kalendertag**; Ablehnung nach 31. Mai. Sanktionsausnahme nach 8.2.6 ist keine pauschale Rückforderungsbefreiung. |

Die 18 vertretbaren Entscheidungen sind in den einzelnen Requirement-Zeilen begründet. Dazu gehören die Erhaltung reiner Rechts-/Quellenkontexte, textgebundene Verwaltungsfolgen, die separate Dokumentationspflicht der Folgefrucht, vollständig verankerte Institutionenlisten sowie die FP-520-Selbstzeile. Ein unvollständig in einen Regelbaum zerlegter, aber eindeutig bedingter Textfakt wird nicht als automatisch entscheidbare Förderung ausgegeben.

## Kombinationen und Klassifikationen

**Alle 26 Tabellenzeilen sind abgedeckt.** Anlage 1 enthält Ja für FP 533 und FP 523, 13 Nein-Zeilen sowie die Strichfolge bei FP 520 selbst. Diese Selbstzeile bleibt Quellenkontext ohne künstlichen Faktenwert oder Selbstrelation. Anlage 2 enthält Ja für ÖR 2, 3, 6 und 7 und Nein für ÖR 1a–1d, 4 und 5. Gedrucktes Nein wird auch bei sachlich anderen Flächentypen erhalten; es wird nicht eigenmächtig in N/A umgedeutet.

Alle 25 Beziehungen behalten `scope=same_area`. Weder erlaubte noch ausgeschlossene Kombinationen werden zu allgemeinen Aussagen über die Teilnahme des ganzen Betriebs auf verschiedenen Flächen erweitert. Die Ja-Zeilen belegen keinen erfundenen summierten Prämiensatz.

Die fünf Klassifikationen wurden gegen Primärdefinition und Aussagekontext geprüft. JRC R14 betrifft verschiedene Hauptfruchtarten im selben Betrieb und Jahr; R121 den geforderten Anbau stickstoffbindender Pflanzen beziehungsweise Eiweißpflanzen. Daraus wird kein mehrjähriger Fruchtwechsel derselben Parzelle abgeleitet. JRC-CSP ARAB und CAPRI ARAB bleiben auf produktives Ackerland qualifiziert. CAPRI CERE bezeichnet den Berechnungsbezug der Getreideobergrenze und ist kein pauschal prägendes Fördermerkmal.

Die Definitionsfundstellen sind pro Assertion im JSON genannt: JRC133862, Tabelle 5 auf physischen Seiten 31–32; gelieferte JRC-CSP-Institutscodeliste; originaler CAPRI-HTML-Snapshot, Tabelle 1, Zeilen ARAB/CERE. Alle fünf Assertions bleiben **`proposed` / `human:not_reviewed`**. Breitere Leguminosen-/Gemüsegruppen erhalten keine unbelegt engeren Ersatzklassen.

## Datenprojektionen und Geltung

Die tatsächlichen Funktionen `load_catalogue`, `build_fact_search_index` und `build_relational_projection` wurden geprüft; Katalog-/Relationsprojektion wurde im Speicher ausgeführt. Alle 157 Fakten sind enthalten: **114 bedingte und 43 unmittelbar anwendbare Bezüge**. Alle 76 ausdrücklich als `conditional` gespeicherten Fakten bleiben bedingt. Die 17 Regeln mit 77 AST-Knoten und 51 Faktenpositionen erhalten Zweige, UND/ODER und Negation.

Die bedingte Tagebuchvorlage, die ÖR-2-Absenkung, die Bagatellablehnung, die Gruppierungsmöglichkeit und die Sanktionsausnahmen werden als bedingt projiziert. Der reguläre Hauptfrucht-Mindestanteil behält seine ausdrücklich verknüpfte Gruppierungsausnahme. Objektgebundene Dokumentations-/Änderungsmitteilungspflichten behalten ihren Wortlaut und ihren vorhandenen Kontext. Es wurde kein konkreter Verlust gefunden, der eine allgemeine Werkzeugänderung erfordert.

**Die Browseroberfläche wurde nicht ausgeführt:** Frontend-Dateien sind in diesem Export nicht enthalten. Die Prüfung umfasst die gelieferten produktiven Python-Projektionen und ihre ausgegebenen Geltungs-/Kontextdaten; eine visuelle Browserabnahme wird nicht behauptet.

## Validierung und Bestandserhaltung

- **66 bestehende Tests bestanden**, keine fehlgeschlagen: Quellenreferenzen, PDFs, Applicability, kompakte Fakten, Faktensuche, relationale Projektion und Faktenanker.
- Alle **137 Anker mit 3.236 Wortpositionen** erneut mit Originaltext und Originalkoordinaten abgeglichen: keine Abweichung. Zitate und Spannen bleiben unverändert.
- Das vorhandene Werkzeug für lange/vermischte Auflagen prüfte alle 117 Einträge. Ein Verdacht am originalen Schluss-„und“ von Nr. 4.1 c wurde fachlich verworfen: Nr. 4.1 d ist separat vollständig vorhanden; der gemeinsame Einleitungssatz bleibt erhalten. Keine erzwungene Kürzung zur Unterdrückung des Signals.
- `tools.build_catalog --check --verify-pdfs` wurde vor und nach den Korrekturen ausgeführt. Beide Läufe enden mit denselben **21 Altfehlern** zu zwei fehlenden gobkit-/quaternius-Manifesten und abhängigen Tierassets. Keine neue Meldung.
- Vollständige JSON-Schemaprüfung: **97 Meldungen im Ausgangsstand und 97 identische Meldungen am Ende**. Fünf betreffen doppelte Quellenreferenzen einer alten HH-Auflage, 92 `fact_id:null` in alten TH-Klassifikationen. Null neue oder aufgelöste Schemafehler; kein globaler Nullfehlerstatus behauptet.
- Der unabhängige Nachprüfer verglich alle **1.364 exportierten Projektdateien** mit dem ursprünglichen ZIP: genau fünf bestehende Dateien geändert. Die beiden neuen Prüfberichte kommen hinzu. Alle **265 vorhandenen PDFs** sowie Anker, Relations, Applicability und Klassifikationsaussagen bleiben bytegleich. Keine fremden Requirement-Datensätze oder Maßnahmen geändert.

Es gab keine Code-/Schemaänderung und daher keine zusätzlichen Implementierungstests. Windows/WPF/PowerShell/WebView2, ein Browserlauf und der tatsächliche SCE-Import auf dem Endnutzerrechner wurden nicht ausgeführt. Keine Commits, Tags oder Veröffentlichungen.

## Grenzen und Vollständigkeit

Der gesamte gelieferte Normtext ist geprüft: **94 nummerierte Haupttextabschnitte, davon 75 inhaltliche Abschnitte und 19 reine Überschriften**, sowie beide vollständigen Tabellen. Nichtoperative Überschriften, das Inhaltsverzeichnis und doppelte Fundstellen erzeugen keine künstlichen neuen Auflagen. Die maschinenlesbare Liste verknüpft jeden geprüften Datensatz mit Facts/Rules, physischen Seiten und Ergebnis; Beziehungen und Assertions sind ausdrücklich einzeln aufgeführt.

Offen bleiben das **zur Antragstellung bekannt gegebene Merkblatt** mit näheren Standards, der unveröffentlichte Sanktionserlass, ausdrücklich referenzierte externe Rechtsinhalte und behördliche Einzelfallentscheidungen. Die Quelle enthält weder eine konkrete Kulturartenliste noch eine Gewichts-/Kornzahlvorgabe für den Saatgutnachweis. Diese Grenzen sind keine behaupteten Auslassungen des gelieferten Richtlinientextes. `extraction_status` bleibt **`partial`**; die fachliche Zweitprüfung ist keine menschliche oder behördliche Freigabe und keine Förderzusage.

### Quelle-zu-Daten-Zuordnung des Haupttexts

In der folgenden Tabelle ist bei den IDs jeweils das Präfix `req-mv-fp520-2023-` ergänzt zu denken. Vollständige IDs, Unterabschnitte, Befunde und Fakten-/Regelverknüpfungen stehen im JSON. Seiten zählen physisch ab der ersten PDF-Seite.

| Abschnitt | PDF-Seite(n) | Geprüfte Requirement-IDs ohne gemeinsames Präfix |
|---|---|---|
| 1.1 | 2 | `purpose` |
| 1.2 | 2, 3 | `legal-bases` |
| 1.3 | 3 | `no-entitlement` |
| 2.1 | 3, 5 | `funding-object`, `crop-count`, `legume-share` |
| 2.2 | 3, 5 | `nonproductive-exclusion` |
| 3 | 3 | `recipient` |
| 4.1 | 4 | `conventional`, `productive`, `minimum-area`, `mv-location` |
| 4.2 | 4 | `early-start` |
| 5.1 | 4 | `funding-form` |
| 5.2 | 4 | `payment-rate` |
| 5.3 | 4 | `payment-parcels` |
| 5.4 | 4 | `combination-basis` |
| 5.5 | 4, 5 | `oer2-adjustment` |
| 5.6 | 3, 5 | `nonproductive-exclusion`, `incompatible-other-area`, `incompatible-oer-area` |
| 5.7 | 5 | `minimum-grant` |
| 6.1 | 5 | `commitment` |
| 6.2 | 5 | `crop-count`, `area-denominator` |
| 6.3 | 5 | `area-denominator` |
| 6.4 | 5, 6 | `crop-shares` |
| 6.5 | 5, 6 | `legume-share`, `mixture-predominance` |
| 6.6 | 6 | `cereal-share` |
| 6.7 | 6 | `horticulture-share` |
| 6.8 | 5, 6 | `crop-shares` |
| 6.9 | 6 | `following-crop`, `following-crop-record`, `diary-source` |
| 6.10 | 6, 14 | `conditionality` |
| 6.11.1 | 6 | `accession-management`, `accession-funding` |
| 6.11.2 | 7 | `replace-commitment` |
| 6.11.3 | 7 | `other-changes` |
| 6.12.1 | 7 | `whole-farm-transfer` |
| 6.12.2 | 7 | `transfer-application` |
| 6.12.3 | 7 | `premature-end-recovery` |
| 6.12.4 | 7 | `land-consolidation-exception` |
| 6.12.5 | 7 | `land-rearrangement-reduction` |
| 6.13.1 | 8 | `force-majeure-framework` |
| 6.13.2 | 8 | `force-majeure-a`, `force-majeure-b`, `force-majeure-c`, `force-majeure-d`, `force-majeure-e`, `force-majeure-f` |
| 6.13.3 | 8 | `force-majeure-area` |
| 6.13.4 | 8 | `force-majeure-notice` |
| 6.14 | 8, 9 | `standards-adjustment`, `standards-notice-adjustment` |
| 7.1.1 | 9 | `initial-application-deadline` |
| 7.1.2 | 9 | `application-forms` |
| 7.2 | 9 | `authority-domestic`, `authority-outside-mv` |
| 7.3.1 | 9 | `annual-payment-timing` |
| 7.3.2 | 9 | `payment-application-deadline`, `payment-application-annex` |
| 7.3.3 | 10 | `payment-forms` |
| 7.3.4 | 10 | `missing-payment-application` |
| 7.3.5 | 10 | `diary-submission` |
| 7.4.1 | 10 | `proof-of-use` |
| 7.4.2 | 10 | `diary-sample-check` |
| 7.4.3 | 10 | `diary-detailed-check` |
| 7.5 | 10 | `administrative-law` |
| 7.6.1 | 10, 11 | `audit-rights` |
| 7.6.2 | 11 | `audit-successors` |
| 8.1.1 | 11 | `administrative-controls` |
| 8.1.2 | 11 | `annual-control-sample` |
| 8.1.3 | 11 | `retain-documents` |
| 8.2.1 | 12 | `undeclared-area-sanction` |
| 8.2.2.1 | 12 | `overdeclaration-sanction` |
| 8.2.2.2 | 12 | `overdeclaration-zero` |
| 8.2.2.3 | 12 | `sanction-crop-group` |
| 8.2.3.1 | 13 | `other-noncompliance` |
| 8.2.3.2 | 13 | `sanction-criteria` |
| 8.2.3.3 | 13 | `sanction-severity` |
| 8.2.3.4 | 13 | `sanction-extent` |
| 8.2.3.5 | 13 | `sanction-duration` |
| 8.2.3.6 | 13 | `sanction-frequency` |
| 8.2.3.7 | 13 | `serious-breach`, `unreachable-target` |
| 8.2.3.8 | 13 | `false-evidence` |
| 8.2.3.9 | 14 | `unpublished-sanction-order` |
| 8.2.4.1 | 14 | `late-payment-application` |
| 8.2.4.2 | 14 | `payment-application-cutoff` |
| 8.2.5 | 14 | `sanction-order` |
| 8.2.6 | 14 | `sanction-force-majeure` |
| 8.2.7 | 15 | `conditionality-calculation` |
| 9 | 15 | `annex-integral` |
| 10 | 15 | `validity` |
