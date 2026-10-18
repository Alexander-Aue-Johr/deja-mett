# Prüfung Bayern, aktuelle Sammlung – doc-01

Geprüft am 7. Oktober 2026 durch ChatGPT. Grundlage ist ausschließlich die mitgelieferte Datei `web/pdf/doc-01.pdf` mit 98 physischen PDF-Seiten. SHA-256: `43836954fb254c0ab40324a41b4143424375b273fe6aef415e760eaf326c1c8d`.

**Alle 98 Seiten wurden gelesen. Der Hauptpatch korrigiert oder präzisiert 47 bestehende Auflagen und ergänzt zwei zuvor fehlende Quellregeln. Der gesonderte Nachtrag erfasst eine weitere Antragsvoraussetzung, zwölf Quellenkontexte und zehn ausdrücklich partielle bundesweite ÖR-Referenzen mit 370 belegten Beziehungen.** Das ist keine Zusicherung, dass sämtliche Informationen aus der Sammlung bereits vollständig im Datenmodell stehen. Die unten benannten offenen Zuordnungen und nicht mitgelieferten Unterlagen bleiben echte Grenzen der Datenbasis.

## Umfang und Methode

Die Prüfung umfasste Codes, Titel, Prämienvarianten und Bezugsgrößen, konkrete Mengen-/Datumsangaben, logische Alternativen, Ausnahmen, Kombinationstabellen und Fassungsangaben. Einschließlich des Nachtrags wurden 31 Seiten zusätzlich als gerenderte Seite angesehen, darunter alle 18 Seiten der Anlagen und Übersichtstabellen auf S. 53–58 und 87–98. Bei den bereits zugeordneten Kombinationstabellen wurden 978 explizite Zellzeichen innerhalb ihrer tatsächlichen PDF-Fundstellen mit dem Originaltext verglichen; es gab keinen Zeichenfehler. Die Fehler lagen insbesondere in der Auslegung zusammengefasster Tabellenzeilen und Fußnoten. Im Nachtrag kommen 308 zuvor nicht als eigene ÖR-Beziehungen erfasste Zellzeichen hinzu; die neuen Markierungen aller fünf betroffenen Tabellen wurden zusätzlich visuell abgeglichen.

Das maschinenlesbare Seitenprotokoll steht als 98-Einträge-Liste in `by_current_page_ledger.json` und mit Gesamtkontext in `by_current_pages.json`. Es enthält für jede einzelne Seite den Prüfumfang, die Methode, konkrete Befunde und Verweise auf offene Punkte. Eine gelesene Seite führt **nicht** zu einer pauschalen Freigabe sämtlicher älterer strukturierter Fakten. Nur die ausdrücklich bearbeiteten Auflagen erhalten eine Einzelprüfung mit `review.method = pdf_source_audit_v4`. Verbleibende Unklarheiten bei K56 und der rechtlichen Reichweite des Schwarzarbeitsabsatzes sind als `reviewed_ambiguous` gekennzeichnet.

Die Sammlung vereinigt mehrere Fassungen: Richtlinie vom 12.09.2023 auf S. 1–52, Merkblatt Februar 2023 auf S. 59–86, VNP-Kombinationen für Antragstellung 2025–2029 auf S. 55–58 sowie teilweise undatierte Übersichten. Diese Fassungen sind nicht austauschbar. Es wurden keine aktuellen Internet-Regeln auf die historischen PDFs übertragen.

## Wesentliche Korrekturen

