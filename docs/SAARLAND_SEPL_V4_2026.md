# Saarland SEPL V4 – Ergänzung der Verfahren 421, 422, 423 und 427

Stand der Bearbeitung: **28.10.2026**. Verwendete Fachquelle: ausschließlich `sources/pdf/doc-sl-sepl-2023-2027-v4.pdf`, **Version 4.0, Änderungsstand 24.06.2026**. Die Titelseite, Fachkapitelcodes und physischen Seiten wurden am bereitgestellten PDF kontrolliert. Der bestehende Hinweis auf die technisch textrestaurierte Arbeitsfassung bleibt erhalten; es wurde keine neue amtliche Fassung behauptet oder eingemischt.

## Ergebnis und Umfang

Vier bislang fehlende Maßnahmen sind ergänzt. Sie bestehen jeweils aus einem Datensatz; Vegetationstypen, Gemenge, Zahlungsalternativen und Verpflichtungsbeginne erzeugen keine zusätzlichen Maßnahmen.

| Code | Verfahren | Daten-ID | Physische Fachseiten |
|---|---|---|---|
| 421 | Artenreiche Kulturlandschaft | `sl-2023-akul-2026` | 105–112 |
| 422 | Blühflächen zum mehrjährigen Bestand | `sl-2023-mblueh-2026` | 113–119 |
| 423 | Förderung großkörniger Leguminosen | `sl-2023-legu-2026` | 120–124 |
| 427 | Natura-2000-Ausgleichszahlungen | `sl-2023-n2k-2026` | 148–154 |

Die Ergänzung enthält **141 Anforderungen, 271 strukturierte Fakten, 35 Regeln, 77 daraus abgeleitete numerische/zeitliche Facetten, 8 Zahlungsalternativen, 59 Beziehungen, 226 neue Quellenannotationen und 24 Klassifikationsassertions**. Die 141 expliziten Anwendbarkeitszuordnungen betreffen ausschließlich die vier neuen Maßnahmen. Gemeinsame Regeln sind als solche verknüpft; Kombinierbarkeit wird nicht als Vererbung von Auflagen behandelt.

Die bestehenden Maßnahmen 424–426 bleiben byteidentisch. Ihre IDs dienen gegebenenfalls als unveränderte Kombinationspartner. Andere Länder, 428, LEADER und Investitionsprogramme werden nicht ergänzt. In den gemeinsamen Bestimmungen gelesene Investitionsregeln werden nur zur Abgrenzung dokumentiert.

## Prüfinventar und Quellenstatus

Das Quelleninventar wurde vor der Integration erstellt und anschließend mit den tatsächlichen Daten-IDs abgeglichen:

- [Prüfinventar](SAARLAND_SEPL_V4_PRUEFINVENTAR.md): **159 Inventarpunkte**, davon 139 geprüft, 12 unklar und 8 ungeprüft; zusätzlich 16 Klassifikationsentscheidungen.
- [Maschinenlesbarer Quellenabgleich](SAARLAND_SEPL_V4_QUELLENABGLEICH.json): alle Requirement-, Fact-, Rule-, Payment-, Relation-, Assertion- und Annotation-IDs, Seitenbezüge, Zuordnungsgründe und externe Abhängigkeiten.
- [Offene Fragen](SAARLAND_SEPL_V4_OFFENE_FRAGEN.md): elf Quellen-/Anwendbarkeitsfragen, zwei offene CAPRI-Kontexte und weitere ausdrücklich referenzierte externe Unterlagen.
- [Prüfergebnisse](SAARLAND_SEPL_V4_PRUEFERGEBNISSE.json): tatsächliche Testresultate, vorhandene Abfragen, Schema- und Bytevergleich einschließlich Bestandsfehlern.

