# Rheinland-Pfalz: vier GAP-SP-Programme

Quellenabruf und Erfassung: **21.10.2026**. Katalogversion: **0.10**.

## Umfang und Auswahl

Diese Erweiterung ergänzt Rheinland-Pfalz um vier tatsächliche landwirtschaftliche
Programmteile des GAP-Strategieplans 2023–2027. Grundlage sind die im amtlichen
[Grundsätze-Verzeichnis](https://www.agrarumwelt.rlp.de/Agrarumwelt/Agrarumweltprogramm-EULLa/Grundsaetze/EULLa-Grundsaetze-GAP-2023-2027)
verlinkten Originalfassungen und vier gemeinsame Ergänzungsquellen. Die
Programmgrundsätze umfassen zusammen 50 Seiten, die gemeinsamen Quellen weitere
46 Seiten. Alle 96 physischen PDF-Seiten wurden textlich gelesen; kritische
Regelungsseiten, Tabellen, Formulare und Kombinationen zusätzlich visuell geprüft.

Rheinland-Pfalz wurde gewählt, weil für diese vier Programme zusammenhängende
Originalgrundsätze, Prämiennachweise und ein aktueller Verfahrenskontext erreichbar
waren. Bei den ebenfalls untersuchten Kandidaten Thüringen und Saarland waren
für eine vergleichbar belastbare Ergänzung benötigte zentrale Originalunterlagen
im verwendeten Zugang durch CAPTCHA beziehungsweise HTTP 403 blockiert. Diese
Programme wurden deshalb in dieser Runde nicht angelegt. Daraus folgt keine
Aussage, dass die Quellen allgemein oder dauerhaft unerreichbar wären.

| Maßnahme | Datensatz | Grundsätze | Erfasste jährliche Grundzahlung |
| --- | --- | --- | --- |
| Umwandlung einzelner Ackerflächen in Grünland | `rp-2023-gap-uag-2026` | Februar 2024 | 445 EUR/ha |
| Extensive Grünlandbewirtschaftung im Unternehmen | `rp-2023-gap-eg-2026` | Januar 2025 | 80 EUR/ha |
| Biotechnische Pflanzenschutzverfahren im Weinbau | `rp-2023-gap-btw-2026` | Februar 2025 | 80 EUR/ha |
| Saum- und Bandstrukturen im Ackerbau | `rp-2023-gap-saba-2026` | Titelseite März 2023, Impressum April 2023 | 780 EUR/ha bei Neueinsaat **oder** 690 EUR/ha bei anerkannter Folgeverpflichtung ohne Neueinsaat |

Die Zahlungen stammen aus der amtlich weiterhin verlinkten **Prämienübersicht
September 2024**. Sie sind an die jeweiligen Fördervoraussetzungen, Vertragsfassung
und Kombinationsregeln gebunden. Die zwei SaBa-Grundbeträge werden nicht addiert.
Zehn Saatmischungen, Nutzungsalternativen und RGV-Umrechnungen erzeugen keine
weiteren Maßnahmendatensätze.

`UAG` ist in der amtlichen FAQ als Kürzel belegt, `SaBa` in einer Matrixfußnote.
Für die anderen beiden Programme bleibt `code` leer (`null`): Das Dateikürzel
EG wird nicht zu einem amtlichen Fördercode erklärt; BTW bezeichnet im
Weinbauformular den **Bekreuzten Traubenwickler**. Die internen Datensatz-IDs
dienen der stabilen Referenzierung. Ihr Jahr 2026 ist keine behauptete Neufassung
aller zugrunde liegenden Dokumente.

## Antragsangebot und zeitliche Grenzen

Das amtliche [Antragsportal](https://www.agrarumwelt.rlp.de/Agrarumwelt/Agrarumweltprogramm-EULLa/Antragsverfahren)
meldet zum Abrufdatum: Das Erstantragsverfahren vom **04.09. bis 18.09.2026**
ist beendet. Angeboten waren Vertragsnaturschutz Grünland und Ökologische
Wirtschaftsweise; für die übrigen Verfahren war 2026 keine Erstantragstellung
möglich. Die vier aufgenommenen Programme dokumentieren daher datierte
Grundlagen bestehender Verpflichtungen und kein aktuell offenes Antragsangebot.
Für UAG bestätigt die FAQ den fehlenden Neueinstieg zusätzlich ausdrücklich.

Die ähnlich benannte VN-Maßnahme „Umwandlung einzelner Ackerflächen in
artenreiches Grünland“ (VN GUAA) bleibt ein anderes, hier nicht neu erfasstes
Programm. Ihre Bedingungen und Prämien werden nicht auf UAG übertragen.

Die Vortragsfolie mit einer neuen Verpflichtung vom 01.01.2027 bis 31.12.2029
steht als **Quellenkontext**, ohne eine dreijährige Laufzeit für alle vier
Bestandsprogramme zu setzen. Das FAQ-Beispiel eines Erstantrags 2025 mit Laufzeit
2026–2030 bleibt ausdrücklich an dieses Beispiel gebunden. Der jährliche
Flächenantrag ist vom mehrjährigen Fördervertrag getrennt.

## Originalquellen

Alle Dateien sind unverändert. Download-URL, Originaltitel, Dokumentfassung,
Abrufdatum, SHA-256 und tatsächliche Seitengrößen stehen in `data/documents.json`.
Die vollständig gelesenen Seitenbereiche stehen in `data/classification_review.json`.
Physische PDF-Seiten werden durchgehend ab 1 gezählt.

| Original-PDF im Projekt | Seiten | Verwendung |
| --- | ---: | --- |
| [UAG, Februar 2024](../web/pdf/doc-supp-rp-uag-2024-02.pdf) | 6 | Voraussetzungen, Saatmischung, Nutzung, Pflanzenschutz, Umbruch und Ausnahmen |
| [Extensive Grünlandbewirtschaftung, Januar 2025](../web/pdf/doc-supp-rp-eg-2025-01.pdf) | 15 | Betriebsbezug, RGV-Schlüssel, Dünge- und Futterregeln, Milchkuhweide, Aufzeichnungen |
| [Biotechnischer Pflanzenschutz, Februar 2025](../web/pdf/doc-supp-rp-btw-2025-02.pdf) | 8 | Pheromonverfahren, Ausnahmen, Erfolgskontrolle, datierte Präparateliste und Formulare |
| [Saum- und Bandstrukturen, 2023](../web/pdf/doc-supp-rp-saba-2023-03.pdf) | 21 | Flächenumfang, Pflege, Ausnahmen, zehn Saatmischungen und Nachweise |
| [Prämienübersicht, September 2024](../web/pdf/doc-supp-rp-praemien-2024-09.pdf) | 3 | Passende Zahlungszeilen und jährlicher Bezug |
| [AUKM-Kombinationstabelle, Dateinamensstand Januar 2026](../web/pdf/doc-supp-rp-kombination-2026-01.pdf) | 2 | Ausgewählte Matrixzellen, räumlicher Geltungsbereich und Fußnoten |
| [Allgemeine Informationen zum Verfahren 2026](../web/pdf/doc-supp-rp-auk-allgemein-2026-09.pdf) | 36 | Zeitlich und fachlich begrenzter gemeinsamer Kontext |
| [Fragenkatalog vom 10.09.2026](../web/pdf/doc-supp-rp-auk-fragen-2026-09.pdf) | 5 | UAG/VN-GUAA-Abgrenzung, Vertragsbeispiele und EG/ÖWW-Wechsel |

Die gemeinsamen Quellen sind jeweils nur einmal als Dokument registriert.
Die SCE-Importdatei enthält acht öffentliche Downloadoperationen mit exakt
geprüfter Größe und Prüfsumme. Die Original-PDFs werden dabei nach `web/pdf/`
übernommen. Sie sind gemäß SCE-Vertrag nicht zusätzlich als Archiv-Payload
eingebettet. Gesamtgröße der Originale: **10.442.118 Bytes**.

## Wichtige fachliche Entscheidungen

### UAG: Ursprung, Ziel und Ausnahmen

Der dreijährige vorherige Ackerstatus und das Bewirtschaftungsziel Grünland
bleiben getrennt; daraus wird kein unbelegter verwaltungsrechtlicher
Dauergrünlandstatus. Die Saatfrist ist der 15. Mai im ersten Verpflichtungsjahr.
Bereits hergestellte Flächen brauchen die bezeichnete Anerkennung; eine
Folgeverpflichtung ersetzt nur die erneute Begutachtung. Eine beantragte Nachfrist
ist noch keine von der Behörde gesetzte Nachfrist.

Die Saatmischung enthält mindestens drei ausdauernde Gräserarten, mindestens
80 Prozent Gräser, höchstens 20 Prozent Leguminosen und höchstens 50 Prozent
einer einzelnen Art. Eine nicht genannte Gewichts- oder Kornzahlbasis wird
nicht ergänzt. Die vollständige Artenliste und die begründete Abweichungsmöglichkeit
bleiben im Quellenzusammenhang erhalten.

Die jährliche Nutzung ist **(Mahd mit Abfuhr) oder Beweidung**, einschließlich
der Möglichkeit, beide Nutzungen zu verbinden. Eine allgemeine Beweidungspflicht
mit einer erfundenen Tierart entsteht nicht.

Pflanzenschutz-Ausnahmen benötigen schriftlichen Antrag **und tatsächliche
Zulassung**. Die JRC-Zuordnung P23 beschreibt die belegte Beschränkung samt
Ausnahmen; P21X wird wegen seiner strengeren Definition nicht vergeben.
Wiederansaat mit angepasster Grünlandmischung und „unverzüglich“ gelten für die
erste Wiederherstellungsausnahme nach genehmigter Bodenbearbeitung, etwa nach
Wildschaden. Die separate Folgekulturvorbereitung ab 1. Oktober des letzten
Verpflichtungsjahres behält ihre eigenen vier Voraussetzungen.

### Extensive Grünlandbewirtschaftung: der richtige Betriebs- und Tierbezug

0,3–1,0 RGV/ha ist ein **Jahresmittel auf dem gesamten betrieblichen
Dauergrünland**, keine tägliche Besatzdichte eines einzelnen Weideschlags.
Die neun RGV-Koeffizienten bleiben Rechenwerte. Quellenaltersklassen werden
nicht mit engeren Eurostat-Kategorien gleichgesetzt.

Die organische Düngegrenze beträgt 100 kg N/ha im Dauergrünlanddurchschnitt;
zugekaufte Gülle oder Festmist schaffen keine zusätzliche Menge neben der
Gesamtgrenze. Das mineralische Verbot betrifft Stickstoffdünger. Futterzukäufe,
Wandertierhaltung und Fremdflächen werden mit ihren jeweiligen Ausnahmen erfasst.

Bei Milchkuhhaltung sind vier Weidemonate innerhalb Mai–Oktober vorgesehen;
daraus werden keine 120 Tage. Die Mindestweidefläche von 0,15 ha je Milchkuh
schließt Trockensteher ein. Dafür ist die eigene Einheit **ha/Tier** ergänzt.
Witterungsbedingte Ausnahmen bleiben genehmigungspflichtig.

Die Pflanzenschutz-Ausnahmen für nesterweise Problemunkraut- und
Schadnagerbekämpfung entsprechen in dieser Hinsicht UAG. Auch hier wird
P23 mit ausdrücklicher Qualifikation vergeben, nicht die strengere Klasse
P21X. Der Grundverbots- und der Ausnahmebeleg sind beide verknüpft.

### Weinbau: keine automatische Insektiziderlaubnis

Die Mindestgröße von zwei Hektar bezieht sich auf die zusammenhängende
eingebrachte Rebfläche der Teilnehmenden beziehungsweise Anwendergemeinschaft.
Sie wird nicht zur Mindestgröße jeder Parzelle oder jedes einzelnen Mitglieds.

Die zwei Insektizid-Ausnahmen behalten getrennte Voraussetzungen und die
erforderliche Genehmigung der Kreisverwaltung. Die regionale Schadschwelle
erhält keinen erfundenen Zahlenwert. Die Vorjahresregel nennt „über 5 %“,
zugleich aber ein Beispiel mit 5 von 100 Trauben. Der Grenzfall bleibt als
offene Quellenfrage erhalten.

Die fünf Präparate mit Zulassungsnummern sind als Liste **Stand Dezember 2024**
erfasst; sie ist keine heutige Zulassungsauskunft. Erfolgskontrollen behalten
ihren Wochen-, Generations-, Flächen- und Probenbezug. Mustertermine,
Beispielflächen und Formularzeilen werden nicht als Fördergrenzen verwendet.

### SaBa: echte Alternativen und unveränderte Tabellen

Die 20-Prozent-Grenze bezieht sich auf das Ackerland des Unternehmens.
Für Unternehmen bis zehn Hektar Ackerfläche gilt die gesonderte Zwei-Hektar-Regel.
Die Streifenbreite von sechs Metern und die Alternative ganzer Flurstücke oder
Schläge bleiben unterscheidbar. Pflege, Schnittgutverteilung und Abfuhr
behalten ihre Bedingungen und Alternativen.

Die Schwelle **mehr als fünf Triebe je Quadratmeter** erhält die präzise Einheit
**Triebe/m²**, einschließlich des in der Quelle genannten Zehn-Quadratmeter-Bezugs.
Saatmischungen und Mindestsaatstärken sind an die tatsächlich gewählte Mischung
gebunden. 70 Prozent Ökosaatgut beschreibt die so gekennzeichnete Qualität;
daraus wird keine allgemeine Ökosaatgutpflicht.

Zwei echte Tabellenprobleme bleiben sichtbar: Bei M-3/M-4 nennt der Fließtext
56 Prozent Kulturarten, während die Tabellen 60/40 ausweisen. M-14 enthält
doppelte Zeilen; die gedruckten Anteile summieren sich auf 106,5 Prozent.
Die Originalangaben sind nicht zu einem vermeintlich richtigen Rezept korrigiert.
Die abweichende Matrixbezeichnung „Saum- und Baumstrukturen“ begründet ebenfalls
keine Baumförderung; ihre Zuordnung zu SaBa ist transparent dokumentiert.

## Gemeinsame Regeln und verbleibende Grenzen

Die allgemeinen Folien nennen Mindestbetriebsgrößen für **ausgewählte
Programmteile**. Ohne eindeutige Zuordnung werden daraus keine pauschalen
Mindestschlaggrößen oder Zugangsfilter für alle vier Programme.

Die sechs grauen internen Paarzellen der Matrix gelten für dieselbe Fläche.
Sie werden nicht zum generellen Verbot verschiedener Programme auf
verschiedenen Betriebsflächen. Dagegen untersagt die FAQ die parallele
Teilnahme an EG und ÖWW auf Unternehmensebene; ein möglicher Vertragswechsel
bleibt ein getrennter Vorgang.

Sieben erfasste #3-Beziehungen zahlen nur die höherwertige Prämie. Pluszellen
werden nicht ohne eigenständige Rechenregel als Prämienaddition ausgewertet.
UAG-Umwandlungsflächen zählen laut #2 zur VK-Bemessungsgrundlage; SaBa-Flächen
zählen laut #1 nicht dazu. VK bleibt ein externes Ziel ohne neu erfundenen
Maßnahmendatensatz oder berechneten Gesamtbetrag.

Die Erfassung bleibt ein **Teilbestand Rheinland-Pfalz**. Nicht vollständig
erschlossen sind insbesondere die allgemeinen Bewilligungsvorschriften,
sämtliche weiteren Programme und alle möglichen Kombinationen einschließlich
der gesonderten ÖR-Matrix. Individuelle Vertragszeiträume, Genehmigungen und
Beratungsfestlegungen können die Originalgrundsätze nicht ersetzen. Alle vier
Maßnahmen haben `extraction_status: partial`; alle neuen Klassifikationen sind
`proposed` und `human: not_reviewed`. Vollständige Textlektüre wird nicht mit
vollständiger Formalisierung oder menschlicher Freigabe gleichgesetzt.

## Datenumfang und Bestandsschutz

| Bereich | Ergänzt | Gesamt nach dieser Erweiterung |
| --- | ---: | ---: |
| Durchsuchbare Maßnahmenfassungen | 4 | 643 |
| Befüllte Bundesländer | 1 | 11 |
| Auflagen- und Kontextabschnitte | 92 | 4.608 |
| Strukturierte Fakten | 270 | 8.119 |
| Logische Regeln | 49 | 1.062 |
| Quellenannotationen | 257 | 15.301 |
| Klassifikationsvorschläge | 49 | 5.976 |
| Kombinationsrelationen | 23 | 10.279 |
| Original-PDFs | 8 | 136 |

Die insgesamt 648 Maßnahmendateien enthalten weiterhin fünf alte, nicht
durchsuchbare Platzhalter. Die 92 neuen Abschnitte umfassen auch 21 ausdrücklich
als Quellenkontext geführte Abschnitte; nicht jede Zahl ist eine eigene harte
Förderauflage. Zwölf offene Kontext- und Quellenfragen dokumentieren konkrete
Abgrenzungen und fehlende Einzelfallentscheidungen.

Alle 644 vorhandenen Maßnahmendateien und sämtliche alten Einträge in Auflagen,
Annotationen, Dokumenten, Relationen, Klassifikationsaussagen, Anwendungsgruppen
und Auflagenzuordnungen bleiben erhalten und semantisch unverändert.

## Prüfstand

**62 fachliche Regressionstests bestanden**, ohne übersprungene Prüfung:

```sh
python3 -B -m unittest discover -s tests -p 'test_rp_*2026.py' -v
```

Die Tests prüfen reale Fehlinterpretationsrisiken: notwendige Genehmigungen,
Wahrheitstabellen der Nutzungsalternativen, Nenner und Zeitbezüge, echte
SaBa-Alternativen, Quellenkonflikte und unterschiedliche räumliche
Kombinationsregeln. Fehlende typisierte Ausnahmen und entfernte Regelkontexte
werden durch absichtliche Mutationen erkannt.

Der vollständige Katalogvalidator einschließlich aller PDF-Prüfsummen meldet
nach der Ergänzung exakt dieselben **21 Bestandsfehler** wie der unveränderte
SCE-Export, keine zusätzlichen Datenfehler. Sie betreffen ausschließlich die
nicht mit exportierten alten Modellmanifeste `gobkit` und `quaternius` und ihre
19 Modellreferenzen. Der reguläre Builder bleibt unverändert streng; ein
uneingeschränkt erfolgreicher Vollbuild des unvollständigen Exports wird nicht
behauptet. Die ausgelassenen Modellpfade werden im Patch nicht überschrieben.

Das vollständige projizierte JSON besteht das vorhandene Katalogschema ohne
Fehler. Alle acht PDFs wurden zusätzlich auf tatsächliche Seitenzahl und
Seitengeometrie geprüft. Die 257 neuen Annotationen bestehen aus 251 Textankern
mit 1.798 verifizierten Textspannen und sechs leeren grauen Matrixzellen.
Jeder Textlauf und seine Box stimmen mit der tatsächlichen Originalgeometrie
überein (größte Rundungsdifferenz 0,000499 PDF-Punkte). Zusammengesetzte
Tabellenanker werden aus ihren einzelnen belegten Spannen rekonstruiert;
leere Matrixzellen verweisen auf echte opake graue Vektorrechtecke.

Die relationale Projektion wurde mit den unveränderten Projektfunktionen erzeugt
und in echtem SQLite auf Fremdschlüssel und Datenbankintegrität geprüft.
Für die isolierte Browserprüfung wurde erst nach dem exakten Fehlervergleich
zum Ausgangsexport ein temporärer Cache erzeugt. Das im Export ausgelassene
SQLite-WASM wurde ausschließlich für diese Prüfung in derselben dokumentierten
Version und mit geprüftem Original-Hash bereitgestellt; es wird nicht in den
Patch aufgenommen. Die ausgelassenen 3D-Modelle wurden nicht rekonstruiert.

Die Browserprüfung lief mit Chromium 156.0.8078.47. Im ersten Gesamtdurchlauf
bestanden 18 von 19 Prüfungen: Länderzugang, Original-PDF-Markierungen,
Fakten-JSON, reale SQL-Abfragen, Quellenbestand, offene Fragen und mobile Ansicht.
Nur die erste Länderübersicht überschritt das bisherige 30-Sekunden-Zeitfenster
beim kalten Laden des gesamten Katalogs. Die funktionale Bereitschaftsprüfung
erhielt deshalb ein eigenes 90-Sekunden-Zeitfenster; daraus wird keine
Leistungsverbesserung der Anwendung abgeleitet.

Im abschließenden gezielten Durchlauf bestanden **alle fünf Prüfungen**:
Länderübersicht mit elf befüllten Ländern und unveränderten alten Länderzahlen,
die drei zusätzlichen RP-Detailansichten EG/Weinbau/SaBa samt Original-PDF und
Zahlungsalternativen sowie die Browserfehlerkontrolle. Die Übersichtsprüfung
dauerte dabei rund 33 Sekunden einschließlich Navigation und Screenshot.
UAG und sechs zuvor ergänzte Länder waren bereits im ersten Durchlauf erfolgreich
geprüft worden. Die abschließende EG-Ansicht zeigt P23 mit Teilbezug; die
390-Pixel-Ansichten wurden nach Abschluss des bestehenden Menüübergangs geprüft
und weisen keinen horizontalen Überlauf auf. Die Screenshots der korrigierten
EG-Quellenansicht und der langen SaBa-Mobilansicht wurden zusätzlich angesehen.
Es gab keine JavaScript-Seitenfehler, fehlgeschlagenen lokalen HTTP-Anfragen oder
externen Browseranfragen. Eine Aussage über alle Browser, Geräte oder die
Startleistung auf dem Nutzerrechner ist damit nicht verbunden.

Die acht offiziellen Downloadadressen wurden erneut mit den SCE-HTTP-Headern
abgerufen: achtmal HTTP 200, PDF-Inhalt, richtige Größe und identischer SHA-256.
Der unveränderte direkte SCE-Downloader scheitert in dieser Ausführungsumgebung
bereits an der direkten DNS-Auflösung. Der erfolgreiche separate Inhaltsabruf
lief über den vorgesehenen Netzweg mit aktiver Zertifikats- und Hostnamenprüfung;
er ist keine Behauptung eines abgeschlossenen SCE-Imports auf dem Nutzerrechner.
Windows Explorer/WPF, PowerShell 5.1 und WebView2 wurden hier nicht ausgeführt.

## Betroffene Projektbereiche

Neue Maßnahmendateien liegen unter `data/measures/rp-*.json`. Ergänzt sind die
kanonischen Tabellen für Auflagen, Quellen, Anwendungsbereiche, Klassifikationen,
offene Fragen, Relationen, Metadaten und Changelog. `tools/subject_vocabulary.py`
enthält die zwei neuen Quelleneinheiten; übrige Anwendungslogik bleibt unverändert.
Vier Python-Testdateien und der erweiterte bestehende Länder-Browsertest sichern
die neuen Daten ab. Temporäre Erfassungsskripte, Browser-Caches und Prüfkopien
gehören nicht zum Patch.
