# Aktuelle Klassifikationsprüfung

Stand: **20. Oktober 2026**. Arbeitsbasis sind die tatsächlichen Dateibytes des
SCE-Requests `83387ed5b6a54993a7f9586c484241eb` auf HEAD `513f554`, einschließlich
des bereits angewendeten vorigen Prüfdurchgangs. Die bestehende Kontextmigration
wurde fortgeführt. **Keine menschliche Fachfreigabe wird behauptet.**

## Ergebnis der 149 Ausgangspaare

| System | Fachlich geändert und gelöst | Unverändert bestätigt | Begründet keine Klasse | Fachlich offen | Extern blockiert |
|---|---:|---:|---:|---:|---:|
| CAPRI | 6 | 0 | 2 | 0 | 1 |
| JRC-Praktiken | 18 | 1 | 2 | 0 | 24 |
| JRC-CSP | 47 | 0 | 3 | 31 | 2 |
| Eurostat-Tierkategorien | 5 | 0 | 5 | 0 | 2 |
| **Summe** | **76** | **1** | **12** | **31** | **29** |

**89 Ausgangspaare sind gelöst, 60 bleiben konkret begründet offen oder
blockiert; keines ist unbearbeitet.** Die Kategorien sind exklusiv. Ein offenes
Paar kann zugleich gesicherte, korrigierte Aussagen enthalten. Die ursprünglichen
671/892/120 Entscheidungen des vorherigen Durchgangs werden hier nicht erneut
als eigene Quellenprüfung gezählt. Dessen Vergleichsbasis war `dbe01d8`.

Zwei notwendige Folgen stehen getrennt von den 149 Ausgangspaaren:
**NRW G-Stoppel/JRC** übernimmt Z18 vom tatsächlichen direkten Maßnahmen-Parent G;
**BY B30, Fassung 2018/CAPRI** erhält SHEP ausschließlich für die eigene
Hüteschafhaltungsalternative. Der Gegenvergleich aller 1.832 Paare findet keine
weitere semantische Änderung außerhalb dieses Umfangs. 105 Paare ändern Aussage
oder Kontext, davon 68 ihre Klassenmenge; drei ändern nur Quellenreferenzen,
fünf nur Begründungen. 1.719 bleiben unverändert. Diese technischen Mengen sind
keine Zählung erledigter Prüfentscheidungen.

## Quellen und begrenzte Extraktion

Die **18 vorhandenen PDFs** mit insgesamt 306 Seiten wurden als unveränderte
Arbeitskopien identifiziert. Ihre frühere Gesamtprüfung ist ein übernommener
Prüfstand. Dieser Durchgang behauptet keine erneute vollständige Lektüre aller
306 Seiten. Individuelle Entscheidungen und die tatsächlich erneut gelesenen
Abschnitte stehen in den getrennten privaten Unterlagen.

**21 zusätzlich beschaffte PDFs** sind mit Herausgeber, Originaltitel,
Fassung, Original- und tatsächlicher Download-URL, Abrufdatum, SHA-256 und
physischer Seitenzahl integriert. Die Tabelle nennt die im aktuellen
Quellenmodell verzeichneten gezielt gelesenen Seiten. Die Inventarisierung
weiterer Überschriften ist keine vollständige Maßnahmenprüfung.

