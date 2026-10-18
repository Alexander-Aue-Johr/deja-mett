#!/usr/bin/env python3
"""Aggregate the V5 reviews without changing any individual review decision.

Requires all three reviewed source patches, the merged explicit applicability
model, and rebuilt fact anchors. Original agent ledgers remain independently
inspectable; the unified ledger indexes all physical PDF pages exactly once.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

try:
    from .build_catalog import load_catalogue, validate
except ImportError:
    from build_catalog import load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-10-08'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def meaning(requirement):
    structured = requirement.get('structured', {})
    return {'text': requirement['text'],
            'facts': [{k: v for k, v in f.items() if k != 'evidence'} for f in structured.get('facts', [])],
            'rules': [{k: v for k, v in f.items() if k != 'evidence'} for f in structured.get('rules', [])],
            'role': requirement.get('role'), 'kind': requirement.get('kind')}


def page_ledger(root, documents):
    rows = []
    inputs = [
        ('by_current_pages.json', 'pages'),
        ('by_historical_page_ledger.json', 'pages'),
        ('nw_page_ledger.json', None),
    ]
    extra_visual = {(p['doc'], p['page']): p for p in read(root / 'docs/audit_v5/root_visual_review.json')['pages']}
    for name, array_key in inputs:
        source = read(root / 'docs/audit_v5' / name)
        pages = source[array_key] if array_key else source
        for i, page in enumerate(pages):
            doc = page.get('doc', page.get('document_id'))
            page_number = page['page']
            lines = page.get('lines', page.get('remaining_lines', []))
            statuses = Counter(line.get('status', line.get('category', 'unspecified')) for line in lines)
            # Each agent explicitly records a V5 reading/recheck; old V4 visual
            # flags are not carried forward as fresh visual inspection.
            if name == 'by_current_pages.json':
                assert page.get('status') == 'reviewed_against_active_source_assignments'
                text_read = True
            elif name == 'by_historical_page_ledger.json':
                assert page.get('review_method') == 'native_source_text_and_active_word_geometry_rechecked_v5'
                text_read = True
            else:
                text_read = page.get('text_read') is True
            visual = bool(page.get('visual_review') or page.get('visually_reviewed') or page.get('visually_reviewed_in_v5'))
            row = {
                'doc': doc, 'page': page_number, 'page_numbering': 'physical_1_based',
                'method': 'pdf_assignment_audit_v5', 'reviewed_at': DAY,
                'text_read': text_read, 'visual_review': visual or (doc, page_number) in extra_visual,
                'duplicate_of': page.get('duplicate_of'),
                'detailed_ledger': 'docs/audit_v5/' + name,
                'detailed_pointer': (('/' + array_key) if array_key else '') + '/' + str(i),
                'line_statuses': dict(sorted(statuses.items())),
                'note': 'Detailed source text, positions, reasons and remaining assignment limits are preserved at detailed_ledger + detailed_pointer.',
            }
            if (doc, page_number) in extra_visual:
                row['additional_visual_review'] = extra_visual[(doc, page_number)]['reason']
            rows.append(row)
    expected = {(d['id'], p) for d in documents for p in range(1, d['page_count'] + 1)}
    found = [(r['doc'], r['page']) for r in rows]
    assert len(found) == len(set(found)), 'Duplicate physical page in the V5 ledger'
    assert set(found) == expected, (expected - set(found), set(found) - expected)
    assert all(r['text_read'] for r in rows), 'Page reading not recorded'
    return sorted(rows, key=lambda p: (p['doc'], p['page']))


def finalize(root=ROOT):
    root = Path(root)
    audit_dir = root / 'docs/audit_v5'
    data = load_catalogue(root)
    old = read(audit_dir / 'baseline_v4_index.json')
    rows = page_ledger(root, data['documents'])
    reqs, measures, annotations = data['requirements'], data['measures'], data['annotations']
    scopes = data['requirement_applicability']
    scope_links = Counter()
    for assignment in scopes['assignments']:
        scope_links[assignment['scope']] += len(assignment['measure_ids'])
    stats = {
        'measure_records': len(measures),
        'live_records': sum(m.get('status') not in ['placeholder', 'external'] for m in measures),
        'unique_requirements': len(reqs),
        'measure_requirement_links': sum(len(m.get('requirement_ids', [])) for m in measures),
        'annotations': len(annotations),
        'active_annotations': sum(not a.get('historical_only') for a in annotations),
        'historical_annotations': sum(a.get('historical_only') is True for a in annotations),
        'relations': len(data['relations']),
        'unlocated_citations': sum(not a.get('boxes') for a in annotations),
        'annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations),
        'active_annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations if not a.get('historical_only')),
        'structured_requirements': sum(bool(r.get('structured', {}).get('facts')) for r in reqs),
        'structured_facts': sum(len(r.get('structured', {}).get('facts', [])) for r in reqs),
        'structured_rules': sum(len(r.get('structured', {}).get('rules', [])) for r in reqs),
        'requirements_with_filter_facets': sum(bool(r.get('constraints')) for r in reqs),
        'filter_facets': sum(len(r.get('constraints', [])) for r in reqs),
        'source_context_records': sum(r.get('role') == 'source_context' for r in reqs),
        'substantive_requirement_records': sum(r.get('role') != 'source_context' for r in reqs),
        'reviewed_original_fact_free_requirements': old['stats']['reviewed_original_fact_free_requirements'],
        'review_statuses': dict(sorted(Counter(r.get('review', {}).get('status', 'unreviewed') for r in reqs).items())),
        'v4_individually_reviewed_requirements': old['stats']['v4_individually_reviewed_requirements'],
        'v5_individually_reviewed_requirements': sum(r.get('review', {}).get('method') == 'pdf_assignment_audit_v5' for r in reqs),
        'record_scopes': dict(sorted(Counter(m.get('record_scope', 'measure') for m in measures).items())),
        'applicability_groups': len(scopes['groups']),
        'applicability_assignments': len(scopes['assignments']),
        'requirement_links_by_scope': dict(sorted(scope_links.items())),
    }
    by_id = {r['id']: r for r in reqs}
    measures_by_id = {m['id']: m for m in measures}
    comparison = {
        'baseline_release': old['release'], 'release': '5.0.0',
        'baseline_archive_sha256': old['source_archive_sha256'],
        'new_requirement_ids': sorted(set(by_id) - set(old['requirements'])),
        'retired_requirement_ids': sorted(set(old['requirements']) - set(by_id)),
        'requirements_with_changed_text_or_semantic_content': sorted(rid for rid in set(by_id) & set(old['requirements']) if digest(meaning(by_id[rid])) != old['requirements'][rid]['meaning_sha256']),
        'requirements_with_changed_review_status': sorted(rid for rid in set(by_id) & set(old['requirements']) if by_id[rid].get('review', {}).get('status', 'unreviewed') != old['requirements'][rid]['review_status']),
        'new_measure_ids': sorted(set(measures_by_id) - set(old['measures'])),
        'retired_measure_ids': sorted(set(old['measures']) - set(measures_by_id)),
        'changed_existing_measure_ids': sorted(mid for mid in set(measures_by_id) & set(old['measures']) if digest(measures_by_id[mid]) != old['measures'][mid]['sha256']),
        'new_relation_ids': sorted({r['id'] for r in data['relations']} - set(old['relation_ids'])),
        'note': 'Text/fact/rule comparison excludes evidence locator fields. Sharing or a scope assignment alone is not counted as an individual semantic review. Existing V4 before states remain preserved in that audit; V5 patches retain their own before states.',
    }
    comparison['counts'] = {k: len(v) for k, v in comparison.items() if isinstance(v, list)}
    comparison['before_stats'], comparison['after_stats'] = old['stats'], stats
    coverage_note = ('Alle physischen Seiten erneut gelesen; noch unmarkierte Textzeilen und Tabellenzellen gezielt abgeglichen. '
                     'Quellenzuordnung, Geltungsbereich, Einzelprüfung und Formalisierungsgrad bleiben getrennte Aussagen. '
                     'Nicht zugeordnete Editions-/externe Matrixreste sind im detaillierten Seitenprotokoll lokalisiert.')
    audit = {
        'version': '5.0.0', 'reviewed_at': DAY, 'reviewer': 'ChatGPT',
        'method': 'pdf_assignment_audit_v5', 'documents': len(data['documents']),
        'physical_pages': len(rows), 'pages_textually_reviewed': len(rows),
        'pages_visually_reviewed': sum(r['visual_review'] for r in rows),
        'verified_duplicate_pages': sum(bool(r['duplicate_of']) for r in rows),
        'coverage_note': coverage_note,
        'page_ledger': 'docs/audit_v5/page_ledger.json',
        'report': 'docs/DATENPRUEFUNG_V5.md',
        'applicability': 'data/requirement_applicability.json',
        'limits': [
            'Offene historische bzw. externe Kombinationstabellenreste werden nicht durch unbelegte Zuordnungen zu vorhandenen Maßnahmen geschlossen.',
            'Übersichts-Teilfassungen enthalten nur in ihrer jeweiligen Ausgabe belegte Angaben; fehlende Detailmerkblätter bleiben fehlende Eingaben.',
            'Seitensichtung ist keine pauschale atomare Nachprüfung jedes unveränderten Altfakts oder jeder früheren Bounding Box.',
            'Geometrische Markierungsabdeckung ist kein Nachweis semantischer oder rechtlicher Vollständigkeit.',
            'Strukturierte Fakten unterstützen die Suche; komplexe Rechtsfolgen, Ermessensentscheidungen und unklare Ausnahmen bleiben als Quelltext und Prüfentscheidung nachvollziehbar.',
            'Die bereitgestellten historischen Ausgaben belegen keinen gegenwärtigen Rechtsstand; CAPRI-/JRC-Zuordnungen bleiben fachliche Vorschläge.',
        ],
    }
    for doc in data['documents']:
        assert hashlib.sha256((root / 'web' / doc['url']).read_bytes()).hexdigest() == doc['sha256']
        entries = [r for r in rows if r['doc'] == doc['id']]
        previous = doc.get('audit')
        if previous and previous.get('version') != '5.0.0':
            history = doc.setdefault('audit_history', [])
            if previous not in history:
                history.append(previous)
        doc['audit'] = {
            'version': '5.0.0', 'reviewed_at': DAY, 'reviewer': 'ChatGPT',
            'method': 'pdf_assignment_audit_v5', 'status': 'reviewed_with_documented_limits',
            'pages_textually_reviewed': len(entries),
            'pages_visually_reviewed': sum(r['visual_review'] for r in entries),
            'verified_duplicate_pages': sum(bool(r['duplicate_of']) for r in entries),
            'coverage_note': coverage_note,
        }
    metadata = read(root / 'data/metadata.json')
    metadata.update(release_version='5.0.0', built_at=DAY, stats=stats, source_audit=audit)
    metadata['notes'] = [n for n in metadata['notes'] if not n.startswith('Version 5:')]
    metadata['notes'].extend([
        'Version 5: Eigene Auflagen, unmittelbar geerbte Basis-/Quellabschnittsauflagen und breit geltende gemeinsame Bestimmungen sind für jede tatsächliche Maßnahmenverknüpfung ausdrücklich und mit Begründung zugeordnet. Kombinierbarkeit erzeugt keine Vererbung.',
        'Version 5: Sämtliche 306 PDF-Seiten wurden erneut gelesen und die noch unmarkierten Textpositionen abgeglichen. Zusätzliche gemeinsame Richtlinienabschnitte, konkrete fehlende Maßnahmendetails und wiederholte Fundstellen sind mit engen Quellenrechtecken erfasst.',
        'Version 5: Historische VNP-Übersichten für 2012–2016 und KULAP-Übersichten ab 2018 liefern eigene partielle Ausgabereferenzen. Titel, Codes und dort ausdrücklich genannte Prämien werden nicht mit Auflagen einer anderen Ausgabe vermischt.',
        'Version 5: Nicht zuordenbare historische Codes und Matrixzellen zwischen externen, nicht angelegten Programmen bleiben im Seitenprotokoll als offene Quellenbereiche erhalten. Reine Gliederung, Herausgeber- und Seitenangaben bleiben als solche benannt.',
        'Version 5: Eine vollständig zugeordnete Auflagenverknüpfung bedeutet weder vollständige Formalisierung des Texts noch automatische Förderfähigkeitsprüfung. Unverändert offene Einzelprüfungen behalten ihren bisherigen Status.',
    ])
    data.update(metadata)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors[:80]))
    write(root / 'data/documents.json', data['documents'])
    write(root / 'data/metadata.json', metadata)
    write(audit_dir / 'page_ledger.json', rows)
    write(audit_dir / 'summary.json', audit)
    write(audit_dir / 'comparison_v4_v5.json', comparison)
    package = read(root / 'package.json')
    package['version'] = '5.0.0'
    write(root / 'package.json', package)
    return {'stats': stats, 'changes': comparison['counts'], 'audit': audit}


if __name__ == '__main__':
    print(json.dumps(finalize(), ensure_ascii=False, indent=2))