| Befund im bisherigen Modell | Belegte Bedeutung und Korrektur | PDF-Seite |
|---|---|---:|
| O10: 23.02.2023 als Antragsfrist | Frist zum rechtswirksamen Abschluss des Kontrollvertrags mit einer zugelassenen Kontrollstelle | 63 |
| K10: eine Besatzgrenze für zwei Aussagen | Tierbesatz höchstens 1 GV/ha **Hauptfutterfläche** und getrennt davon aufgenommener Wirtschaftsdünger als höchstens 1 GV/ha **LF** | 64 |
| K18: jährliche Mahd als unbedingte Pflicht | Mindestens einmal jährlich mähen **oder** durch Hüteschafhaltung beweiden | 65 |
| I84/I86/I88: mindestens zwei Jahre bis Zahlungsantrag | Zahlungsantrag **spätestens** zwei Jahre nach Bewilligung | 41, 45, 48 |
| I84: fünf Jahre als maximale Verpflichtungsdauer im Zuschussabsatz | Mindestbetrag 2.500 EUR, Maximalzuschuss 50.000 EUR, Ausschöpfung der Obergrenze höchstens einmal je fünf Jahre | 40 |
| I86: fünfjährige Zweckbindung aus einer Ausschlussklausel abgeleitet | Rückblick auf Förderung in den **vergangenen** fünf Jahren; die tatsächliche neue Zweckbindung steht in einer anderen Auflage | 43–44 |
| Teiche: Verlandungsanteil höchstens 20 % | Die 20-%-Grenze betrifft **Inseln**; Dammkronenbreite höchstens 4 m ist ein eigener Flächenbestandteil | 83 |
| Röhricht: zwei scheinbar kumulative Mahdtermine | Abschnittweise Mahd **erlaubt** vor 01.03. **oder** nach 30.09.; keine jährliche Mahdpflicht aus diesem Satz | 83–84 |
| Wiederbespannung: mindestens sieben Tage | Beginn des Einstaus **innerhalb von sieben Tagen** nach Ablassen | 84 |
| Q21: falsche Richtung des Start-/Enddatums | Einstau spätestens ab 01.03.; Bespannung bleibt bis 15.09. bestehen; Wiedereinstau innerhalb von sieben Tagen | 84 |
| R07: genau 30 Tage bis erster Schnitt | Erster Schnitt spätestens 30 Tage nach vereinbartem Schnittzeitpunkt | 82 |
| EA/E: drei Jahre als Verpflichtungsdauer | Höchstens drei Ausnahmejahre innerhalb von fünf Jahren; mindestens zwei vollständige Mahdjahre; 100 % ohne bzw. 80–95 % mit Q34 | 78 |
| Mindestpflege als unbedingte jährliche Mahd/Mulchpflicht | Mindestens jedes zweite Verpflichtungsjahr je Teilfläche, alternative Pflegehandlungen und gegebenenfalls NC-583-Ausnahme; Voraussetzung zum Erhalt der Einkommensgrundstützung | 75, 78 |
| G11: ein-/zweijährige Verpflichtung | Beschränkung bestimmter Anbaugruppen auf ein Jahr bzw. erlaubte zwei Kleegrasjahre bei entsprechender Fruchtfolge innerhalb der fünfjährigen Verpflichtung | 74 |
| Streuobst: 1,6 m Stammhöhe und 30 cm Umfang für alle Bäume | 1,6 m regulär **oder** biotopkartierter Baum mit 1,4 m Stammhöhe und mindestens 30 cm Umfang in 1 m Höhe | 76, 79, 83 |
| Q19: höchstens 2 ha zwingend | Bewirtschaftungseinheit höchstens 2 ha **oder** erschwerte Beweidung | 83 |
| Q05/Q23: letzte zulässige Handlung statt Erhaltefrist | Erhalt mindestens bis 15.02. des Folgejahres; ausdrücklich genannte Ausnahme bis 14.09. des laufenden Jahres | 76 |
| Beweidung: 01.05.–30.09. als vorgeschriebene Beweidungsperiode | Zeitraum des **Zufütterungsverbots**, mit Zustimmung/Notzeit und ausdrücklich ausgenommenen Fütterungen | 82 |
| K54: isolierte Stückzahlen | 200.000 Nützlinge je ha; alternative Ausbringungsformen 50 Rähmchen oder 100 Kugeln/Kapseln je ha, auf allen betrieblichen Maisflächen | 70 |
| Q09: 40 % Hangneigung als Flächenminimum | Nachgewiesene Einsatzfähigkeit des Spezialschleppers bei mindestens 40 %; kein Flächenminimum und keine pauschale Bedingung an alle anderen Bauarten | 80 |
| R04: allgemeine Dauer von fünf Jahren | Erlaubtes Aussetzen des Abfischens in zwei von fünf Jahren | 84 |

Weitere Änderungen betreffen den Unterschied zwischen Meldung und Bewirtschaftung, den Zeitraum des Folgejahres, das Verbot von Fäkalien neben Klärschlamm, die Lagekonstanz eines Altgrasstreifens, K99-Größenalternativen, die Kennartenliste und die Umstellungsflächenbedingung für Öko-Neueinsteiger. In den 49 bearbeiteten oder neuen Auflagen stehen nach dem Patch 170 Fakten und 45 explizite Regeln. Diese Zahl bezeichnet den Bestand dieser Auflagen nach der Bearbeitung, nicht 170 zusätzlich neu entdeckte Angaben.

## Zwei fehlende Quellregeln ergänzt

