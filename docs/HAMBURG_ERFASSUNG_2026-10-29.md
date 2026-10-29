# Hamburg – Quellenprüfung und Ergänzung vom 29.10.2026

## Ergebnis und tatsächlicher Patchumfang

Der bereitgestellte Repository-Stand enthält bereits **elf Hamburger Maßnahmenfassungen**.
Dieser Patch prüft und ergänzt diesen Bestand; er legt keine weiteren Verfahren an.
Alle elf Datensätze bleiben ausdrücklich `extraction_status: partial`. Die 34 vorbereiteten
PDFs sind ein Quellenvorrat und werden nicht zu 34 Förderprogrammen umgedeutet.

| Verfahren im geprüften Bestand | Fachliche Abgrenzung |
| --- | --- |
| BV 1 | Ökologischer Landbau; Einführung/Beibehaltung, Flächenkategorien, Transaktionskosten und ÖR-Abzüge |
| AN 2 | Extensiver Getreideanbau; Zahlungs- und Zuschlagsalternativen sowie Bewirtschaftungsbedingungen |
| AN 3 | Dauerhafte Umwandlung von Acker in Grünland; Zahlungsalternativen, Bewirtschaftung und Verpflichtungsübernahme |
| AN 8 | Feldvogelinseln; Stoppelbrache oder Leguminosenmischung, alternative Öko-/Regelsätze |
| BF 1 | Strukturreiche Blüh- und Schutzstreifen mit jährlicher Aussaat |
| BF 2 | Mehrjährige Blüh- und Schutzstreifen; zulässiger Zuschlag B getrennt von der Grundprämie |
| GN 5 | Artenreiches Grünland; GN56/GN58 als Zahlungsvarianten, Kennarten und Nachweise |
| BK 1 | Moorschonender Einstau; Regel-/Ökosatz, Wasserstands- und Flächenbedingungen |
| Vertragsnaturschutz | Ein Verfahren mit GC/GD/GH/GI, Zuschlägen und gebundener Natura-2000-Zahlungsaufteilung |
| EA Pflanzenschutz | Alternative Sätze von 382 bzw. 1.527 EUR/ha/Kalenderjahr für produktives Ackerland bzw. produktive Dauerkulturen |
| Sommerweide | 75 EUR/GVE/Verpflichtungsjahr nach durchschnittlichem förderfähigem Milchkuhbestand im Weidezeitraum |

### Was gegenüber dem gelieferten Stand geändert wird

- **AUKM:** Vier zusätzliche, Hamburg zugeordnete Auflagenkontexte zu Flächenzugang,
  Verpflichtungsanpassung, Übergang ohne Übernahme und Änderung des Rechtsrahmens
  (Nr. 6.3/6.4, 6.6–6.8, 6.10 und 6.18; physische PDF-S. 13–18). Sechs neue Fakten,
  zwei Regelbäume und 32 Anwendbarkeitszuordnungen ergänzen die acht Verfahren.
  Die Rückzahlungsregel aus Nr. 6.10 gilt strukturiert nur für AN 3. Notwendige
  Anpassungsvoraussetzungen begründen keine automatische Genehmigung. Nicht vollständig
  strukturierte Bedingungen bleiben als abgegrenzter Originaltext erhalten.
- **Vertragsnaturschutz:** Die Befugnis zur Zulassung eines höheren Tierbesatzes und eine
  tatsächlich erteilte Einzelfallzulassung werden getrennt. Eine bedingte Erlaubnis zur
  Grabenrandmahd wird nicht als jährliche Mahdpflicht ausgegeben. GI bleibt ausschließlich
  Vertragsnaturschutz; die Natura-Zahlungsaufteilung wird auf die passenden Varianten begrenzt.
  Die Anzeige bei höherer Gewalt verwendet quellengetreu 15 Werktage. Datumswerte von GH/GI
  erhalten die vorhandene Einheit `date`; daraus wird kein zuvor falscher Datumsvergleich behauptet.
  Ein neuer Ausnahmefakt und fünf korrigierte Klassifikationskontexte bewahren diese Grenzen.