**Geprüft** heißt, dass Aussage und Zuordnung gegen die gelieferten Quellbytes kontrolliert wurden. **Unklar** heißt, dass ein gelesener Wortlaut, Quellenkonflikt oder Eintritt einer Bedingung nicht abschließend aufgelöst ist. **Ungeprüft** betrifft fehlende externe Volltexte, Anlagen oder individuelle Belege. Die Status beziehen sich auf den bezeichneten Gegenstand: Ein geprüfter Verweis macht seinen externen Volltext nicht geprüft. Die menschlichen Reviewfelder bleiben `not_reviewed`, die vier Maßnahmen `extraction_status: partial`.

Textlich gelesen wurden S.8–17, 74–124, 148–154 und 250–255. Tatsächlich visuell geprüft wurden **S.1, 8–17, 77–78, 108, 110, 117, 120, 148, 152 und 250–255**. Die Kombinationstabellen auf S.77/78 wurden mit Köpfen, Legende und Originalzellen kontrolliert. Alle zweispaltigen Ortslisten auf S.9–16 wurden ebenfalls als Bilder gelesen: Die beiden Seitenhälften sind getrennte Listenfortsetzungen, umbrochene Zellen keine zusätzlichen Gemeinden. Frühere Prüfungen zu 424–426 werden beibehalten, aber nicht als neue Prüfung dieses Auftrags ausgegeben.

Die ausdrücklichen Bezüge wurden bis zu den gemeinsamen Bestimmungen **4.1.1, S.74–82**, den subsidiären Bestimmungen **4.1.2, S.83–104**, dem darin referenzierten **Kapitel 1.2, S.8–17**, sowie den Anlagenankündigungen und Übergangsseiten **250–255** verfolgt. Kapitel 1.2 stellt die Ortsliste vor die Karte, den Durchführungsort vor den Antragstellersitz und erlaubt maßnahmenspezifische Abweichungen in 4.2. Daraus werden keine ungeprüften Gemeinde-IDs oder zusätzlichen allgemeinen Gebietsvoraussetzungen erzeugt.

Die auf S.250/251 angekündigten Kontrollbestätigungs-, Evaluatoren- und Prämienkalkulationsanlagen sind **nicht in der 255-seitigen Datei enthalten**. Die folgenden Seiten betreffen Übergang und Kontakt. Die Fachkapitelprämien sind geprüft; die angekündigten Gutachten selbst bleiben ungeprüft.

## Wesentliche fachliche Entscheidungen

### 421 und 422

421 erhält die Pflichtkomponenten mit zwei mindestens 3 m breiten Rotkleerandstreifen, zwei mindestens 6 m breiten Blühstreifen und einem mindestens 3 m breiten Sonnenblumen-Lichtacker. Die Mindestbreite und Mindestlänge von jeweils 21 m sowie 0,5 ha Mindestfläche gelten nebeneinander. Optionale Gras-, Schon- und Offenbereiche bleiben bedingt. Richtanteile von ungefähr 57/14/25 Prozent werden nicht zu exakten allgemeinen Quoten. Die Neuansaat-Ausnahme mit Behördenzustimmung betrifft nur die wendende Bodenbearbeitung der Blühstreifen; sie wird nicht auf Mahd und Mulchen übertragen. Quellen: S.106, 108–110; Inventar I421-07 und I421-14–24.

Bei 421 gelten 850 bzw. mit ÖR1a 350 EUR/ha/Jahr, bei 422 767 bzw. 267 EUR/ha/Jahr. Diese Beträge ersetzen einander. Die jährlichen Einstiegsgrenzen von 250 bzw. 267 EUR sind keine Hektarsätze. Die 25-Prozent- und 5-ha-Grenzen samt Übernahmeausnahme bleiben erhalten. Die zusätzliche 1-ha-Regel bei 422 begrenzt die bezahlte Fläche eines größeren Schlages; sie verbietet nicht den größeren Schlag insgesamt und wird nicht von der Übernahmeausnahme erfasst. Quellen: S.106–107, 115–116; Inventar I421-06/11/12 und I422-07/12/13.