**Wasserschutzzonen I/II, S. 62:** Die konkrete Ausschlussregel gilt für K10, K18, K40, K42, K44, K50, K51, K70 und K72. Sie wurde genau diesen neun Maßnahmen zugeordnet. Die Regel enthält eine Bedingung „Fläche in WSG-Zone I/II“ mit der Folge „Förderung ausgeschlossen“.

**Mitteilungspflicht, S. 63:** Förderrelevante Änderungen sind unverzüglich schriftlich mitzuteilen. Fälle höherer Gewalt sind innerhalb von 15 **Arbeitstagen** ab dem Zeitpunkt zu melden, ab dem der Antragsteller hierzu in der Lage ist. Die Klausel wurde den laufenden, tatsächlich beschriebenen AUKM des Merkblatts zugeordnet. Die gesonderten Investitionsmaßnahmen, T10 und bloße Platzhalter wurden nicht darunter subsumiert.

Für beide Quellregeln wurden 16 neue Zeilenrechtecke unmittelbar aus den Schriftzeichen des Original-PDF abgeleitet, auf die tatsächlich sichtbare Tinte zugeschnitten und auf den gerenderten Seiten visuell geprüft. Überschriften wurden nicht als separate inhaltliche Auflagen erzeugt.

## Kombinationen und Prämien

Auf S. 56 wurden **28 zu weit aus Gruppenbezeichnungen abgeleitete Kombinationen** berichtigt. Die Fußnoten beschränken Q14 und R07 auf die genannten G/D-Grundleistungen, Q34 auf bestimmte E-Grundleistungen und G20 auf die ausdrücklich genannten G-Grundleistungen. Eine Pluszelle in einer zusammengefassten G/D/E-Zeile gilt nicht automatisch für jede darin enthaltene Einzelmaßnahme.

Zwei Ausnahmen G/D32–K10 waren nur auf S. 57 belegt, aber fälschlich dem Merkblatt Februar 2023 zugeschrieben. Sie erhalten den tatsächlichen Tabellenstand **VNP-Antragstellung 2025–2029**.

Die positive Matrixverknüpfung Q13/Q34 bzw. R07/Q34 bleibt ein **Quellenkonflikt**: Die Plusfelder widersprechen der Zusammenschau der zulässigen Grundleistungen in den Fußnoten. Sie sind als `unresolved` gekennzeichnet. Eine anwendbare reale Kombination wird damit nicht fachlich bestätigt.

An den positiven Beziehungen von Q15 und Q26 stehen nun die konkreten Voraussetzungen. Q15 betrifft die bezeichneten Wiesenlebensräume C/E einschließlich Wiedervernässung und benötigt eine passende Grundleistung. Q26 verlangt **EMZ ≥4.000**; die zulässigen Grundleistungen unterscheiden sich zwischen Lebensraum B und den übrigen Lebensräumen. Die bereits vorhandenen Fußnotenverweise wurden damit in der sichtbaren Beschreibung konkretisiert. Insgesamt sind 100 unterschiedliche Beziehungen korrigiert, mit einer Editionsangabe versehen oder genauer eingeschränkt worden; nicht alle davon hatten zuvor einen falschen Verbindungstyp.

T10 enthält bereits einen Beleg für **höchstens 75 EUR/GV**. Dieser Wert wird als ausdrücklicher Förderhöchstbetrag (`kind: cap`) modelliert. Die tatsächliche Zahlung hängt von der Weidedauer ab; das hierfür referenzierte Detailmerkblatt fehlt. Es wurde deshalb kein fester tatsächlicher Prämiensatz von 75 EUR/GV behauptet. Anzeige und Filterverhalten werden bei der gemeinsamen V4-Integration geprüft.

## Was weiterhin offen ist

