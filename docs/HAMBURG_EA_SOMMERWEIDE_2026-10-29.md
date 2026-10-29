# Hamburg: Erschwernisausgleich Pflanzenschutz und Sommerweide

Erfassungsstand: 29.10.2026. Die beiden Verfahren sind **partiell modelliert**.
Die zugrunde liegenden Fassungen, tatsächlichen Prüfseiten und offenen
Vollzugsgrundlagen sind unten abgegrenzt. Die Erfassung belegt weder ein heute
offenes Antragsfenster noch einen individuellen Förderanspruch oder eine
erteilte Ausnahmegenehmigung.

## Datensätze und Umfang

| Datensatz | Erfasste Fassung | Zahlung und Bemessung |
| --- | --- | --- |
| [`hh-2023-ea-pflanzenschutz-2023`](../data/measures/hh-2023-ea-pflanzenschutz-2023.json) | Richtlinie vom 16.01.2023, veröffentlicht im Amtlichen Anzeiger Nr. 7 am 24.01.2023; Inkrafttreten mit Veröffentlichung, Bewilligungen nach dieser Fassung bis 31.12.2027 | Alternative Flächensätze von 382 EUR/ha/Jahr für produktives Ackerland oder 1.527 EUR/ha/Jahr für produktive Dauerkulturen; beantragbarer Ausgleich mindestens 300 EUR. |
| [`hh-2023-sommerweide-milchkuehe-2025`](../data/measures/hh-2023-sommerweide-milchkuehe-2025.json) | Hamburg-Anteil der konsolidierten Richtlinie vom 01.03.2023, geändert am 01.06.2024 und 09.12.2024; letzte Zahlungsänderung wirksam ab 01.03.2025, ergänzendes Merkblatt vom 05.03.2025 | 75 EUR/GVE und Verpflichtungsjahr; durchschnittlicher förderfähiger Milchkuhbestand im Weidezeitraum nach HI-Tier; jährlicher Gesamtbetrag je Empfänger strikt über 500 EUR. |

Die Ergänzung umfasst 65 quellennahe Auflagentexte, davon 23 zum
Erschwernisausgleich und 42 zur Sommerweide, 80 Annotationen, 60 strukturierte
Fakten, sieben Regelbäume und 14 kontextgebundene Klassifikationsaussagen.
Zwei offene Klassifikations-/Quellenfragen bleiben ausdrücklich dokumentiert.
Diese Zahlen beschreiben den Erfassungsumfang und keine fachliche
Vollständigkeit. Nicht vollständig strukturierte Passagen bleiben als
abgegrenzter Quellentext einschließlich `residual_spans` erhalten.

Es werden vorhandene Schemata, Einheiten, Taxonomien und Rollen verwendet.
Die Kataloggruppe `p2023` ersetzt weder die datierten Fassungen noch den
individuellen Bewilligungs- oder Verpflichtungszeitraum. Bestehende
Niedersachsen-Datensätze werden durch diese Hamburg-Ergänzung nicht geändert.

## Quellen und tatsächlich geprüfte Seiten

Seitenangaben bezeichnen physische PDF-Seiten, einschließlich vorhandener
Deckblätter. Sämtliche acht Dokumente liegen als Original-PDF im bereitgestellten
Bestand vor; `source_status` lautet `available_original`.

| Quelle | Textlich gelesen | Zusätzlich visuell geprüft | Dokument-Prüfstatus |
| --- | --- | --- | --- |
| [EA Pflanzenschutz](../sources/pdf/doc-supp-hh-erschwernisausgleich-pflanzenschutz.pdf) | S. 2–5, vollständiger EA-Artikel | S. 2–5 | `pdf_text_and_layout` |
| [Sommerweide-Richtlinie, konsolidierte Fassung](../sources/pdf/doc-supp-ni-hh-sommerweide-richtlinie-2024.pdf) | S. 1–9 vollständig, einschließlich Rassenanlage | S. 4 und 8–9 | `pdf_text` |
| [Änderungsrichtlinie vom 09.12.2024](../sources/pdf/doc-supp-ni-hh-sommerweide-aenderung-2024.pdf) | S. 1 vollständig | – | `pdf_text` |
| [Merkblatt vom 05.03.2025](../sources/pdf/doc-supp-ni-hh-sommerweide-merkblatt-2025.pdf) | S. 1–2 vollständig | S. 1–2 | `pdf_text_and_layout` |
| [Anzeige einer Abweichung wegen des Flächenzustands, Stand 28.02.2023](../sources/pdf/doc-supp-ni-hh-sommerweide-abweichung.pdf) | S. 1 vollständig | S. 1 | `pdf_text_and_layout` |
| [Antrag auf Ausnahmegenehmigung, Stand 28.02.2023](../sources/pdf/doc-supp-ni-hh-sommerweide-ausnahme.pdf) | S. 1 vollständig | S. 1 | `pdf_text_and_layout` |
| [Erklärung zur Hofübertragung](../sources/pdf/doc-supp-ni-hh-sommerweide-hofuebertragung.pdf) | S. 1 vollständig | – | `pdf_text` |
| [Weidetagebuch](../sources/pdf/doc-supp-ni-hh-sommerweide-tagebuch.pdf) | S. 1 vollständig | S. 1 | `pdf_text_and_layout` |

