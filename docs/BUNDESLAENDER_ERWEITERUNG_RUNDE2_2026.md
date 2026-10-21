# Zweite Ländererweiterung: Brandenburg, Sachsen-Anhalt und Mecklenburg-Vorpommern

**Erfassungs- und Abrufstand: 21.10.2026.** Diese Runde ergänzt Deja METT um drei
weitere Bundesländer mit zusammen **20 quellenbelegten Datensätzen**. Damit sind
**639 Maßnahmenfassungen aus zehn Bundesländern** durchsuchbar. Die fünf schon
vorhandenen Platzhalter bleiben außerhalb der Suche; auf Dateiebene enthält der
Katalog insgesamt 644 Maßnahmendatensätze.

Die Erweiterung ist additiv. Die bisherige Erfassung in Bayern,
Nordrhein-Westfalen, Baden-Württemberg, Hessen, Niedersachsen, Sachsen und
Schleswig-Holstein wird erhalten. Neue Landesbestände bestehen aus tatsächlich
ausgewerteten Programmausschnitten. Ein bevölkerter Landesfilter bedeutet keine
vollständige Erfassung aller Förderprogramme dieses Landes.

## Auswahl und tatsächlicher Umfang

| Bundesland | Erfasster Ausschnitt | Datensätze | Anforderungen | Fakten | Regeln | Zahlungskomponenten | PDF-Anker |
|---|---|---:|---:|---:|---:|---:|---:|
| Brandenburg | FP 3110, 3120, 3210, 3150 und 3230; Teile II A–E der Richtlinie vom 31.03.2026 | 5 | 133 | 341 | 109 | 22 | 165 |
| Sachsen-Anhalt | MS10–MS14, MS20, MS21 und MS30; Antragsunterlagen 2026 für Verpflichtungsbeginn 2027 | 8 | 72 | 139 | 4 | 8 | 102 |
| Mecklenburg-Vorpommern | Sieben Verpflichtungsvarianten 6.2–6.8 der Dauergrünlandrichtlinie vom 14.12.2023, ergänzt um Hinweise 2026 | 7 | 127 | 365 | 54 | 21 | 169 |
| **Neu insgesamt** | | **20** | **332** | **845** | **167** | **51** | **436** |

Die Zähleinheiten sind bewusst unterschiedlich benannt: Brandenburg enthält fünf
Förderprogramme mit internen Varianten; Sachsen-Anhalt acht ausdrücklich
ausgewiesene Bindungscodes; Mecklenburg-Vorpommern sieben nummerierte
Verpflichtungsvarianten. Eine Maßnahmenzahl ist daher keine Rangliste der
Fördervielfalt. Die 51 Zahlungskomponenten sind ebenfalls keine 51 zusätzlichen
Maßnahmen und dürfen nicht pauschal addiert werden.

Die Auswahl folgt vier Kriterien: erreichbare unveränderte Originalquellen,
eindeutige Fassungen und Codes, zusammenhängende fachliche Ausschnitte und eine
beherrschbare Prüfung der Bedingungen und Ausnahmen. Die drei ausgewählten
Länder bieten unterschiedliche, gut belegbare Inhalte: Grünland, Beweidung,
Ackernaturschutz, Streuobst, großkörnige Leguminosen, Blühstrukturen und spezielle
Dauergrünlandlebensräume.

Weitere Kandidaten wurden geprüft. Bei Rheinland-Pfalz blieb der unveränderte
Download zentraler EULLa-Programmgrundsätze trotz erreichbarer Übersichtsquellen
gesperrt. Beim Saarland enthielt der zugängliche Überblick widersprüchliche
Laufzeiten und Beträge; der ergänzende maßgebliche Originalzugang war nicht
zuverlässig erreichbar. Diese Länder werden in dieser Runde nicht als erfasst
gezählt. Die Quellen und konkreten Befunde stehen im
[Auswahlvergleich des MV-Berichts](MECKLENBURG_VORPOMMERN_DGL_2026.md).
Gemeinsame Quellen erzeugen auch keinen duplizierten Berliner Bestand.