- **EA und Sommerweide:** Die erneute Prüfung bestätigt die vorhandenen materiellen
  Kernbedingungen. Zwei Sommerweideformulare tragen nachweislich den Stand **28.02.2023**.
  Ihre Metadaten, Quellenkontexte und vier Belege werden präzisiert. Die Auswahl einzelner
  Tiere/Gruppen betrifft eine Abweichung und schafft keine frei wählbare Teilherde bei der
  Programmteilnahme. Eine Ohrmarkenliste wird nur für diese Formularoption verlangt.
  Es entstehen keine neuen Teilnahme- oder Genehmigungsfakten aus leeren Formularfeldern.

Insgesamt kommen **vier Anforderungen, sieben Fakten, zwei Regelbäume und 13 Quellenanker**
hinzu. Zehn bestehende Anforderungen und fünf bestehende Klassifikationsaussagen werden
gezielt berichtigt. Die Beträge, Einheiten und Bezugsgrößen sämtlicher Zahlungsdatensätze
bleiben unverändert; die oben genannte GI-/Natura-Zuordnung wird fachlich eingegrenzt.

### Gesondert begründete gemeinsame Korrektur

Die wiederverwendete Anforderung `req-ni-common-6-11-2026` bezeichnet die Anzeige höherer
Gewalt auf physischer AUKM-PDF-S. 16 ausdrücklich als **fünfzehn Werktage**. Der Fakt
`fact-ni-common-6-11-force-majeure-notice-2026` verwendete bisher `working_day` (Arbeitstage).
Er erhält die bereits vorhandene Einheit `workday` (Werktage). Diese eine gemeinsame
Anforderung wird von acht Hamburger und 24 niedersächsischen Maßnahmen referenziert.
Die Korrektur erfolgt am gemeinsamen Quellenfakt, damit Hamburg keine widersprüchliche
regionale Kopie erhält. Andere länderübergreifend verwendete Anforderungen werden nicht geändert.

## Quellen, Fassungen und Antragsangebot

| Primäre Quelle | Für diese Prüfung maßgebliche Fassung |
| --- | --- |
| [Gemeinsame AUKM-Richtlinie](../sources/pdf/doc-supp-ni-aukm-richtlinie-2025.pdf), [Änderung](../sources/pdf/doc-supp-ni-aukm-aenderung-2025.pdf) | Änderung vom 01.12.2025, Wirkung ab 01.01.2026; ausdrücklich Hamburg betreffende Teile und referenzierte Anlagen |
| [AUKM-Antragsangebot](../sources/pdf/doc-supp-ni-aukm-angebot-2026.pdf), [Merkblätter](../sources/pdf/doc-supp-ni-aukm-merkblaetter-2026.pdf) | Angebot vom 11.02.2026, Hamburg-Spalte; Merkblätter ergänzend zur Klärung konkreter Fragen |
| [Vertragsnaturschutz](../sources/pdf/doc-supp-hh-vns-richtlinie-2024.pdf) | Richtlinie vom 25.07.2023, Geltung 01.01.2024–31.12.2030; acht physische Seiten einschließlich Anlagen |
| [EA Pflanzenschutz](../sources/pdf/doc-supp-hh-erschwernisausgleich-pflanzenschutz.pdf) | Richtlinie vom 16.01.2023, veröffentlicht am 24.01.2023; vollständiger EA-Artikel auf physischen S. 2–5 |
| [Sommerweide-Richtlinie](../sources/pdf/doc-supp-ni-hh-sommerweide-richtlinie-2024.pdf), [Änderung](../sources/pdf/doc-supp-ni-hh-sommerweide-aenderung-2024.pdf) | Konsolidierte Richtlinie mit Änderung vom 09.12.2024; maßgeblicher Zahlungsstand ab 01.03.2025; vollständige Rassenanlage |

Die vier vorhandenen AUKM-Kernquellen behalten ihre IDs und Metadaten. Ihre NI-Dateinamen
werden nicht als Landesgrenze gelesen. Die ältere VNS-Richtlinie wird nicht mit dem Stand
ab 2024 vermischt. Auch Formularstand, Abrufdatum und Zahlungsfassung bleiben getrennt.

