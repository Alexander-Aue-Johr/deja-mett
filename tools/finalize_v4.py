#!/usr/bin/env python3
"""Reconcile V4 audit ledgers and catalogue counts after the reviewed patches.

This does not extract new facts or confer a review status. It aggregates the
page reviews already documented in docs/audit_v4 and recomputes release counts.
Run after the source patches and anchor_semantic_facts.py --apply, then build.
"""
from __future__ import annotations
import collections
import hashlib
import json
from pathlib import Path
from build_catalog import load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-10-07'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def meaning(requirement):
    s = requirement.get('structured', {})
    return {'text': requirement['text'],
            'facts': [{k:v for k,v in f.items() if k != 'evidence'} for f in s.get('facts', [])],
            'rules': [{k:v for k,v in f.items() if k != 'evidence'} for f in s.get('rules', [])],
            'role': requirement.get('role'), 'kind': requirement.get('kind')}

def finalize(root=ROOT):
    root = Path(root)
    audit_dir = root / 'docs/audit_v4'
    data = load_catalogue(root)
    # Physical p. 86 is the last page of the February 2023 leaflet
    # (printed p. 28); the attached overview starts on physical p. 87.
    for doc in data['documents']:
        if doc['id'] != 'doc-01':
            continue
        for version in doc.get('versions', []):
            if version['label'] == 'Merkblatt Februar 2023':
                assert version['pages'] in ([59, 85], [59, 86])
                version['pages'] = [59, 86]
            elif version['label'] == 'Übersichten und Kombinationstabellen':
                assert version['pages'] in ([86, 98], [87, 98])
                version['pages'] = [87, 98]
    rows = []
    for name in ['by_current', 'by_historical', 'nw']:
        rows.extend(read(audit_dir / (name + '_page_ledger.json')))
    expected = {(d['id'], p) for d in data['documents'] for p in range(1, d['page_count'] + 1)}
    found = [(r['doc'], r['page']) for r in rows]
    assert len(found) == len(set(found)), 'Duplicate physical page review'
    assert set(found) == expected, ('Missing/extra page review', expected - set(found), set(found) - expected)
    assert all(r.get('text_read') is True for r in rows), 'Some pages have not been read'
    rows.sort(key=lambda r: (r['doc'], r['page']))
    coverage_note = ('Seitensichtung mit gezieltem Datenabgleich. Noch offene Ergänzungen und unklare Quellen bleiben gekennzeichnet; '
                     'keine pauschale Einzelprüfung aller vorhandenen Fakten.')
    for d in data['documents']:
        entries = [r for r in rows if r['doc'] == d['id']]
        assert hashlib.sha256((root / 'web' / d['url']).read_bytes()).hexdigest() == d['sha256']
        d['audit'] = {'version': '4.0.0', 'reviewed_at': DAY, 'reviewer': 'ChatGPT',
                      'method': 'pdf_source_audit_v4', 'pages_textually_reviewed': len(entries),
                      'pages_visually_reviewed': sum(r.get('visual_review') is True for r in entries),
                      'verified_duplicate_pages': sum(bool(r.get('duplicate_of')) for r in entries),
                      'status': 'reviewed_with_documented_limits', 'coverage_note': coverage_note}
    reqs, ms, annotations = data['requirements'], data['measures'], data['annotations']
    statuses = collections.Counter(r.get('review', {}).get('status', 'unreviewed') for r in reqs)
    facts = [f for r in reqs for f in r.get('structured', {}).get('facts', [])]
    rules = [f for r in reqs for f in r.get('structured', {}).get('rules', [])]
    old = read(audit_dir / 'baseline_v3_index.json')
    req_by_id = {r['id']: r for r in reqs}
    ms_by_id = {m['id']: m for m in ms}
    diff = {
        'baseline_release': old['release'], 'release': '4.0.0',
        'baseline_archive_sha256': old['source_archive_sha256'],
        'new_requirement_ids': sorted(set(req_by_id) - set(old['requirements'])),
        'retired_requirement_ids': sorted(set(old['requirements']) - set(req_by_id)),
        'requirements_with_changed_text_or_semantic_content': sorted(rid for rid in set(req_by_id) & set(old['requirements']) if digest(meaning(req_by_id[rid])) != old['requirements'][rid]['meaning_sha256']),
        'requirements_with_changed_review_status': sorted(rid for rid in set(req_by_id) & set(old['requirements']) if req_by_id[rid].get('review', {}).get('status', 'unreviewed') != old['requirements'][rid]['review_status']),
        'new_measure_ids': sorted(set(ms_by_id) - set(old['measures'])),
        'retired_measure_ids': sorted(set(old['measures']) - set(ms_by_id)),
        'changed_existing_measure_ids': sorted(mid for mid in set(ms_by_id) & set(old['measures']) if digest(ms_by_id[mid]) != old['measures'][mid]['sha256']),
        'note': 'Semantic comparison excludes locator evidence fields so an anchor rebuild alone does not count as a substantive correction. A changed measure may reflect only a shared requirement or an explicit quality note.'
    }
    stat = {
        'measure_records': len(ms),
        'live_records': sum(m.get('status') not in ['placeholder', 'external'] for m in ms),
        'unique_requirements': len(reqs),
        'measure_requirement_links': sum(len(m.get('requirement_ids', [])) for m in ms),
        'annotations': len(annotations),
        'active_annotations': sum(not a.get('historical_only') for a in annotations),
        'historical_annotations': sum(a.get('historical_only') is True for a in annotations),
        'relations': len(data['relations']),
        'unlocated_citations': sum(not a.get('boxes') for a in annotations),
        'annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations),
        'active_annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations if not a.get('historical_only')),
        'structured_requirements': sum(bool(r.get('structured', {}).get('facts')) for r in reqs),
        'structured_facts': len(facts), 'structured_rules': len(rules),
        'requirements_with_filter_facets': sum(bool(r.get('constraints')) for r in reqs),
        'filter_facets': sum(len(r.get('constraints', [])) for r in reqs),
        'source_context_records': sum(r.get('role') == 'source_context' for r in reqs),
        'substantive_requirement_records': sum(r.get('role') != 'source_context' for r in reqs),
        'reviewed_original_fact_free_requirements': 1191,
        'review_statuses': dict(sorted(statuses.items())),
        'v4_individually_reviewed_requirements': sum(r.get('review', {}).get('method') == 'pdf_source_audit_v4' for r in reqs),
        'record_scopes': dict(sorted(collections.Counter(m.get('record_scope', 'measure') for m in ms).items()))
    }
    audit = {
        'version': '4.0.0', 'reviewed_at': DAY, 'reviewer': 'ChatGPT',
        'method': 'pdf_source_audit_v4', 'documents': len(data['documents']),
        'physical_pages': len(rows), 'pages_textually_reviewed': len(rows),
        'pages_visually_reviewed': sum(r.get('visual_review') is True for r in rows),
        'verified_duplicate_pages': sum(bool(r.get('duplicate_of')) for r in rows),
        'coverage_note': coverage_note,
        'page_ledger': 'docs/audit_v4/page_ledger.json',
        'report': 'docs/DATENPRUEFUNG_V4.md',
        'limits': [
            'Seitensichtung und gezielter Datenabgleich sind keine dokumentierte atomare Nachprüfung jedes unveränderten Altfakts oder jeder alten Bounding Box.',
            'In den Quellen referenzierte, nicht mitgelieferte Detailmerkblätter bleiben fehlende Eingaben.',
            'Widersprüche, unklare Grenzen und nicht bezifferte Kürzungen werden nicht durch erfundene Werte geschlossen.',
            'CAPRI-/JRC-Zuordnungen bleiben fachliche Vorschläge; keine amtlichen Codes aus diesen Förder-PDFs.',
            'Datengrundlage sind die bereitgestellten historischen Ausgaben, kein Nachweis des gegenwärtigen Rechtsstands.'
        ]
    }
    meta = read(root / 'data/metadata.json')
    meta.update(release_version='4.0.0', built_at=DAY, stats=stat, source_audit=audit)
    meta['notes'] = [n for n in meta['notes'] if not n.startswith('Version 4:')]
    meta['notes'] = [n.replace('Alle Voraussetzungen sind quellennah als Absätze einschließlich Nutzungscodes und Ausnahmen bewahrt.',
                              'Erfasste Voraussetzungen bleiben quellennah als Absätze einschließlich Nutzungscodes und Ausnahmen bewahrt; der Seitenprüfbericht benennt verbleibende Lücken.') for n in meta['notes']]
    meta['notes'].extend([
        'Version 4: Alle 18 bereitgestellten PDFs mit 306 physischen Seiten wurden erneut gelesen und gezielt mit Titeln, Codes, Prämien, Auflagen und Beziehungen abgeglichen. Ein Seitenprotokoll trennt Lesen, visuelle Kontrolle, Duplikate und verbleibende Lücken.',
        'Version 4: Korrigiert sind unter anderem Vergleichsrichtungen, feste und wiederkehrende Termine, Teilmaßnahmenbezüge, unterschiedliche Bezugsflächen, ODER-Ausnahmen und Fußnoten der Kombinationsmatrizen. Original-Oder-Verknüpfungen mit unklarer Reichweite bleiben als unsicher gekennzeichnet.',
        'Version 4: Die 2022-Richtlinie zu Teichen ist mit einer eigenen B58-Teilfassung und einem ausdrücklich allgemeinen VNP-Teichdatensatz erfasst. Zeitgleiche Detailmerkblätter und dort nicht genannte Prämien werden nicht durch Werte von 2015 ersetzt.',
        'Version 4: T10 enthält einen belegten Förderhöchstbetrag von 75 Euro/GV, aber keinen belegten festen Auszahlungsbetrag. Der Filter Betragsart erlaubt die gesonderte Suche nach Höchstbeträgen, Zusatzprämien und Abzügen.',
        'Version 4: Überholte Quellengeometrie bleibt als historical_only ohne aktive Besitzer nachvollziehbar und wird weder im PDF hervorgehoben noch als aktive Erfassungsabdeckung gezählt.',
        'Version 4: Unveränderte Altabsätze ohne dokumentierte Einzelprüfung behalten ihren offenen Prüfstatus. Erneute Seitensichtung bedeutet keine pauschale Umstufung sämtlicher vorhandener Fakten.'
    ])
    if any(m.get('record_scope') == 'external_program_reference' for m in ms):
        meta['notes'].append('Version 4: Bundesweite Ökoregelungen aus den BY-Kombinationstabellen sind ausdrücklich als partielle Programmreferenzen mit BY-Quellenkontext erfasst. Ihre geografische Geltung ist bundesweit; der BY-Katalogeintrag behauptet keine ausschließlich bayerische Förderung.')
    data.update(meta)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors[:40]))
    diff['counts'] = {k: len(v) for k, v in diff.items() if isinstance(v, list)}
    diff['before_stats'] = old['stats']; diff['after_stats'] = stat
    write(root / 'data/documents.json', data['documents'])
    write(root / 'data/metadata.json', meta)
    write(audit_dir / 'page_ledger.json', rows)
    write(audit_dir / 'summary.json', audit)
    write(audit_dir / 'comparison_v3_v4.json', diff)
    return stat, diff['counts'], audit

if __name__ == '__main__':
    stats, changes, audit = finalize()
    print(json.dumps({'stats': stats, 'changes': changes, 'audit': audit}, ensure_ascii=False, indent=2))
