# Sachsen-Anhalt: begrenzte MSUL-Erfassung für Verpflichtungsbeginn 2027

**Quellenprüfung und Datenerfassung: 21.10.2026.** Erfasst werden acht tatsächlich ausgewiesene Bindungscodes in drei zusammenhängenden MSUL-Programmen: extensive Dauergrünlandbewirtschaftung (FP 8103), mehrjährige Blühstreifen und Blühflächen (FP 8104) und Baumschnitt extensiver Obstbestände (FP 8105). Die Blühsplitterfläche bleibt eine bedingte Variante von MS21. Es entstehen keine zusätzlichen Maßnahmen für Zahlungsvarianten, Saatmischungen oder lediglich erwähnte Fremdprogramme.

Die Erfassung ergänzt **acht Maßnahmen, 72 Auflagen- und Quellenkontextblöcke, 139 strukturierte Fakten, 36 Klassifikationsvorschläge und 16 interne Kombinationsrelationen**. Sie verwendet **sieben unveränderte Original-PDFs mit zusammen 51 Seiten und 2.296.613 Bytes**. Alle acht Datensätze bleiben `extraction_status: partial`. Sämtliche neuen Klassifikationen sind vorgeschlagen und tragen `human: not_reviewed`.

## Auswahl und zeitlicher Bezug

Sachsen-Anhalt eignet sich für diesen begrenzten Import, weil ELAISA aktuelle, kleine und gut lesbare Fachmerkblätter mit eindeutigen Bindungscodes, Prämienspalten, Bewirtschaftungsvorgaben und Antragsarten veröffentlicht. Dazu liegen ein allgemeines Merkblatt, eine aktuelle Kombinationstabelle, ein Bindungskatalog und eine eigene Terminübersicht vor. Der Block erschließt ein neues Bundesland mit fachlich zusammenhängenden, belegbaren Daten, ohne den gesamten AUKM-Bestand nur oberflächlich abzuschreiben.

Die Fachmerkblätter stammen aus **Februar/März 2026 und betreffen Verpflichtungsbeginn 01.01.2027**. Die Kombinationstabelle gilt ab 2026. Der Bindungskatalog bezeichnet das Antragsjahr 2026; er dient dem Codeabgleich und begründet selbst keine 2027-Antragsberechtigung.

Die Terminübersicht nennt für die hier einschlägigen Anträge **15.05.2026** als Einreichungsfrist. Diese Frist ist am Erfassungsdatum bereits abgelaufen. Die Datensätze beschreiben die dokumentierte Runde und behaupten keine gegenwärtig offene Antragstellung. Bei Grünland und Obst werden 2027 nur Erweiterungen bestehender Verpflichtungen angeboten; bei FP 8104 sind nach den näheren Voraussetzungen Neuantrag, Erweiterung oder Ersetzung möglich. Die verschiedenen Antragsarten und ihre Bezugsgrößen bleiben getrennt. [Terminübersicht, S. 3](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_AGZ_Termine.pdf)

## Erfasste Maßnahmen

| Code | Katalog-ID | Fördergegenstand | Prämiensatz der Merkblatt-Tabelle |
|---|---|---|---:|
| MS10 | `st-2023-msul-ms10-2027` | Erstmahd mit einjähriger Schonfläche | 140 EUR/ha |
| MS11 | `st-2023-msul-ms11-2027` | Erstmahd mit zweijähriger Schonfläche | 220 EUR/ha |
| MS12 | `st-2023-msul-ms12-2027` | Erstbeweidung mit Schafen, Ziegen oder beiden | 145 EUR/ha |
| MS13 | `st-2023-msul-ms13-2027` | Erstbeweidung mit einjähriger Schonfläche | 235 EUR/ha |
| MS14 | `st-2023-msul-ms14-2027` | Erstbeweidung mit zweijähriger Schonfläche | 325 EUR/ha |
| MS20 | `st-2023-msul-ms20-2027` | Mehrjährige Blühstreifen, NC 574 | 844 EUR/ha |
| MS21 | `st-2023-msul-ms21-2027` | Mehrjährige Blühflächen, NC 575; bedingt Blühsplitterflächen, NC 888 | 844 EUR/ha |
| MS30 | `st-2023-msul-ms30-2027` | Qualifizierter Erhaltungsschnitt extensiver Obstbestände | 6,50 EUR/Baum |