421 verbietet die Düngung insgesamt, den Pflanzenschutz ausdrücklich chemisch-synthetisch. 422 verbietet sämtliche Pflanzenschutzmittel, bei Düngemitteln ausdrücklich die stickstoffhaltigen. Die Anlagefrist 30.04. bei 421, Einsaatfrist 31.05. des ersten Jahres bei 422 und jährliche Antragstellung zum 15.05. bleiben getrennt. Bei 422 sind Saatgutetikett **oder** Rechnung alternative Nachweise. Quellen: S.108–111, 117–118; Inventar I421-20/21/28 und I422-15/17/21/26.

Offen bleiben die 5-/3-m-Angaben für den Offenbereich und die Beziehung zwischen 10–12 kg/ha und halber Saatstärke bei 421. Bei 422 stehen ÖR2-Ausschluss im Fachtext und X in der Matrix nebeneinander. Fehlerhafte interne Verweise zur Ökosaat werden nicht stillschweigend korrigiert. Diese Konflikte sind im Datenstand und in den offenen Fragen sichtbar.

### 423

29 EUR/ha/Jahr beziehen sich auf die gesamte förderfähige Ackerfläche des Betriebs, nicht allein auf Leguminosenschläge. Unproduktive GLÖZ-8-Flächen sind von der Prämienzahlung ausgeschlossen. Die jährlichen Anforderungen umfassen mindestens fünf Hauptfruchtarten, jeweils 10–30 Prozent, mindestens 10 Prozent großkörnige Leguminosen sowie mindestens 50 Prozent Leguminosen im Gemenge; Getreide- und Raufuttergemenge-Obergrenzen sind keine Anbaupflichten. Anteile im Gemenge sind zu dokumentieren. Quellen: S.120–123; Inventar L03, L14–22.

Die ÖR2-Teilnahme ist optional, ihre Voraussetzungen gelten nach dem SEPL dennoch zusätzlich. Die RLP-Flächenausnahme und der Zustimmungsvorbehalt aus 4.1.1.12 werden ausschließlich 423 zugeordnet. Die Zustimmung selbst ist nicht belegt. Ministerielle Artenliste und vollständige externe ÖR2-/GAK-Regeln bleiben ungeprüft. Die konkrete Staffel fünf/vier/drei Jahre und die ausdrücklich genannten vorzeitigen Beginnjahre 2023, 2025, 2026, 2027 sind erhalten; 2024 wird nicht ergänzt. Quellen: S.80–81, 121–123; Inventar L08/11/12/18 und G16.

### 427

427 ist eine jährliche Förderung von Acker oder Grünland in der belegten saarländischen Gebietskulisse. Natura 2000 und entsprechend qualifizierte nationale Schutzgebiete bleiben Alternativen. Es gilt weder eine übertragene AUKM-Laufzeit noch eine allgemeine Betriebssitz-Saarland-Voraussetzung. Die Förderung liegt außerhalb GAK; das allgemeine Verbot vorzeitigen Vorhabensbeginns ist ausdrücklich ausgenommen. Quellen: S.148–153; Inventar N02/05/09/10/14/21.

200, 150 und 125 EUR/ha/Jahr bleiben alternative Zahlbeträge mit ihren Bedingungen. Der 125-EUR-Satz mit ÖR4 setzt die entsprechende GAP-SP-Änderung voraus; deren Wirksamkeit wird nicht behauptet. Mehrfachkombinationen behalten die allgemeine Abzugsregel und den Vorrang der GAP-SP-Tabelle; daraus wird keine automatische Summe von Partnerprämien erzeugt. Die jährliche Bagatellgrenze von 150 EUR bleibt vom 150-EUR-Hektarsatz getrennt. Quellen: S.78, 150–152; Inventar N07/08/13/16 und G09.

Die Pufferformel lautet Fläche/Umfang × 3,33; sie wird nicht als feste Breite von 3,33 m modelliert. Schlagbezug und Gebietsgrenzen bleiben Bedingungen. Art und Datum sämtlicher Bewirtschaftungsmaßnahmen sind aufzuzeichnen und auf Verlangen vorzulegen. Gebietspläne und konkrete Nutzungsbeschränkungen fehlen; Beispiele im SEPL begründen deshalb keine allgemeinen Dünge-, Pflanzenschutz-, Mahd- oder Beweidungsverbote. Quellen: S.149/151/153–154; Inventar N03/04/11/12/19/24.