## Original-PDFs und Lesedeckung

| Bundesland | Neue Original-PDFs | Enthaltene physische Seiten | Tatsächlich gelesene Seiten | Originalbytes |
|---|---:|---:|---:|---:|
| Brandenburg | 2 | 153 | 65 | 2.692.965 |
| Sachsen-Anhalt | 7 | 51 | 51 | 2.296.613 |
| Mecklenburg-Vorpommern | 3 | 94 | 46 | 2.551.896 |
| **Gesamt** | **12** | **298** | **162** | **7.541.474** |

Die beiden großen ergänzenden Dokumente wurden gezielt ausgewertet: von der
Brandenburger Antragsbroschüre die dokumentierten 32 Seiten, vom MV-Vortrag die
16 relevanten Seiten. Die übrigen Seiten bleiben im Original verfügbar. Sie
werden weder als vollständig geprüft noch als vollständig in Fakten zerlegt
ausgegeben. Beide ausgewählten Richtlinien, alle sieben ST-Dokumente und das
MV-FAQ wurden vollständig im Text gelesen. Tabellen, Prämien, Legenden und
kritische Formulierungen wurden zusätzlich an gerenderten Originalseiten geprüft.

Die vollständigen Downloadadressen, Fassungen, Seitenzahlen und SHA-256-Werte
stehen in `data/documents.json`, die erschlossenen Abschnitte in
`data/source_supplements.json` und die tatsächlichen Lesebereiche in
`data/classification_review.json`. Im Dashboard sind diese Informationen unter
**Quellenergänzungen & offene Fragen** erreichbar. Die Länderberichte enthalten
die Quellenlisten mit direkten amtlichen Downloadlinks:

- [Brandenburg: AUKM 2026](BRANDENBURG_AUKM_2026.md)
- [Sachsen-Anhalt: MSUL, Verpflichtungsbeginn 2027](SACHSEN_ANHALT_MSUL_2027.md)
- [Mecklenburg-Vorpommern: Dauergrünland](MECKLENBURG_VORPOMMERN_DGL_2026.md)

## Was die Datenerfassung leistet

Die 332 neuen Anforderungen enthalten Originalabschnitte mit Quellenbelegen,
845 strukturierte Fakten und 167 Regeln. Erfasst sind unter anderem Zahlungen
mit ihrer Einheit und Bedingung, Flächengrößen und Bezugsflächen, Nutzungsarten,
Tieralternativen, Schonflächen, Termine, Besatzdichten, Dünge- und
Pflanzenschutzvorgaben, Nachweise, genehmigungsabhängige Ausnahmen und
programmbezogene Verfahrenshinweise. 332 explizite Anwendbarkeitszuweisungen
ordnen die Anforderungen den jeweils betroffenen Datensätzen zu.

Gemeinsame Anforderungen werden über ihre Anwendbarkeit verwendet. Deshalb kann
die Summe der in einzelnen Maßnahmendetails sichtbaren Fakten über der Zahl der
eindeutigen Fakten liegen. Die bedingte Übernahme von 6.3- oder 6.5-Regeln in den
MV-Wiesenbrüterschutz bleibt an den gewählten Zweig und dessen Abweichungen
gebunden. Daraus werden keine unbedingten zusätzlichen Pflichten erzeugt.

Sachsen-Anhalt ergänzt 16 konkrete interne Kombinationsrelationen: zehn
Unvereinbarkeiten zwischen den fünf Grünlandbindungen, eine zwischen MS20 und
MS21 sowie fünf bedingte Kombinationen der Obstbaumpflege mit dem Grünlandunterwuchs.
Baum- und Hektarzahlungen werden dabei nicht zu einem unbelegten Gesamtbetrag
zusammengerechnet. Für die nicht vollständig erfassten BB-/MV-Kombinationsmatrizen
werden keine vermeintlich vollständigen Relationen erzeugt.

Inhaltliche Prüfung war besonders dort nötig, wo ähnliche Formulierungen
unterschiedliche Folgen haben:

