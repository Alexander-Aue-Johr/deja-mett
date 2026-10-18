"""Write the detailed, reproducible V10 source-review report from its proposal."""
from pathlib import Path
import collections
import json

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def source_label(a):
    return f"[{a['doc']}, PDF-Seite {a['page']}](../../web/pdf/{a['doc']}.pdf#page={a['page']})"


def main():
    proposal = read(ROOT / 'docs/audit_v10/data_review_proposal.json')
    annotations = {a['id']: a for a in read(ROOT / 'data/annotations.json')}
    reqs = {q['id']: q for q in read(ROOT / 'data/requirements.json')}
    measures = {m['id']: m for p in (ROOT / 'data/measures').glob('*.json') for m in [read(p)]}
    before_measures = {**measures, **{c['measure_id']: c['before'] for c in proposal['measures']}}
    changed_facts = []
    for c in proposal['requirements']:
        before = {f['id']: f for f in c['before']['structured']['facts']}
        changed_facts.extend(f for f in c['after']['structured']['facts'] if before.get(f['id']) != f)
    stats = {**proposal['summary'],
             'changed_facts': len(changed_facts),
             'grouped_facts': sum(bool(f['subject'].get('items')) for f in changed_facts),
             'documented_exception_entries': sum(len(f.get('exceptions', [])) for f in changed_facts),
             'conditional_fact_entries': sum(f.get('conditional') is True for f in changed_facts),
             'conditional_exception_entries': sum(e.get('conditional') is True for f in changed_facts for e in f.get('exceptions', [])),
             'measure_editions_referencing_changed_requirements': len({mid for c in proposal['requirements'] for mid in c['measure_ids']})}
    classification_decisions = []
    for mid, old in sorted(before_measures.items()):
        c = next((c for c in old['classifications'] if c['scheme'] == 'jrc' and {'jrc:F112', 'jrc:F11X'} & set(c['class_ids'])), None)
        if not c:
            continue
        code = old['code']
        after = next(c for c in measures[mid]['classifications'] if c['scheme'] == 'jrc')['class_ids']
        if mid in {'by-2007-z21-2012', 'by-2007-g26-2012'}:
            decision = 'corrected'
            reason = 'Der eigene Abschnitt fordert den Verzicht auf jegliche Düngung, ohne differenzierte Düngergruppen oder dokumentierte Düngeausnahme. Allgemeine Praxis F11X ersetzt die aus dem Gesamtverbot abgeleiteten Einzelcodes F112/F113.'
        elif code in {'A22', 'A23', 'B20', 'B21', 'B22', 'B23', 'K10'}:
            decision = 'retained'
            reason = 'Mineraldünger werden ausdrücklich benannt; Wirtschaftsdüngung bleibt unter eigenen Grenzen möglich. Kalkung sowie bedarfsabhängige, im Ökolandbau zugelassene mineralische Ergänzungsdünger sind dokumentierte Ausnahmen. Das ist kein Totalverbot sämtlicher Düngung.'
        elif code in {'A24', 'B30', 'K18'}:
            decision = 'retained'
            reason = 'Die Kurzform „jegliche Düngung“ hat ausdrücklich eine Kalkungsausnahme; außerdem ist Hüteschafbeweidung zugelassen. Die JRC-Definition von F11X behandelt erlaubte Beweidung nicht als vollständigen Düngerausschluss. Deshalb keine pauschale Verschiebung zu F11X; die Ausnahmen sind nun am Fakt sichtbar.'
        elif code in {'N21', 'P21', 'H27'}:
            decision = 'retained'
            reason = 'Das Verbot wird im eigenen Abschnitt durch eine mit Zustimmung mögliche Kalkung eingeschränkt. Diese konkrete Ausnahme bleibt sichtbar. Aus dem Wort „jegliche“ wird deshalb keine uneingeschränkte Totalverbotsklassifikation abgeleitet.'
        elif code == 'G27':
            decision = 'retained'
            reason = 'Diese Fassung erlaubt Beweidung als Alternative zur Mahd. F11X setzt nach der JRC-Definition ein vollständiges Düngeverbot voraus; erlaubte Beweidung ist dort ausdrücklich ein Abgrenzungsfall. Die spezifischen Düngepraxisbezüge bleiben erhalten.'
        elif code in {'Z10', 'Z20'}:
            decision = 'retained'
            reason = 'Das ganzjährige organische Düngeverbot ist bereits eine Voraussetzung der Fläche. Die zusätzliche Leistung benennt ausdrücklich den Mineraldüngerverzicht. Voraussetzung und neu geförderte Praxis werden nicht zu einem anderen Hauptcode verschmolzen.'
        elif code in {'Z12', 'Z22', 'N12', 'N22', 'P12', 'P22'}:
            decision = 'retained'
            reason = 'Mineraldüngerverzicht ist ausdrücklich belegt, während Festmist als organisches Düngemittel ausgenommen bleibt. Die jeweilige Fassung bestimmt, ob der Festmist auf Huf-/Klauentiere eingegrenzt ist und ob Kalkung, Pferchung oder Schwefeldüngung zusätzlich zulässig sind. F112 bleibt deshalb fachlich passend; fehlende Teilregeln wurden ergänzt.'
        elif code == 'P23':
            decision = 'retained'
            reason = 'Das Dokument benennt Mineral- und organische Dünger ausdrücklich, begrenzt deren Verbot aber auf die Verpflichtungsjahre 2–5. Erhaltungsdüngung im ersten Jahr sowie Kalkung sind bedingt zulässig. Das ist kein während der gesamten Verpflichtung geltendes F11X-Totalverbot.'
        elif code == 'P11':
            decision = 'retained'
            reason = 'Die Hauptleistung lautet ausdrücklich Verzicht auf jegliche Düngung. Die separate Schwefeldüngungserlaubnis bei bestimmten Leguminosen bleibt als bedingte Ausnahme verknüpft; für diese Nutzungscodes wird die Zusatzleistung laut eigener Quelle nicht ausgezahlt. Die Hauptklassifikation bleibt ein Vorschlag zur geförderten Praxis, keine Behauptung ausnahmsloser Geltung in jedem Nulljahr.'
        else:
            decision = 'retained'
            reason = 'Der eigene Absatz verlangt ausdrücklich Verzicht auf jegliche Düngung. Beim geprüften spezifischen Verbot ist keine Düngeausnahme dokumentiert; F11X bleibt erhalten.'
        classification_decisions.append({'measure_id': mid, 'code': code, 'title': old['title'],
                                         'edition': old.get('edition', ''), 'before': c['class_ids'], 'after': after,
                                         'decision': decision, 'reason': reason, 'source_refs': c['source_refs']})

    retained_practice_reviews = [
        {'class_id': 'jrc:G24', 'decision': 'retained',
         'requirement_ids': ['req-6528d7b9e3b3d06a', 'req-73059b7e71ea2cd7', 'req-ccbcd867b2759a02'],
         'reason': 'Die 19 ursprünglichen Treffer beruhen auf drei in mehreren Paketen verwendeten Nachsaatverboten. Originaltabellen und Fußnoten 5/10/16 nennen keine Nachsaatverfahren oder Erlaubnisausnahmen. Die Fußnoten behandeln 30 Euro Prämienabzug bei bereits bestehendem gesetzlichem Nachsaatverbot. Deshalb bleibt die Verbotsmodalität erhalten; keine erfundenen Verfahrens- oder Ausnahmefacetten.'},
        {'class_id': 'jrc:G27', 'decision': 'corrected_in_generated_index',
         'requirement_ids': ['req-0e87ea58504ba904'],
         'fact_ids': ['fact-a408c57dde787dea'],
         'reason': 'Grünlanderneuerung ist keine Umwandlung von Acker in Grünland. Die Originalquelle verlangt bei Erneuerung ab dem zweiten Jahr den Verzicht auf wendende/lockernde Bodenbearbeitung. Der Quellenfakt bleibt erhalten; sein falscher G27-Assertion-Bezug ist im generierten V10-Index entfernt. Der passende G2X-Bezug bleibt mit der ursprünglichen Bedingungsmodalität erhalten. Die unabhängige Indexprüfung dokumentiert den Vergleich mit V9.'},
        {'class_id': 'jrc:G27', 'decision': 'retained',
         'requirement_ids': ['req-9a96919dd3be899c', 'req-f55185ed6e41da70'],
         'reason': 'Die eine Quelle verlangt ausdrücklich Acker→Grünland, die andere untersagt dessen Rückumwandlung. Beide sind tatsächliche Praxisbezüge mit unterschiedlichen Modalitäten und bleiben entsprechend getrennt auffindbar.'},
    ]
    additional_refs = {ref for r in retained_practice_reviews for rid in r['requirement_ids'] for ref in reqs[rid]['source_refs']}
    all_pages = {(a['document_id'], a['physical_page']) for a in proposal['source_review']}
    all_pages |= {(annotations[ref]['doc'], annotations[ref]['page']) for ref in additional_refs}
    stats['reviewed_pages_including_retained_practices'] = len(all_pages)
    output = {'schema_version': '1.0.0', 'requirements_sha256': proposal['after_requirements_sha256'],
              'statistics': stats, 'classification_decisions': classification_decisions,
              'retained_practice_reviews': retained_practice_reviews,
              'data_changes': [{k: c[k] for k in ['requirement_id', 'index', 'reasons', 'measure_ids']}
                              | {'source_refs': c['after']['source_refs'], 'text': c['after']['text']}
                              for c in proposal['requirements']],
              'limits': ['Diese endliche Datenprüfung ersetzt keine Vollrekonstruktion sämtlicher PDFs.',
                         'Die Kategorieinventur prüft Verteilungen für alle Filter. Eine fachliche Einzelprüfung der Quellen erfolgt gezielt in den hier benannten Problemgruppen.',
                         'conditional=true dokumentiert zusätzliche Voraussetzungen, modelliert deren Inhalt aber absichtlich nicht.',
                         'reviewed_none bedeutet keine dokumentierte Ausnahme im geprüften Aussagezusammenhang; fehlende Felder und ungeprüfte Reststellen sind kein Negativbeleg.',
                         'Gleichlautende Titel verschiedener Förderperioden bleiben selbstständige Quellenfassungen.']}
    dest = ROOT / 'docs/audit_v10/data_review_report.json'
    dest.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    lines = ['# V10 – Quellenprüfung und Korrekturbericht', '',
             'Stand: 09.10.2026. Dieser Bericht dokumentiert die fachlichen Datenkorrekturen. Die Filterrichtlinien, Hierarchiesuche und Bedienungsprüfung stehen im übergreifenden V10-Bericht.', '',
             '## Ergebnis', '',
             f"**{stats['changed_requirements']} vorhandene Auflagensätze** wurden gezielt korrigiert oder ergänzt. Dabei wurden **{stats['added_facts']} fehlende Fakten** angehängt; sämtliche bisherigen Fakt-IDs und Arraypositionen blieben erhalten. **Zwei Hauptklassifikationen** wurden von F112/F113 auf F11X berichtigt.", '',
             f"Die Änderungen betreffen {stats['changed_facts']} neue oder überarbeitete Fakten. Darunter sind {stats['grouped_facts']} kompakte Gruppenfakten und {stats['documented_exception_entries']} dokumentierte Ausnahmeangaben. {stats['conditional_exception_entries']} Ausnahmen und {stats['conditional_fact_entries']} weitere Fakten markieren zusätzliche Voraussetzungen mit `conditional: true`.", '',
             f"Die betroffenen Belege stammen aus {stats['reviewed_physical_pages']} Original-PDF-Seiten. Mit den gesondert beibehaltenen Nachsaat-/Umwandlungsfällen wurden {stats['reviewed_pages_including_retained_practices']} unterschiedliche PDF-Seiten in diesen Problemgruppen herangezogen. Die Ausgangstexte, Auflagen-IDs, Quellsegmente und PDF-Rechtecke bleiben unverändert.", '',
             '## 1. Das Beispiel P22', '',
             'In der PDF steht ein gemeinsames Verbot für mineralische und organische Dünger. Zuvor war nur der mineralische Teil gespeichert. Der vorhandene Fakt bleibt derselbe; `subject.items` nennt nun beide Gegenstände. Festmist von Huf- und Klauentieren bezieht sich ausdrücklich auf den organischen Zweig. Kalkung wird als bedingte Ausnahme kenntlich gemacht. Die Zustimmungs- und Ausführungsvorgaben der uNB verbleiben im Freitext.', '',
             'Die Quellfassung von 2023 grenzt Festmist auf Huf- und Klauentiere ein. Diese Eingrenzung wurde nicht in ältere Fassungen hineinkopiert, die nur „Festmist“ nennen.', '',
             source_label(annotations['a-35a5f46952540681']) + '.', '',
             '## 2. Kompaktes Modell und Nachvollziehbarkeit', '',
             '- `subject.items` enthält gleichrangige Gegenstände derselben Aussage; Modalität und Operator gelten gemeinsam.',
             '- `exceptions[].applies_to` verweist auf die genaue Gegenstands-ID. Materialausnahmen werden dadurch nicht versehentlich auf einen anderen Zweig übertragen.',
             '- `qualifier` ergänzt einen eng begrenzten Bezug, etwa die Herkunft des Festmists.',
             '- `conditional: true` kennzeichnet eine im Quelltext formulierte weitere Voraussetzung. Es entsteht kein künstlicher Regelbaum für einen Einzelfall.',
             '- `exception_status: documented` bedeutet vorhandene, belegte Ausnahmen; `reviewed_none` setzt die Prüfung des relevanten Aussagezusammenhangs voraus. Ein fehlendes Feld bleibt ungeprüft.',
             '- Quellen aus einer anderen Auflage besitzen `evidence.requirement_id` und einen darauf bezogenen Textbereich. Die Hauptaussage führt diese PDF-Belege zusätzlich unter `context_source_refs`.', '',
             'Bei den älteren Z12/Z22-Fassungen bestanden bereits zwei überlappende Fakten. Ihre IDs blieben erhalten: aus dem allgemeinen Doppelbeleg wurde der organische Teil mit Festmistausnahme; der mineralische Teil bleibt daneben. Ein explizites `classification_fact_bundles` verknüpft genau diese gleichrangigen Aussagen für Klassifikationsfacetten.', '',
             '## 3. Inhaltliche Fehler neben fehlenden Ausnahmen', '',
             '**Erlaubnis im Nebensatz führte zu falscher Erlaubnis im Hauptsatz.** Bei A35 war „Düngemittel ausbringen“ irrtümlich erlaubt, weil später im Satz die Einzelpflanzenbehandlung möglich ist. Düngung, flächiger Pflanzenschutz und Bodenbearbeitung sind nun als Verbote erfasst; die Ausnahme bleibt am Pflanzenschutz. Entsprechend wurde almeigener Festmist bei H32/F32 von einer allgemeinen Düngeerlaubnis wieder zu einer engen Ausnahme des Düngeverbots.', '',
             '**Fehlende Verbote in zusammengesetzten VNP-Auflagen.** Mehrere Weideauflagen enthielten bisher nur die spätere, bedingte Einzelpflanzenbehandlung. Das ausdrückliche Dünge- und Pflanzenschutzverbot ist ergänzt. Die erlaubte Tätigkeit heißt jetzt genau „Chemische Einzelpflanzenbehandlung durchführen“.', '',
             '**Variantenspezifische Regeln waren zu weit wirksam.** Die Dünge-/Pflanzenschutzregeln für späte Schnitttermine gelten nur für die ausdrücklich genannten Varianten G24/G25, E24/E25 beziehungsweise H24/F24/H25/F25. Ihre Fakten haben jetzt diesen Geltungsbereich.', '',
             '**Zeitliche Reichweite fehlte.** Bei P23 gilt das Verbot in den Jahren 2–5; die bedingte Erhaltungsdüngung im ersten Jahr ist nun ebenfalls vorhanden. Bei K52 gilt die Erntepflicht in den Folgejahren, während die Ernte im Aussaatjahr erlaubt ist.', '',
             '**Mahd und Altgras.** Drei wiederkehrende Mähauflagen enthielten teils nur Abfuhr oder einen Flächenanteil. Fehlende Mahd, Jahresfrequenz und das Mulchverbot beim ersten Schnitt sind ergänzt. „Altgras bis 20 % zulässig“ ist als Erlaubnis gekennzeichnet. Die jährliche Regelfrequenz wird nicht auf EA-Varianten mit besonderen Erfüllungsregeln übertragen; G27 behält die Beweidung als Alternative.', '',
             '**Beispiele sind keine zusätzlichen Verbote.** Die administrative Erläuterung der förderschädlichen Teilidentität nennt Düngeverbote nur als Beispiel. Diese Fakten sind nun Definitionen mit `scope.role: illustrative_example`.', '',
             '## 4. Prüfung von F112 und F11X', '',
             'In der vorhandenen JRC-Liste heißt der Mineraldüngercode **F112**. P112 ist in diesem Zusammenhang ein Schreibfehler; P-Codes gehören zum Pflanzenschutz. Die JRC-Taxonomie bleibt unverändert.', '',
             'Nicht jeder Satz mit „jegliche Düngung“ belegt ein vollständiges F11X-Totalverbot: Ausnahmen und ausdrücklich zugelassene Beweidung sind mitzuprüfen. Die folgende Liste dokumentiert jede der ursprünglich direkt F112 oder F11X zugeordneten Maßnahmenfassungen.', '',
             '| Maßnahme / Fassung | Vorher | Nachher | Entscheidung |', '|---|---|---|---|']
    for c in classification_decisions:
        lines.append(f"| {c['measure_id']} | {', '.join(x.replace('jrc:', '') for x in c['before'])} | {', '.join(x.replace('jrc:', '') for x in c['after'])} | {'Korrigiert' if c['decision'] == 'corrected' else 'Beibehalten'} |")
    lines += ['', '### Begründungen je Maßnahmenfassung', '']
    for c in classification_decisions:
        lines += [f"#### {c['measure_id']} – {c['title']}", '', c['reason'], '',
                  'Quelle: ' + '; '.join(dict.fromkeys(source_label(annotations[r]) for r in c['source_refs'])) + '.', '']
    lines += ['## 5. Weitere bewusst beibehaltene oder begrenzte Praxisbezüge', '']
    for r in retained_practice_reviews:
        lines += [f"### {r['class_id'].replace('jrc:', '')}", '', r['reason'], '',
                  'Quellen: ' + '; '.join(dict.fromkeys(source_label(annotations[ref]) for rid in r['requirement_ids'] for ref in reqs[rid]['source_refs'])) + '.', '']
    lines += ['## 6. Grenzen dieser Prüfung', '']
    lines.extend('- ' + x for x in output['limits'])
    lines += ['', 'Die Original-PDF-Abschnitte wurden textlich gegen die Angaben geprüft; die zentrale P22-Seite wurde zusätzlich als gerenderte Seite betrachtet. Die Zahlen oben bedeuten keine vollständige visuelle Prüfung sämtlicher Seiten oder eine fachrechtliche Freigabe der gesamten Maßnahmenbibliothek.', '',
              '## 7. Vollständige Liste der geänderten Auflagen', '',
              'Das exakte Vorher-/Nachher-JSON steht in [data_review_proposal.json](data_review_proposal.json). Die folgende Liste beschreibt die Korrektur und ihren Quellenbezug, ohne die Originalauflagen umzuschreiben.', '']
    for c in proposal['requirements']:
        q = c['after']
        lines += [f"### {q['id']}", '',
                  '**Verknüpfte Maßnahmenfassungen:** ' + ', '.join(c['measure_ids']) + '.', '',
                  '**Quelltext:** ' + q['text'], '',
                  '**Änderung:** ' + ' '.join(c['reasons']), '',
                  '**Quelle:** ' + '; '.join(dict.fromkeys(source_label(annotations[r]) for r in q['source_refs'])) + '.', '']
    lines += ['## Reproduktion', '',
              'Auf der unveränderten V9-Basis:', '',
              '```bash', 'python tools/review_data_v10.py --propose', 'python tools/review_data_v10.py --apply', '```', '',
              'Auf dem angewendeten V10-Stand:', '',
              '```bash', 'python tools/review_data_v10.py --check', 'python -m unittest discover -s tests -p "test_data_review_v10.py" -v', '```', '',
              'Die übrige Generierung und der übergreifende Änderungsnachweis werden vom V10-Releasewerkzeug ausgeführt. Dieses Teilskript schreibt keine PDF-Annotationen und verändert keine anderen als die explizit protokollierten Auflagen- und Maßnahmedateien.', '']
    (ROOT / 'docs/audit_v10/data_review_report.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    main()