Die Tabellen nennen EUR/ha beziehungsweise EUR/Baum **ohne ausdrücklichen Jahreszusatz**. Deshalb werden diese Beträge nicht eigenmächtig als jährlich garantiert oder als Gesamtbetrag einer mehrjährigen Verpflichtung bezeichnet. Im Zahlungsdatensatz steht `period: not_specified_in_rate_table`; die Bedingungen erläutern den fehlenden eindeutigen Periodenbeleg. Es werden keine Beträge mit Laufzeit multipliziert. [Grünland, S. 3–4](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_DGL_MB.pdf), [Blühstrukturen, S. 3–4](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf), [Obst, S. 2–3](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Obst_MB.pdf)

## Originalquellen und Integrität

Einstiegsquelle ist das [amtliche ELAISA-Verzeichnis der Leerformulare und Informationen](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=infoinet.htm). Die Dateien wurden unverändert heruntergeladen. Die SHA-256-Werte und Originaladressen stehen zusätzlich maschinenlesbar in `data/documents.json`; das SCE-Downloadmanifest enthält außerdem die tatsächlichen Byteanzahlen. Für die SCE-Übernahme sind diese öffentlichen PDFs als Download-Operationen vorgesehen, nicht als eingebettete PDF-Payloads.

| Originaldatei / direkter Download | Gedruckter Stand oder Bezug | Seiten | Bytes |
|---|---|---:|---:|
| [ST26ELER_DGL_MB.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_DGL_MB.pdf) | 20.02.2026; FP 8103; Beginn 2027 | 8 | 331.748 |
| [ST26ELER_Blue_MB.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf) | 19.03.2026; FP 8104; Beginn 2027 | 17 | 850.472 |
| [ST26_AUKM_Obst_MB.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Obst_MB.pdf) | 20.02.2026; FP 8105; Beginn 2027 | 5 | 271.387 |
| [ST26_AUKM_MB_allgemein.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_MB_allgemein.pdf) | 20.02.2026; allgemeine AUKM-Regeln; Beginn 2027 | 7 | 198.501 |
| [ST26_AUKM_Kombitabelle.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Kombitabelle.pdf) | 20.02.2026; Kombinationen ab 2026 | 9 | 364.520 |
| [ST26_FL_Bindungskatalog.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_FL_Bindungskatalog.pdf) | Antragsjahr 2026 | 1 | 97.565 |
| [ST26_AUKM_AGZ_Termine.pdf](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_AGZ_Termine.pdf) | 17.03.2026; Agrarjahr 2026 / ELER-Beginn 2027 | 4 | 182.420 |

| Originaldatei | SHA-256 |
|---|---|
| ST26ELER_DGL_MB.pdf | `bc35ecfff031dab207452cd66995170755fb0dd27fc79ab4de85bb130f7a1698` |
| ST26ELER_Blue_MB.pdf | `d92699c65cc454a82559dbbd4c927e8d47b72d2f9225542d0431a105d040e66a` |
| ST26_AUKM_Obst_MB.pdf | `bdf345a590d2d72051cc300d777284cea868f084e1332051e0a1be639e6fd244` |
| ST26_AUKM_MB_allgemein.pdf | `0037acd59133c54a2895c70f7f7def163fa43be01826c04b68acd7a57c5548b5` |
| ST26_AUKM_Kombitabelle.pdf | `9049a7f55471e287125cdd1d2589d239a894f744adc425d12cfcbc567d92715e` |
| ST26_FL_Bindungskatalog.pdf | `d6b8fd265b68308b281c9a7fdcdc0deecc5097c28fb32fa95af04d7d2d55b18e` |
| ST26_AUKM_AGZ_Termine.pdf | `db7651d269571589eddb443403f777402a58f159fa722428cc8be7cef3091046` |