Damit sind 20 fachlich relevante physische Seiten textlich geprüft. Der
konservative Status `pdf_text` der neunseitigen Sommerweide-Richtlinie
behauptet keine Layoutprüfung sämtlicher Seiten; die tatsächlich zusätzlich
geprüften drei Seiten stehen ausdrücklich in der Review-Notiz.

Beim EA beginnt der Artikel auf S. 2 erst unten in der linken Spalte und setzt
sich in der rechten Spalte fort. Die vorhergehende Forschungsrichtlinie wird
nicht übernommen. Auf S. 5 wird nur der EA-Abschluss erfasst; die nachfolgenden
Straßen- und Planungsbekanntmachungen bleiben außerhalb des Datensatzes.
Alle Annotationen verwenden tatsächliche PDF-Textzeilenrechtecke und
quellengleiche Zitate. Es werden keine geschätzten Ganzseitenrechtecke
verwendet.

## Erschwernisausgleich: fachliche Entscheidungen

Die Förderung setzt produktiv genutzte Acker- oder Dauerkulturflächen in
Hamburg voraus. Die Fläche muss sowohl in einer der ausdrücklich genannten
Schutzgebietskategorien als auch innerhalb von Natura 2000 liegen. Die
Schutzgebietskategorie und Natura-2000-Lage sind deshalb als gemeinsame
Voraussetzungen modelliert, nicht als frei austauschbare Alternativen
(EA-Richtlinie, PDF-S. 3, Ziffer 3).

Der Pflanzenschutzbezug umfasst den in § 4 Absatz 1 PflSchAnwV bezeichneten
Verzicht auf bestimmte Herbizide und Insektizide. Daraus wird kein vollständiges
Pflanzenschutzmittelverbot, keine allgemeine Insektizidfreiheit und keine
Ökolandbaupflicht abgeleitet. Begünstigtenkreis, Unternehmensausschlüsse,
Eigenbewirtschaftung, Verwaltungsanforderungen und externe rechtliche
Grundanforderungen bleiben quellengebunden erhalten (PDF-S. 2–3).

Drei flächenbezogene Förderausschlüsse sind als Alternativen verbunden:
fehlende landwirtschaftliche Erzeugung, eine im betreffenden Kalenderjahr
zugelassene Ausnahme nach § 4 Absatz 2 PflSchAnwV oder bereits bestehende
AUKM-Förderung einschließlich Vertragsnaturschutz auf derselben Fläche.
Ein bloßer Ausnahmeantrag erfüllt den zweiten Ausschluss nicht. Für die
zentrale Verknüpfung mit den übrigen Hamburg-Verfahren steht der gemeinsame
Quellenanker `a-hh-ea-flaechenausschluesse-2023-p3` zur Verfügung; diese
Teilerfassung legt keine doppelten internen Kombinationsrelationen an
(PDF-S. 3, Ziffer 3).

Die beiden Jahresprämien sind Flächennutzungsalternativen. Sie werden weder
addiert noch als zwei eigenständige Förderverfahren geführt. Die Schwelle
von 300 EUR ist einschließlich des Grenzwertes modelliert. Die gesonderte
10.000-EUR-Grenze betrifft die Transparenzveröffentlichung und ist keine
Zahlungsobergrenze (PDF-S. 4, Ziffern 4.4 und 6.6).

Antragsverfahren, jährliche Zahlungsanträge, Nachweise, Kontrollen,
Rückforderungen und Prüfungsrechte bleiben als datierter Quellenkontext
erhalten. Die Richtlinie verweist dynamisch auf spätere GAK-Beschlüsse.
Diese Erfassung behauptet daher keine vollständige Prüfung sämtlicher
späterer Änderungen. Die dokumentierte Befristung wird genau übernommen;
eine pauschale Kennzeichnung als unverändert geltendes aktuelles Recht wird
nicht daraus abgeleitet (PDF-S. 4–5).

