# Hessen: HALM 2, Richtlinienfassung 2025 mit Quellenstand 2026

Stand: 21. Oktober 2026.

Die unabhängige Teilprüfung vom 30.10.2026 für **D.1 einschließlich A–E** steht im
[D.1-Prüfbericht](HESSEN_HALM2_D1_PRUEFUNG_2026-10-30.md). Er dokumentiert drei
gezielte Fehlerkorrekturen, bestätigte Aussagen, Quellenunterschiede und die
verbleibenden Grenzen der Formalisierung sowie des exportbedingten Katalogbaus.

## Umfang und Auswahl

Hessen besitzt eine zusammenhängende amtliche Quellenbasis: unterschriebene
Richtlinie, aktuelle Übersicht, Nutzcodematrix und ergänzende Fachblätter sind
über das [Landwirtschaftsministerium](https://landwirtschaft.hessen.de/landwirtschaft/foerderung/agrarumweltprogramm)
öffentlich zugänglich. Maßgeblich ist die Richtlinie vom **02.06.2025**, in Kraft
seit 10.06.2025, ergänzt um ausdrücklich passende Hinweise zum Antragsstand
2026. Die aktuelle Übersicht trägt im Dokument das Datum **10.08.2026**; ihr
historischer Download-Dateiname bestimmt nicht die Fassung.

Erfasst sind **30 Datensätze, darunter 27 Blattmaßnahmen und drei Basisgruppen**:
A.1/A.2, B.1, C.1 mit A–E, C.3.2/3.3/3.5/3.6, D.1 mit A–E,
E.1/E.2.1/E.2.2/E.3, G.2, H.1 mit A/B, H.2, H.2.SB und H.3 A.
Die Erfassung enthält **291 Auflagen, 816 strukturierte Fakten, 98 Regelbäume,
59 Prämienpositionen und 200 Klassifikationsaussagen**. Die Aussagen verteilen
sich auf JRC (111), CAPRI (42), JRC-CSP (35) und Eurostat-Tierkategorien (12).
Mehrere Belege und Parent-Projektionen sind keine zusätzlichen kanonischen
Maßnahmen oder mehrfach angelegten Auflagen.

Der vorhandene Bestand von 521 Datensätzen bleibt erhalten; der Gesamtkatalog
umfasst damit **551 Datensätze**, davon **546 durchsuchbare Maßnahmenfassungen**.
Die fünf bereits bestehenden Platzhalter werden weiterhin nicht als Suchtreffer
gezählt. Alle 30 neuen Hessen-Datensätze sind durchsuchbar. Die nicht besetzten bzw. nur in
Altverpflichtungen vorkommenden Codes D.2, D.3 und G.1 werden nicht als neue
aktuelle Maßnahmen angelegt. Sieben weitere Programmabschnitte des Gemeinsamen
Antrags, darunter AGZ, Direktzahlungen und Rebflächenumstrukturierung, stehen
ausschließlich in der Importvormerkliste. Andere hessische Programme und ältere
HALM-Fassungen sind damit nicht vollständig erfasst.

## Originalquellen und tatsächlich gelesener Umfang

Die **neun Original-PDFs mit insgesamt 243 physischen Seiten** sind unverändert
eingebunden. Tatsächlich gelesen wurden die folgenden **119 Seiten**; Tabellen
und strittige Textauszüge wurden zusätzlich an Seitenbildern kontrolliert.
Dies ist keine Behauptung einer Vollprüfung aller anderen Programme und
Saatgutmischungen in den umfangreichen PDFs.

| Originalquelle | Fassung im Dokument | Gelesene physische Seiten |
|---|---|---|
| HALM-2-Richtlinien | 02.06.2025 | 1–67 |
| HALM 2 – Das Wichtigste im Überblick | 10.08.2026 | 1–25 |
| Anlage 10 – Förderfähige Kulturen in HALM 2 und AGZ | März 2026 | 1–3 |
| Anlage 6 – Kulturartenlisten/Saatgutmischungen | undatiert, aktuell amtlich verlinkt | 2, 5 von 5 |
| Saatgutmischungen | Stand 2026 | 1 von 27 |
| Handreichung C.1 | undatiert, aktuell amtlich verlinkt | 1–2 |
| Informationsblatt zu Nistkästen in HALM 2 E.2 | undatiert, aktuell amtlich verlinkt | 1–3 |
| Merkblatt für Öko-Betriebe zu mehrjährigen Blühmischungen | Bezug auf HALM 2 ab 2023; historische Sorteneinstufung | 1–2 von 4 |
| Merkblatt zum Gemeinsamen Antrag 2026, WIBank | März 2026 | 1–4, 49–51, 54–57, 60–61, 70 |

Originaltitel, Herausgeber, Ausgabe, öffentliche Downloadadresse, Abrufdatum,
SHA-256 und Seitengeometrie stehen in [documents.json](../data/documents.json).
Die tatsächlichen Lektürebereiche und Einschränkungen stehen in
[classification_review.json](../data/classification_review.json). Die einzelnen
Aussagen sind über physische Seiten, echte Textzeilen und PDF-Rechtecke
nachvollziehbar. Die bestehenden PDF-, JSON- und Taxonomieaktionen werden
weiterverwendet. Alternative PDFs ergänzen den Beleg derselben Aussage.

## Fachliche Entscheidungen

- **Fassungen:** Nach RL III.5 behalten ältere Verpflichtungen grundsätzlich ihre
  bisherigen Regeln. Beispielsweise wird der Ansaattermin 30.04. für ältere
  C.3.2-Anträge nicht in die hier erfasste Fassung mit 31.05. übertragen.
- **Echte Parents:** C.1 A–E, D.1 A–E und H.1 A/B erben nur die anwendbaren
  Grundverpflichtungen ihrer ausdrücklich bezeichneten Basismaßnahme.
  E.2.2 benötigt E.2.1 auf derselben Fläche; daraus entsteht keine pauschale
  Vererbung sämtlicher E.2.1-Auflagen. Taxonomische Eltern spielen dabei keine Rolle.
- **Düngung und Kalkung:** Die D.1-Varianten behalten ihre verschiedenen Verbote,
  Festmist-Ausnahmen, Bodenproben und Genehmigungsbedingungen. Kalkung ist nicht
  pauschal vom Verbot ausgenommen. Festmist von Huf-/Klauentieren bezeichnet die
  Herkunft eines Betriebsmittels. Daraus folgt keine Haltung aller genannten Tiere.
- **Alternativen:** Beweidung oder Mahd mit Abfuhr, C.3.5-Lichtstreifen oder späte
  Bodenbearbeitung sowie die wählbaren H.1-Bausteine bleiben getrennte Regelzweige.
  In der Standardansicht wird eine Alternative entsprechend gekennzeichnet.
- **Nutzcodes:** Alle ausdrücklich markierten relevanten Spalten der aktuellen
  Matrix sind strukturiert auffindbar. Codebereiche bleiben Bereiche.
  `vf` und hochgestelltes `t` bedeuten Verpflichtungserfüllung ohne Auszahlung;
  Buchstaben F/G verweisen auf konkret bezeichnete Varianten der Codeliste B.
  NC 577 ist nur für H.2.SB belegt. Für C.1 B werden aus dem Bereich 612–620
  ausschließlich die drei in Fußnote 4 genannten Senfcodes angerechnet.
- **Tiere:** G.2 enthält 18 wählbare Rassen und getrennte Grund-/Vatertierprämien.
  Die Tierarten stehen im Kontext einer Prämienoption. Eine GVE-Tabelle erzeugt
  keine Haltungspflicht. Der H.2.SB-Besatz von 0,3 RGV/ha bleibt numerisch erfasst;
  eine unbelegte Gleichsetzung mit schlagbezogener Mindestweidedichte unterbleibt.
  Bei ausdrücklich genannter Schaf-/Ziegenbeweidung werden die CAPRI-Bestandsklassen
  `SHEP` und `GOAT` als inklusive Alternativen geführt. Der gemeinsame Mindestbesatz
  bleibt ein Mengenfakt; es entstehen keine zwei artbezogenen Mindestbesätze.
  Grundlage der Klassenwahl sind die Bestandsdefinitionen und Verbindungen in
  [CAPRI, Tabellen 1 und 3](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists).
- **Ökolandbau:** Gesamtbetriebliche Ökovorgaben, zwei-/dreijährige Umstellungsfristen,
  fünfjährige Einführungsprämie, Beibehaltung und einzelne Flächenprämien bleiben
  getrennt. Obst und Wein sowie Acker, Grünland und Gemüse haben eigene
  Klassifikationsfakten. Ausgenommen erwähnte Bienen/Aquakultur werden nicht
  zu einem positiven Tierhaltungslabel. Der originale JRC-Code `012` wurde im
  amtlichen JRC-Bericht einschließlich Seitenbild bestätigt und unverändert benutzt.
- **Quellenunterschiede:** Bei verkürzten oder abweichenden Angaben der Übersicht
  bleibt die präzisere Richtlinie maßgeblich. Das betrifft unter anderem C.3.3,
  C.3.5, D.1 D/E, H.1 und die strikten E.3-Hangneigungs-/Flurbereinigungsbedingungen.
  Konkrete Unterschiede sind in den betroffenen Datensätzen vermerkt.
- **Streuobst:** Das Ministerium meldet die Aussetzung von E.2-Neuanträgen 2026
  nach Einführung der gesonderten Streuobstrichtlinie. Bestehende Verpflichtungen
  bleiben erfasst. Nistkastenvögel sind Naturschutzbezug und keine Nutztierhaltung.

Der bestehende gemeinsame Kontextvertrag und die getrennte Labelpolitik gelten
auch für Hessen. Eigene und direkte Parent-Aussagen können Standardlabels
begründen; allgemeine Regeln, Nutzcodeoptionen und weitere Details bleiben
gezielt zuschaltbar. Die Auswahl sichtbarer Labels verändert keine Ergebnis-IDs.
Die relationale Datenbank bleibt eine aus den kanonischen Daten erzeugte Abbildung.

## Konkrete Grenzen und offene Fragen

**E.3, Anlage 11 D3:** Die Richtlinie verweist auf die Stoffstrombilanzverordnung.
Der [Landesbetrieb Landwirtschaft Hessen meldet deren Außerkrafttreten zum 08.07.2025](https://llh.hessen.de/pflanze/boden-und-duengung/duengerecht/stoffstrombilanz-ausser-kraft/).
Ob der Verweis als eigenständige HALM-Auflage weiterwirkt, benötigt eine aktuelle
behördliche Klarstellung oder einschlägige Bewilligung. Nur diese Teilfrage bleibt
offen; die übrigen E.3-Fakten und Klassen bleiben gesichert.

**H.1 und H.2:** Tatsächlich ausgewählte Sonderleistungen, individuelle
Biotopschutzpläne und konkrete Kulissenzugehörigkeit lassen sich nicht aus dem
allgemeinen Programm ableiten. Die erlaubten Optionen und Bedingungen sind
erfasst; individuelle Erfüllung wird nicht behauptet. Diese fallabhängigen
Grenzen stehen getrennt von der E.3-Quellenfrage auf der bestehenden Unterseite
„Quellenergänzungen & offene Fragen“.

## Technische Prüfung und Lieferung

Der Katalogbau prüft Schema, Quellenreferenzen, genaue Fakt-Textspannen,
Regelbäume, Kontexte, Nutzcodebindung und Original-PDF-Prüfsummen.
Neue dauerhafte Regressionen sichern die hessischen Varianten, echte Parents,
Kalkungsausnahmen, Prämienoptionen, NC 577, getrennte Tabellenzeilen und
die neue numerische Spannungseinheit Volt. Abschließende Ergebnisse:

- Katalogbau mit `--verify-pdfs`: erfolgreich, einschließlich aller 59 lokalen
  Original-PDFs; 551 Datensätze, 3.232 Auflagen und 13.045 Quellenmarkierungen.
- Python-Vollsuite: 432/432 bestanden, keine übersprungenen Tests. Nach den
  zusätzlichen Arten-Gegenproben wurden die nun 22 Hessen-Regressionen nochmals
  erfolgreich ausgeführt; zwei davon sind neue dauerhafte Tests.
- JavaScript: 530 Tests der Vollsuite ausgeführt. Die fachlichen Gegenproben
  führten zu Korrekturen der neuen CAPRI-Daten. Anschließend bestanden die
  unveränderte V9-Quellenregression und der Kontextkatalog erneut mit 27/27 Tests.
  Kein bestehender Test wurde zur Anpassung an die Daten abgeschwächt.
- Reales Chromium: 10 Hessen-Prüfgruppen, 16 bestehende Abfragelabor-Prüfgruppen
  und vier abschließende Arten-/Quellenprüfungen bestanden. Geprüft wurden unter
  anderem alle 30 Hessen-IDs, unabhängige und persistente Labelpräferenzen,
  Prozentprämien, PDF-Wechsel, gespeicherte JSON-Fakten, SQLite-Abfragen und das
  390-Pixel-Layout. NC 577 ergibt ausschließlich H.2.SB; die bestehende
  Bayern-Abfrage mit Kalkungsausnahme weiterhin 19 Treffer. Keine App- oder
  HTTP-Fehler und keine externen Laufzeitanfragen in diesen Prüfungen.

Die Browserprüfung erfolgte unter Chromium 155 auf Linux. Andere Browser,
Grafikgeräte und der Windows-SCE-Import selbst wurden hier nicht geprüft.
Die im Export ausgelassenen 280 Modell-/BCMap-Dateien standen als verifizierte
Testkopien zur Verfügung und werden nicht als Projektänderungen geliefert.
Alle 521 bisherigen Maßnahmen-Dateien und sämtliche bereits vorhandenen
Auflagen, Aussagen, Quellen und Beziehungszeilen blieben unverändert.

Der SCE-Patch wird mechanisch aus der mitgelieferten `request.json` erzeugt,
als **7z/LZMA2 mit Kompressionsstufe 9**. Die neun öffentlichen PDFs werden über
den SCE-Downloadmechanismus mit geprüftem SHA-256 und tatsächlicher Größe
bezogen. Das vorhandene `download_source_pdfs.py` kann sie ebenfalls anhand
der kanonischen Dokumentmetadaten laden. Bestehende PDFs, ausgelassene lokale
3D-Dateien, Tasks und Serverkonfigurationen werden nicht ersetzt.