Katalog-Dokument-IDs: `doc-supp-st-msul-dgl-2027`, `doc-supp-st-msul-blue-2027`, `doc-supp-st-msul-obst-2027`, `doc-supp-st-msul-general-2027`, `doc-supp-st-msul-kombi-2027`, `doc-supp-st-msul-codes-2027`, `doc-supp-st-msul-termine-2027`. Zielpfad jeweils `web/pdf/<Dokument-ID>.pdf`.

## Inhaltliche Erfassung und wichtige Entscheidungen

### Dauergrünland

Gemeinsam erfasst sind das Verbot **mineralischer stickstoffhaltiger Düngemittel**, wendender/lockernder Bodenbearbeitung, Beregnung und neuer Meliorationen sowie die Mindestnutzung und das Pflanzenschutzmittel-Regelverbot. Das N-Verbot wird nicht zu einem Verbot aller Düngemittel oder aller organischen N-Dünger erweitert. Die ausdrücklich erwähnten Ausnahmen bei Pflanzenschutz, Mindestnutzung und Erstmahd bleiben erkennbar und werden nicht als bereits genehmigt angenommen. [Grünland, S. 3](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_DGL_MB.pdf)

Die einjährige Schonfläche verlangt mindestens 10 %, die zweijährige mindestens 5 % der Gesamtparzelle; **beide müssen strikt unter 50 % bleiben**. Deshalb gibt es getrennte `gte`- und `lt`-Fakten, keinen scheinbar geschlossenen Bereich „10–50 %“ oder „5–50 %“. Sechs Wochen bei einjährigen Schonflächen sind relativ zur Erstnutzung des Restschlags modelliert, ohne erfundenes fixes Kalenderdatum. Bei zweijährigen Schonflächen liegt die früheste Aufwuchsbeseitigung im Folgejahr bei der ersten Schnittnutzung (MS11) beziehungsweise ersten Beweidung (MS14). Zusätzlich bleiben zusammenhängende Schonfläche und Nutzungsobliegenheit im richtigen Jahr erhalten. Ausschließliches Mulchen der gesamten Parzelle ersetzt die Nutzung nicht. [Grünland, S. 3–6](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_DGL_MB.pdf)

Die Tierwahl in MS12–MS14 ist als echtes inklusives **ODER** formalisiert: Schafe reichen aus, Ziegen reichen aus, beide zusammen sind möglich, keines von beiden erfüllt die Erstbeweidung nicht. Die Eurostat- und CAPRI-Zuordnungen hängen an diesen alternativen Fakten. Der bedingt erforderliche Pflegeschnitt wird nicht zur pauschalen jährlichen Mähpflicht. Das besondere Weidetagebuch wird ausschließlich MS12–MS14 zugeordnet; die allgemeine Schlagkartei gilt für alle erfassten Codes. [Grünland, S. 4](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_DGL_MB.pdf), [allgemeines Merkblatt, S. 4–5](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_MB_allgemein.pdf)

### Blühstreifen und Blühflächen

MS20 hat mindestens 5 m Breite und mindestens das Längen-Breiten-Verhältnis 2:1. Das Merkblatt nennt ausdrücklich **keine maximale Breite**. Für reguläre MS20-/MS21-Flächen gilt strikt weniger als 20 % des Gesamtschlags. MS21-NC575 hat zusätzlich höchstens 2,5 ha je Schlag. Die Variante NC888 kann dagegen die gesamte, bereits vorhandene Klein-/Restparzelle bis 2,5 ha belegen; künstliche Schlagteilung ist ausgeschlossen. Diese Sonderregel liegt innerhalb von MS21. [Blühmerkblatt, S. 3–5](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf)

Die Blühregeln verbieten N-haltige Dünger allgemein und Pflanzenschutzmittel. Etablierung im ersten Verpflichtungsjahr, Nachbestellung bei Fehlschlag, Aufwuchsnutzungsverbot, Saatgutbelege und höchstens 70 % Pflegeschnitt in Folgejahren sind erfasst. Regiosaatgut muss aus 100 % gebietseigenen Wildpflanzen bestehen; die Zertifikate **VWW-Regiosaaten oder RegioZert** sind alternativ modelliert. Bei zulässigem Artenaustausch bleiben Obergrenze fünf Arten, Listenbezug und Anzeige vor Aussaat erhalten. [Blühmerkblatt, S. 3–4 und 7–9](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf)