### Gemeinsame Regeln und Anwendbarkeit

Die subsidiären Bestimmungen 4.1.2 werden unter dem ausdrücklichen Vorrang der fachlichen Regeln angewandt. Bei der Abtretungsausnahme sind Behördenzustimmung **und** unbedrohter Förderzweck notwendig. Ein getrenntes Buchführungssystem **oder** geeigneter Code sind Alternativen. Aufbewahrung für die einschlägige Zweckbindung, mindestens fünf Jahre nach Verwendungsnachweis **und** mindestens bis 31.12.2032 sowie gegebenenfalls längere gesetzliche oder bescheidliche Fristen bleiben nebeneinander bestehen. Der Festbetragsfall lässt den Nachweis tatsächlicher Ausgaben entfallen, nicht die im Bescheid vorgesehenen Festbetragsbelege. Quellen: S.83/86/97/99–100; Inventar C01/05/13–15.

Ausgabenbezogene Vergabeschwellen, 95-Prozent-Auszahlung, 12-jährige Investitionsbindung und allgemeine Haushaltszeitfenster werden nicht zu neuen allgemeinen Flächenauflagen. Die 60-Tage-Sollfrist für einen Rückforderungsbescheid bleibt Behördenkontext; der mögliche dreijährige Förderausschluss bleibt bedingt. Quellen: S.83–104; Inventar C03/04/06/08–10/17/18. Begründete Nichtzuordnung ist im Inventar ausdrücklich erfasst.

## Klassifikationen

Alle vier Projekttaxonomien wurden je Maßnahme anhand der exportierten Definitionen geprüft. 14 der 16 Entscheidungen sind geprüft, zwei CAPRI-Teilzuordnungen unklar. Die 24 positiven Assertions haben konkrete Requirement-/Fact- und Quellenbezüge sowie explizite Anwendbarkeit. Die Taxonomiedefinitionen selbst wurden nicht geändert.

| Verfahren | Positive Zuordnungen | Wesentliche Begrenzung |
|---|---|---|
| 421 | CAPRI/CSP ARAB; JRC L211, L21X, F11X, P2X, S13, Z13 | Grasstreifen optional; S13 konkret für Blühstreifen; Z13 nur invasive Arten. Habitatansaaten erzeugen keine Erwerbskultur-/Tierhaltungsklassen. |
| 422 | CAPRI/CSP ARAB; JRC L211, F1X, P21X, Z13 | N-haltige Düngung von vollständigem PSM-Verbot getrennt; keine absolute Bodenbearbeitungssperre aus der Soll-Formulierung. |
| 423 | CAPRI/CSP ARAB; JRC R14, R121, R15 | Jährliche Kulturvielfalt ist keine zeitliche Fruchtfolge; R15 nur Gemengefall. CAPRI PULS/SOYA mangels Artenabgrenzung nicht behauptet. |
| 427 | CAPRI ARAB; CSP ARAB/GRAS; JRC Z17 | Nutzungsalternativen bleiben alternativ; Z17 nur Natura-2000-Teilkulisse. CAPRI GRAS erfordert einen hier nicht allgemein belegten Dauergrünlandstatus. |

Die F-/P-Klassen sind definierte taxonomische Teilklassifikationen. Ihre Definitionsgrenzen verändern weder die Quellverbote noch Fördervoraussetzungen. Keine Maßnahme erhält eine Eurostat-Tierhaltungsklasse aus bloßen Zielarten. Die vollständigen Definitionstitel, JSON-Pfade, Assertion-IDs und Nichtzuordnungen stehen im Quellenabgleich.

## Durchgeführte Prüfungen und Grenzen

