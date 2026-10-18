#!/usr/bin/env python3
"""Generate the German V4 release report from already finalized audit counts."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def read(p): return json.loads((ROOT / p).read_text(encoding='utf-8'))
def de(n): return f'{n:,}'.replace(',', '.')

def write_report():
    meta = read('data/metadata.json'); s = meta['stats']; audit = meta['source_audit']
    comparison = read('docs/audit_v4/comparison_v3_v4.json'); c = comparison['counts']
    ledger = read('docs/audit_v4/page_ledger.json'); docs = read('data/documents.json')
    by = {d['id']: d for d in docs}
    doc_rows = '\n'.join(f"| `{d['id']}` · {d['short_title']} | {d['page_count']} | {d['audit']['pages_visually_reviewed']} | {d['audit']['verified_duplicate_pages']} |" for d in docs)
    review_rows = '\n'.join(f'| {label} | {de(s["review_statuses"].get(key,0))} |' for key,label in [
        ('reviewed_structured','Geprüft · Fakten zugeordnet'),('reviewed_no_fact','Geprüft · keine eigenständigen Fakten'),
        ('reviewed_context','Geprüft · Quellenkontext'),('reviewed_ambiguous','Geprüft · Zuordnung unsicher'),('unreviewed','Detailprüfung offen')])
    report = f'''# Deja METT · Datenprüfung Version 4

**Grundlage:** das vom Nutzer erneut bereitgestellte V3-Projekt und seine 18 unveränderten Original-PDFs. **Prüfdatum: 7. Oktober 2026.** Die Ausgabe- und Verpflichtungsjahre der Quellen bleiben maßgeblich. Dieses Dokument beschreibt die tatsächlich durchgeführte Prüfung, die Änderungen und die verbleibenden Grenzen.

## Ergebnis und Umfang

Alle **306 physischen PDF-Seiten** wurden als Quelltext gelesen und mit dem vorhandenen Bestand abgeglichen. **{audit['pages_visually_reviewed']} Seiten** wurden zusätzlich visuell geprüft, insbesondere Übersichten, Kombinationstabellen, mehrspaltige Abschnitte, neue Quellenanker und auffällige Textübergänge. **14 Seiten** der NRW-Anlagen sind exakte Wiederholungen; dafür wurden sowohl extrahierter Text als auch gerenderte Raster verglichen. Sie bleiben zusätzliche PDF-Fundstellen derselben Angaben.

Die Prüfung hat konkrete Fehler und bislang fehlende Inhalte gefunden. Im Vergleich zum hochgeladenen V3-Bestand wurden **{c['requirements_with_changed_text_or_semantic_content']} vorhandene Absätze in Text oder strukturierter Bedeutung verändert**, **{c['new_requirement_ids']} Auflagen-/Kontexteinträge neu angelegt** und **{c['retired_requirement_ids']} redundante Kurztexte bzw. Satzfragmente ersetzt**. Änderungen ausschließlich an automatisch erzeugten Faktenankern zählen dabei nicht als inhaltliche Korrektur. Maßnahmenspezifische Zuordnungen und Qualitätsvermerke können sich zusätzlich geändert haben.

| Bestand | V3 | V4 |
| --- | ---: | ---: |
| Maßnahmen-/Referenzdatensätze insgesamt | {de(comparison['before_stats']['measure_records'])} | {de(s['measure_records'])} |
| Im regulären Katalog sichtbare Fassungen/Referenzen | {de(comparison['before_stats']['live_records'])} | {de(s['live_records'])} |
| Auflagen- und Kontexteinträge | {de(comparison['before_stats']['unique_requirements'])} | {de(s['unique_requirements'])} |
| Strukturierte Fakten | {de(comparison['before_stats']['structured_facts'])} | {de(s['structured_facts'])} |
| Logische Regeln | {de(comparison['before_stats']['structured_rules'])} | {de(s['structured_rules'])} |
| Numerische/zeitliche Filterfacetten | {de(comparison['before_stats']['filter_facets'])} | {de(s['filter_facets'])} |
| Beziehungen | {de(comparison['before_stats']['relations'])} | {de(s['relations'])} |

Die Datensatzanzahl umfasst Fassungen, Variantenbausteine, allgemeine Programmteile und ausdrücklich partielle Referenzen. Sie ist keine Anzahl voneinander unabhängiger Förderprogramme. Die fünf ursprünglichen Platzhalter bleiben gesondert gespeichert. Die Original-PDFs wurden weder verändert noch durch neue Fassungen aus dem Internet ersetzt.

## Wesentliche Korrekturen

### Bayern · aktuelle Sammlung

**Fristen und Vergleichsrichtungen.** Das Datum 23.02.2023 bei O10 betrifft den Kontrollvertrag; es wurde nicht weiter als allgemeine Antragsfrist bezeichnet. Ein Vollzug innerhalb von zwei Jahren nach Bewilligung ist eine Höchstfrist. Ebenso bleiben sieben Tage nach Ablassen eines Teichs eine Höchstfrist. Anfangsbezug, Richtung und Einheit stehen getrennt in den Fakten. Die AUKM-Meldepflicht verwendet ausdrücklich Arbeitstage; daraus werden keine Kalendertage.

**Unterschiedliche Bezugsflächen.** Bei K10 bezeichnet der tatsächliche Viehbesatz die Hauptfutterfläche, während die Aufnahme von Wirtschaftsdünger auf die landwirtschaftlich genutzte Fläche bezogen ist. Beide Angaben tragen eigene Dimensionen und Bezugsflächen, obwohl ihre Zahl und Einheit ähnlich aussehen. Eine pauschale Zusammenlegung würde falsche Filtertreffer erzeugen.

**Alternativen und Ausnahmejahre.** Mahd oder Schafbeweidung bleiben Alternativen. Bei der Schilfmahd werden die zeitlichen Möglichkeiten vor dem 1. März beziehungsweise nach dem 30. September mit ODER verknüpft. Beim Erschwernisausgleich sind bis zu drei Ausnahmejahre innerhalb von fünf Verpflichtungsjahren von der mindestens zweimaligen vollständigen Mahd unterschieden. Flächenanteile, Teilmahd und Zahlungsfolgen bleiben zusätzlich erfasst.

**Matrix-Fußnoten.** Die 978 kontrollierten Originalzeichen der untersuchten Tabellen stimmten mit der Rohmatrix überein. Fehler lagen insbesondere bei der Übertragung gruppierter Zeilen und ihrer Fußnoten auf einzelne Maßnahmen. In der VNP-Matrix 2025–2029 wurden unter anderem Q14/E, R07/E, Q34/G bzw. D und G20/D bzw. E entsprechend den Einschränkungen berichtigt. Insgesamt wurden 100 unterschiedliche vorhandene Beziehungen geändert oder näher bestimmt; davon betrafen 28 den Beziehungstyp. Das bedeutet nicht 100 falsch gelesene Matrixzeichen.

Die Plusfelder Q13/Q34 und R07/Q34 stehen neben Fußnoten mit nicht überschneidenden zulässigen Grundleistungen. Diese Fälle bleiben als Quellenkonflikt offen. Q15- und Q26-Bedingungen sind sichtbar, einschließlich der EMZ-Untergrenze von 4.000 bei Q26. Unterschiedliche Ausgaben der Tabellen werden nicht stillschweigend mit dem Merkblatt 2023 vereinheitlicht.

**Förderhöchstbetrag T10.** Die Richtlinie belegt höchstens 75 Euro/GV; ein tatsächlicher fester Auszahlungsbetrag ist aus dem vorhandenen Material nicht belegt. Der Betrag ist als `kind: cap` gespeichert. Der zusätzliche Filter „Betragsart“ macht diesen Höchstbetrag auffindbar und hält ihn von regulären Prämien und addierbaren Zahlungen getrennt.

### Bayern · historische Ausgaben

**A22/A23.** Gemeinsame Quellabsätze enthalten 1,76 beziehungsweise 1,40 GV/ha als unterschiedliche Obergrenzen. Die Fakten gelten jetzt nur für die passende Maßnahme. Die Wirtschaftsdüngermenge und der tatsächliche Viehbesatz sind getrennte Größen. Die allgemeine 2,00-GV-Regel ist nur den belegten A11-/A31-Fällen zugeordnet.

**Ausgaben und Teilmaßnahmen.** Feste Verpflichtungsenden 2013/2014 und 2019/2020 werden nicht als jährlich wiederkehrende Bewirtschaftungstermine behandelt. Die Sonderregel für Obstflächen bei B37 wurde von B38 entfernt. Die 70-%-Angabe beschreibt dort ein Breitenverhältnis zwischen Fahrgasse und Baumreihenabstand. Bei B46 sind zulässiger Ersatz alter Kulturen und die verbleibende alte Kultur gemeinsam modelliert.

**B58-Teiche.** Der große vorhandene Sammeltext wurde in vollständige, thematisch zusammenhängende Abschnitte aufgeteilt. Zwölf Besatzwerte bleiben an Fischart, Altersstufe und Region gebunden. Fütterung, Gemeingebrauch, Ausnahmejahr, Meldefrist und Dokumentation haben eigene Fakten und verknüpfte Regeln. Die entsprechenden PDF-Textzeilen und Satzfortsetzungen bleiben erhalten.

**Allgemeine Voraussetzungen.** Ergänzt wurden unter anderem Bodenuntersuchung und Nährstoffbilanz samt Ausnahmen, stoffbezogene Schwellen, Abstände, Geräte-/Aufbewahrungsfristen und KMU-Kriterien. Die KMU-Regel lautet in der gelieferten historischen Quelle: weniger als 250 Beschäftigte UND (höchstens 50 Millionen Euro Jahresumsatz ODER höchstens 43 Millionen Euro Jahresbilanzsumme). Die drei Werte sind keine voneinander unabhängigen Zulassungsregeln. Partner- und verbundene Unternehmen sowie die Berechnungsbasis sind zusätzlich berücksichtigt.

**2022-Teilfassungen.** Die bislang fehlenden Teichbestimmungen der Richtlinie ab 2022 sind als eigene B58-Referenz und allgemeiner VNP-Teichdatensatz erfasst. Der VNP-Gruppendatensatz erhält keinen erfundenen H41–H45-Code. Beide bleiben ohne Fördersatz, weil das gelieferte Dokument Mindestzuwendungen, aber keine passende Prämientabelle enthält. Bewirtschaftungsgrenzen und Prämien aus 2015 wurden nicht übernommen.

### Nordrhein-Westfalen

**Prämienabgleich.** Alle 79 NW-Maßnahmen und ihre 227 Prämienobjekte wurden gegen separat aus den gelieferten Tabellen notierte Erwartungswerte, Einheiten und Prämienarten verglichen. In diesem Abgleich ergaben sich keine weiteren Betragsabweichungen. Varianten und Zusatzpakete bleiben getrennt; für nicht bezifferte Kürzungen entsteht keine erfundene Rechnung.

**Mindeststandards und Fristen.** Die Einhaltung von Mindeststandards beim Pflanzenschutz bedeutet keine Pflicht, Pflanzenschutzmittel einzusetzen. Die Aufbewahrung von Unterlagen wurde als mindestens fünf Jahre nach Ende des Verpflichtungszeitraums berichtigt. Höchstflächen, optionale Tätigkeiten, Genehmigungen und Ausnahmen tragen ihre tatsächliche Bedeutung.

**Unbelegte Bezugsgrößen.** Bei zwölf Weidevarianten belegt die konkrete Tabelle 2 beziehungsweise 4 GVE ohne eindeutiges „je ha“. Eine daraus abgeleitete GVE/ha-Faktduplikation wurde entfernt; der Prüfstatus bleibt unsicher. Auch eine unklare Höhenklassengrenze wird nicht frei interpretiert. Ein fehlerhafter Tabellenumbruch mit eingemischten Spaltenbezeichnungen wurde bereinigt und sein Quellenbereich korrigiert.

**Fehlende allgemeine Angaben.** Ergänzt wurden unter anderem Gebietskulissen, Paketwechsel, Flächenänderungen, Übertragung, höhere Gewalt, Meldefristen und die Einordnung von Sanktions-/Verfahrensanhängen. Reine Quellenkontexte erhalten keine Auflagennummer. Die auf der Titelseite der gelieferten neueren AUM-Fassung genannte Gültigkeitsgrenze 03.03.2026 ist am Datensatz vermerkt; eine längere allgemeine Erlassfrist ersetzt keinen Beleg für die Aktualität dieser konkreten Ausgabe.

## Was „geprüft“ hier bedeutet

Eine Seitensichtung stellt sicher, dass die Quelle durchgesehen und auf Lücken oder Widersprüche mit dem Bestand abgeglichen wurde. Eine dokumentierte Einzelprüfung bezieht sich auf einen bestimmten Absatz. Der Grad der Strukturierung beschreibt wiederum, wie viel seiner Bedeutung in den gespeicherten Fakten und Regeln wiedergegeben ist. Diese drei Ebenen bleiben unabhängig voneinander.

| Einzelprüfstatus im aktuellen Bestand | Einträge |
| --- | ---: |
{review_rows}

{de(s['v4_individually_reviewed_requirements'])} aktive Auflagen-/Kontexteinträge tragen die V4-Einzelprüfung. Bereits in V3 wurden alle 1.191 damals faktfreien Einträge einzeln geprüft; ihre ursprünglichen Entscheidungen und Texte bleiben über Vorherstände und Ersetzungszuordnungen nachvollziehbar. Unveränderte, zuvor automatisch strukturierte Absätze werden durch das Lesen ihrer PDF-Seite nicht pauschal als vollständig erneut geprüft eingestuft.

## Verbleibende Lücken und Unsicherheiten

- **Fehlende Eingaben:** Referenzierte Spezialmerkblätter unter anderem zu I80/I82/I84/I86/I88, K76/K77 und T10 sowie zeitgleiche Detailanhänge der 2022-Teichfassung fehlen. Ihre nicht enthaltenen Bedingungen und Fördersätze lassen sich aus dieser Auswahl nicht vollständig ergänzen.
- **Ausgabenbezug:** Historische Kombinationstabellen mit nicht eindeutig datierter Übertragung bleiben offen. Wiederverwendete Codes sind kein ausreichender Nachweis identischer Bedingungen.
- **Widersprüche der Quelle:** Die genannten Matrixkonflikte, die nicht ausdrücklich belegte genaue EMZ-Grenze 3.500 bei K56 und abweichende G12/G13-Grenznotationen verschiedener Ausgaben bleiben kenntlich. Die grammatische Reichweite einzelner K56-Grenzen sowie wörtliche Oder-Verknüpfungen in Schwarzarbeitsklauseln werden nicht stillschweigend korrigiert.
- **Vollständigkeit der Formalisierung:** Nicht jeder Verwaltungs-, Rechts- und Sanktionssatz ist als atomar auswertbare Regel formalisiert. Die vollständige juristische Förderfähigkeit eines Betriebs ergibt sich nicht aus einem Einzelbedingungsfilter.
- **Klassifikationen:** CAPRI-/JRC-Zuordnungen sind fachliche Vorschläge. Die gelieferten historischen Förder-PDFs enthalten keine amtlichen Mappings. Für neue partielle Referenzen bleiben nicht belastbar zugeordnete Codes offen.
- **Quellengeometrie:** Neue und gezielt korrigierte Quellenanker wurden kontrolliert. Nicht jede einzelne unveränderte Alt-Bounding-Box wurde manuell neu abgenommen. Automatische Geometrie- und Referenzprüfungen betreffen den gesamten Bestand.

Diese Grenzen sind keine verdeckten Freigaben: `quality_notes`, `review.reason`, unsichere Beziehungen und das Seitenprotokoll halten sie am jeweiligen Inhalt fest. Unmarkierte PDF-Flächen zeigen weiterhin, welche Bereiche noch keiner aktiven Maßnahme zugeordnet sind.

## Dokumente und physische Seiten

„Visuell“ zählt tatsächlich zusätzlich angesehene gerenderte Seiten. Die Duplikatspalte zählt zusätzlich exakt per Text und Raster verglichene Wiederholungsseiten; sie ist keine weitere Anzahl eigenständiger Inhalte.

| PDF | Gelesene Seiten | Zusätzlich visuell | Verifizierte Duplikate |
| --- | ---: | ---: | ---: |
{doc_rows}
| **Gesamt** | **306** | **{audit['pages_visually_reviewed']}** | **14** |

## Technische Nachweise und Reproduktion

- `audit_v4/page_ledger.json`: lückenloses Protokoll aller 306 physischen Seiten.
- `audit_v4/comparison_v3_v4.json`: geänderte/neue/ersetzte IDs und Zählungen; der Vergleich referenziert die SHA-256-Prüfsumme des tatsächlichen hochgeladenen V3-ZIPs.
- `audit_v4/by_current_patch.json`, `by_historical_patch.json` und `nw_applied.json`: konkret angewendete Änderungen. Zusätzliche Folgeergänzungen liegen ebenfalls unter `audit_v4/`.
- `audit_v4/nw_payment_review.json`: separat transkribierter NW-Prämienvergleich; `nw_matrix_review.json` und die BY-Berichte dokumentieren Matrixprüfung und Grenzen.
- `FACT_ANCHORS.json`: aktuelle Faktenanker und ausdrücklich erhaltene Absatz-Fallbacks bei unsicherer Textausrichtung.
- `qa/release-v4.json`: Daten-/Anwendungsprüfungen einschließlich Portstart, kanonischer JSON-Kopien und Originaldateien.

Die Katalogvalidierung prüft existierende Maßnahmen-, Fakten-, Regel-, Prämien- und Quellenverweise, gültige Textbereiche, physische Seiten, endliche Rechtecke innerhalb der Seite sowie Prüfsummen der Original-PDFs. Quellenrevisionen behalten ihren eigenen Originaltext und dessen Hash. Überholte Annotationen bleiben nur als historische Herkunft erhalten und werden nicht mehr aktiv hervorgehoben.

Die Anwendungsregressionen prüfen unter anderem Tierzahl- und Einheitenfilter, Datums- und ODER-Logik, Variantenbezüge, Höchstbeträge, belegte Kombinationsrechnungen, Quellenwechsel und Rücksprünge zum Dashboard-/JSON-Detail. Die separate Browservorschau war nicht mit dem lokalen Server verbunden. Deshalb werden keine visuelle Browserabnahme, keine interaktiv geprüfte VS-Code-Portdialogbox und keine ausgeführte Windows-Installation behauptet.
'''
    refs = [m for m in (read('data/measures/' + mid + '.json') for mid in comparison['new_measure_ids']) if m.get('record_scope') == 'external_program_reference']
    if refs:
        paragraph = f'''**Ökoregelungs-Verweise.** Zusätzlich sind {len(refs)} in den gelieferten BY-Tabellen eindeutig benannte bundesweite Ökoregelungen als partielle Referenzen erfasst. Ihre Tabellenbeziehungen behalten Ausgabe, Symbol und eventuelle Einschränkungen. Sie erhalten keine aus anderen Quellen erfundenen Prämien oder vollständigen Teilnahmebedingungen. `region: BY` beschreibt den Kontext der vorliegenden Tabelle; `geographic_scope: federal` und die sichtbare Kennzeichnung erhalten die bundesweite Geltung. Genauere Grenzen stehen im Folgeprüfbericht unter `audit_v4/`.

'''
        report = report.replace('### Bayern · historische Ausgaben\n', paragraph + '### Bayern · historische Ausgaben\n')
    (ROOT / 'docs/DATENPRUEFUNG_V4.md').write_text(report, encoding='utf-8')
    return len(report)

if __name__ == '__main__':
    print('German audit report written:', write_report(), 'characters')