Die JRC-Zuordnung des Pflanzenschutzverbots berücksichtigt den Flächenbezug: **MS20 erhält P24**, weil der Blühstreifen nur eine begrenzte Teilfläche des Gesamtschlags einnimmt. **MS21 erhält die gemeinsame Oberkategorie P2X mit ausdrücklicher Qualifikation**, da derselbe PSM-Fakt sowohl die Teilparzelle NC575 als auch die Ganzparzelle NC888 erfasst. Ein pauschales P21X-Ganzparzellenverbot wäre für reguläre Blühstrukturen zu weit; eine pauschale P24-Teilflächenzuordnung würde die NC888-Variante falsch eingrenzen. Die Originalfakten und ihre Quellenbelege bleiben unverändert. Maßgeblich sind die Definitionen P2X, P21X und P24 in `tools/taxonomy_sources/jrc_2024.tsv` sowie [Blühmerkblatt, S. 3–5](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf).

Die fünf vollständigen Saatmischungstabellen einschließlich Austausch-/Zusatzarten sind als Quellenkontexte erfasst. Die Haupttabellen enthalten 28, 30, 30, 29 und 27 Arten. Gedruckte Saatmengen von ungefähr 4,9 / 5,2 / 5,1 / 4,0 / 4,1 kg/ha werden nicht zu einem globalen exakten 5-kg-Gebot. Wildpflanzen werden nicht allein wegen einer Namensähnlichkeit zu landwirtschaftlichen CAPRI-Kulturen klassifiziert. Ebenso bleiben 30–50 % bevorzugte Pflegefläche, ca. 15/20 cm Schnitthöhe, der günstige Julitermin und die ca. 100-g-Rückstellprobe als Empfehlungen/Richtwerte im Text. [Blühmerkblatt, S. 9–10 und 13–17](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf)

Der reguläre Feldvogelschutzzeitraum 01.04.–15.08. und die im Merkblatt ausdrücklich genannte Ausnahme ab 2026 für die Erfüllung von ÖR-/AUKM-/vergleichbaren freiwilligen Verpflichtungen bleiben zusammen erhalten. Es entsteht weder ein ausnahmefreies Mähverbot noch eine pauschale Freigabe aller Arbeiten. Artenschutzrecht bleibt zu beachten. [Blühmerkblatt, S. 8](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26ELER_Blue_MB.pdf)

### Extensive Obstbestände

MS30 erhält höchstens 100 Obstbäume/ha, regulär mindestens 1,80 m Stammhöhe bis Kronenansatz und die eng begrenzte Altbestand-Ausnahme 1,40 m. Die Ausnahme betrifft Bäume aus den Antragsverfahren 2014/2015, die damals entsprechend gefördert wurden; sie wird nicht auf jeden alten Baum übertragen. Der Erhaltungsschnitt ist mindestens einmal **im gesamten Verpflichtungszeitraum** erforderlich, nicht jährlich. Qualifikation, sämtliche anerkannten Nachweisalternativen, die Zusatznachweispflicht bei fachfremden Abschlüssen und das Beseitigungsverbot während der Verpflichtung sind erhalten. [Obstmerkblatt, S. 2–4](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Obst_MB.pdf)

Bei einer Erweiterung bezieht sich die 50-Prozent-Grenze auf die **bisherige Anzahl der Obstbäume**, nicht auf eine Flächengröße. Andere Landbewirtschafter und Zusammenschlüsse außerhalb des allgemeinen Landwirtekreises sind hier ausdrücklich begünstigt; diese zusätzliche Berechtigung wird nicht auf MS10–MS21 erweitert. [Obstmerkblatt, S. 4–5](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Obst_MB.pdf), [allgemeines Merkblatt, S. 3](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_MB_allgemein.pdf)

### Kombinationen und Kulissen