| Prüfung | Tatsächliches Ergebnis |
|---|---|
| Neue fachliche Python-Regressionen `test_sl_sepl_v4_*.py` | **61/61 bestanden**, keine übersprungen: 13 für 421/422, 27 für 423/427, 11 Klassifikation, 10 gemeinsame Regeln/Integration. |
| Bestehende Saarland-Regressionen `test_sl_*_2026.py` | **36/36 bestanden**, wie vor der Änderung. |
| Neue JavaScript-Regression `sl-sepl-v4-semantics.test.mjs` | **3/3 bestanden**: Verbotsrekonstruktion ohne Quelltext, UND-Bedingung der Abtretungsausnahme, korrekte Hektar-/Jahresdarstellung der acht Zahlbeträge. |
| Bestehende JS-Dateien `semantic-view`, `requirement-scope`, `combination-conditions` | **20/20 bestanden**, keine übersprungen. |
| 20 bestehende Python-Module zu Klassifikation, Anwendbarkeit, Fakten, Quellen, Projektion und Taxonomien | **250 ausgeführt: 246 bestanden, 3 Assertion-Fehler, 1 Laufzeitfehler**. Alle vier Ursachen nachweislich im Ausgangsbestand vorhanden; siehe unten. |
| Bestehendes `query-model.test.mjs` | **19 ausgeführt: 17 bestanden, 2 fehlgeschlagen**, da die veröffentlichte `web/data/query-projection.json` im Export fehlt. Dies sind fehlgeschlagene Ausführungen, keine bestandenen oder still übersprungenen Tests. |
| Vorhandene Query-Compiler gegen aktuelle SQLite-Projektion | **3/3 geprüfte Erwartungen erfüllt**, Quellen-Evidence erreichbar, `foreign_key_check` leer, `integrity_check=ok`. |
| `python3 -m tools.build_catalog --check --verify-pdfs` | **Exit 1**, exakt dieselben 21 Assetmeldungen wie im unveränderten Export; keine zusätzlichen Katalogmeldungen. |
| Regulärer Build `python3 -m tools.build_catalog --verify-pdfs` | **Exit 1 vor der Veröffentlichung**, blockiert durch dieselben 21 Assetmeldungen. Keine Web-Ausgabedateien erzeugt. |
| Vollständiges JSON Schema, Original gegenüber Ergänzung | **92 vorher / 92 nachher**, exakt gleiche Pfade, Meldungen, Schemastellen und betroffene alte IDs. **0 neue Schemafehler**. |
| Schema der neuen Objekte separat | **0 Fehler** für vier Maßnahmen, 141 Anforderungen, 271 Fakten, 35 Regeln, 59 Beziehungen, 226 Annotationen, 24 Assertions, zwei offene Kontexte, zwei Gruppen und 141 Zuordnungen. |
| Klassifikations-/Anwendbarkeitsvalidatoren | `validate_classification_assertions`, `validate_classification_context_index`, `validate_classification_review`, `validate_applicability`: jeweils **0 Fehler**. |

Die vorhandene Abfragestrecke `createQueryState` → `compileQuery`/`compileEvidenceQuery` wurde unverändert gegen eine aus dem aktuellen Katalog erstellte Projektion außerhalb von `project/` verwendet. Innerhalb der vier neuen Verfahren liefert die Suche nach Tätigkeit `fertilise` mit Modalität `prohibition` genau **421 und 422**; die CSP-Klasse `ARAB` liefert alle vier einschließlich der bedingten Ackeroption bei 427. Die engere Abfrage `ARAB` + `eligible_land_use` + `condition` liefert 421 und 422. SQL, Parameter, IDs, Evidence und Projektionsfingerprint stehen im Prüfprotokoll. Dies ersetzt nicht die zwei blockierten Tests der veröffentlichten Web-Artefakte.

### Belegte Bestandsfehler

