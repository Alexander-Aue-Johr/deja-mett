# Brandenburg: AUKM Biodiversität und Bodenschutz, Teil II A–E

**Folgeprüfung vom 29.10.2026:** Der folgende Text dokumentiert den Importstand vom 21.10.2026. Die unabhängigen Korrekturen, die erschlossene Kombinationsmatrix und der aktuelle Prüfstatus stehen im [neuen Prüfbericht](BRANDENBURG_AUKM_PRUEFUNG_2026-10-29.md). Frühere Prüfbehauptungen dieses Importberichts wurden dabei nicht als Beweis übernommen.

Stand der Quellenprüfung: **21. Oktober 2026**. Dieser Bericht beschreibt den neuen, bewusst begrenzten Brandenburg-Bestand für Deja-METT. Er dokumentiert die Quellen, die fachlichen Entscheidungen und die verbleibenden Grenzen. Die Erfassung ist maschinell kuratiert und **nicht menschlich oder behördlich freigegeben**.

## 1. Ergebnis und Abgrenzung

Erfasst sind **fünf tatsächliche Förderprogramme** der amtlichen Richtlinie vom 31. März 2026. Die Varianten und Zuschläge bleiben innerhalb ihrer Programme. Sie werden weder zu zusätzlichen Programmen noch zu einem zweiten Landesbestand Berlin gezählt.

| Förderprogramm | Katalog-ID | Inhalt | Zahlungskomponenten |
|---|---|---|---:|
| FP 3110 | `bb-2023-aukm-fp3110-2026` | Naturschutzorientierte Grünlandbewirtschaftung | 9 |
| FP 3120 | `bb-2023-aukm-fp3120-2026` | Naturschutzorientierte Beweidung | 4 |
| FP 3210 | `bb-2023-aukm-fp3210-2026` | Naturschutzorientierte Ackernutzung | 7 |
| FP 3150 | `bb-2023-aukm-fp3150-2026` | Erhalt und Pflege von Streuobstbeständen | 1 |
| FP 3230 | `bb-2023-aukm-fp3230-2026` | Anbau großkörniger Leguminosen | 1 |

Der Teilbestand enthält **133 eigenständige Anforderungen, 341 Fakten, 109 Regeln, 87 Klassifikationsvorschläge, 165 Quellenannotationen, 22 Zahlungskomponenten und 10 offene Kontexte**. Gemeinsame Regeln sind einmal gespeichert und über 133 explizite Zuordnungen den jeweils betroffenen Programmen zugewiesen. Die Summe der in den fünf Detailansichten sichtbaren Fakten ist deshalb größer als die Zahl der eindeutigen Fakten.

Alle fünf Programme haben `record_scope: measure` und `extraction_status: partial`. Die Fakten und Regeln erschließen konkrete Kernaussagen; sie bilden keine vollständige ausführbare Förderentscheidung. Die Originalabschnitte bleiben mit ihrer jeweiligen Fassung, lokalen Textspannen und echten PDF-Koordinaten erhalten. Ein positives Such- oder Klassifikationsergebnis bestätigt weder einen Förderanspruch noch eine aktuell geöffnete Neuantragstellung. Insbesondere wird aus der Fassung 2026 keine neue Antragsöffnung für 2027 abgeleitet.

Nicht importiert wurden die Richtlinienteile F–H (FP 3180, 3160, 3170), weitere Programme der Antragsbroschüre, die gesamte Öko-Regelungswelt, Natura-2000-Ausgleich oder eine bloße Kopie der teilweise mit Berlin gemeinsamen Förderung. Diese Grenzen stehen auch im Quelleninventar.

## 2. Amtliche Originaldateien