Die Farb- und Symboltabellen wurden am gerenderten Original gelesen. Die im PDF extrahierbaren Textzeilen allein erklären leere/grüne/graue Tabellenzellen nicht. Entsprechende Fakten tragen daher eine ausdrücklich auf das PDF-Layout bezogene Extraktionsmethode.

- Die fünf Grünlandbindungen sind untereinander auf derselben Fläche unvereinbar: zehn belegte Paarrelationen.
- MS20 und MS21 sind auf derselben Gesamtparzelle unvereinbar: eine Relation mit der im Merkblatt beschriebenen Ablehnung der kleineren Struktur.
- MS30 ist mit jeder der fünf Grünlandbindungen für den Unterwuchs bedingt kombinierbar: fünf Relationen. EUR/Baum und EUR/ha werden nicht in einen unbelegten Gesamtbetrag umgerechnet.
- ÖR1d kann bei MSUL-Grünland beantragbar sein, führt auf derselben Fläche aber zu keiner MSUL-/Öko-Zahlung. Bei ÖR3 wird die Agroforst-Nebennutzungsfläche nicht gefördert.
- MS10–MS13 sind mit Ökolandbau-Grünland nicht als zusätzliche MSUL-Zahlung kombinierbar; bei MS14 gilt nur die höhere Zuwendung. MS20/MS21 mit Ökolandbau-Acker oder -Gemüse erhalten ebenfalls nur die höhere Zuwendung. Externe Programme bekommen dafür keine künstlichen eigenen Datensätze.

Diese Regeln stehen in [Kombinationstabelle, S. 2–5 und Legende S. 9](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=ST26_AUKM_Kombitabelle.pdf). Die unterschiedlichen Schutzgebietsmatrizen bleiben codespezifisch; aus einer grünen Zelle wird nur die grundsätzliche Kulissenzulässigkeit, keine Prüfung eines konkreten Grundstücks oder Bewilligungszusage abgeleitet.

## Nachweisführung und Prüfungen

**102 Quellenanker** enthalten echte Seitenkoordinaten und zusammen **2.717 tatsächliche PDF-Textspannen auf 39 physischen Quellseiten**. Die automatisierte Geometrieprüfung verglich jede gespeicherte Textspanne mit dem Original an derselben Position: keine Abweichungen. Auflagentexte bestehen aus den zugeordneten Originalspannen; Source-Segmente, Faktenbelege und Eingabehashes bleiben überprüfbar. Weitere PDF-Seiten wurden gelesen, ohne daraus künstlich zusätzliche Auflagen zu erzeugen.

Die Fachmerkblätter und gemeinsamen Quellen wurden vollständig als Text gelesen. Zusätzlich erfolgten Layoutprüfungen der Bewirtschaftungs-/Prämientabellen, Kulissenmatrizen, Kombinationen, der relevanten Terminseite und der fünf Blühmischungen. Eine erste Kontrolle der Abschnittslänge deckte eine zu früh endende Obst-Qualifikationspassage auf; der finale Datensatz enthält alle fünf Nachweisalternativen und die abschließende Einschränkung bei fachfremden Abschlüssen.

Ergebnisse:

- Katalogvalidierung gegen den neuen Projektstand: **keine Fehler**.
- JSON-Schema: **keine Fehler**.
- Fachliche Regressionen in `test_st_msul_2027.py`: **17 Tests bestanden**. Geprüft werden unter anderem ODER-Tierlogik, strikte Schonflächenobergrenze, relative Zeiträume, NC888-Ausnahme einschließlich der unterschiedlichen PSM-Taxonomie für Teil- und Ganzparzellen, Düngegegenstände, Qualifikationsvollständigkeit, vergangene Antragsfrist, Baumschnittfrequenz und fehlende Jahresperiodenbehauptung.
- Zahlenscreening: acht Zahlungen, 37 numerische Faktwerte, fünf Datumsfaktwerte. Ein automatisch zur Nachsicht markierter Wert 1 ist durch das ausgeschriebene Wort „einmal“ im Originalabsatz zur jährlichen Nutzung der einjährigen Schonfläche belegt; kein Zahlenfehler.

