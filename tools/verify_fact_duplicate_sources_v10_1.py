#!/usr/bin/env python3
"""Reproduce the PDF source inventory for the finite V10.1 fact review.

Read-only for all canonical data, PDFs, annotations, and the frozen proposal.
The generated source report explicitly distinguishes machine extraction from
the targeted visual checks performed during the semantic review.
Requires PyMuPDF, already used by the catalogue's PDF maintenance tooling.
"""
import argparse
import hashlib
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = Path('docs/audit_v10_1')

# Review log, not an assertion that all 68 relevant pages were viewed visually.
VISUAL_CHECKS = {
    ('doc-06', 1): 'Saatmischungen A/B: unterschiedliche Arten und zusammengefasste Tabellenzellen.',
    ('doc-16', 8): 'Paket-/Höhenstufentabelle: erster Schnitt sowie vorher abzuschließende Pflege- und Düngemaßnahmen.',
}
TEXT_CHECKS = {
    ('doc-01', 29), ('doc-01', 30), ('doc-01', 39),
    ('doc-01', 74), ('doc-01', 75),
    ('doc-16', 7), ('doc-16', 8), ('doc-18', 20),
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(items):
    return list(dict.fromkeys(items))


def anchor_refs(requirement):
    refs = list(requirement.get('source_refs', []))
    for fact in requirement.get('structured', {}).get('facts', []):
        for key in ('source_refs', 'parent_source_refs', 'context_source_refs'):
            refs.extend(fact.get('evidence', {}).get(key, []))
    return unique(refs)


def words_for_anchor(words, anchor):
    """Use word centres because the annotations follow raster ink bounds.

    Font ascender/descender rectangles extend beyond those tight PDF highlights.
    No source geometry is altered. Coordinates are retained in the original
    annotation; this helper only extracts a readable independent PDF excerpt.
    """
    result = []
    for word in words:
        x0, y0, x1, y1, token = word[:5]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(b[0] - 1 <= cx <= b[2] + 1 and b[1] - 3 <= cy <= b[3] + 3
               for b in anchor.get('boxes', [])):
            result.append(token)
    return ' '.join(result)


def generate(root):
    proposal = read_json(root / REPORT_DIR / 'duplicate_review_proposal.json')
    requirements_sha = sha256(root / 'data/requirements.json')
    if requirements_sha != proposal['after_requirements_sha256']:
        raise ValueError('Requirements do not match the applied finite proposal.')
    annotations = {a['id']: a for a in read_json(root / 'data/annotations.json')}
    documents = {d['id']: d for d in read_json(root / 'data/documents.json')}
    refs_by_requirement = {c['requirement_id']: anchor_refs(c['after']) for c in proposal['changes']}
    all_refs = unique(ref for refs in refs_by_requirement.values() for ref in refs)
    missing = [ref for ref in all_refs if ref not in annotations]
    if missing:
        raise ValueError('Missing source annotations: ' + ', '.join(missing))
    required_pages = sorted({(annotations[ref]['doc'], annotations[ref]['page']) for ref in all_refs})
    words_by_page = {}
    document_records = []
    for doc_id in sorted({doc_id for doc_id, _ in required_pages}):
        document = documents[doc_id]
        path = root / 'web' / document['url']
        actual_sha = sha256(path)
        if actual_sha != document['sha256']:
            raise ValueError('PDF checksum differs: ' + str(path))
        pages = [p for d, p in required_pages if d == doc_id]
        with fitz.open(path) as pdf:
            if len(pdf) != document['page_count']:
                raise ValueError('PDF page count differs: ' + doc_id)
            for page_number in pages:
                words_by_page[(doc_id, page_number)] = pdf[page_number - 1].get_text('words', sort=True)
        document_records.append({
            'document_id': doc_id,
            'original_filename': document['original_filename'],
            'project_path': path.relative_to(root).as_posix(),
            'sha256': actual_sha,
            'canonical_sha256_match': True,
            'page_count': document['page_count'],
            'physical_pages_referenced': pages,
        })
    anchors = []
    for ref in all_refs:
        anchor = annotations[ref]
        key = (anchor['doc'], anchor['page'])
        excerpt = words_for_anchor(words_by_page[key], anchor)
        anchors.append({
            'source_ref': ref, 'document_id': anchor['doc'],
            'physical_page': anchor['page'],
            'annotation_quote': anchor.get('quote', ''),
            'original_pdf_excerpt': excerpt,
            'pdf_text_extraction': 'words_intersecting_source_boxes' if excerpt else 'no_words_in_source_boxes',
        })
    rows = []
    for change in proposal['changes']:
        refs = refs_by_requirement[change['requirement_id']]
        pages = sorted({(annotations[ref]['doc'], annotations[ref]['page']) for ref in refs})
        rows.append({
            'requirement_index': change['requirement_index'],
            'requirement_id': change['requirement_id'],
            'source_refs': refs,
            'sources': [{
                'document_id': doc_id,
                'original_filename': documents[doc_id]['original_filename'],
                'physical_page': page,
            } for doc_id, page in pages],
        })
    report = {
        'schema_version': '1', 'source_release': '10.0.0',
        'requirements_sha256': requirements_sha,
        'status': 'passed',
        'method': 'Quellenverzeichnis zu sämtlichen 123 geänderten Auflagen. Alle referenzierten Dokumente sind per SHA256 und Seitenzahl mit den kanonischen Dokumentmetadaten abgeglichen. Aus den tatsächlichen PDFs werden die Wörter im Umfeld der unveränderten Quellenboxen ausgelesen. Diese Reproduktion ergänzt die endlichen semantischen Einzelentscheidungen; sie behauptet keine vollständige visuelle Prüfung aller Seiten.',
        'summary': {
            'requirements': len(rows), 'documents': len(document_records),
            'physical_pages': len(required_pages), 'source_anchors': len(anchors),
            'anchors_with_pdf_text': sum(bool(a['original_pdf_excerpt']) for a in anchors),
            'targeted_visual_pages': len(VISUAL_CHECKS),
        },
        'targeted_visual_checks': [{'document_id': d, 'physical_page': p, 'finding': finding}
                                  for (d, p), finding in sorted(VISUAL_CHECKS.items())],
        'targeted_full_page_text_checks': [{'document_id': d, 'physical_page': p}
                                         for d, p in sorted(TEXT_CHECKS)],
        'documents': document_records,
        'requirements': rows,
        'source_anchors': anchors,
        'limits': [
            'Physische PDF-Seitennummern beginnen bei 1 und können von gedruckten Seitenzahlen abweichen.',
            'Automatische Textauszüge können bei Tabellen, Ligaturen und Worttrennungen von der Lesereihenfolge des Auflagentexts abweichen; sie sind kein automatischer Beweis der fachlichen Identität.',
            'Die zwei visuell geprüften Tabellen sind ausdrücklich benannt. Weitere Seiten wurden anhand von Volltext, Quellenankern und konkretem Auflagentext beurteilt.',
        ],
    }
    output = root / REPORT_DIR / 'duplicate_review_sources.json'
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        report = generate(args.root.resolve())
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit('Fact source verification failed: ' + str(exc))
    print(json.dumps({'status': report['status'], **report['summary']}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