- **ODER und UND:** Schafe oder Ziegen sind echte Alternativen. Doppelter
  Reihenabstand und halbierte Aussaatstärke beim BB-Lichtacker gelten dagegen
  gemeinsam.
- **Bezugsfläche:** Betrieblicher Mindestbesatz, Besatz einer Förderparzelle,
  Anteil einer Blühfläche und Größe des Elternschlags bleiben getrennt.
- **Termine:** „Nach“ behält eine strikte Grenze; relative Fristen werden nicht
  zu erfundenen festen Kalendertagen. Ein zweijähriger Mahdrhythmus wird nicht
  zu einer jährlichen Pflicht.
- **Genehmigung:** Eine beantragte Ausnahme ersetzt keine erteilte Zulassung.
  Die MV-Düngeerlaubnis verlangt gemeinsam die belegten Bodenbedingungen,
  Untersuchung und tatsächliche schriftliche Zustimmung.
- **Klassifikation:** Grünland-Pflugverbote werden nicht als Direktsaat
  klassifiziert. Eine Mahdruhe mit erlaubter Mähweide ist keine vollständige
  Bewirtschaftungsruhe. Teilflächen- und Ganzparzellenverbote bleiben unterscheidbar.
- **Zahlungsperiode:** In den ST-Prämienspalten fehlt ein ausdrücklicher
  Jahreszusatz. Die gespeicherten Beträge erhalten deshalb keine erfundene
  Jahres- oder Gesamtperiodenzusage.

Alle 20 neuen Datensätze bleiben **`extraction_status: partial`**.
Die **241 neuen Klassifikationsvorschläge** bleiben **`proposed`** mit
**`human: not_reviewed`**. Die Daten
erschließen belegte Inhalte für Recherche und Vergleich; sie sind kein
vollständiger automatisierter Förderfähigkeits- oder Zahlungsbescheid.

## Zeitlicher Bezug und offene Fragen

Die Richtlinienfassung, das Jahr eines Merkblatts, das Antragsjahr und der
Verpflichtungsbeginn werden getrennt gespeichert. Besonders Sachsen-Anhalt
benötigt diese Unterscheidung: Die Merkblätter stammen aus Februar/März 2026 und
betreffen Beginn **01.01.2027**. Die dokumentierte Einreichungsfrist
**15.05.2026** ist am Erfassungsdatum abgelaufen. Bei Grünland und Obst werden
in dieser Runde nur Erweiterungen bestehender Verpflichtungen angeboten. Die
Daten behaupten keine aktuell offene Neuantragstellung.

Die **31 neuen offenen Kontexte** benennen jeweils gesicherten Inhalt, fehlenden
Beleg beziehungsweise Konflikt und den vorgesehenen Klärungsschritt:

- **Brandenburg, zehn Kontexte:** Unterschiede zwischen der Richtlinie vom
  31.03.2026 und der älteren Broschüre vom 24.02.2026, unter anderem zu Beratung
  bei Streuobst, NC 213, Umwandlung 3216 und verspäteten Anträgen. Beide Fassungen
  bleiben nachvollziehbar. Hinzu kommen die externe XLSX-Kombinationsmatrix,
  konkrete Kulissen, Nutzungspläne und weitere externe Listen.
- **Sachsen-Anhalt, zehn Kontexte:** Der aktuelle konsolidierte Richtlinienvolltext
  ließ sich über den öffentlichen Landesrechtszugang nicht vollständig abrufen.
  Die sieben Original-PDFs tragen einen ausdrücklich als Merkblattserfassung
  begrenzten Bestand. Widersprüchliche Laufzeit-/Auszahlungsformulierungen,
  Sonderpflege zweijähriger Schonflächen und Einzelfallnachweise bleiben offen.
- **Mecklenburg-Vorpommern, elf Kontexte:** Die erreichbare Richtlinien-PDF nennt
  Anlagen 1 und 2, enthält aber deren Tabellen nicht. Weitere Grenzen betreffen
  das ergänzende Merkblatt, den Sanktionserlass, Flächenkulissen, individuelle
  Genehmigungen und den Unterschied zwischen Richtlinie und Verwaltungshinweisen
  zur Tagebucheinreichung.