1. **Nicht mitgelieferte Einzelmerkblätter:** Insbesondere ergänzende Details zu K76/K77, den Investitionsmaßnahmen und T10 sind aus der Richtlinie allein nicht vollständig rekonstruierbar.
2. **Vollständige Ökoregelungs-Definitionen und Beträge:** Der Nachtrag bildet alle 308 expliziten Zellen auf S. 90–92 und 95–96 durch 370 Beziehungen zu zehn partiellen bundesweiten Referenzen ab. Die Quellen enthalten die Kurzbeschreibungen und Kombinationszeichen, aber keine vollständigen ÖR-Förderbestimmungen oder ÖR-Prämiensätze. Unbezifferte Kürzungen bleiben unbekannt; graue/leere Zellen ergeben wegen möglicher nutzungsbezogener Fälle keine pauschalen Verbote. Historische Zeilen bleiben editionsoffene externe Verweise.
3. **Historische Kombinationstabellen:** S. 54 und 94 sind gelesen, aber nicht als vollständig editionssichere Relationsmenge umgesetzt. Ein historischer Code darf ohne Fassungsklärung nicht auf irgendeinen gleichnamigen Alt-Datensatz zeigen.
4. **Quelleninterne Lücken und Fassungsabweichungen:** Genau 3.500 EMZ fehlt in der K56-Tarifstaffel auf S. 71/88. G12/G13 verwenden im Merkblatt inklusive und in der späteren Matrix abweichende exklusive Grenzzeichen. Diese Unterschiede stehen als Qualitätsnotizen im Datensatz.
5. **K56-Flächenumfang:** Regelfläche, Erweiterung, 10-%-Bezug und absoluter 10-ha-Deckel sind belegt. Die Reichweite des 10-%-Satzes auf den Regelfall ist nicht eindeutig genug, um eine zusätzliche Ausnahme zu erfinden. Der betreffende Auflagenreview trägt deshalb ein Unsicherheitslabel.
6. **Allgemeine und rechtliche Abschnitte:** Der über S. 85–86 laufende Schwarzarbeits-/Sozialrechtsabsatz ist nun eine zusammenhängende Antragsvoraussetzung mit sechs Fakten; seine gedruckte Oder-Verknüpfung bleibt erhalten und rechtlich mehrdeutige Reichweite ist gekennzeichnet. Die verfügbaren Datenschutz-/Veröffentlichungsabsätze auf S. 84–85 sind vollständiger Quellenkontext. Der dort im Original unvollständige Platzhalter „VO (EU) Nr. )“ bleibt erkennbar. Andere allgemeine Rechts-, Flächen-, Verfahrens- und Sanktionsabschnitte sind weiterhin nicht Absatz für Absatz vollständig strukturiert. Verwaltungs- und Sanktionswerte werden nicht als Bewirtschaftungsgrenzen oder Prämiensätze behandelt.
7. **Unbelegte Codes und Klassifikationen:** M12/M14/M16/M18 bleiben Platzhalter; K24 bzw. die Gruppierung K75/K76 liefern keine vollständigen Detailregeln. CAPRI-/JRC-Zuordnungen werden durch diesen Dokumentenabgleich nicht zu offiziell in den PDFs angegebenen Klassifikationen oder fachlich freigegebenen Zuordnungen.

Alle offenen Punkte sind in `by_current_pages.json` mit konkreten Seiten hinterlegt. Nicht hervorgehobener PDF-Text kann damit weiterhin eine echte Erfassungslücke oder bewusst nicht als Maßnahmenfakt strukturierte Information enthalten.

## Reproduzierbare Anwendung

```bash
python tools/audit_v4_by_current.py
python tools/audit_v4_by_current.py --apply
python tools/audit_v4_by_current_followup.py
python tools/audit_v4_by_current_followup.py --apply
```

Die Aufrufe ohne `--apply` erstellen Vorschauen und aktualisieren das eigene Seitenprotokoll mit ausdrücklich noch nicht angewandtem Nachtrag. Die Aufrufe mit `--apply` schreiben die geprüften Korrekturen in die kanonischen JSON-Dateien und bewahren Vorzustände in `by_current_patch.json` bzw. `by_current_followup_patch.json`. Auflagen behalten zusätzlich eine Version-4-Quellenrevision einschließlich ursprünglichem Text, SHA-256, Quellen und Quellsegmenten. Eine erneute Anwendung erkennt den bereits angewandten Patch und überschreibt den historischen Bericht nicht. Die Original-PDF-Datei wird niemals verändert. Der zusätzliche Bericht `by_current_followup.md` erläutert Umfang und Grenzen der Ergänzungen.

Nach allen V4-Patches werden die semantischen PDF-Anker und der Browserkatalog gemeinsam neu erzeugt. Die isolierte Prüfung des Hauptpatches und die tatsächliche Anwendung des Nachtrags in einer getrennten Katalogkopie ergaben keine Fehler im vorhandenen Katalogvalidator; Idempotenz und unveränderte PDF-Prüfsummen wurden ebenfalls geprüft. Dies war keine Prüfung durch eine zusätzliche JSON-Schema-Engine. Die neuen PDF-Zeilenboxen wurden visuell geprüft. Der Prüfbericht ist keine Aussage über eine vollständige externe Rechtsnormen- oder Fachgutachterprüfung.