## Sommerweide: fachliche Entscheidungen

### Zeitstand, Geltungsbereich und Zahlung

Das erfasste Verfahren gilt für den Hamburg-Bestand. Der ausdrückliche
länderübergreifende Bezug der Quelle bleibt erhalten: Betriebssitz und Stall
müssen in Niedersachsen oder Hamburg liegen; einbezogen sind alle
förderfähigen Milchkühe des Betriebes in beiden Ländern. Die Teilnahme
erlaubt keine freie Auswahl einzelner Kühe aus dieser Herde. Erfasst sind
Selbstbewirtschaftung und Milcherzeugung, nicht eine allgemeine Förderung
jeder Rinderhaltung (Richtlinie, PDF-S. 2–3, Ziffern 2–4).

Die Grundlaufzeit des Erlasses und dessen Antragsverfahren 2023–2027 werden
von der letzten Zahlungsänderung getrennt. Die Änderungsrichtlinie streicht
Ziffer 5.3 Absatz 2 mit Wirkung zum **01.03.2025**. Der unbekannte frühere
Absatzinhalt wird nicht rekonstruiert, und der konsolidierte Zahlungsstand
wird nicht auf frühere Fassungen zurückprojiziert
([Änderungsrichtlinie](../sources/pdf/doc-supp-ni-hh-sommerweide-aenderung-2024.pdf),
PDF-S. 1).

Ein Verpflichtungsjahr läuft vom 1. Januar bis 31. Dezember. Der Satz von
75 EUR wird je **GVE**, im vorhandenen Datenmodell `unit: gv`, erfasst.
Bemessungsgrundlage ist der durchschnittliche förderfähige Milchkuhbestand
während des Weidezeitraums nach HI-Tier. Ein Stichtagsbestand oder eine
kopfbezogene Prämieneinheit wäre unzutreffend. Die jährliche Bagatellgrenze
lautet **mehr als** 500 EUR; genau 500 EUR reichen nicht aus (Richtlinie,
PDF-S. 3–4, Ziffern 4.1.5 und 5.2–5.4).

### Weide, Futterfläche und Ausnahmen

Die Milchkuhdefinition setzt ein weibliches Rind mit mindestens einer Kalbung
und Zugehörigkeit zur Rassenanlage voraus. Die 29 Rassenschlüssel auf
PDF-S. 8–9 wurden vollständig gelesen und visuell geprüft, einschließlich
98 für Fleischrind-Milchrind-Kreuzungen und 99 für Milchrind-Milchrind-
Kreuzungen. Diese Schlüssel sind keine Flächennutzcodes und begründen keine
Pflicht, jede genannte Rasse zu halten.

Je förderfähiger Milchkuh werden **2.000 m² Gras- und Grünfutterfläche ohne
Mais** sowie **1.000 m² verfügbare Weidefläche** getrennt geführt. Die zweite
Vorgabe wird nicht zu einer eigenständigen Besatzobergrenze jedes einzelnen
Schlags umgedeutet. Dauergrünland, Dauerweideland, Wechselgrünland,
Ackergras und Kleegras sind zulässige Nutzungsalternativen; eine ausschließliche
Dauergrünlandpflicht entsteht nicht (Richtlinie, PDF-S. 4, Ziffern 6.1–6.3).

Alle betroffenen Milchkühe müssen vom **16. Mai bis einschließlich
15. September** täglich mindestens **sechs Stunden** weiden. Die Regel bewahrt
die ausdrücklich bestimmten Ausnahmen und ihre unterschiedlichen Bedingungen
(Richtlinie, PDF-S. 4–5, Ziffern 6.4–6.7):

- Eine tierärztliche Verordnung gilt für den darin bezeichneten Zeitraum.
- Eine offenkundige Erkrankung kann nach eigener Einschätzung höchstens
  drei aufeinanderfolgende Tage rechtfertigen.
- Ein voraussichtlicher Kalbetermin muss weniger als 14 Tage entfernt sein.
  Daraus folgt keine pauschale Ausnahme für alle Trockensteher.
- Ein am Standort zu erwartendes Unwetter erfordert zugleich eine regionale
  DWD-Warnung der Stufe 3 oder höher.
- Ein ungeeigneter Flächenzustand erfordert eine vorherige Anzeige bei der
  Bewilligungsbehörde.