Das Angebot vom **11.02.2026** nennt für Hamburg BV1 mit Erst-, Folge- und Neuantrag sowie
AN2, BF1, BF2 und GN56/GN58 mit Folgeantrag. AN3 fehlt in dieser Übersicht; AN8 und BK1
haben darin kein Hamburger Angebot. Der dokumentierte Richtlinienbestand bleibt erhalten.
**Ein heute offenes Antragsfenster wird nicht behauptet.**

Hamburgs UNB-Ausschluss nach AUKM Nr. 2.8, physische S. 9, bleibt berücksichtigt. Insbesondere
werden die 107-EUR-UNB-Zuschläge von BF1/BF2 nicht übernommen. NI-/HB-Betriebssitzdeckel,
niedersächsische EEA-Regeln und LAVES-Zuständigkeiten werden nicht auf Hamburg übertragen.
Die [AUKM-/ÖR-Matrix](../sources/pdf/doc-supp-ni-hh-aukm-oer-kombinationen.pdf), physische S. 1,
wurde erneut visuell einschließlich Zeilen, Spalten und Legende geprüft. Die vorhandenen
28 internen AUKM-Paarungen, 80 ÖR-Bezüge und neun EA-Ausschlussrelationen bleiben unverändert.
Kombinierbarkeit allein erzeugt keine Addition; passende Alternativen, Zuschläge und
Natura-Anteile bleiben getrennt. Die entsprechenden vorhandenen Verhaltenstests wurden erneut ausgeführt.

## Offene Fragen und Erfassungsgrenzen

- **AUKM Nr. 6.10:** Die Quelle verweist für die Übertragung auf Nr. 6.8, während die
  Übernahmeregel in Nr. 6.9 steht. Der Originalverweis bleibt erhalten; ein neuer offener
  Quellenkontext dokumentiert die fehlende amtliche Klarstellung (physische S. 14–16).
- **BV1 / ÖR1d:** Richtlinie Nr. 11.4, physische S. 22, nennt einen Zahlungsausschluss;
  Merkblatt S. 6 und Matrix weichen davon ab. Keine zusätzliche Auszahlung wird daraus beschlossen.
- **AN8 / organische Dünger:** Richtlinie Nr. 50.6, physische S. 43, und Merkblatt S. 18
  unterscheiden sich. Ein allgemeines Organikverbot wird nicht erfunden.
- **UNB / Agri-PV und BV1-Erweiterung:** Das Verhältnis von Nr. 6.17 zu Hamburgs Ausnahme
  nach Nr. 2.8 sowie abweichende Formulierungen bei genau 50 Prozent Flächenerweiterung
  bleiben offen. Keine Zuständigkeit oder Bewilligung wird unterstellt.
- **VNS:** Individuelle Bewirtschaftungsverträge, Zusatzvereinbarungen, tatsächlich geltende
  Schutzgebietsverordnungen, erteilte Gestattungen und das gesonderte Sanktionssystem fehlen
  als vollständige fallbezogene Unterlagen. Eine Genehmigungsbefugnis ersetzt diese nicht.
- **Sommerweide:** Die mehrdeutige Nutzcodezeile zur ausdrücklichen Mahdnutzung im Merkblatt,
  verkürzte Tagebuchhinweise und die heutige Vollzugsgeltung der Formulare von 2023 sind
  nicht abschließend geklärt. Individuelle Tierdaten, Anzeigen und Genehmigungen fehlen.
- **Externe und räumliche Voraussetzungen:** Konkrete Förderkulissen, Bescheide, Stauhöhen-/
  Nachbarunterlagen und dynamisch einbezogene Rechts-/GAK-Fassungen sind nicht vollständig
  geprüft. Klassifikationen bleiben vorgeschlagen und ohne menschliche Fachfreigabe.

## Tatsächlich durchgeführte Prüfungen