Ausgangspunkt war das [Förderportal des MLEUV für AUKM Biodiversität und Bodenschutz](https://mleuv.brandenburg.de/mleuv/de/service/foerderung/landwirtschaft/foerderung-aukm-biodiversitaet-und-bodenschutz/). Die Dateien wurden von amtlichen URLs unverändert heruntergeladen. Für die spätere SCE-Übernahme sind sie als Downloads mit tatsächlichem SHA-256 und tatsächlicher Dateigröße vorgesehen, nicht als eingebettete Nutzlast oder nacherzeugte PDF.

### 2.1 Richtlinie vom 31. März 2026

- Original: [RL-AUKM-Biodiversitaet-Bodenschutz.pdf](https://mleuv.brandenburg.de/sixcms/media.php/9/RL-AUKM-Biodiversitaet-Bodenschutz.pdf)
- Dokument-ID: `doc-supp-bb-aukm-biodiversitaet-2026`
- Ziel: `web/pdf/doc-supp-bb-aukm-biodiversitaet-2026.pdf`
- Umfang: **33 physische PDF-Seiten**, **480.175 Bytes**.
- SHA-256: `0efda2f85b4604bce3880850d1aad446fba6ddf3846a325cfc4f331bd66afdb7`
- Fassung: 31.03.2026; Inkrafttreten 01.01.2026; Außerkrafttreten 31.12.2029.

**Alle 33 Seiten wurden als Text gelesen.** Teil I steht auf Seiten 1–8, die ausgewählten Teile II A–E auf Seiten 9–19, die nicht importierten Teile F–H auf Seiten 19–25 und Teil III auf Seiten 25–28. Der Sanktionsanhang auf Seiten 29–31, der außerhalb des Teilbestands liegende Anhang 2 auf Seite 32 und der RGV/GVE-Schlüssel auf Seite 33 wurden ebenfalls gelesen. Die Seiten 9, 10, 11, 17, 19, 29 und 33 wurden zusätzlich als gerenderte Seitenbilder geprüft.

Die allgemeinen Regeln gelten im Import nur, soweit sie die fünf ausgewählten Programme tatsächlich betreffen. Die nach Tiergenressourcen verlangten Einzeltiereinträge wurden beispielsweise nicht als gemeinsame Pflicht aller Flächenprogramme ausgegeben. Der RGV/GVE-Schlüssel erzeugt keine Tierhaltungsklassifikation aus bloßen Tabellenzeilen. Die Sanktionsmatrix bleibt ein belegter Originalkontext; es wurde kein unvollständiger automatischer Sanktionsrechner daraus gebaut.

### 2.2 Agrarförderantrag 2026

- Original: [Agrarförderantrag 2026 – Erläuterungen und Hinweise](https://mleuv.brandenburg.de/sixcms/media.php/9/Agrarfoerderantrag2026-Hinweisbroschuere-Antragsjahr2026.pdf)
- Dokument-ID: `doc-supp-bb-agrarfoerderantrag-2026`
- Ziel: `web/pdf/doc-supp-bb-agrarfoerderantrag-2026.pdf`
- Umfang: **120 physische PDF-Seiten**, **2.212.790 Bytes**.
- SHA-256: `1e32cd347fd0f77581e7360f94156fdf0e7ca3467737fb3958b01a99c5654bc9`
- Im Impressum ausgewiesener Stand: **24.02.2026**.

Diese ergänzende Broschüre wurde in den Bereichen **1–2, 7–12, 14–16, 36, 76–78 und 81–97** gelesen: insgesamt 32 Seiten. Die übrigen Seiten sind als Bestandteil der Originaldatei verfügbar, aber nicht als vollständig geprüft deklariert. Sichtprüfungen erfolgten auf den Seiten 12, 81, 82, 83, 84, 85, 88, 95 und 97.

Die Broschüre liefert Antragsbindungen, Nutzungscodes, konkrete Verfahrenshinweise für 2026, Kulissenüberdeckung und die Präzisierung der Teilmahd. Weil sie zeitlich vor der Richtlinie liegt und einzelne Angaben abweichen, wurde sie nicht pauschal als gleichlautende oder vorrangige Fassung behandelt.

### 2.3 Externe Kombinationstabelle

Die amtlich verlinkte [Kombinationstabelle AUKM Natura ÖR](https://mleuv.brandenburg.de/sixcms/media.php/9/Kombinationstabelle-AUKM-Natura-%C3%96R.xlsx) wurde zusätzlich unverändert heruntergeladen und im schreibgeschützten Verfahren eingesehen. Die Prüfung nutzte den Spreadsheets-Workflow. Es wurde keine bearbeitete Arbeitsmappe erzeugt und keine Excel-Datei als PDF ausgegeben.

- Umfang: sieben Tabellenblätter, 96.510 Bytes.
- In der Kombinationstabelle ausgewiesener Stand: 11.03.2026.
- SHA-256: `408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda`.

Die vollständige Kreuzmatrix wurde **nicht** als geprüfte Relationstabelle in Deja-METT übernommen. Der neue Bestand enthält daher keine aus dieser Matrix erzeugten `relations`-Einträge. Die konkreten, ausdrücklich in den beiden PDFs genannten Kombinationsbedingungen sind als solche erfasst. Andere Kombinationen und mögliche Prämienanpassungen müssen anhand der aktuellen Originalmatrix einschließlich Legende und Fußnoten geprüft werden. Der Katalog benennt diese Grenze ausdrücklich in `open-bb-combination-matrix-2026`.

## 3. Fachliche Erfassung der fünf Programme

### FP 3110: Grünlandbewirtschaftung

Die Grundförderung von **165 EUR/ha/Jahr** ist ausschließlich zusammen mit mindestens einer zulässigen Zusatzförderung beantragbar. Die acht Zusatzsätze sind **49, 130, 146, 97, 104, 111, 40 und 59 EUR/ha/Jahr**. Sie sind weder beliebig untereinander kombinierbar noch pauschal zu einem Gesamtsatz addiert. Die Zusatzgruppen 1–3 und 4–6 schließen sich laut Richtlinie gegenseitig aus. Die PDF-Hinweise zu ÖR 4, Bindung 11Z und 3182 bleiben ausdrücklich bedingte Kombinationen.

Die Nutzungstermine behalten ihre strikten Grenzen: erste Nutzung **nach** dem 1. Juli bzw. **nach** dem 15. Juli; bei Nutzungspause erste Nutzung **vor** dem 15. Juni und jede weitere Nutzung **nach** dem 31. August. Behördliche Abweichungsmöglichkeiten stehen gesondert mit ihrer Zuständigkeit und Voraussetzung. Sie werden nicht zu einem allgemeinen Recht auf selbst gewählte Terminverschiebung.

Die Mindestbesatzdichte **0,3 RGV/ha** bezieht sich auf die **Dauergrünlandfläche des Betriebs**, nicht allein auf die beantragte Parzelle. Sie gilt ausschließlich bei Zusatzförderung 2 oder 3 / Bindung 3111B oder 3111C. Die E1-/E2-Flächen werden nach dem ergänzenden Antragshinweis nicht in den Nenner der Tierbesatzermittlung aufgenommen.

Bei Teilmahd gelten höchstens **50 % je Mahdtermin** und mindestens **10 Tage Abstand**, jeweils nur für die erste Nutzung. Die Broschüre präzisiert den Abstand zwischen Abschluss der ersten Hälfte und Beginn der zweiten Hälfte; einzelne Arbeitsschritte innerhalb einer Hälfte sind möglich. Beweidung ersetzt diese vergütete erste Teilmahd nicht. Spätere Beweidung bzw. weitere Schnitte bleiben möglich.

Jährliche Nutzung ist als **Beweidung oder Mahd mit Beräumung** modelliert. Bis zu 10 % jährlich wechselnde Überjährigkeitsflächen bleiben zugelassen; dieselbe Fläche muss mindestens alle zwei Jahre genutzt werden. Die Handlungsfakten beziehen sich auf den tatsächlich genutzten Anteil. Die Nutzungsalternativen erzeugen keinen gleichzeitigen Zwang zu Mahd und Beweidung.

### FP 3120: Naturschutzorientierte Beweidung

Vier Varianten unterscheiden Flächentyp und Tiergruppe:

| Fläche und Tiergruppe | Satz je ha und Jahr |
|---|---:|
| Heide mit Schafen, Ziegen und/oder Equiden | 346 EUR |
| Heide mit Rindern | 161 EUR |
| Ertragsarmes Dauergrünland / GL-ELP mit Schafen, Ziegen und/oder Equiden | 258 EUR |
| Ertragsarmes Dauergrünland / GL-ELP mit Rindern | 111 EUR |

Schafe, Ziegen und Equiden sind echte Alternativen oder Kombinationen. Aus einer zulässigen Tierart wird kein Nachweis tatsächlicher Haltung. Das allgemeine Wort Rinder wird nicht zu Milchkühen verengt. Der spezielle Ausschluss der Kombinationen 3182 und 3111 gehört zur beweideten **NC-492-/GL-ELP-Fläche**. Er gilt nicht undifferenziert für alle vier Varianten.

Die jährliche Beweidung und die 10-%-Ausnahme wurden erfasst. Düngungs- oder Pflanzenschutzverbote aus benachbarten Programmen wurden nicht auf FP 3120 übertragen.

### FP 3210: Naturschutzorientierte Ackernutzung

Die fünf Fördergegenstände bleiben ein Programm: Feldvogelinsel **305 EUR/ha/Jahr**, Lichtacker **180 EUR/ha/Jahr**, Ackerland als extensives Grünland **320 EUR/ha/Jahr**, dauerhafte Umwandlung in extensives Dauergrünland **1.600 EUR/ha/Jahr** und extensive Natura-2000-Ackernutzung **170 EUR/ha/Jahr**. Die beiden Zuschläge zum letzten Gegenstand betragen **156 EUR/ha/Jahr** für vollständigen Düngungsverzicht und **150 EUR/ha/Jahr** für die förderfähigen alten Sorten. Die Ganzschlag- und Streifenform des Lichtackers erzeugen keinen zusätzlichen Programmdatensatz und keinen doppelten Fördersatz.

Bei Feldvogelinseln wurden die Bezugsflächen getrennt: Elternparzelle mindestens **5 ha**; einzelne Insel **0,5–2 ha**; Inselbreite mindestens **50 m**; alle Inseln zusammen höchstens **50 %** der Parzelle; mindestens **50 m** Abstand zu vertikalen Strukturen. Die Bewirtschaftungsruhe beginnt **genau am 1. März** und endet mit der Ernte der angrenzenden Hauptfrucht. Ein späterer Beginn ist nicht durch einen unpassenden `gte`-Operator freigegeben. Die Düngungs- und Pflanzenschutzverbote sind an diese Bewirtschaftungsruhe und die Insel gebunden.

Beim Lichtacker gelten **doppelter Reihenabstand und halbierte Aussaatstärke gemeinsam**. Höchstens 4 % der angemeldeten betrieblichen Ackerfläche dürfen dieser Verpflichtung unterliegen. Die Breite von **10–50 m** gilt ausschließlich für die Streifenalternative. Sie wurde nicht auf den ganzen Schlag übertragen. Die Nutzcodes 171 und 411 bleiben als Maisausschlüsse erhalten.

Temporäre Grünlandnutzung (3214) und dauerhafte Umwandlung (3216) behalten ihre Unterschiede: Vorjahreskulturausschluss NC 422/424/433 nur bei 3214; Hauptbodennutzung bleibt bei 3214 Ackerland, wird bei 3216 Dauergrünland. Jegliche Stickstoffdüngung ist auf der entstandenen Grünlandfläche verboten. Andere ausdrücklich genannte mineralische Nährstoffe können unter den Bodenuntersuchungsbedingungen erlaubt sein. Das Untersuchungsergebnis darf höchstens 24 Monate alt sein; dies ist keine allgemeine Pflicht zur erneuten Probenahme jedes Jahr.

Die jährlich wechselnde Überjährigkeitsfläche darf hier bis **50 %** betragen. Die 10-%-Regeln anderer Programme wurden nicht übertragen. Bei 3216 müssen die in Abschnitt 4 erläuterten widersprüchlichen Kulissen-, Nachweis- und Ansaatangaben zusätzlich geprüft werden.

### FP 3150: Streuobstbestände

Die Förderung beträgt **8,50 EUR je gepflegtem Streuobstbaum**, nicht je Hektar. Der Jahresbezug folgt aus der jährlichen Zahlungssystematik; II D 5 selbst nennt den Baumbezug. Es wurde kein fester Hektarsatz aus einer angenommenen Baumzahl errechnet.

Der Bestand muss je Antragsparzelle **40–100 Bäume/ha** umfassen. Erhaltungsschnitt ist im ersten **oder** zweiten Verpflichtungsjahr vorgesehen; Bewirtschaftung oder Pflege unter und zwischen den Bäumen grundsätzlich jährlich. Die zugelassene, jährlich wechselnde Überjährigkeit bis 10 % ist als ausdrückliche Ausnahme auch unmittelbar an der Unterwuchspflege hinterlegt.

Nur abgestorbene oder erkrankte Bäume dürfen beseitigt werden; sie sind im aktuellen Jahr, spätestens im Folgejahr zu ersetzen. Nachpflanzungen müssen eine Stammhöhe von mindestens **1,80 m erwarten lassen**. Der Wert ist keine ungeprüft behauptete aktuelle Pflanzhöhe. Mahdgut darf frühestens **drei Tage nach dem Schnitt** abgeräumt werden. Fachliche Qualifikation und Pflanzenschutzausnahmen bleiben belegt.

### FP 3230: Großkörnige Leguminosen

Die Richtlinie benennt die zwölf Nutzungscodes **210, 211, 212, 220, 221, 222, 230, 240, 250, 330, 635 und 645** als Alternativen. Es gibt keine Pflicht zum gleichzeitigen Anbau aller Kulturen. Ökologisch wirtschaftende Betriebe sind ausgeschlossen. Der Satz beträgt **85 EUR/ha/Jahr**; die expliziten Hinweise zur möglichen Kombination mit ÖR 6 bzw. ÖR 2 wurden quellengebunden erfasst.

Die Schwelle von mindestens **60 %** ist ausschließlich bei Gemengen mit **NC 250** relevant und bezeichnet den **Gewichtsanteil der großkörnigen Leguminosen an der Aussaatmenge**. Sie beschreibt weder einen Betriebsflächenanteil noch einen Pflanzenzählanteil. Bis zu **30 kg N/ha/Jahr** sind nur zur **Bestandsetablierung** erlaubt. Der davon getrennte mineralische Nährstoffhinweis enthält S, P, K, Mg, Kalk und Mikronährstoffe sowie das höchstens 24 Monate alte Bodenuntersuchungsergebnis. Jährliche Beerntung und Pflanzenschutzverzicht wurden erfasst.

## 4. Offene Konflikte und konkrete Abhängigkeiten

Die widersprüchlichen Abschnitte wurden nicht stillschweigend vereinigt. Fünf Anforderungen enthalten die abweichenden Originaltexte beider PDFs, haben `reviewed_ambiguous` und erzeugen selbst keine als gesichert behandelten Fakten.

| Thema | Nachgewiesene Differenz | Behandlung |
|---|---|---|
| Beratung FP 3150 | Richtlinie I 6.10, S. 8: nur Teile A–C. Broschüre S. 81: zusätzlich FP 3150. | Dreijahrespflicht eindeutig nur A–C zugeordnet; bei 3150 weder Pflicht noch Befreiung behauptet. Bescheid/Behördenklärung erforderlich. |
| NC 213 bei FP 3230 | Richtlinie S. 18–19 enthält zwölf Codes ohne 213; Broschüre S. 97 nennt zusätzlich Winter-Erbsen NC 213. | Zwölferliste ausdrücklich an Richtlinienfassung gebunden; 213 nicht als gesichert förderfähig ergänzt. |
| Dauerhafte Umwandlung 3216 | Richtlinie C 4.4.1, S. 15, nennt Beginn 01.01.2024, besondere Verantwortung Brandenburgs und Bestätigung zum ersten Zahlungsantrag. Broschüre S. 83/95 verengt ab 2026 auf FFH-LRT 6510 und beschreibt Bestätigung mit Förderantrag. | Keine pauschale Förderzusage. Geltende Kulisse, Beginn und Einzelfallbestätigung müssen geprüft werden. Der im Fließtext vorkommende Code 2216 erzeugt keinen neuen Datensatz. |
| Ansaat 3216 | Richtlinie: bis zum ersten Zahlungsantrag. Broschüre S. 95: zum Verpflichtungsbeginn. | Beide Termine stehen getrennt im Quellenkontext; kein automatisch bestimmter spätester Termin. |
| Verspätete Zahlungseinreichung | Richtlinie III 1.1: mehr als 25 Kalendertage unzulässig. Broschüre S. 12: 16.–31. Mai 2026, Ablehnung ab 1. Juni. S. 15 nennt Arbeitstage statt Kalendertage. | Fristgerechter 15. Mai 2026 ist gesichert; keine abschließende verspätete Zulässigkeits- oder Kürzungsberechnung. |

Weitere offene Kontexte betreffen: die nach Beginn fünf-, vier- oder dreijährige Laufzeit gegenüber einzelnen pauschalen Fünfjahresformulierungen in Nachweishinweisen; die vollständige XLSX-Kombinationsmatrix; räumliche Kulissen und individuelle Nutzungspläne; die externe BLE-Sortenliste; und eine nicht belegte feinere JRC-CSP-Rinderkategorie.

Ein weiterer redaktioneller Widerspruch bleibt im Streuobst-Originaltext sichtbar: Die aktuelle Anweisung nennt **3151A**, während zwei Rechenbeispiele **2151A** verwenden. Die Erfassung übernimmt die ausdrücklich bezeichnete aktuelle Bindung und erzeugt aus dem abweichenden Beispielcode kein zusätzliches Programm.

## 5. Klassifikationen und Quellengeometrie

Die 87 Klassifikationen verteilen sich auf **19 CAPRI-, 41 JRC-, 15 JRC-CSP- und 12 Eurostat-Zuordnungen**. Jede Zuordnung gehört zu einem konkreten Fakt, behält dessen Modalität und Regelzweig und hat `status: proposed` sowie `human: not_reviewed`. Tierarten in Alternativen bleiben bedingt. Wildvögel und die Tiere des RGV-Umrechnungsschlüssels erzeugen keine Nutztierhaltungsklassen.

Die JRC-Zuordnung wurde gegen die im Projekt hinterlegten Originaldefinitionen geprüft. Der betriebliche Mindestbesatz gehört zu **A8**, nicht zur feldbezogenen Höchstbesatzklasse G132. Das ausdrückliche Pflugverbot gehört zu **G25**, nicht zur Nutzungsumwandlung G26. Ausbringungsverzicht bei zulässiger Beweidung wird konservativ unter **F1X** geführt, weil F11X diese Konstellation ausdrücklich ausschließt. Feldvogelinseln sind Teilparzellen und erhalten **F14/P24**; die gemeinsamen Lichtackerfakten über Ganzschlag und Streifen erhalten die belastbaren Oberklassen **F1X/P2X**. Diese Entscheidungen erhöhen die Zahl der Vorschläge nicht.

Alle **165 Annotationen** enthalten echte `text_runs` mit zugehörigen Bounding-Boxen aus dem jeweiligen PDF. Die Quellenprüfung hat **1.514 Textläufe auf 41 tatsächlich verwendeten Seiten** gegen die unveränderten Originaldateien verglichen. Die normalisierten Texte, Spannen und Koordinaten stimmen überein. Selbst formulierte Labels, Bedingungen und Werte wurden redaktionell lesbar gemacht; Zitate und Geometrie wurden dabei nicht verändert.

## 6. Prüfung und Übergabe

Die fokussierte Fachsuite `tests/test_bb_aukm_2026.py` prüft **23 Fälle**. Sie schützt unter anderem die fünf echten Programmdatensätze, Baum- gegenüber Hektarzahlung, nicht additive Varianten, strikte Nutzungstermine, betrieblichen Besatznenner, erste Teilmahd, echte Nutzungs- und Tieralternativen, Inselgeometrie, Lichtacker-UND-Bedingung, den exakten Beginn der Bewirtschaftungsruhe, 10-/50-%-Ausnahmen, Düngungsarten, NC-213-Grenze, Saatgutgewicht, Fassungsunterschiede und die fehlende vollständige Kombinationstabelle.

Das Zahlen-Screening umfasst 22 Zahlungen, 71 numerische Faktwerte und 13 Datumswerte. Sieben Kandidaten wurden anschließend gegen den Originaltext geprüft: fünfmal steht die Zahl 1 als **einmal jährlich**, außerdem stehen die Faktoren 2 und 0,5 als **doppelt** und **halbiert**. Das sind nachvollziehbare sprachliche Normalisierungen; kein Betrag wurde aus einem fehlenden Beleg ergänzt.

Die additive Vorprüfung gegen den neuen Projektstand erfolgte mit dem bestehenden Katalogvalidator und JSON-Schema. Die beiden im Export ausgelassenen alten Tiermodell-Manifeste wurden ausschließlich für diesen Test als vorherige Fixtures verknüpft; sie sind kein Inhalt der Brandenburg-Erweiterung. Die Ergebnisse der gemeinsamen Build- und Browserprüfungen nach der Zusammenführung stehen im [zweiten Erweiterungsbericht](BUNDESLAENDER_ERWEITERUNG_RUNDE2_2026.md).

Die erfassten Inhalte stehen in den kanonischen Datentabellen und den fünf neuen Dateien unter `data/measures/`. `data/documents.json` dokumentiert die Originalquellen; `data/classification_review.json` und `data/source_supplements.json` halten Prüf- und Erfassungsumfang fest. Mitgeliefert werden dieser Bericht und die Fachregression. Die externe XLSX-Matrix ist nicht als vollständig erfasste Datenquelle ausgegeben.