Die Prüfung erfolgte in einer getrennten Testkopie. Die vom neuen Export ausgelassenen Tier-Asset-Manifeste wurden ausschließlich zur unveränderten Baseline-Prüfung aus dem vorherigen Export erreichbar gemacht; der ST-Import verändert keine solchen Assets.

## Offene Grenzen und Fassungsfallen

**Richtlinienvolltext.** Alle drei Fachmerkblätter erklären, dass sie die verbindliche Richtlinie nur zusammenfassen. Der [amtliche Landesrechtsverweis](https://www.landesrecht.sachsen-anhalt.de/bsst/document/VVST-VVST000013503) lieferte beim öffentlichen Abruf lediglich eine JavaScript-Hülle; der reguläre anonyme Dokumentabruf wurde nicht authentifiziert. Ein gültiger eigenständiger konsolidierter Volltext einschließlich aller Änderungen konnte deshalb nicht vollständig gegengelesen werden. Ein auffindbarer Richtlinienentwurf wurde bewusst nicht als geltendes Recht übernommen. Ein vermeintlicher Ministerialblatt-Treffer führte tatsächlich zur aktuellen Ausgabe 29/2026 und belegte die gesuchte frühere Richtlinie ebenfalls nicht.

**Portal-Fassungsfehler.** Der ELAISA-Link „Merkblatt MSUL“ verweist auf `ST26ELER_allgemein_MB.pdf`, dessen Inhalt tatsächlich den Stand 21.02.2025 und Beginn 2026 trägt. Importiert wurde das inhaltlich aktuelle `ST26_AUKM_MB_allgemein.pdf` mit Stand 20.02.2026 und Beginn 2027, obwohl der Portal-Link dafür „Merkblatt Auszahlungsantrag AUKM“ lautet. Das ältere allgemeine Merkblatt bleibt außerhalb des importierten Dokumentbestands; Dateinamen und Linkbezeichnungen ersetzen keine Inhaltsprüfung.

**Zeitliche Spannungen.** Das allgemeine Merkblatt nennt letzte Zahlungen 2029 und Auszahlung nach dem Bezugsjahr, zugleich eine dreijährige neue Blühverpflichtung 01.01.2027–31.12.2029. Daraus wurde kein letzter Auszahlungstermin errechnet. Im Blühmerkblatt spricht ein Absatz zur erneuten Anlage noch von einer „vierjährigen Standzeit“, während der aktuelle Antragsteil ausdrücklich drei Jahre vorgibt. Die dreijährige Antragsregel ist formal erfasst; der andere Absatz bleibt als Widerspruch vollständig erhalten.

**Pflege zweijähriger Schonflächen.** Die [amtliche ELAISA-FAQ 97 vom 28.04.2026](https://www.inet17.sachsen-anhalt.de/webClient_ST_P/public?disposition=inline&resource=faqinet.htm) erklärt, dass Schleppen und Walzen der zweijährigen Schonfläche nicht erlaubt sind. Diese ergänzende HTML-Quelle wurde nicht in ein vermeintliches Original-PDF umgewandelt. Deshalb ist im Datensatz keine uneingeschränkte Pflegeerlaubnis aus der allgemeinen Grünlandtabellenzeile modelliert; die erforderliche besondere Prüfung ist als offener Kontext bezeichnet.

**Einzelfall und Taxonomie.** Vollständige Kulturarten-/Nutzcodezuordnung aus dem einschlägigen Anhang III, konkrete Flächenkulisse, individuelle Bewilligung, bestehende Verpflichtung und genehmigte Ausnahmen bleiben erforderlich. Botanische Wildsaatgutarten und Baumförderung werden nicht künstlich auf unpassende Produktionskategorien abgebildet. Diese Grenzen sind in zehn konkreten offenen Kontexten mit gesichertem Inhalt, benötigtem Beleg und vorgesehenem Klärungsschritt dokumentiert.

FNL, ökologischer Landbau, kooperativer Naturschutz, Natura-Ausgleich, Ausgleichszulage und ältere Bindungen werden durch diesen Block nicht als eigene Maßnahmen importiert. Soweit sie in gemeinsamen PDFs vorkommen, bleibt dies im Quelleninventar erkennbar.
