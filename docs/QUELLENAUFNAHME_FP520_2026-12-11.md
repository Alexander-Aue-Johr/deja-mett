# Quellenaufnahme und Folgearbeit: FP 520

**Stand 11.12.2026 · Abgeschlossen mit dokumentierten Prüfgrenzen**

## Umfang und Ablage

Die freigegebenen **22 Hauptdokumente und zwei ergänzenden MV-Quellen** erhalten eigene Fassungsidentitäten im bestehenden Dokumentregister. Einschließlich **32 unveränderter MV-Bestandteile** sind dies **56 zusätzliche PDFs**. Die neun zusammengestellten MV-Lesefassungen und ihre Bestandteile bilden jeweils ein Quellenpaket; aus ihnen entstehen keine mehrfachen Programme.

Herkunft, Prüfsummen, lokale Repräsentationen, Abschnitte und Seitenzuordnung stehen ausschließlich in `data/documents.json`: insbesondere `provenance`, `audit.acquisition`, `audit.download_check`, `audit.composition.components` und `audit.reading_copy_membership`. Das vorhandene `data/source_supplements.json` bleibt das maßgebliche Familieninventar. Es wird um 56 Quellenzeilen ergänzt; die 32 Bestandteile haben ein leeres Inventar und verweisen auf ihre Lesefassung. Die 131 neuen Inventarzeilen beschreiben Familien und Unterfamilien, **keine 131 abgeschlossenen Facherfassungen**.

Der SCE-Patch transportiert **41 PDFs direkt** und enthält für **15 öffentlich verifizierte Originale prüfsummengepinnte Downloadaufträge**. Beim Import werden diese 15 Dateien anhand der angegebenen URL, SHA-256 und Größe nachgeladen. Alle 56 Dateien wurden im Arbeitsbestand geprüft; ihre PDF-Bytes sind nicht sämtlich im Patch eingebettet. Ein separates Quellenarchiv ist nicht vorgesehen.

Die JSON-Begleitdatei `QUELLENAUFNAHME_FP520_2026-12-11.json` enthält 24 kompakte Folgearbeitsdatensätze mit Dokument-ID, Ausgabe, Inventarverweisen, vorhandenem Bestand, Lücken, benötigten Unterlagen, Folgeauftrag und Unsicherheiten. Sie ist ein Arbeitsbericht und ersetzt weder das Dokumentregister noch den Maßnahmenbestand.

## Quellen und nächste Facharbeit

Alle Seitenangaben im Inventar sind **physische PDF-Seiten**. Bei MV-Familien beziehen sie sich auf die Lesefassung; die tatsächlichen FP-520-Anker verwenden den unveränderten Haupttext beziehungsweise die jeweilige Anlage. `not_imported` betrifft die genannte Programm-/Fassungsidentität, auch wenn einzelne Regeln später wiederkehren. `uncertain` kennzeichnet belegte Teilüberschneidungen mit offener Fassungs- oder Vollständigkeitsfrage.