- Weitere vorübergehende Abweichungen nach Ziffer 6.7 erfordern dagegen
  eine vorherige Genehmigung. Die beiden Verfahren sind nicht austauschbar.

Freier Zugang zu ausreichend Tränkewasser und die laufende, unverzügliche
Dokumentation im Weidetagebuch bleiben eigenständige Anforderungen.
Die bereitgestellten Anzeige- und Genehmigungsformulare konkretisieren
Vollzugsschritte. Ihre leeren Felder und die Existenz eines Antragsformulars
belegen keine erfolgte Anzeige oder erteilte Genehmigung.

Die Anzeige nach Nr. 6.4 und der Genehmigungsantrag nach Nr. 6.7 tragen jeweils
den **Formularstand 28.02.2023** in der Fußzeile von PDF-S. 1. Diese Datierung
war im Dokumentregister und Downloadinventar bisher nicht bestätigt und ist
nun mit eigenen Textrechtecken belegt. Der Abruf vom 29.10.2026 und die
Zahlungsfassung ab 01.03.2025 bleiben davon getrennt; eine aktuelle
Vollzugsgeltung der älteren Formulare ist damit nicht nachgewiesen.

Beide Formulare unterscheiden Abweichungen für alle Milchkühe und für einzelne
Tiere/Gruppen. Nur für den zweiten Fall ist eine Liste der Ohrmarkennummern
anzuhängen. Diese Auswahl bleibt als Formularwortlaut im `source_context`
erhalten. Sie schafft weder eine allgemeine Ohrmarkenlistenpflicht noch eine
frei wählbare Teilherde bei der Teilnahme am Förderverfahren. Eine erteilte
Genehmigung oder eine tatsächlich ausgefüllte Auswahl bleibt eine fehlende
Einzelfallunterlage.

### Weitere Vollzugsbedingungen

Das Verbot weiterer öffentlicher Mittel betrifft vergleichbare Leistungen.
Es wird daraus kein pauschales Verbot sämtlicher flächenbezogenen Programme
abgeleitet. Belegaufbewahrung von mindestens sechs Jahren nach Ende der
Verpflichtung, Mitwirkung und Kontrollrechte sind erfasst. Die Auszahlung
nach dem 1. Dezember des Antragsjahres bis zum 30. Juni des Folgejahres wird
als Zahlungszeitraum geführt und nicht als Antragsfenster
(Richtlinie, PDF-S. 5–6).

Bei Hofübertragung sind die Anzeige binnen 14 Kalendertagen und die Übernahme
sowie Einhaltung der Verpflichtung durch den Nachfolger getrennt erhalten.
Ohne entsprechende Übernahme und Einhaltung entsteht keine Auszahlung für
den übertragenen Verpflichtungsteil. Die 15-Tage-Frist für höhere Gewalt
wird dagegen in **Arbeitstagen**, gerechnet ab der Möglichkeit zur Mitteilung,
geführt (Richtlinie, PDF-S. 6–7). Das Übertragungsformular ändert die
grundsätzliche Gesamtbetriebsbindung nicht zu einer frei wählbaren Teilherde.

## Klassifikationen und offene Quellenfragen

Alle 14 Aussagen verwenden vorhandene Klassen, bleiben `proposed` und
`human: not_reviewed`. Faktverweise, Anwendbarkeit und berechneter
`rule_context` sind verknüpft; Alternativen und Ausnahmen bleiben im jeweiligen
Kontext sichtbar.

| Bereich | Gesicherte Zuordnung | Abgrenzung |
| --- | --- | --- |
| EA-Flächennutzung | CAPRI `ARAB` und `PERM`; JRC-CSP `ARAB` | Ackerland und Dauerkultur sind bedingte Alternativen. JRC-CSP `OPRM` bedeutet sonstige Dauerkulturen und wird nicht als Oberklasse aller Dauerkulturen verwendet. |
| EA-Bewirtschaftung | JRC `P23` und `Z17` | Selektiver Pflanzenschutzverzicht und Natura-2000-Bezug; kein `P21X`-Vollverbot, kein pauschales `P213` und keine Tierklassifikation aus allgemeinen Begünstigtendefinitionen. |
| Sommerweide-Tiere | CAPRI `DCOW`, JRC-CSP `DCOW`, Eurostat `A2300F` | Milchkuhdefinition und tatsächliche Milcherzeugung belegt; keine Übertragung auf beliebige Rinder oder wildlebende Tiere. |
| Sommerweide-Bewirtschaftung | JRC `G11` und `A13` | Konkrete Weide-/Tierhaltungsauflagen mit Quellenbezug; Zeitraum und Dauer sowie Ausnahmen bleiben angebunden. |
| Sommerweide-Flächen | JRC-CSP `GRAS` oder `ARAB`; CAPRI `GRAS` oder `GREF` | Bedingte zulässige Nutzungsalternativen. Die Quelle erzwingt keine bestimmte einzelne Alternative. |