Die einschlägigen Fachabschnitte und Anlagen wurden textlich gelesen; die genauen physischen
Seiten und die jeweils zusätzlich visuell geprüften Seiten stehen in den drei Teilberichten.
Tabellen wurden dort visuell geprüft, wo Textauslese allein ihre Zuordnung nicht trägt.
Die erneute AUKM-Prüfung umfasst keine nochmalige Layoutprüfung der BK1-Formulare;
entsprechende ältere Prüfvermerke sind vom Nachtrag getrennt. Geometrische Prüfungen ersetzen
keine rechtliche Bewertung und keine vollständige Sichtprüfung aller PDF-Seiten.

| Prüfung am zusammengeführten Endstand | Ergebnis |
| --- | --- |
| `python3 -m unittest discover -s tests -p 'test_hamburg*.py' -v` | **57 bestanden**, keine übersprungen |
| Sieben JS-Testsuiten mit `node --test --test-isolation=none` | **41 bestanden**, keine übersprungen |
| PDF-Textgeometrie für alle 281 Hamburger Anker und den berichtigten gemeinsamen AUKM-Fristanker | **282 Annotationen, 2.539 Textrechtecke, 16 PDFs, 62 physische Seiten; keine Abweichung** |
| `python3 -m tools.build_catalog --check --verify-pdfs` | Ausgeführt, Exit 1: dieselben **21 Assetmeldungen** wie im unveränderten Export; keine zusätzlichen Meldungen |
| Abgleich mit dem bereitgestellten Stand | Alle **750 anderen Länder-Maßnahmendateien**, alle **197 PDF-Dateien**, Beziehungen, Taxonomien und Web-Dateien byteidentisch; gemeinsame Ausnahme Nr. 6.11 oben begründet |

Die JS-Prüfung umfasst `hamburg-combinations`, `hamburg-common-rules`,
`hamburg-vns-followup`, `combination-conditions`, `requirement-scope`,
`source-supplements` und `requirement-lifecycle` (jeweils `tests/*.test.mjs`). Neue Tests
prüfen unter anderem echte Regelbaumauswertung, unbekannte Eingaben, tatsächliche
Einzelfallzulassung statt bloßer Befugnis, Fristeinheiten und Formularoptionen im Faktensuchindex.

Alle 197 katalogisierten Original-PDFs sind vorhanden und bestehen die Prüfsummenprüfung.
Der Gesamtkatalog bleibt dennoch blockiert: Im SCE-Export fehlen die Inhalte von
`web/assets/animals/gobkit/manifest.json` und `web/assets/animals/quaternius/manifest.json`.
Die zwei fehlenden Manifeste und 19 dadurch unbekannten Assetkennungen erzeugen die genannten
21 Meldungen. Für eine vollständig erfolgreiche Gesamtkatalogprüfung sind **genau diese
beiden Dateien mit C aktiviert** erneut bereitzustellen. Ersatzdaten werden nicht erfunden.

Die vollständige Repository-Testsuite und Browser-/UI-End-to-End-Tests wurden nicht ausgeführt.
Es werden keine geprüften Browserbuilds mitgeliefert. WPF-, Windows-PowerShell-5.1-,
Clipboard- und WebView2-Prüfungen wurden nicht ausgeführt; es gibt keine entsprechenden Änderungen.
Quellenverfügbarkeit und bestandene Einzeltests belegen keine vollständige rechtliche oder fachliche Abdeckung.

## Review-Einstieg

- [AUKM-Teilbericht](HAMBURG_AUKM_2026-10-29.md) und [Gegenprüfung](HAMBURG_AUKM_GEGENPRUEFUNG_2026-10-29.json)
- [VNS-Teilbericht](HAMBURG_VNS_2026-10-29.md)
- [EA-/Sommerweide-Teilbericht](HAMBURG_EA_SOMMERWEIDE_2026-10-29.md)
- Datenänderungen in den bestehenden Auflagen-, Quellen-, Anwendbarkeits- und Klassifikationstabellen;
  vier neue Testdateien und die gezielte Fristkorrektur in `tests/test_hamburg_vns.py`.

Commit-Vorschlag: fix(data): refine Hamburg funding conditions