| Quelle / Dokument-ID | Ausgabe | Familien und Folgearbeit | Priorität |
|---|---|---|---|
| BB KULAP 2014<br>`doc-supp-bb-kulap-2014-fassung-2020` | 2020-09-14 | Ökolandbau; Acker-/Grünlandverfahren; Obstpflege; genetische Ressourcen | 2 |
| BB Klima/Wasser<br>`doc-supp-bb-aukm-klima-wasser-2023` | 2023-01-24 | II A–E erfasst: 13 Fördergegenstände/Varianten einschließlich allgemeiner Regeln und Anhang 1; Kombinationstabelle, Kulissen und benannte Quellspannungen offen. Siehe `BB_KLIMA_WASSER_ERFASSUNG_2026-12-11.*`. | 1 |
| BB Kooperative Maßnahmen<br>`doc-supp-bb-aukm-kooperative-massnahmen-2023` | 2023-01-24 | Kooperatives Klima-/Biodiversitätsprogramm | 1 |
| BB Vertragsnaturschutz Offenland<br>`doc-supp-bb-vn-offenland-2024` | 2024-06-06 | Grünland; Acker; Biotoppflege; Artenhilfen | 1 |
| BB Vertragsnaturschutz Wald<br>`doc-supp-bb-vn-wald-2024` | 2024-08-29 | A1–A4 und B–E: Waldstrukturen, Rohboden, Biotoppflege, Nutzungsverzicht, Artenhilfen | 1 |
| HE HALM<br>`doc-supp-he-halm-2020` | 2020-11-02 | A.1–H.2 einschließlich historischer Winterbegrünung, Bodenbrüter- und Kennartenverfahren | 2 |
| MV Acker-/Dauergrünland<br>`doc-supp-mv-acker-dauergruenland-2023` | 2023-12-14 | FP 530 | 1 |
| MV Erosionsschutz<br>`doc-supp-mv-erosionsschutz-2023` | 2023-12-14 | FP 532 und FP 533 | 1 |
| MV Extensivierung/Ökolandbau<br>`doc-supp-mv-extensivierung-2026` | 2026-01-06 | FP 528; tatsächliche Ausgabe 2026 | 1 |
| MV Gewässerschutzstreifen<br>`doc-supp-mv-gewaesserschutzstreifen-2023` | 2023-12-14 | FP 521 | 1 |
| MV Stauhaltung/Paludikulturen<br>`doc-supp-mv-moorschonende-stauhaltung-paludi-2023` | 2023-12-14 | FP 531 und FP 535 | 1 |
| MV Natura-2000-Ausgleich<br>`doc-supp-mv-natura-2000-ausgleich-2025` | 2025-03-17 | Natura-/PSM-Ausgleich, Unterfamilien 6.1–6.6 | 1 |
| MV Naturschutz-Ackernutzung<br>`doc-supp-mv-naturschutz-ackernutzung-2023` | 2023-12-14 | FP 522, FP 523 und FP 524 | 1 |
| MV Obst-/Gemüsebau<br>`doc-supp-mv-obst-gemuese-2023` | 2023-12-14 | FP 527: Obst, Gemüse, Biodiversität | 1 |
| MV Vielfältige Kulturen<br>`doc-supp-mv-vielfaeltige-kulturen-2023` | 2023-12-14 | FP 520; Facherfassung in diesem Auftrag | 2 |
| NW MSL<br>`doc-supp-nw-msl-2011` | 2011-11-18 | A–F: Fruchtfolge, Grünland, Ökolandbau, Blühstreifen, Zwischenfrucht, Erosionsschutz | 2 |
| NW VNS-Handbuch<br>`doc-supp-nw-vns-handbuch-2010` | 2010-03 | 4xxx-Pakete; Empfehlungen zur 2009-Rahmenrichtlinie | 2 |
| NW VNS-Rahmenrichtlinie<br>`doc-supp-nw-vns-2017` | 2017-01-12 | Historische 5xxx-Pakete und gemeinsame Tabellen | 2 |
| RP GAP Landwirtschaft<br>`doc-supp-rp-gap-kurzfassung-lw-2023` | 2023-11 | SaBa/EG/UAG/BTW teilweise vorhanden; fünf weitere Familien fehlen | 1 |
| RP GAP Vertragsnaturschutz<br>`doc-supp-rp-gap-kurzfassung-vn-2023` | 2023-04 | Neun VN-Familien; Zusatzmodule den Grünlandfamilien zuordnen | 1 |
| RP EULLa Landwirtschaft<br>`doc-supp-rp-eulla-kurzfassung-lw-2021` | 2021-01 | Elf historische Familien; Ausgabe Januar 2021 | 2 |
| SN AUK/2015<br>`doc-supp-sn-auk-2015-fassung-2022` | 2022-04-26 | AL.1–AL.7 und GL.1–GL.5 mit Varianten | 2 |
| MV FP-528-Basis<br>`doc-supp-mv-extensivierung-basis-2023` | 2023-12-14 | Ergänzender Haupttext; Anlagen 1–3 fehlen | 1 |
| MV FP-528-Merkblatt 2025<br>`doc-supp-mv-fp528-merkblatt-2025` | 2024-11-18 | Jahresbezogene Ergänzung; keine vollständige Richtlinie | 1 |

## Grenzen vorhandener Erfassung

**Historische Editionen bleiben getrennt.** KULAP 2020, HALM 2020, NW 2011/2010/2017, EULLa 2021 und AUK/2015 in Fassung 2022 sind keine bloßen Dubletten aktueller Programme. Der vorhandene Maßnahmenbestand und ausgewählte konkrete Auflagen wurden erneut geprüft. Bei KULAP-Streuobst, BB-Kooperativen/Offenland, NW-Jahresnutzung und Sachsen bestehen begrenzte gemeinsame Regelinhalte; sie begründen keine vollständige Aufnahme der früheren Ausgabe.

Zwei größere Überschneidungen sind konkret bestätigt: **HALM 2020, S. 57**, enthält dieselbe vollständige Artenliste wie `req-he-h-2-wildlife-targets-2026` und die HALM-2-Quelle von 2025, ebenfalls S. 57. **NW VNS 2017, S. 25**, enthält die acht Tiergruppen mit denselben GVE-Werten wie `req-e31b297e1f850f20`. Diese Listen können in Folgearbeit als begrenzte Quellenbeziehungen berücksichtigt werden. Historische Zahlungen, übrige Auflagen und Programmidentitäten bleiben offen.