Quellenkonflikte werden nicht durch eine frei gewählte Zahl oder eine scheinbar
sichere Förderzusage aufgelöst. Umfang und verbleibende Grenzen sind auch direkt
an den betroffenen Maßnahmen und Quellen sichtbar.

## Integration und Übergabe

Die Daten stehen in den vorhandenen kanonischen JSON-Dateien; neue Maßnahmen
haben jeweils eine eigene Datei unter `data/measures/`. Der normale Katalogbuild
erzeugt daraus die Browserdaten und die relationale SQLite-Abfrageprojektion.
Für die Erweiterung ist keine neue Datenbankstruktur erforderlich.

Das SCE-Paket verwendet zwölf geprüfte Download-Operationen für die öffentlich
verfügbaren Original-PDFs. Die PDF-Bytes wurden tatsächlich heruntergeladen und
gegen Hash und Größe geprüft. Sie werden entsprechend dem SCE-Vertrag nicht
zusätzlich als PDF-Nutzlast eingebettet. SCE zeigt die Downloadziele bei der
Übernahme an und prüft die Bytes vor der Anwendung. Andere Daten und neue
Dokumentation werden als reguläre Dateipatches geliefert.

Die detaillierten Ergebnisse der gemeinsamen Abschlussprüfung folgen im
nachstehenden Prüfprotokoll.

## Gemeinsames Prüfprotokoll

### Quellen, Schema und Bestandserhalt

- Alle zwölf neuen PDFs erneut direkt von den amtlichen Downloadadressen
  geladen: HTTP 200, PDF-Signatur, tatsächliche Größe und SHA-256 jeweils
  unverändert. Gesamtumfang 7.541.474 Bytes.
- Alle 436 neuen Anker gegen die PDF-Originale geprüft: **5.080 echte Textspannen
  auf 109 verwendeten Quellseiten**, ohne Text-/Koordinatenabweichung. Die 109
  Seiten mit gespeicherten Ankern sind eine andere Zähleinheit als die 162
  tatsächlich gelesenen Seiten.
- Gemeinsamer Katalogvalidator mit Prüfung aller Original-PDF-Hashes und
  JSON-Schema: **keine Daten- oder Schemafehler**.
- **Alle 624 ursprünglichen Maßnahmendateien und 116 ursprünglichen PDFs sind
  bytegleich erhalten.** Auch die bisherigen Zeilen in Anforderungen, Fakten,
  Regeln, Annotationen, Assertions, Relationen, Anwendbarkeit, Quelleninventar
  und offenen Kontexten sind erhalten. Bestehende Changelogtexte wurden nur
  durch zusätzliche Einträge ergänzt.
- Keine neuen IDs kollidieren mit dem Ausgangsbestand. Die 20 neuen
  Maßnahmendateien entsprechen genau den drei geprüften Landesbeständen.

### Fachliche und technische Regressionen

**57 neue Fachtests bestehen:** Brandenburg 23, Sachsen-Anhalt 17 und
Mecklenburg-Vorpommern 17. Sie prüfen konkrete Quellenbedeutungen einschließlich
Negativfällen: Genehmigungen, Ausnahmen, Bezugsflächen, Datumsgrenzen,
Nutzungsalternativen, Zahlungen, Quellenlücken und Taxonomieabgrenzungen.

Die vollständige Python-Suite wurde in **41 getrennten Dateiprozessen**
ausgeführt, um den Speicherverbrauch des gewachsenen Katalogs zu begrenzen.
**550 Testfälle wurden vollständig ausgeführt; 549 bestanden.** Ein
monolithischer Vorlauf endete ohne Abschlussbericht und wird nicht als
vollständiger Nachweis gezählt. Die dabei erkannte Abweichung von der
kanonischen Klassifikationsstruktur wurde behoben: Die acht neuen ST-Dateien
enthalten kein überflüssiges Inlinefeld `classifications`; die zentrale
Assertion-Tabelle bleibt die einzige gepflegte Klassifikationsquelle.