1. **92 Schemafehler** in schon vorhandenen Klassifikationsassertions mit `fact_id: null`, Indizes 6959–7077 des ursprünglichen Bestands von 7078 Assertions. Die rekonstruierte Baseline wurde aus 764 gegen die Exporthashes verifizierten kanonischen Originaldateien aufgebaut. Beide vollständigen Schemaläufe sind im Detail identisch. Der bestehende Schema-Regressionstest scheitert an diesen unveränderten Einträgen.
2. **Subject-Vokabular:** zwei Reihenfolgedifferenzen zwischen exportiertem Vokabular und Builder, bei den Actions `destroy_stubbles`/`drive_on_land` und Methods `starter_fertilisation`/`intensive_portion_grazing`. Die Inhalte je ID sind gleich. Der unveränderte Einzeltest scheitert ebenso gegen die Originaldaten.
3. **21 3D-Assetmeldungen:** zwei nicht exportierte Legacy-Manifeste (`gobkit`, `quaternius`) und 19 dadurch unbekannte Legacy-Assets. Katalogprüfung, regulärer Build und entsprechender bestehender Test sind dadurch blockiert. Der Fehlerbestand ist gegenüber der Baseline identisch.
4. **Eurostat-Quelle:** Der Offline-Taxonomiebau meldet `checksum mismatch: ifs-2020.pdf`; die Datei fehlt tatsächlich im Export. Der Loader benutzt diese Meldung auch für fehlende Dateien. Der unveränderte Einzeltest wurde mit denselben Originalinputs erneut als Fehler reproduziert.

Diese Bestandsprobleme werden nicht durch Änderungen an fremden Datensätzen, Quellen, Validatoren oder Tests verdeckt. Fehlende Dateien werden nicht ersetzt oder gelöscht.

### Nicht ausgeführte Prüfungen

Die vollständigen projektweiten Python-/npm-Suiten, Browser-/Webansichtstests und eine erfolgreiche Veröffentlichung des Webkatalogs wurden nicht als bestanden ausgegeben. Reale Browser-/Webansichtsprüfungen fehlen wegen der nicht vollständig exportierten Web-Abhängigkeiten und des blockierten Builds. Netzwerkabrufe externer Fördertexte, fehlender Anlagen, amtlicher Gebietsgeometrien und heutiger Antragsöffnungen wurden nicht durchgeführt. Windows-spezifische WPF-, PowerShell-5.1-, Shell-/Zwischenablage- und WebView2-Prüfungen wurden nicht ausgeführt.

## Byteerhaltung und SCE-Patch

Alle **1280 ursprünglich exportierten Dateien** wurden zu Beginn anhand tatsächlicher Größe und SHA-256 geprüft. Grundlage waren `request.json` und `SELECTION.jsonl`; nur exportierte Bytes waren bearbeitbare Originale. Die sechs gemeinsamen JSON-Dateien wurden um neue Objekte erweitert. Vorhandene Objektfolgen bleiben identische Präfixe; allein der Dokumentprüfeintrag zur SEPL-V4-PDF erhält zusätzlich belegte Seitenbereiche und eine erläuterte Reichweite. Die bisherige Quellen- und Reviewhistorie bleibt erhalten. README erhält einen gezielten Hinweis auf diese Ergänzung.

Alle ursprünglichen Maßnahmen, einschließlich 424–426, und die PDF sind byteidentisch. Der PDF-Hash lautet `c9047ee4d98cd44fe74a3ced3562122b129ff1661f54b103c63bc54e8a1d18fe`. Kein ursprünglicher Pfad fehlt; nicht exportierte Pfade bleiben unberührt. Autorenhilfen, Bilder, temporäre Projektionen, Abhängigkeiten und Cachedateien sind keine Patchnutzdaten.

Der Antwortpatch wird mit dem unveränderten `build_patch.py` außerhalb von `project/` erzeugt. Maßgeblich ist die tatsächliche Archiveinstellung in `request.json`: **7z / LZMA2 / Level 8**. Der Patch enthält vollständige geänderte Dateien, neue Maßnahmen und Tests, die Reviewdokumente sowie `summary.md`; keine Löschoperationen, Downloads, Ausführungshaken, Commits oder Pushes.

**Aus bestandenen Tests folgt kein Vollständigkeitsnachweis.** Der Quellenabgleich beschreibt den tatsächlich geprüften Umfang und bewahrt fehlende externe Regeln, unaufgelöste Widersprüche und individuelle Förderfragen als offene Grenzen.