**RP Landwirtschaft:** Die tatsächlich registrierte vollständige Kurzfassung nennt November 2023; die Fußzeile auf dem Deckblatt nennt noch April 2023. Ihre Produktliste Juli 2022 datiert nicht das gesamte Dokument. SaBa, EG, UAG und BTW überschneiden sich konkret mit bestehenden Grundsätzen. Ökolandbau, zusätzliche alternative Pflanzenschutzverfahren, Talauen Südpfalz, Steil-/Steilstlagenweinbau und vielfältige Kulturen benötigen eigene Fachaufträge und passende Detailgrundsätze.

**Offene SaBa-Frage:** Die November-2023-Kurzfassung verlangt auf physischer S. 4 ausschließlich Drillsaat. `doc-supp-rp-saba-2023-03`, S. 4–5, bezeichnet Drillsaat als bevorzugt und behandelt auch eine Saat ohne Drillsaat. Betroffen ist `req-rp-saba-saatverfahren-hinweise`. Fassungs-/Vertragsbezug und mögliche Änderungen müssen geklärt werden; **die vorhandenen RP-Auflagen werden deshalb nicht geändert**.

**RP Vertragsnaturschutz:** Neun Familien sind noch nicht als eigene Maßnahmen vorhanden. GUAA ist die Umwandlung zu artenreichem Grünland im Vertragsnaturschutz und bleibt von der vorhandenen landwirtschaftlichen UAG getrennt. Die Zusatzmodule auf S. 8 sind den Grünlandfamilien zuzuordnen. Für eine vollständige Erfassung werden die VN-Grundsätze, Kennarten-/Saatgutgrundlagen und konkreten Vertragsbedingungen benötigt. Die EULLa-Ausgabe Januar 2021 mit Listenstand Oktober 2020 erhält ebenfalls eine eigene historische Identität.

**BB Waldnaturschutz ist ausdrücklich freigegeben.** Ein Folgeauftrag kann A1–A4 und B–E einschließlich Biotoppflege durch Tiere erfassen. Anlage 1, S. 9, und Anlage 2, S. 10–12, sind vorhanden. Jahresraten, Einmalzahlungen und Einzelfallkalkulationen müssen dabei getrennt bleiben; eine weitere grundsätzliche Umfangsfreigabe ist keine Voraussetzung.

## MV-Ausgaben, Anlagen und FP 520

Die registrierte Extensivierungs-Lesefassung trägt **06.01.2026**, Natura 2000 **17.03.2025**. Die zusätzliche Extensivierungsbasis **14.12.2023** enthält nur 18 Seiten Haupttext; die im Anlagenverzeichnis genannten Anlagen 1–3 fehlen dort. Das Merkblatt für **2025, Stand 18.11.2024**, ist ein begrenzter Jahresbeleg. Keine dieser Quellen ersetzt die weiterhin fehlende konsolidierte Extensivierungsfassung vom 17.03.2025. FP 528 bleibt Folgearbeit.

Die drei Extensivierungsanlagen von 2026 und die vier Obst-/Gemüsebauanlagen sind visuell lesbar, haben jedoch fehlerhaft kodierte Textschichten. Eine spätere Facherfassung muss die Seitenbilder oder eine geprüfte OCR-Arbeitsdarstellung verwenden. Originalbytes und vorhandene Seitenanker bleiben erhalten. Die FP-520-Anlagen sind davon nicht betroffen. Für andere MV-Programme sind je nach Familie zusätzlich Kulissen, genehmigte Stauziele, Saatgutmischungen/Jahresmerkblätter und Maßnahmetagebücher erforderlich; das Inventar nennt die konkreten Ansatzpunkte.

**FP 520 ist fachlich aufgenommen:** `mv-2023-fp520-2023` erschließt den vollständigen gelieferten Haupttext mit 15 Seiten und beide einseitigen Anlagen. Der Bestand enthält **117 Auflagen-/Kontexteinträge, 157 Fakten, 17 logische Regeln, 137 Originalanker, 25 flächenbezogene Kombinationsbeziehungen und fünf belegte Klassifikationsaussagen**. Quellenanker verweisen auf den unveränderten Haupttext beziehungsweise die jeweilige Anlage. Die Lesefassung erzeugt keine zusätzliche Maßnahme. Die unabhängige Nachprüfung hat die drei während der Prüfung festgestellten Punkte nach gezielter Korrektur als gelöst bestätigt.