| Ergänzte Originalquelle | PDF-Seiten insgesamt | Gezielt erfasste physische Seiten |
|---|---:|---|
| [NRW Vertragsnaturschutz: Anwenderhandbuch 2023–2027](../web/pdf/doc-supp-nw-vns-handbook-2023.pdf) | 68 | 1–8, 16–17, 35, 37, 44–46, 49–51, 67–68 |
| [NRW Vertragsnaturschutz: Maßnahmenhilfe 2023](../web/pdf/doc-supp-nw-vns-help-2023.pdf) | 32 | 1–3, 10–11, 18, 20–21, 23–24, 26, 28, 32 |
| [NRW große Reihenweite: Erläuterung 2024](../web/pdf/doc-supp-nw-aum-wide-2024.pdf) | 2 | 1–2 |
| [JRC133862: Klassifikationsmethodik 2024](../web/pdf/doc-supp-csp-methodology.pdf) | 76 | 1–2, 16–17, 45–46, 51–53, 62–63 |
| [BY AUM: Verpflichtungszeitraum 2012–2016](../web/pdf/doc-supp-by-aum-2012-2016.pdf) | 13 | 1, 9–12 |
| [BY AUM: Verpflichtungszeitraum 2018–2022](../web/pdf/doc-supp-by-aum-2018-2022.pdf) | 19 | 1, 4–11 |
| [BY AUM: Verpflichtungsbeginn 2022](../web/pdf/doc-supp-by-aum-2022.pdf) | 24 | 1, 7, 11–12 |
| [BY gemeinsame AUM-Richtlinie 2018](../web/pdf/doc-supp-by-aum-guideline-2018.pdf) | 42 | 1, 27–28 |
| [BY B60: Sommerweidehaltung 2015](../web/pdf/doc-supp-by-b60-2015.pdf) | 29 | 1, 23–24, 27–28 |
| [BY B60: Sommerweidehaltung 2022](../web/pdf/doc-supp-by-b60-2022.pdf) | 4 | 1–2 |
| [BY Flächen- und Nutzungsnachweis 2015](../web/pdf/doc-supp-by-fnn-2015.pdf) | 14 | 4, 12 |
| [BY Flächen- und Nutzungsnachweis 2018](../web/pdf/doc-supp-by-fnn-2018.pdf) | 17 | 15 |
| [BY Nutzcodetabelle 2022](../web/pdf/doc-supp-by-fnn-codes-2022.pdf) | 3 | 1 |
| [BY T10: Sommerweidehaltung, März 2023](../web/pdf/doc-supp-by-t10-2023.pdf) | 4 | 1–2 |
| [BY K76/K77: Originalanlage Dezember 2022](../web/pdf/doc-supp-by-k76-k77-2023.pdf) | 51 | 1, 6, 27–29, 48–51 |
| [BY Landtag: Moorentwürfe, Drucksache 18/30437](../web/pdf/doc-supp-by-landtag-moor-18-30437.pdf) | 8 | 1–8 |
| [BY AUKM: spätere Fassung 2024–2028](../web/pdf/doc-supp-by-aukm-2024-2028.pdf) | 31 | 1, 17–18, 22–23 |
| [BY K24: spätere Fassung 2025](../web/pdf/doc-supp-by-k24-2025.pdf) | 82 | 1–3, 53, 62, 73–74 |
| [BMEL: GAP-Broschüre März 2023](../web/pdf/doc-supp-de-bmel-gap-2023.pdf) | 98 | 1, 3–5, 29–31, 35, 97–98 |
| [BY Flächen- und Nutzungsnachweis 2023](../web/pdf/doc-supp-by-fnn-2023.pdf) | 21 | 10–11, 19 |
| [JKI: Statusbericht biologischer Pflanzenschutz 2018](../web/pdf/doc-supp-jki-biopflanzenschutz-2018.pdf) | 128 | 1–3, 90–91, 94, 97, 123 |

Die JRC-CSP-v3-Originaldatei wurde zusätzlich einschließlich Kopfzellen und
konkreter Artbeispiele gelesen; Abruf, Prüfsumme, Zellen und ihre Grenzen stehen
in [den Taxonomiequellen](sources/TAXONOMY_LICENSES.md). Originaltaxonomien und
Codes bleiben unverändert.

Der Maßnahmenbestand bleibt bei **458 Fassungen**. Die neue Unterseite
**„Quellenergänzungen & offene Fragen“** enthält 384 Inventareinträge „Noch nicht
importiert“, 245 Fundstellen bereits vorhandener Fassungen und elf ungeklärte
Fassungsvergleiche. Das sind Fundstellen je Quelle, teilweise mit gemeinsam
bezeichneten Codes, keine behauptete Anzahl unterschiedlicher neuer Maßnahmen.
Sie erzeugen keine Such-, Matrix- oder CSV-Treffer.

## Entscheidende fachliche Abgrenzungen

- **B20/B21/B40:** Der Schafbezug bleibt eine Nutzcodeoption. Die passende
  FNN-Definition belegt NC 460 (2015, physisch 4/12; 2018, physisch 15).
  Benachbarte Nutzcodes und Besatzanforderungen werden nicht mit übernommen.
- **K18:** Mahd und Hüteschafhaltung bleiben eigene, gekennzeichnete
  Bewirtschaftungsalternativen; das Umbruchverbot und der Nutzcodebezug sind
  getrennte Aussagen (doc-01, physisch 65).
- **T10/B60:** Die passenden Sommerweidemerkblätter belegen OCAT qualifiziert
  nur für ausdrücklich beschriebene wählbare Gruppen B/C/D. Die allgemeine
  Kuhgruppe ohne Milchnutzungsangabe bleibt unspezialisiert. Bei B60-2018 werden
  die Gruppen und Codes von 2015/2022 nicht rückwirkend eingesetzt.
- **K24 und M12/M14/M16/M18:** Spätere Fassungen werden vorgemerkt. Der amtlich
  belegte Entwurfsstatus der Moorvorschläge beendet die Quellenblockade,
  begründet aber keine operativen Verpflichtungen für 2023.
