#!/usr/bin/env python3
"""Apply the reviewed V6 source reconciliation without deleting stable JSON rows.

The manifest is the reviewable migration, not a heuristic merge command. Preparation
uses the original V5 rows and an explicit, source-checked decision list. Applying it
checks each input hash, or verifies an already-applied result. No extraction or V5
scope generator is rerun. ``--check`` is read-only and works without PDF packages.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'docs' / 'audit_v6'
MANIFEST = AUDIT / 'data_reconciliation_manifest.json'
VERSION = '6.0.0'
METHOD = 'source_reconciliation_v6'
DATE = '2026-10-08'

# V5 array positions are used only while preparing the frozen manifest. Each
# applied row is subsequently guarded by its stable ID and its entire input hash.
# Replacements have been read in their PDF paragraph and measure/edition context.
REPLACEMENTS = {
    19: [2430, 20],
    778: [775], 779: [772], 780: [771],
    793: [783, 784, 785, 786], 808: [803], 841: [833], 850: [845],
    907: [902], 908: [891],
    942: [943, 944, 945, 946, 947],
    1036: [1022], 1065: [1064], 1075: [1068, 1070],
    1077: [1076, 1070], 1086: [1080, 1082], 1088: [1087, 1082],
    1107: [1099, 1103], 1117: [1115], 1131: [1119],
    1148: [1137], 1149: [1141], 1165: [1154], 1166: [1158],
    1167: [1152], 1179: [1170], 1186: [1183],
    1194: [1188, 1191], 1201: [1196, 1199], 1217: [1203, 1204, 1205],
    1218: [1206], 1221: [1220], 1235: [1227, 1229], 1246: [1241],
    1260: [1255], 1281: [1277, 1278], 1305: [1302], 1306: [1294],
    1318: [1310], 1332: [1329], 1339: [1333], 1345: [1340],
    1351: [1346], 1358: [1353], 1364: [1361],
    1399: [1400, 1401, 1403, 1405, 1407, 1409],
    1402: [1401], 1404: [1403], 1406: [1405], 1408: [1407],
    1410: [1409], 1411: [1409], 1419: [1414], 1427: [1421],
    1459: [1457], 1472: [1469], 1475: [1473], 1484: [1478],
    1500: [1495], 1507: [1504], 1542: [1539], 1547: [1544],
    1551: [1550], 1559: [1558], 1565: [1564],
}


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding='utf-8'))


def dump(path, value):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(value):
    if isinstance(value, bytes):
        return hashlib.sha256(value).hexdigest()
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


def unique(values):
    return list(dict.fromkeys(values))


def indexed_operation(path, before, after, member=None):
    """Keep the manifest small: unchanged canonical rows need no duplicate copy."""
    prior = before if member is None else before[member]
    updated = after if member is None else after[member]
    patches = []
    for index, item in enumerate(updated):
        if index >= len(prior) or item != prior[index]:
            patches.append({'index': index, 'before_sha256': sha(prior[index]) if index < len(prior) else None,
                            'after': item})
    op = {'path': path, 'before_sha256': sha(before), 'after_sha256': sha(after),
          'kind': 'indexed_array', 'before_length': len(prior), 'after_length': len(updated), 'rows': patches}
    if member is not None:
        op['member'] = member
        if {k: v for k, v in before.items() if k != member} != {k: v for k, v in after.items() if k != member}:
            raise ValueError('Indexed member migration changed unreviewed metadata.')
    return op


def materialize(op, current):
    if op.get('kind') != 'indexed_array':
        return copy.deepcopy(op['after'])
    result = copy.deepcopy(current)
    rows = result if 'member' not in op else result[op['member']]
    if len(rows) != op['before_length']:
        raise ValueError('Unexpected source array length: ' + op['path'])
    for patch in op['rows']:
        index = patch['index']
        if index < len(rows):
            if sha(rows[index]) != patch['before_sha256']:
                raise ValueError(f'Indexed input row changed: {op["path"]}/{index}')
            rows[index] = copy.deepcopy(patch['after'])
        elif index == len(rows) and patch['before_sha256'] is None:
            rows.append(copy.deepcopy(patch['after']))
        else:
            raise ValueError('Indexed patch has a gap or would shift a row.')
    if len(rows) != op['after_length'] or sha(result) != op['after_sha256']:
        raise ValueError('Materialized output checksum differs: ' + op['path'])
    return result


def native_text(value):
    """Only layout normalization: dehyphenate physical line breaks, keep words."""
    value = value.replace('\xad', '')
    value = re.sub(r'(?<=[A-Za-zÄÖÜäöüß])[-­]\s*\n\s*(?=[a-zäöüß])', '', value)
    return re.sub(r'\s+', ' ', value).strip()


def fact_ids(requirement):
    s = requirement.get('structured', {})
    return [f['id'] for f in s.get('facts', [])] + [f['id'] for f in s.get('rules', [])]


def reconcile_scope_evidence(requirements, annotations, applicability):
    """An active scope link must follow the surviving source, not a retired box."""
    req = {r['id']: r for r in requirements}
    ann = {a['id']: a for a in annotations}
    active_assignments = [x for x in applicability['assignments']
                          if x.get('lifecycle', {}).get('status') != 'superseded']
    changes = []
    for assignment in active_assignments:
        old = assignment.get('source_refs', [])
        if any(ann[x].get('historical_only') for x in old):
            new = req[assignment['requirement_id']]['source_refs']
            assignment['source_refs'] = list(new)
            assignment.setdefault('source_revisions', []).append({
                'version': VERSION, 'method': METHOD, 'reviewed_at': DATE,
                'original_source_refs': old,
                'reason': 'Die Auflagenzuordnung folgt nach dem Quellenabgleich den aktiven, präziseren Textstellen; Umfang und Geltungsbereich bleiben unverändert.'})
            changes.append({'kind': 'assignment', 'requirement_id': assignment['requirement_id'],
                            'before_source_refs': old, 'after_source_refs': new})
    active_groups = {x.get('group_id') for x in active_assignments}
    for group in applicability['groups']:
        if group['id'] not in active_groups:
            continue
        old = group.get('source_refs', [])
        new = [x for x in old if not ann[x].get('historical_only')]
        if new == old:
            continue
        if not new:
            new = unique(ref for assignment in active_assignments if assignment.get('group_id') == group['id']
                         for ref in req[assignment['requirement_id']]['source_refs'])
        if not new or any(ann[x].get('historical_only') for x in new):
            raise ValueError('An active scope group has no surviving source: ' + group['id'])
        group['source_refs'] = new
        group.setdefault('source_revisions', []).append({
            'version': VERSION, 'method': METHOD, 'reviewed_at': DATE,
            'original_source_refs': old,
            'reason': 'Nur noch historische Doppelbelege entfallen aus dem aktiven Gruppenbeleg. Die verbleibenden Quellen und die individuellen Auflagenzuordnungen belegen denselben unveränderten Gruppenbereich.'})
        changes.append({'kind': 'group', 'group_id': group['id'], 'before_source_refs': old, 'after_source_refs': new})
    return changes


def rebuild_constraints(requirement):
    """Rebuild numeric facets only from the reviewed facts of a changed record."""
    previous = {x.get('fact_id'): x for x in requirement.get('constraints', [])}
    result = []
    for f in requirement.get('structured', {}).get('facts', []):
        if f.get('dimension') not in {'area', 'length', 'percentage', 'count', 'animals',
                                     'animal_count', 'density', 'stocking_density',
                                     'date', 'duration', 'frequency', 'mass', 'volume',
                                     'height', 'width', 'altitude', 'number', 'quantity'}:
            if f['id'] not in previous and ('unit' not in f or 'value' not in f):
                continue
        if 'value' not in f or 'unit' not in f:
            continue
        c = copy.deepcopy(previous.get(f['id'], {}))
        c.update({
            'dimension': f.get('dimension', f.get('kind', 'quantity')),
            'subject': f['subject']['label'], 'operator': f['operator'],
            'value': f['value'], 'unit': f['unit'],
            'context': f.get('context', f['subject']['label']),
            'fact_id': f['id'], 'origin': METHOD,
            'source_refs': f.get('evidence', {}).get('source_refs', []),
        })
        for key in ['min_value', 'max_value', 'modality', 'temporal', 'scope', 'applies_to',
                    'predicate_role', 'basis', 'value_kind', 'inclusive_min', 'inclusive_max']:
            if key in f:
                c[key] = copy.deepcopy(f[key])
            else:
                c.pop(key, None)
        result.append(c)
    requirement['constraints'] = result


def prepare():
    old_r = load(ROOT / 'data/requirements.json')
    if len(old_r) != 2473 or old_r[1305]['id'] != 'req-de8697ea62044144':
        raise ValueError('Preparation needs the verified V5 source row order.')
    if any(x.get('lifecycle', {}).get('status') == 'superseded' for x in old_r):
        raise ValueError('Refusing to prepare against already migrated data; use --check.')
    old_a = load(ROOT / 'data/annotations.json')
    old_app = load(ROOT / 'data/requirement_applicability.json')
    paths = sorted((ROOT / 'data/measures').glob('*.json'))
    old_m = {x.stem: load(x) for x in paths}
    requirements, annotations, applicability, measures = copy.deepcopy((old_r, old_a, old_app, old_m))
    ann = {x['id']: x for x in annotations}
    original_req = {x['id']: x for x in old_r}
    changed = {}
    corrections = []
    original_owners = collections.defaultdict(set)
    for m in old_m.values():
        for rid in m.get('requirement_ids', []):
            original_owners[rid].add(m['id'])

    def revise(i, reason, status='source_transcription'):
        r = requirements[i]
        if i not in changed:
            before = old_r[i]
            revision = {
                'version': VERSION, 'method': METHOD, 'reviewed_at': DATE,
                'reason': reason,
                'original_text': before['text'],
                'original_sha256': hashlib.sha256(before['text'].encode()).hexdigest(),
                'original_source_refs': before['source_refs'],
                'source_refs': before['source_refs'],
                'source_segments': before['source_segments'],
                'previous_structured': before['structured'],
                'previous_constraints': before['constraints'],
                'previous_review': before.get('review'),
            }
            r.setdefault('source_revisions', []).append(copy.deepcopy(revision))
            changed[i] = []
        changed[i].append(reason)
        r['source_fidelity'] = {'status': status, 'method': METHOD, 'reviewed_at': DATE,
                                'reason': ' '.join(changed[i])}
        return r

    def set_text(i, text, refs=None, reason='', status='source_transcription', segments=None):
        r = revise(i, reason, status)
        r['text'] = text
        if refs is not None:
            r['source_refs'] = unique(refs)
        r['source_segments'] = segments or [{'start': 0, 'end': len(text), 'source_refs': r['source_refs']}]
        return r

    def copy_annotation(source_id, quote, boxes=None, suffix=''):
        source = ann[source_id]
        boxes = boxes or source['boxes']
        aid = 'a-v6-source-' + sha([source['doc'], source['page'], quote, boxes, suffix])[:16]
        if aid not in ann:
            item = {
                'id': aid, 'doc': source['doc'], 'page': source['page'],
                'quote': quote, 'boxes': copy.deepcopy(boxes), 'owners': [],
                'locator_status': 'reviewed_source_fragment',
                'source_reconciliation': {'version': VERSION, 'method': METHOD,
                                          'source_annotation_id': source_id,
                                          'reviewed_at': DATE},
            }
            annotations.append(item)
            ann[aid] = item
        return aid

    def edit_fact(i, fid, reason, **updates):
        r = revise(i, reason)
        f = next(f for f in r['structured']['facts'] if f['id'] == fid)
        f.update(copy.deepcopy(updates))
        f['extraction'] = {'method': METHOD, 'confidence': 'high'}
        return f

    def add_fact(i, label, kind, operator, value=None, unit=None, dimension=None,
                 quote=None, subject=None, modality='obligation', **extras):
        r = requirements[i]
        fid = 'fact-v6-' + sha([r['id'], label, kind, operator, value, unit])[:16]
        evidence_quote = quote or r['text']
        if evidence_quote not in r['text']:
            raise ValueError(f'New fact quote missing in {r["id"]}: {evidence_quote}')
        start = r['text'].index(evidence_quote)
        refs = unique(ref for seg in r['source_segments']
                      if seg['start'] < start + len(evidence_quote) and seg['end'] > start
                      for ref in seg['source_refs']) or r['source_refs']
        f = {'id': fid, 'kind': kind,
             'subject': {'id': subject or re.sub(r'[^a-z0-9]+', '_', label.lower()).strip('_'), 'label': label},
             'operator': operator, 'modality': modality, 'context': label,
             'evidence': {'quote': evidence_quote, 'source_span': {'start': start, 'end': start + len(evidence_quote)},
                          'source_refs': refs, 'parent_source_refs': refs, 'locator_status': 'parent_source'},
             'extraction': {'method': METHOD, 'confidence': 'high'}}
        if value is not None: f['value'] = value
        if unit is not None: f['unit'] = unit
        if dimension is not None: f['dimension'] = dimension
        f.update(extras)
        r['structured']['facts'].append(f)
        return f

    # Source-faithful current BY text. Short legacy summaries are replaced by
    # the original clause and no condition from an unrelated programme is added.
    set_text(13, 'Bei Teilnahme an Ökolandbau, KULAP und „Moorbauernprogramm“ dürfen im Betrieb im gesamten Verpflichtungszeitraum kein Klärschlamm und keine Fäkalien ausgebracht werden.',
             reason='Die ausdrücklich genannten Programme und der vollständige Satz werden wiedergegeben; die bestehenden, begrenzten Maßnahmezuordnungen bleiben erhalten.')
    one = copy_annotation(requirements[14]['source_refs'][0],
                          'Der Bewilligungs- und Verpflichtungszeitraum umfasst fünf Kalenderjahre.',
                          ann[requirements[14]['source_refs'][0]]['boxes'][:1])
    set_text(14, ann[one]['quote'], [one], 'Der allgemeine Fünfjahressatz wird wörtlich abgelegt; der besondere Endtermin gehört ausschließlich zu K44/K48.')
    set_text(16, 'Öffentlich-rechtliche Gebietskörperschaften wie Landkreise und Gemeinden, sowie Teilnehmergemeinschaften können nicht an den unter B beschriebenen Maßnahmen teilnehmen.',
             reason='Der Ausschluss wird mit seinem ursprünglichen Bezug auf Abschnitt B statt als verkürzte allgemeine Aussage wiedergegeben.')
    set_text(17, 'Bei sämtlichen Maßnahmen zählt hierzu die Einhaltung der einschlägigen obligatorischen Grundanforderungen gemäß Titel III Kapitel I Abschnitt 2 der Verordnung (EU) 2021/2115 und deren nationale Umsetzung gemäß GAPKondG sowie GAPKondV.',
             reason='Der Satz über die obligatorischen Grundanforderungen wird unmittelbar aus S. 9 übernommen; die redaktionelle Erweiterung GAB/GLÖZ wird aus dem Quellentext entfernt.')
    part1 = 'Die Höhe der Zuwendung je Einheit (z. B. Hektar, Streuobstbaum, GV) ist aus den Maßnahmenübersichten (Anlagen 2 bis 4) sowie dem Merkblatt (Anlage 1) ersichtlich. Diese Sätze stellen Höchstsätze dar.'
    part2 = 'Die Höhe der Auszahlung für das jeweilige Verpflichtungsjahr wird bei den flächenbezogenen Maßnahmen auf der Grundlage des jährlichen Zahlungsantrages (i. d. R. Mehrfachantrag) und der aktuellen InVeKoS-Daten (Flächen- und Nutzungsnachweis und Viehverzeichnis zum Mehrfachantrag) bestimmt. Dazu sind die beantragten KULAP-, VNP- sowie sonstigen Agrarumwelt- und Klimamaßnahmen im Flächen- und Nutzungsnachweis gesondert auszuweisen (KULAP-, VNP-, sonstige AUK-Maßnahmencodes).'
    refs1 = old_r[20]['source_refs'][:3]
    refs2 = unique(old_r[20]['source_refs'][3:] + old_r[19]['source_refs'][3:5])
    set_text(20, part1 + '\n\n' + part2, refs1 + refs2,
             'Zwei zusammengehörige Richtlinienabsätze von S. 9/10 ersetzen die verkürzte Zusammenfassung. Der vollständige FNN-Satz wird ergänzt; die versehentlich erfasste folgende Überschrift zu investiven AUKM gehört nicht dazu.',
             segments=[{'start': 0, 'end': len(part1), 'source_refs': refs1},
                       {'start': len(part1) + 2, 'end': len(part1) + 2 + len(part2), 'source_refs': refs2}])
    add_fact(20, 'Förderflächen und Maßnahmencodes im FNN gesondert ausweisen', 'action', 'required',
             quote=part2[part2.index('Dazu sind'):], subject='separate_fnn_measure_codes')
    revise(2430, 'Die jährliche Antragspflicht aus der ersetzten Kurzfassung ist bereits im vollständigen Absatz enthalten und erhält einen eigenen belegten Handlungsfakt.')
    add_fact(2430, 'Jährlichen Zahlungsantrag im Mehrfachantrag stellen', 'action', 'required',
             quote='Zusätzlich ist ein jährlicher Zahlungsantrag im Rahmen des Mehrfachantrags zu stellen.',
             subject='annual_payment_application', temporal={'recurrence': 'annual'})
    set_text(150, 'Der Bewilligungs- und Verpflichtungszeitraum umfasst fünf Kalenderjahre. Der Verpflichtungszeitraum endet bei den Maßnahmen K44- „Verzicht auf Intensivkulturen“ bzw. K48- „Winterbegrünung mit wildtiergerechten Saaten“ jeweils am 15.02. des sechsten Kalenderjahres.',
             reason='Die quellenbelegte Sonderregel für K44/K48 wird vollständig wiedergegeben; der abweichende Endtermin bleibt auf diese beiden Maßnahmen begrenzt.')
    set_text(299, 'Der Bewilligungs- und Verpflichtungszeitraum umfasst fünf Kalenderjahre.',
             reason='Die historische Kurzfassung wird durch den wortgleichen Satz der VNP-Richtlinie auf S. 24 ersetzt.')
    for i in [519, 524, 525, 526]:
        set_text(i, ann[requirements[i]['source_refs'][0]]['quote'],
                 reason='Die Stufe und der konkrete Teich-Code gehören zur Tabellenzeile; die Werte werden nicht auf andere Varianten übertragen.', status='table_transcription')
    context902 = requirements[902]['context_prefixes'][0]['text']
    body902 = 'die Mindestgröße einer Maßnahmenfläche 0,05 ha beträgt.'
    body_ref902 = copy_annotation('a-37ede92986f954ef', body902, ann['a-37ede92986f954ef']['boxes'][:1])
    context_refs902 = requirements[902]['context_prefixes'][0]['source_refs']
    set_text(902, context902 + ' ' + body902, context_refs902 + [body_ref902],
             'Die anschließende Abschnittsüberschrift „b) Gebietskulisse“ gehört nicht zur Mindestgrößen-Auflage. Der wiederholte Einleitungssatz und die separate Textzeile bleiben gemeinsam belegt.',
             status='contextual_transcription', segments=[
                 {'start': 0, 'end': len(context902), 'source_refs': context_refs902, 'role': 'context'},
                 {'start': len(context902) + 1, 'end': len(context902) + 1 + len(body902), 'source_refs': [body_ref902]}])

    # Alternative table rows: preserve codes, dates and premiums in their own
    # row; the aggregate containing every alternative is retired below.
    for offset, i in enumerate([943, 944, 945, 946, 947]):
        refs = old_r[942]['source_refs'][offset * 2:offset * 2 + 2]
        text = ' '.join(native_text(ann[x]['quote']) for x in refs)
        text = re.sub(r'^–\s*–\s*', '', text)
        set_text(i, text, refs, 'Nur die zugehörige ursprüngliche Schnittzeitpunkt-Zeile bleibt aktiv; benachbarte Tabellenzeilen werden aus dem Quellenbeleg entfernt.', status='table_transcription')
    for offset, i in enumerate([1400, 1401, 1403, 1405, 1407]):
        refs = old_r[1399]['source_refs'][offset * 2:offset * 2 + 2]
        text = ' '.join(native_text(ann[x]['quote']) for x in refs)
        text = re.sub(r'^-\s*', '', text)
        set_text(i, text, refs, 'Die Schnittzeitpunkt-Zeile wird mit ihren H/F-Codes wörtlich wiedergegeben; die gesonderte Erschwernisausgleich-Paraphrase wird mit derselben Quellenzeile zusammengeführt.', status='table_transcription')
    text = native_text(ann[old_r[1409]['source_refs'][0]]['quote'])
    text = re.sub(r'^-\s*', '', text)
    set_text(1409, text, reason='Die ganze Tabellenzeile H26/F26 einschließlich der nur nach Zustimmung der uNB möglichen Ausnahmen ersetzt drei verkürzte Wiedergaben.', status='table_transcription')
    text564 = 'Mahd und Abfuhr bis einschl. 14.06., Bewirtschaftungsruhe vom 15.06. bis einschl. 31.08. (aus artenschutzrechtlichen Gründen, z. B. bei Brut gefährdeter Vogelarten auf der Förderfläche, oder wegen Nichtmähbarkeit aufgrund von z. B. Hochwasser sind nach Zustimmung der uNB Ausnahmen möglich). G26/D26 420 €/ha'
    set_text(564, text564, reason='Die aktuelle G26/D26-Zeile wird einschließlich ihrer Zustimmungsvoraussetzung und Ausnahmen vollständig wiedergegeben.', status='table_transcription')

    # Older correct text remains the replacement, but demonstrable extraction
    # mistakes must not survive merely because the source paragraph is better.
    for fid in ['fact-62a390cfd9a0a57b', 'fact-4502b512f1bd86c7']:
        f = edit_fact(784, fid, '10 %/30 % beziehen sich auf die Hauptfruchtart; das Leguminosenminimum ist gesondert 5 %.',
                      subject={'id': 'main_crop_share', 'label': 'Anteil einer Hauptfruchtart'}, context='Anteil einer Hauptfruchtart')
        if f['value'] == 10:
            f['scope'] = {'crop_group_excluded': 'Leguminosen', 'basis': 'Ackerfläche des Betriebs'}
        else:
            f['scope'] = {'basis': 'Ackerfläche des Betriebs'}
    edit_fact(786, 'fact-ab59c7a30bccb252', 'Die Folgefrucht muss mindestens bis 15.01. des Folgejahres beibehalten werden; das ist ein Mindest-Enddatum.',
              operator='gte', subject={'id': 'cover_retention_end', 'label': 'Begrünung mindestens beibehalten bis'}, context='Mindestdauer der Begrünung bis zum Enddatum')
    edit_fact(1141, 'fact-84ab34eab8e61429', 'Das Datum bezeichnet die früheste Bodenbearbeitung nach der Winterbegrünung, keine eigenständige Aussaatfrist.',
              subject={'id': 'tillage_date', 'label': 'Früheste Bodenbearbeitung nach der Winterbegrünung'}, context='Bodenbearbeitung')
    edit_fact(1170, 'fact-0c9ba4109d211925', 'Die geforderte Handlung nach der Vorfruchternte ist die Zwischenfruchtaussaat.',
              subject={'id': 'cover_crop_sowing', 'label': 'Zwischenfrucht nach der Hauptfruchternte aussäen'}, context='Zwischenfruchtaussaat', temporal={'relative_to': 'Ernte der Hauptfrucht des Vorjahres', 'direction': 'after'})
    edit_fact(1170, 'fact-769d2cc8f0bf092d', '10 % bezeichnet die erosionsmindernde Mulchabdeckung im Frühjahr.',
              subject={'id': 'mulch_cover_share', 'label': 'Erosionsmindernde Mulchabdeckung'}, context='Mulchabdeckung im Frühjahr', temporal={'within': 'Frühjahr'})
    edit_fact(1183, 'fact-d73b7929e9752b3d', 'Die Winterbegrünung muss bis 15.02. des Folgejahres bestehen; es handelt sich um das Mindest-Enddatum der Erhaltung.',
              operator='gte', subject={'id': 'cover_retention_end', 'label': 'Winterbegrünung mindestens beibehalten bis'}, context='Ende der Winterbegrünung')
    edit_fact(1196, 'fact-ef7d1483e414ee72', 'Nutzungsverzicht vor 01.07. bedeutet früheste Nutzung am 01.07., nicht eine Nutzung vor dem Datum.',
              operator='gte', modality='obligation', subject={'id': 'usage_date', 'label': 'Frühester Nutzungszeitpunkt'}, context='Frühester Nutzungszeitpunkt')
    edit_fact(1204, 'fact-089ada9b5da261d2', 'Die Ausnahme bis 40 % gilt nur für Ackerfutter mit den angegebenen NC und jeweils für eine Hauptfruchtart.',
              subject={'id': 'fodder_main_crop_share', 'label': 'Anteil einer Hauptfruchtart bei Ackerfutter'}, context='Ackerfutter-Ausnahme', scope={'crop_codes': ['421', '422', '423', '424', '425'], 'basis': 'Ackerfläche des Betriebs'})
    edit_fact(1220, 'fact-48311813cb6ebf5c', 'Die B45-Zeile verlangt ausdrücklich großkörnige Leguminosen beziehungsweise ein Gemenge, das solche enthält; der konkrete Kulturbezug der ersetzten Kurzfassung bleibt erhalten.',
              subject={'id': 'large_seed_legume_share', 'label': 'Anteil großkörniger Leguminosen'}, context='Großkörnige Leguminosen oder sie enthaltendes Gemenge',
              scope={'crop_group': 'großkörnige Leguminosen oder ein Gemenge, das großkörnige Leguminosen enthält', 'basis': 'Ackerfläche des Betriebs'})
    edit_fact(1227, 'fact-64cacbee98a88d87', '01.09. ist das inklusive Ende des Verbots nach der Aussaat, keine späteste Aussaat.',
              subject={'id': 'management_rest_end', 'label': 'Ende des Verbots von Befahren, Bearbeitung und Nutzung'}, context='Ende der Bewirtschaftungsruhe',
              operator='eq', modality='definition', temporal={'recurrence': 'annual', 'start_event': 'Aussaat', 'end_inclusive': True})
    for label, subject in [('Fläche befahren', 'driving'), ('Fläche bearbeiten', 'tillage'), ('Aufwuchs nutzen', 'use_growth')]:
        add_fact(1227, label, 'action', 'prohibited', subject=subject, modality='prohibition',
                 temporal={'start_event': 'Aussaat', 'end': '09-01', 'end_inclusive': True})
    edit_fact(1278, 'fact-4155d1bc760556b2', 'Die Quelle schreibt „maxi. 100“; es handelt sich um eine Obergrenze, nicht um exakt 100 Bäume.', operator='lte')
    # Keep the complete 3-of-5-years condition and the separate annual notice.
    edit_fact(1353, 'fact-740e0a3dc2944d39', 'Die Stoppelbrache ist in den ausgewählten Verpflichtungsjahren bis einschließlich 14.09. zu erhalten.',
              subject={'id': 'stubble_retention_end', 'label': 'Stoppelbrache mindestens erhalten bis'}, context='Erhalt der Stoppelbrache', operator='gte', temporal={'within': 'Jahre mit Stoppelbrache', 'end_inclusive': True})
    edit_fact(1353, 'fact-63fdfd27034c20aa', 'Mindestens drei Jahre innerhalb eines fünfjährigen Zeitraums sind eine Häufigkeitsregel, kein dreijähriger Verpflichtungszeitraum.',
              kind='frequency', dimension='frequency', subject={'id': 'stubble_year_frequency', 'label': 'Jahre mit Stoppelbrache'}, context='Stoppelbrache innerhalb des Verpflichtungszeitraums',
              temporal={'period': {'value': 5, 'unit': 'year'}}, value=3, unit='year', operator='gte')
    add_fact(1353, 'Verpflichtungszeitraum', 'duration', 'eq', 5, 'year', 'duration', quote='5-jährigen Verpflichtungszeitraums', subject='commitment_period')
    add_fact(1353, 'Jährliche Mitteilung zur Stoppelbrache spätestens am', 'date', 'lte', '09-14', 'date', 'date',
             quote='jährlich bis spätestens 14.09. mitzuteilen', subject='stubble_notification_date', temporal={'recurrence': 'annual'})
    add_fact(1353, 'Mitteilen, ob die Stoppelbrache-Verpflichtung eingegangen wird', 'action', 'required',
             quote='Es ist jährlich bis spätestens 14.09. mitzuteilen, ob die Verpflichtung zum Erhalt der Stoppelbrache eingegangen wird', subject='stubble_annual_notification', temporal={'recurrence': 'annual'})
    edit_fact(1473, 'fact-c60d50e55402c47f', 'Die Obergrenze betrifft Frühmahdstreifen/-flächen; dieser konkrete Bezug darf beim Ersetzen der Kurzfassung nicht zu einem allgemeinen Prozentfakt werden.',
              subject={'id': 'early_mowing_strip_share', 'label': 'Anteil Frühmahdstreifen/-flächen'}, context='Frühmahdstreifen/-flächen', scope={'basis': 'Fläche'})
    for i, date_fid, action_fid in [(1478, 'fact-c523dd1c68efcbef', 'fact-7cf55ea0ab470459'), (1495, 'fact-1b31785be5d0cb21', 'fact-80113b2c3bcd81a5')]:
        edit_fact(i, date_fid, '01.05.–30.09. grenzt das Zufütterungsverbot während der Beweidung ein und verpflichtet nicht zu einer durchgehenden Beweidung.',
                  subject={'id': 'feeding_prohibition_period', 'label': 'Zeitraum des Zufütterungsverbots'}, context='Zufütterungsverbot während der Beweidung', modality='prohibition', predicate_role='prohibited_window')
        edit_fact(i, action_fid, 'Die Handlung wird auf Grund- und Kraftfutter auf den geförderten Flächen während der Beweidung und des genannten Zeitfensters beschränkt.',
                  subject={'id': 'feeding', 'label': 'Grund- oder Kraftfutter auf Förderflächen zufüttern'},
                  temporal={'recurrence': 'annual', 'start': '05-01', 'end': '09-30', 'within': 'während der Beweidung'},
                  scope={'feed_types': ['Grundfutter', 'Kraftfutter'], 'surface': 'in die Zuwendung einbezogene Flächen'})
    edit_fact(1544, 'fact-0eb3d66cf7708dca', '01.03. bezeichnet den spätesten Beginn des Einstaus.', subject={'id': 'pond_filling_start', 'label': 'Spätester Beginn des Einstaus'}, context='Beginn des Einstaus')
    edit_fact(1544, 'fact-aef4d5329a321caa', 'Die permanente Bespannung muss mindestens bis 15.09. bestehen.', operator='gte', subject={'id': 'pond_water_retention_end', 'label': 'Permanente Bespannung mindestens bis'}, context='Ende permanenter Bespannung')
    edit_fact(1544, 'fact-1f209c4e8ae9fece', 'Innerhalb von sieben Tagen nach dem Ablassen bedeutet eine Höchstfrist von sieben Tagen.', operator='lte', temporal={'relative_to': 'Ablassen des Teiches', 'direction': 'after'})

    # Approved independent NW patch is integrated only after the second reviewer
    # has produced a complete proposal; preparation can be repeated before apply.
    nw_patch_path = AUDIT / 'independent_nw_patch.json'
    nw_patch = load(nw_patch_path) if nw_patch_path.exists() else None
    if nw_patch:
        if nw_patch.get('status') != 'reviewed_patch_proposal' or not all(x.get('passed') for x in nw_patch.get('checks', [])):
            raise ValueError('The independent NW proposal is not fully reviewed.')

    # Correct evidence spans after text edits while keeping precise existing fact
    # anchors whenever their quote still occurs in the source-faithful text.
    for i in changed:
        r = requirements[i]
        for item in r['structured'].get('facts', []) + r['structured'].get('rules', []):
            ev = item.get('evidence', {})
            quote = ev.get('quote', '')
            if quote and quote in r['text']:
                start = r['text'].index(quote)
                ev['source_span'] = {'start': start, 'end': start + len(quote)}
                # Source parents must actually belong to this updated paragraph.
                if not set(ev.get('parent_source_refs', [])) <= set(r['source_refs']):
                    ev['parent_source_refs'] = r['source_refs']
            else:
                ev.update({'quote': r['text'], 'source_span': {'start': 0, 'end': len(r['text'])},
                           'source_refs': r['source_refs'], 'parent_source_refs': r['source_refs'],
                           'locator_status': 'parent_source'})
                ev.pop('alignment_coverage', None)
            item['evidence'] = ev
        r['review'] = {'status': 'reviewed_structured' if r['structured']['facts'] else 'reviewed_no_fact',
                       'method': METHOD, 'reviewed_at': DATE, 'reviewer': 'ChatGPT',
                       'reason': ' '.join(changed[i]),
                       'input_sha256': hashlib.sha256(r['text'].encode()).hexdigest(),
                       'scope': 'Einzelprüfung von Quellentext, Quellenbezug und den ausdrücklich korrigierten Fakten; keine pauschale fachliche Freigabe aller Restdetails.'}
        r['structured']['coverage_note'] = (r['structured'].get('coverage_note', '') +
             ' V6: Der Quellentext und die ausdrücklich genannten Faktenkorrekturen wurden einzeln abgeglichen. Ausnahmen bleiben, soweit nicht atomar modelliert, im vollständigen Quellentext erhalten.')
        r['structured']['residual_spans'] = [{'start': 0, 'end': len(r['text']),
                                            'reason': 'Nicht atomar modellierte Bedingungen und Ausnahmen bleiben im vollständigen Quellenbeleg erhalten.'}]
        rebuild_constraints(r)
        corrections.append({'requirement_id': r['id'], 'index': i, 'reasons': changed[i],
                            'source_refs': r['source_refs'], 'before_text': old_r[i]['text'], 'after_text': r['text']})

    if nw_patch:
        for item in nw_patch['replacements']:
            i = item['baseline_index']
            before = old_r[i]
            independent_sha = hashlib.sha256(json.dumps(before, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            if before['id'] != item['requirement_id'] or independent_sha != item['before_sha256']:
                raise ValueError('Independent NW input differs: ' + item['requirement_id'])
            if i in changed or i in REPLACEMENTS:
                raise ValueError('Conflicting reviewers edit ' + item['requirement_id'])
            requirements[i] = copy.deepcopy(item['after'])
            changed[i] = [item['reason']]
            r = requirements[i]
            corrections.append({'requirement_id': r['id'], 'index': i, 'reasons': changed[i],
                                'source_refs': r['source_refs'], 'before_text': before['text'], 'after_text': r['text'],
                                'independent_review': 'docs/audit_v6/independent_nw_patch.json'})
        for item in nw_patch['annotations_add']:
            if item['id'] in ann:
                if ann[item['id']] != item:
                    raise ValueError('Independent annotation ID collision: ' + item['id'])
            else:
                item = copy.deepcopy(item)
                annotations.append(item)
                ann[item['id']] = item

    replacement_ids = {old_r[i]['id']: [old_r[j]['id'] for j in js] for i, js in REPLACEMENTS.items()}
    decisions = []
    specific_table_codes = {
        942: {'G21': 943, 'G22': 944, 'E22': 944, 'G23': 945, 'E23': 945, 'G24': 946, 'E24': 946, 'G25': 947, 'E25': 947},
        1399: {'H21': 1400, 'H22': 1401, 'F22': 1401, 'H23': 1403, 'F23': 1403, 'H24': 1405, 'F24': 1405, 'H25': 1407, 'F25': 1407, 'H26': 1409, 'F26': 1409},
    }
    for i, replacement_indices in REPLACEMENTS.items():
        r = requirements[i]
        reason = 'Ältere Kurzfassung oder zusätzliche Faktextraktion derselben Quellenstelle; der vollständige, bereits vorhandene Quellentext erhält Vorrang. Maßnahme, PDF-Fassung und Verpflichtung wurden einzeln abgeglichen.'
        category = 'legacy_summary_duplicate'
        if i == 1305:
            reason = 'Derselbe Satz zur Mindestgröße 0,05 ha wie req-34b3acb45b33fb9d auf doc-04 S. 35. Der Zusatz „Trägerkriterien und Teich-Sonderbestimmungen bleiben maßgeblich“ steht dort nicht und wird nicht als Auflage oder Fakt übernommen.'
            category = 'unsupported_editorial_addition'
        elif i in specific_table_codes:
            reason = 'Die Sammelzeile enthält alternative Schnitttermine für verschiedene Maßnahmen. Jeder Datensatz behält ausschließlich seine konkrete Tabellenzeile; die anderen Termine dürfen nicht als gemeinsame Auflagen in seine Filterdaten gelangen.'
            category = 'alternative_table_aggregate'
        elif i in {1402, 1404, 1406, 1408, 1411}:
            reason = 'H- und F-Variante verweisen auf dieselbe Tabellenzeile mit gemeinsamem Schnitttermin. Die quellengetreue Zeile nennt beide Codes und ersetzt die nachträglich unterschiedlich formulierten Wiederholungen; die Maßnahmen und Prämien bleiben getrennt.'
            category = 'shared_table_row'
        elif i == 19:
            reason = 'Die Kurzfassung wiederholt die bereits vollständig erfasste jährliche Zahlungsantragspflicht und den Richtliniensatz zur gesonderten FNN-Ausweisung. Beide Aussagen bleiben in den vollständigen Quellenabsätzen erhalten.'
        elif i == 778:
            reason = 'Wortgleiche doppelte Auflage zum Jahresdurchschnitt von mindestens zehn Mutterschafen/-ziegen auf derselben PDF-Zeile und bei derselben Maßnahme. Tierarten, Mindestbestand und Jahresbezug bleiben im Originalsatz erhalten.'
            category = 'exact_duplicate'
        owners = sorted(original_owners[r['id']])
        actual_links = {}
        for mid in owners:
            if i in specific_table_codes:
                code = measures[mid].get('code')
                if code not in specific_table_codes[i]:
                    raise ValueError(f'Unknown table owner/code {mid}/{code}')
                js = [specific_table_codes[i][code]]
            else:
                js = replacement_indices
            actual_links[mid] = [requirements[j]['id'] for j in js]
        for mid in owners:
            ids = measures[mid]['requirement_ids']
            out = []
            for rid in ids:
                out.extend(actual_links[mid] if rid == r['id'] else [rid])
            measures[mid]['requirement_ids'] = unique(out)
        replacements = replacement_ids[r['id']]
        r['lifecycle'] = {'status': 'superseded', 'superseded_in': VERSION,
                          'replaced_by': replacements, 'reason': reason,
                          'reviewed_at': DATE, 'method': METHOD,
                          'evidence_source_refs': unique(r['source_refs'] + [ref for j in replacement_indices for ref in requirements[j]['source_refs']]),
                          'affected_measure_ids': owners}
        r['superseded_in'] = VERSION
        decisions.append({'requirement_id': r['id'], 'index': i, 'category': category,
                          'replaced_by': replacements, 'reason': reason, 'replacement_links': actual_links,
                          'source_evidence': [{'annotation_id': ref, 'document_id': ann[ref]['doc'], 'page': ann[ref]['page'],
                                               'quote': ann[ref]['quote'], 'boxes': ann[ref]['boxes']}
                                              for ref in r['lifecycle']['evidence_source_refs']],
                          'before_text': r['text'], 'replacement_texts': [requirements[j]['text'] for j in replacement_indices],
                          'old_fact_ids': fact_ids(r), 'replacement_fact_ids': [fid for j in replacement_indices for fid in fact_ids(requirements[j])]})

    # Historical assignment rows keep their JSON pointer. Newly shared rows get
    # an explicit direct assignment for the additional measure, never inferred
    # parenthood or accidental propagation through a code family.
    for a in applicability['assignments']:
        if a['requirement_id'] in replacement_ids:
            lifecycle = next(r['lifecycle'] for r in requirements if r['id'] == a['requirement_id'])
            a['lifecycle'] = copy.deepcopy(lifecycle)
        elif a['requirement_id'] in {requirements[i]['id'] for i in changed}:
            # The assignment evidence is kept stable where possible, while its
            # additional exact text locator can be followed from the requirement.
            pass
    current_scope_links = {(a['requirement_id'], mid) for a in applicability['assignments']
                           if a.get('lifecycle', {}).get('status') != 'superseded' for mid in a['measure_ids']}
    req_by_id = {r['id']: r for r in requirements}
    for m in measures.values():
        for rid in m.get('requirement_ids', []):
            if (rid, m['id']) not in current_scope_links:
                r = req_by_id[rid]
                applicability['assignments'].append({'requirement_id': rid, 'measure_ids': [m['id']],
                    'scope': 'direct', 'label': 'Gemeinsame ursprüngliche Tabellenzeile · ' + str(m.get('code', '')),
                    'source_refs': r['source_refs'], 'reason': 'Die Quellenzeile nennt den Maßnahmen-Code ausdrücklich. Die Ersetzung einer doppelten Formulierung ändert weder die Prämie noch die Maßnahme.',
                    'method': METHOD, 'reviewed_at': DATE})
                current_scope_links.add((rid, m['id']))

    # Reconcile only affected owner fields. Unrelated title/payment/relation and
    # classification owners are untouched, even if their boxes overlap.
    touched_ids = set(replacement_ids) | {requirements[i]['id'] for i in changed}
    touched_ids |= {rid for ids in replacement_ids.values() for rid in ids}
    field_to_req = {}
    for rid in touched_ids:
        for r in [original_req[rid], req_by_id[rid]]:
            field_to_req[rid] = rid
            for fid in fact_ids(r): field_to_req[fid] = rid
    desired = collections.defaultdict(dict)
    for m in measures.values():
        for rid in m.get('requirement_ids', []):
            if rid not in touched_ids: continue
            r = req_by_id[rid]
            for aid in r['source_refs']:
                desired[aid][(m['id'], rid)] = {'measure_id': m['id'], 'field_id': rid, 'kind': 'requirement', 'label': r['text'][:140]}
            for kind, items in [('structured_fact', r['structured'].get('facts', [])), ('structured_rule', r['structured'].get('rules', []))]:
                for item in items:
                    for aid in item.get('evidence', {}).get('source_refs', []):
                        if aid not in ann: raise ValueError(f'Missing evidence annotation {aid}')
                        desired[aid][(m['id'], item['id'])] = {'measure_id': m['id'], 'field_id': item['id'], 'kind': kind,
                                                             'label': item.get('subject', {}).get('label', item.get('label', 'Strukturierte Regel'))[:140]}
    owners_retired = 0
    for a in annotations:
        keep = []
        historical = a.get('historical_owners', [])
        for owner in a.get('owners', []):
            rid = field_to_req.get(owner.get('field_id'))
            key = (owner.get('measure_id'), owner.get('field_id'))
            if rid and key not in desired[a['id']]:
                archived = copy.deepcopy(owner)
                archived.update({'superseded_in': VERSION, 'requirement_id': rid,
                                 'reason': 'Quellenabgleich: ersetzte Auflage oder korrigierter Fundstellenbezug.'})
                if archived not in historical: historical.append(archived)
                owners_retired += 1
            elif not rid:
                keep.append(owner)
        keep.extend(desired[a['id']].values())
        a['owners'] = keep
        if historical: a['historical_owners'] = historical
        if not keep and historical:
            a['historical_only'] = True
            a['superseded_in'] = a.get('superseded_in') or VERSION
        elif keep:
            a.pop('historical_only', None)
            if a.get('superseded_in') == VERSION: a.pop('superseded_in', None)

    scope_evidence_changes = reconcile_scope_evidence(requirements, annotations, applicability)

    # Save exact, independently reviewable before/after operations. Large native
    # PDFs are immutable; only hashes and source coordinates are in the manifest.
    operations = []
    for rel, before, after in [('data/requirements.json', old_r, requirements),
                               ('data/annotations.json', old_a, annotations),
                               ('data/requirement_applicability.json', old_app, applicability)]:
        if rel.endswith('requirement_applicability.json') and before['groups'] != after['groups']:
            operations.append({'path': rel, 'before_sha256': sha(before), 'after_sha256': sha(after), 'after': after})
        else:
            operations.append(indexed_operation(rel, before, after, 'assignments' if rel.endswith('requirement_applicability.json') else None))
    for mid, before in old_m.items():
        after = measures[mid]
        if before != after:
            operations.append({'path': f'data/measures/{mid}.json', 'before_sha256': sha(before), 'after_sha256': sha(after), 'after': after})
    stats = {'source_requirement_records': len(old_r), 'superseded_records': len(REPLACEMENTS),
             'active_requirement_records': len(old_r) - len(REPLACEMENTS),
             'source_text_or_semantics_corrected': len(changed),
             'measure_files_changed': len(operations) - 3,
             'measure_requirement_links_before': sum(len(m.get('requirement_ids', [])) for m in old_m.values()),
             'measure_requirement_links_after': sum(len(m.get('requirement_ids', [])) for m in measures.values()),
             'annotation_owners_retired': owners_retired,
             'annotation_records_before': len(old_a), 'annotation_records_after': len(annotations),
             'scope_source_evidence_records_updated': len(scope_evidence_changes),
             'active_facts_before': sum(len(r['structured']['facts']) for r in old_r),
             'active_facts_after': sum(len(r['structured']['facts']) for r in requirements if r.get('lifecycle', {}).get('status') != 'superseded')}
    manifest = {'schema_version': '1.0', 'version': VERSION, 'method': METHOD, 'reviewed_at': DATE,
                'status': 'reviewed', 'baseline_requirement_ids': [r['id'] for r in old_r],
                'pdf_sha256': {d['id']: d['sha256'] for d in load(ROOT / 'data/documents.json')},
                'summary': stats, 'decisions': decisions, 'corrections': corrections, 'operations': operations,
                'scope_evidence_changes': scope_evidence_changes,
                'independent_nw_proposal_sha256': sha(nw_patch_path.read_bytes()) if nw_patch else None,
                'retained_distinct_sources': (nw_patch or {}).get('not_merged', []),
                'source_review': {'physical_pages_visually_reviewed': [{'doc': 'doc-04', 'pages': [35, 37, 39]}, {'doc': 'doc-02', 'pages': [6]}],
                                  'additional_independent_visual_reviews': (nw_patch or {}).get('visual_review_pages', []),
                                  'scope': 'Gezielter Gesamtdatenbestand-Abgleich auf doppelte Altformulierungen und Quellenabweichungen, mit Einzelprüfung aller angewendeten Ersetzungen. Kein erneutes Vollständigkeitsversprechen für jede PDF-Zeile.'}}
    AUDIT.mkdir(parents=True, exist_ok=True)
    dump(MANIFEST, manifest)
    dump(AUDIT / 'data_decisions.json', {k: manifest[k] for k in ['version', 'reviewed_at', 'summary', 'decisions', 'corrections', 'source_review']})
    dump(AUDIT / 'data_summary.json', stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


def validate(manifest, requirements, annotations, applicability, measures):
    errors = []
    rows = {r['id']: r for r in requirements}
    old_ids = manifest['baseline_requirement_ids']
    if [r['id'] for r in requirements[:len(old_ids)]] != old_ids:
        errors.append('Existing requirement IDs or positions shifted.')
    retired = {r['id'] for r in requirements if r.get('lifecycle', {}).get('status') == 'superseded'}
    for r in requirements:
        for rid in r.get('lifecycle', {}).get('replaced_by', []):
            if rid not in rows or rid in retired:
                errors.append(f'Non-active replacement {r["id"]} -> {rid}')
    actual = {(rid, m['id']) for m in measures.values() for rid in m.get('requirement_ids', [])}
    for rid, mid in actual:
        if rid not in rows or rid in retired: errors.append(f'Inactive measure link {mid}/{rid}')
    assignment_links = collections.Counter((a['requirement_id'], mid) for a in applicability['assignments']
        if a.get('lifecycle', {}).get('status') != 'superseded' for mid in a.get('measure_ids', []))
    if set(assignment_links) != actual: errors.append('Active assignment links differ from active measure links.')
    if any(n != 1 for n in assignment_links.values()): errors.append('An active link has more than one scope assignment.')
    retired_fields = retired | {f for rid in retired for f in fact_ids(rows[rid])}
    for a in annotations:
        if a.get('historical_only') and a.get('owners'): errors.append(f'Historical annotation has active owners: {a["id"]}')
        for o in a.get('owners', []):
            if o.get('field_id') in retired_fields: errors.append(f'Retired field retains active PDF owner: {a["id"]}/{o["field_id"]}')
    ann = {a['id']: a for a in annotations}
    changed_ids = {c['requirement_id'] for c in manifest['corrections']}
    for rid in changed_ids:
        r = rows[rid]
        for seg in r['source_segments']:
            if not 0 <= seg['start'] < seg['end'] <= len(r['text']): errors.append(f'Bad source segment {rid}')
            if any(ref not in ann for ref in seg['source_refs']): errors.append(f'Missing source annotation {rid}')
        for f in r['structured']['facts'] + r['structured'].get('rules', []):
            ev = f.get('evidence', {})
            span = ev.get('source_span', {})
            if r['text'][span.get('start', -1):span.get('end', -1)] != ev.get('quote'):
                errors.append(f'Fact quote is not an exact substring: {rid}/{f["id"]}')
            if any(ref not in ann for ref in ev.get('source_refs', [])): errors.append(f'Missing fact annotation {f["id"]}')
    # Protect the actual user example and equally important distinct sources.
    h33 = measures['by-2014-h33-2015']['requirement_ids']
    if 'req-de8697ea62044144' in h33 or h33.count('req-34b3acb45b33fb9d') != 1:
        errors.append('H33 still has a duplicated/invented minimum-area requirement.')
    for mid, expected in [('by-2014-h21-2015', '06-01'), ('by-2014-f24-2015', '08-01')]:
        dates = {f.get('value') for rid in measures[mid]['requirement_ids'] for f in rows[rid]['structured']['facts']
                 if f.get('subject', {}).get('id') == 'mowing_date' and f.get('operator') == 'gte'}
        if not dates <= {expected} or expected not in dates:
            errors.append(f'Alternative table dates leak into {mid}: {dates}')
    return errors


def check(manifest):
    r = load(ROOT / 'data/requirements.json')
    a = load(ROOT / 'data/annotations.json')
    app = load(ROOT / 'data/requirement_applicability.json')
    m = {p.stem: load(p) for p in (ROOT / 'data/measures').glob('*.json')}
    errors = validate(manifest, r, a, app, m)
    report = {'version': VERSION, 'method': METHOD, 'errors': errors, 'checks_passed': not errors,
              'stable_existing_requirement_positions': len(manifest['baseline_requirement_ids']),
              'superseded_requirements': sum(x.get('lifecycle', {}).get('status') == 'superseded' for x in r),
              'active_scope_links': sum(len(x.get('requirement_ids', [])) for x in m.values())}
    dump(AUDIT / 'data_validation.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return not errors


def apply(manifest):
    ops = manifest['operations']
    states = []
    for op in ops:
        actual = sha(load(ROOT / op['path']))
        if actual == op['after_sha256']: states.append('after')
        elif actual == op['before_sha256']: states.append('before')
        else: raise ValueError('Input differs from reviewed manifest: ' + op['path'])
    if all(x == 'after' for x in states):
        print('Manifest already applied; verifying without mutation.')
        return check(manifest)
    if any(x == 'after' for x in states):
        raise ValueError('Mixed before/after state. Resolve the interrupted migration before applying.')
    prepared = {x['path']: materialize(x, load(ROOT / x['path'])) for x in ops}
    measures = {p.stem: prepared.get('data/measures/' + p.name, load(p)) for p in (ROOT / 'data/measures').glob('*.json')}
    errors = validate(manifest, prepared['data/requirements.json'], prepared['data/annotations.json'],
                      prepared['data/requirement_applicability.json'], measures)
    if errors: raise ValueError('Preflight failed: ' + '\n'.join(errors))
    for op in ops:
        dump(ROOT / op['path'], prepared[op['path']])
    dump(AUDIT / 'data_applied.json', {'version': VERSION, 'status': 'applied', 'method': METHOD,
                                     'manifest_sha256': sha(manifest), 'operations': len(ops), 'reviewed_at': DATE})
    return check(manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--prepare', action='store_true')
    modes.add_argument('--apply', action='store_true')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
        return 0
    manifest = load(MANIFEST)
    return 0 if (apply(manifest) if args.apply else check(manifest)) else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, StopIteration) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