`extraction_status` bleibt ausdrücklich **`partial`**, die menschliche Prüfung **`not_reviewed`**. Das bezeichnet die verbleibenden Formalisierungs-/Detailgrenzen und ersetzt keine menschliche Freigabe. Offen sind das zur Antragstellung bekannt gegebene Merkblatt mit weiteren Anwendungs-/Konditionalitätsdetails, der unveröffentlichte Sanktionserlass und behördliche Einzelentscheidungen. Breite Leguminosen-/Gemüsegruppen werden ohne passenden Beleg nicht engeren CAPRI-Codes gleichgesetzt; auch die JRC-Folgefruchtzuordnung bleibt offen. Betriebsweite Zulässigkeit wird nicht automatisch in eine Kombination auf derselben Fläche übersetzt.

## Ausgeführte Prüfungen und offene Grenzen

Für dieses Folgeinventar wurden alle 24 Haupt-/Ergänzungsquellen aus den aktuellen Eingabebytes neu extrahiert und Titel, Gliederungen, operative Familienabschnitte sowie Anlagenverweise gelesen. Bestehende Maßnahmeneditionen, relevante Inventare und ausgewählte konkrete Auflagentexte wurden abgeglichen. Die Wald-Maßnahmentabelle und die RP-SaBa-Tabelle wurden zusätzlich als Seitenbild geprüft. Dies ist eine begrenzte Inventarisierung; eine vollständige Fachprüfung sämtlicher übriger Programme wurde nicht vorgenommen.

Die vorhandene `validate_source_supplements`-Prüfung akzeptiert das Inventar mit den registrierten Dokumenten und realen Maßnahmenreferenzen. Die unveränderten 168 bisherigen Ergänzungsquellen bleiben erhalten; die Familienseiten liegen innerhalb der zugeordneten Dokumente.

Die Quellen-, Referenz-, PDF- und Umfangsprüfungen zeigen **keine neuen Fehler**: 56 neue PDFs mit zusammen **718 physischen Dateiseiten**. Dabei werden MV-Lesefassungen und ihre unveränderten Bestandteile jeweils gezählt; dies sind keine 718 inhaltlich verschiedenen Quellenseiten. Die 200 bisherigen Dokumentdatensätze und die bisherigen Datenzeilen bleiben unverändert. **46 vorhandene Unit-Tests** zu Quellen-/Anwendbarkeits-/Fakten-/Lebenszyklusverhalten sind bestanden. Für die **neuen Datensätze und Ergänzungen einschließlich FP 520 liegen keine Schemafehler vor**; sämtliche 137 FP-520-Anker mit 3.236 Wortpositionen stimmen exakt mit den Original-PDFs überein.

Das vorhandene Auflagenprüfwerkzeug prüfte 117 Einträge und meldete einen Verdacht: Der Text von Nr. 4.1 c endet im Original mit „und“. Nr. 4.1 d ist als eigener Eintrag vorhanden; der gemeinsame Satzbezug bleibt erhalten. Der Befund wurde als zusammenhängende Quellenliste geprüft, nicht als abgeschnittene Bedingung bestätigt.

Die **Gesamtprüfung bleibt mit dokumentierten Altfehlern behaftet**: `build_catalog` endet weiterhin mit genau denselben **21 Altfehlern** wegen zwei fehlender gobkit-/quaternius-3D-Assetmanifeste. Die globale JSON-Schemaprüfung meldet im Originalexport und im Endbestand jeweils **97 identische Meldungen**: fünf zu doppelten `source_refs` an der alten Auflage `req-hh-aukm-bf2-saatqualitaet-2026` und 92 zu `fact_id: null` in alten TH-Klassifikationen. Sowohl die Rohpfad-/Meldungs-Multimengen als auch die nach tatsächlichen IDs normalisierten Multimengen stimmen überein: **0 neue und 0 aufgelöste Schemafehler**. Alle betroffenen Originaldatensätze sind unverändert. Diese Bestandsprobleme wurden nicht im Rahmen der Quellenaufnahme verändert; ein globaler Nullfehlerstatus wird nicht behauptet.

Ausgeschlossen bleiben die abgeschnittenen BW-Quellen, die BW-FAKT-Amtsblattausschnitte, der MV-Sommerweide-Änderungsartikel als Ersatz einer Grundrichtlinie sowie die frühen RP-Auszüge. Vollständige verfügbare spätere RP-Ausgaben werden unter ihren eigenen Daten registriert. Keine Aussage in diesem Bericht bestätigt eine heute offene Antragsrunde oder ersetzt fehlende historische Belege.
