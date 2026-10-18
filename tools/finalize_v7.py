#!/usr/bin/env python3
"""Finalize the additive V7 filter/subject release, without source re-extraction."""
import json
from collections import Counter
from pathlib import Path
from build_catalog import load_catalogue, validate, build
from enrich_subjects_v7 import digest, strip_subject_extensions, EXPECTED_V6_CORE_SHA256

ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def finalize(root=ROOT):
    root = Path(root)
    data = load_catalogue(root)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors))
    if digest(strip_subject_extensions(data['requirements'])) != EXPECTED_V6_CORE_SHA256:
        raise ValueError('V7 may add subject indexes only; original V6 requirement content differs.')
    active = [r for r in data['requirements'] if r.get('lifecycle', {}).get('status') != 'superseded']
    facts = [f for r in active for f in r.get('structured', {}).get('facts', [])]
    profiles = [f['subject']['normalized'] for f in facts]
    counts = dict(sorted(Counter(p['status'] for p in profiles).items()))
    subjects = {f['subject']['label'] for f in facts}
    topics = sorted({p['topic'] for p in profiles})
    metadata = json.loads((root / 'data/metadata.json').read_text(encoding='utf-8'))
    baseline = root / 'docs/audit_v7/baseline_v6_metadata.json'
    if not baseline.exists():
        if metadata.get('release_version') != '6.0.0':
            raise ValueError('The V6 metadata snapshot is missing.')
        write(baseline, metadata)
    metadata['release_version'] = '7.0.0'
    metadata['built_at'] = '2026-10-08'
    metadata['stats'].update(
        normalized_subject_facts=len(facts),
        normalized_subject_facets=sum(len(r.get('constraints', [])) for r in active),
        original_subject_labels=len(subjects),
        subject_topic_groups=len(topics),
        subject_model_statuses=counts,
    )
    metadata['subject_index'] = {
        'version': '1',
        'release': '7.0.0',
        'method': 'additive_typed_subject_index_v7',
        'report': 'docs/BEZUEGE_UND_FILTER_V7.md',
        'audit': 'docs/audit_v7/subject_enrichment.json',
        'original_v6_core_sha256': EXPECTED_V6_CORE_SHA256,
        'scope_note': 'Suchgruppen und eindeutig zuordenbare Rollen ergänzen die ursprünglichen Subjects. Wortlaut, Faktenwerte, Regeln, Geltungsbereiche, Prüfstatus und PDF-Belege bleiben erhalten. Gruppierung ist keine neue fachliche Freigabe.',
    }
    metadata['notes'] = [n for n in metadata.get('notes', []) if not n.startswith('Version 7:')] + [
        'Version 7: Maßnahmen und Kombinationen verwenden dieselben erweiterten Filter. In der Matrix gelten sie für beide Achsen; vorhandene Kombinationsregeln werden dadurch nicht geändert.',
        'Version 7: Neue semantische Bedingungen beginnen ohne Einschränkung. UND/ODER-Schaltflächen und sichtbare Gruppen bilden eine Suche mit UND-Vorrang vor ODER; leere Zeilen haben keine Filterwirkung.',
        'Version 7: Kanonische deutsche Filterbegriffe fassen echte Synonyme zusammen. Tier-Untergruppen, GV/RGV, Arbeitstage und Kalendertage bleiben unterschieden. Bedeutung und weitere vorangehende Felder begrenzen nachfolgende Auswahlwerte auf dieselben anwendbaren Fakten.',
        'Version 7: subject.normalized und constraint.subject_model ergänzen einen typisierten Suchindex mit getrennten Rollen für Tätigkeit, Gegenstand, Eigenschaft, Bezugspunkt und klar benannte räumliche Zusatzangaben. Die bisherige Aussage und ihre numerischen Grenzen bleiben erhalten.',
    ]
    write(root / 'data/metadata.json', metadata)
    package = json.loads((root / 'package.json').read_text(encoding='utf-8'))
    package['version'] = '7.0.0'
    write(root / 'package.json', package)
    _, target = build(root, verify_pdf=True)
    report = {
        'release': '7.0.0', 'status': 'passed',
        'source_records_unchanged_except_additive_subject_fields': True,
        'original_requirement_positions': len(data['requirements']),
        'active_requirements': len(active),
        'facts': len(facts), 'filter_facets': metadata['stats']['normalized_subject_facets'],
        'original_subject_labels': len(subjects), 'used_topic_groups': len(topics),
        'subject_statuses': counts,
        'stats': metadata['stats'],
        'original_core_sha256': EXPECTED_V6_CORE_SHA256,
    }
    write(root / 'docs/audit_v7/release_summary.json', report)
    return {'catalogue': str(target), **report}


if __name__ == '__main__':
    print(json.dumps(finalize(), ensure_ascii=False, indent=2))