Der verbleibende Python-Testfall
`test_bundled_models_and_textures_match_their_manifest` meldet ausschließlich
123 fehlende Modell-/Texturdateien. Alle 123 Pfade sind im gelieferten
SCE-Inventar ausdrücklich als **omitted** ausgewiesen. Der Test wurde nicht
abgeschwächt, die Dateien wurden nicht in den Patch aufgenommen. Die übrigen
18 Testfälle derselben Datei bestehen.

Bei JavaScript wurden **51 Testdateien** ausgeführt. Zwei historische
Erwartungslisten für Wasserbüffel mussten um die quellenbelegten MV-Treffer 6.3
und 6.6 erweitert werden. Die Tier-Suchtreffer bleiben dabei von der engeren
Menge expliziter CAPRI-BUFF-Zuordnungen getrennt. Nach diesen gezielten
Korrekturen bestehen beide betroffenen Testdateien; insgesamt sind damit
**50 von 51 Testdateien erfolgreich**. Die verbleibende Datei
`taxonomy-animals.test.mjs` besteht in acht von neun Fällen; der eine Fehler
betrifft die ebenfalls ausdrücklich ausgelassene Bestandsdatei
`web/assets/animals/gobkit/sheep.png`. Es bleiben keine ungeklärten Fehler in
den Daten-, Quellen- oder Filtertests.

### Browser und sichtbares Ergebnis

**38 von 38 Browserprüfungen bestehen** in Chromium 156.0.8078.47:

| Suite | Erfolgreiche Prüfungen | Abdeckung |
|---|---:|---|
| Neue Länder, beide Ergänzungsrunden | 17 | Zehn befüllte Landesfilter, vollständige Erreichbarkeit aller neuen Datensätze, richtige PDF-Seite/Markierung, kanonischer Fakt-JSON-Verweis, SQL-Zählungen, offene Fragen, 390-Pixel-Ansicht |
| Abfragelabor | 16 | Filter-/SQL-Konsistenz, Ausnahmen, Originalbelege, Tastaturbedienung, Ergebnisgrenzen, CSV, Abbruch/Reset und Cache-Erneuerung |
| Quellenergänzungen | 5 | Quelleninventar, physische PDF-Seiten, eigene Belege offener Fragen, schmale Ansicht und Quellennavigation |

In diesen Abläufen gab es keine ungefangenen Anwendungsfehler, fehlgeschlagenen
lokalen Anfragen oder externen Netzwerkanfragen. Repräsentative Ansichten der
drei neuen Länder, PDF-Fundstellen und die schmale Darstellung wurden auch
visuell kontrolliert. Die für die Prüfung fehlenden Browserbibliotheken und
zwei alten Tier-Manifeste wurden ausschließlich in einer getrennten Testkopie
bereitgestellt; sie sind keine Projektänderungen.

**Nicht ausgeführt:** Windows/WPF, Windows PowerShell 5.1, Shell-/Clipboard-
Integration, WebView2 und die tatsächliche SCE-Anwendung auf dem Rechner des
Nutzers. Die unverändert ausgelassenen 3D-Dateien konnten hier nicht auf ihre
Bytes geprüft werden. Diese Grenzen betreffen keine als erfolgreich
ausgewiesene Prüfung der neuen Landesdaten.

### Endbestand

| Einheit | Vor dieser Runde | Ergänzung | Endbestand |
|---|---:|---:|---:|
| Durchsuchbare Maßnahmenfassungen | 619 | 20 | **639** |
| Befüllte Bundesländer | 7 | 3 | **10** |
| Eindeutige Anforderungen | 4.184 | 332 | **4.516** |
| Strukturierte Fakten | 7.004 | 845 | **7.849** |
| Regeln | 846 | 167 | **1.013** |
| Klassifikationsvorschläge/-assertions | 5.686 | 241 | **5.927** |
| Quellenanker | 14.608 | 436 | **15.044** |
| Original-PDFs | 116 | 12 | **128** |
| Konkrete offene Kontexte | 95 | 31 | **126** |