Für den EA fehlt die konkrete Nutzung zur feineren CSP-Zuordnung der
Dauerkulturfläche. Daneben bleiben aktuelle Vordrucke, flächenbezogene
Schutzgebiets- und Nutzungsnachweise sowie dynamisch einbezogene Rechts- und
GAK-Fassungen externe Voraussetzungen.

Das Sommerweide-Merkblatt vom 05.03.2025 nennt zusätzliche
Milchliefernachweise für Januar bis einschließlich März, eine ergänzende
dreitägige Meldeangabe und ausdrücklich seinen fehlenden eigenständigen
Rechtsgrundlagencharakter. Diese datierten Aussagen bleiben als
`source_context` erhalten. Die missverständliche Nutzcodezeile lautet
im Original „ausschließlich NC mit ausdrücklicher Mahdnutzung“. Sie wird
nicht stillschweigend in einen gegenteiligen Wortlaut geändert. Für eine
konkrete Nutzcodeentscheidung fehlen die jeweils maßgebliche ANDI-Nutzcodeliste
und eine Klärung dieser Zeile durch die zuständige Stelle
([Merkblatt](../sources/pdf/doc-supp-ni-hh-sommerweide-merkblatt-2025.pdf),
PDF-S. 1–2).

Weitere kleinere Quellenabweichungen sind transparent erhalten: Die
Richtlinienanlage schreibt bei Rassenschlüssel 52 „Normande“, das Merkblatt
„Normanne“; verwendet wird der Richtlinienwortlaut. Der Tagebuchkopf nennt
Unwetterwarnungen bis zu drei Tagen und Trockensteher in verkürzter Form.
Daraus werden keine erweiterten allgemeinen Ausnahmen gegenüber Ziffer 6.4
der Richtlinie formalisiert. Individuelle Tierdaten, Tagebücher, Anzeigen,
Genehmigungen und Bewilligungen bleiben Einzelfallnachweise.

## Prüfung und Integration

Der bereitgestellte Repository-Stand enthielt beide Maßnahmen bereits. Die
erneute Quellenprüfung bestätigt die bisherigen materiellen Kernbedingungen,
Zahlungen, Ausnahmen und Klassifikationsabgrenzungen. Dieser Nachtrag ändert
zwei Formularkontexte, ihre Fassungsangaben und vier zusätzliche Quellenanker;
er erzeugt keine weiteren Verfahren, Förderfakten oder Regelbäume. Die oben
genannten EA-Ziffernverweise und der Verweis auf das Sommerweide-
Verpflichtungsjahr wurden am Original berichtigt.

Der ausgeführte Befehl
`python3 -m unittest discover -s tests -p 'test_hamburg_ea_sommer*.py'`
ergab **16 bestandene Tests**. Die 13 vorhandenen Tests in
[`tests/test_hamburg_ea_sommerweide.py`](../tests/test_hamburg_ea_sommerweide.py)
decken Zahlungen, Gebietsbedingungen, Ausnahmen und Fristeinheiten ab.
Die drei zusätzlichen Tests in
[`tests/test_hamburg_ea_sommer_followup.py`](../tests/test_hamburg_ea_sommer_followup.py)
prüfen die Trennung von Formular-, Abruf- und Zahlungsfassung, den Ausschluss
neuer Teilnahme-/Genehmigungsfakten aus den Formularoptionen im tatsächlichen
Faktensuchindex sowie die neuen Rechtecke gegen die Original-PDF-Textgeometrie.

Der Kataloglauf mit `python3 -m tools.build_catalog --check --verify-pdfs`
wird mit dem abschließenden Gesamtstand im Hauptbericht ausgewiesen. Die im
SCE-Export nicht mit Inhalt bereitgestellten Dateien
`web/assets/animals/gobkit/manifest.json` und
`web/assets/animals/quaternius/manifest.json` werden durch diesen Nachtrag
nicht ersetzt. Die Erfassung bleibt partiell und ist keine menschliche
fachliche Freigabe.