- **GRAS und OANI:** Die tatsächliche v3-Datei bezeichnet GRAS als Grassland.
  Dokumentierte Pferde-/Eselbeispiele tragen qualifizierte OANI-Abbildungen.
  GVE-Zeilen bleiben Berechnung. Allgemeine Rinder, Fisch, Kamelartige oder
  Hirschartige werden nicht aus einer bloßen Restklassenvermutung spezialisiert.
- **K54/B63:** Der JKI-Bericht belegt gezüchtete lebende Trichogramma als
  Betriebsmittelherkunft (physisch 90/97/123). A6720 ist damit qualifiziert
  begründet, ohne eine Tierhaltung des teilnehmenden Betriebs zu behaupten.

## Tatsächlich verbleibende Grenzen

Die **31 fachlichen Fragen** betreffen die positive CSP-Restklassenabgrenzung
für Fische/Aquakultur (27), Kamelartige (3) und Dam-/Rotwild (1). Bereits gesicherte
Regeln derselben Maßnahmen bleiben gültig. Die **29 Blockaden** betreffen 24
individuelle UNB-Festlegungen, ein AELF-Konzept und vier Maßnahme-System-Paare mit
fehlenden historischen Spezialmerkblättern zu A46/A47 beziehungsweise A48.
Bei A48/CSP besteht zusätzlich eine taxonomische Teilfrage; sie wird nicht doppelt
gezählt. Öffentliche Recherche und nachvollziehbare Archivfassungen konnten diese
konkreten Abhängigkeiten nicht ersetzen. Personenbezogene Bescheide wurden nicht
beschafft oder veröffentlicht.

## Modell, Darstellung und Prüfung

Der gemeinsame Kontextvertrag bleibt erhalten: Herkunft, Rolle, Bedeutung,
Geltung, Regelposition, Evidenz und getrennte Prüfstände. Ableitbare Vererbung und
Nutzcodes entstehen aus bestehenden Maßnahmen-, Quellen- und Faktbindungen.
Standardlabels verlangen zugleich eine prägende Rolle und eine passende eigene
oder direkte Parent-Aussage. Varianten, Nutzcodeoptionen, Berechnung und
Betriebsmittelherkunft bleiben Details; Alternativen und Verbote sind markiert.
Die Labelauswahl ändert keine Ergebnis-IDs. Alle Belege bleiben in den Details
zugänglich. Es gibt keine zusätzliche Zuordnungshistorie.

- Build einschließlich Schema-, Quellen-, Kontext- und PDF-Prüfsummenprüfung:
  **39 PDFs bestanden**.
- Python: **277 Tests bestanden, keine Fehler, keine übersprungenen Tests**.
- JavaScript: **420 von 421 bestanden**. Der unveränderte Assettest scheitert
  an der nicht exportierten Datei `tools/asset_sources/gobkit-free.json.gz`.
- Tatsächliches Chromium: neue Unterseite **5/5**, Klassifikationskontexte
  **14/14**, Tierfilter **15/15**, bestehender Taxonomieatlas **28/28**.
  Tieratlas **22/24**: Zwei Prüfabläufe erreichen wegen fehlender bestehender
  Tiermodelle den erwarteten Zustand nicht. Das ist keine erfolgreiche Abnahme
  dieser beiden Abläufe. Funktionen und Tests wurden nicht entfernt oder abgeschwächt.
- Das mitgelieferte Downloadskript wurde gegen alle **21 öffentlichen
  Zusatzquellen** ausgeführt; PDF-Kennung und SHA-256 stimmen. Vorhandene Dateien
  mit anderem Inhalt werden nicht überschrieben.

## Anwendung der Lieferung

Der mechanisch aus genau diesem Request erzeugte Projektpatch enthält keine
PDF-Binärdateien, keine alten Original-Arbeitskopien, privaten Prüfdaten oder
lokale Git-Historie. Beide Lieferarchive verwenden ZIP/Deflate-Stufe **9**.
Nach dem Anwenden des Patches im Projektordner ausführen:

```sh
python download_source_pdfs.py
python tools/build_catalog.py --verify-pdfs
```

Das Skript liest dieselben kanonischen Dokumentmetadaten wie das Dashboard und
legt ausschließlich die ergänzten PDFs unter `web/pdf/doc-supp-*.pdf` ab. Die
18 bereits vorhandenen Originale bleiben Voraussetzung des vollständigen
Katalogtests. Mit `python download_source_pdfs.py --check` lässt sich der
Zusatzbestand später erneut prüfen. Lokale Tasks und Serverkonfigurationen
bleiben unverändert.
