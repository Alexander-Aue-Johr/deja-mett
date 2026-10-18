#!/usr/bin/env python3
"""Finalize V8 metadata and generated files without rewriting source requirements."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from build_catalog import build, load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def finalize(root=ROOT):
    root = Path(root)
    data = load_catalogue(root)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors))
    baseline = json.loads((root / 'docs/audit_v8/classification_baseline_v7.json').read_text(encoding='utf-8'))
    requirements_sha = hashlib.sha256((root / 'data/requirements.json').read_bytes()).hexdigest()
    if requirements_sha != baseline['requirements_sha256']:
        raise ValueError('V8 extends classifications only; the source requirements must remain byte-identical to V7.')
    source = root / 'docs/sources/jrc_csp.json'
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    if source_sha != data['vocabularies']['jrc_csp_metadata']['source_sha256']:
        raise ValueError('The original JRC-CSP source list differs from its recorded checksum.')
    assertions = data['classification_assertions']['assertions']
    csp = [c for m in data['measures'] for c in m.get('classifications', []) if c['scheme'] == 'jrc_csp']
    summary = {
        'classification_assertions': len(assertions),
        'classification_assertions_by_scheme': dict(sorted(Counter(a['scheme'] for a in assertions).items())),
        'fact_bound_classification_assertions': sum(bool(a.get('fact_id')) for a in assertions),
        'classification_source_facts': len({a['fact_id'] for a in assertions if a.get('fact_id')}),
        'classification_measure_links': sum(len(a['measure_ids']) for a in assertions),
        'measures_with_classification_evidence': len({mid for a in assertions for mid in a['measure_ids']}),
        'jrc_csp_codes': len(data['vocabularies']['jrc_csp']),
        'jrc_csp_assigned_measures': sum(bool(c['class_ids']) for c in csp),
        'jrc_csp_unresolved_measures': sum(not c['class_ids'] for c in csp),
    }
    metadata = json.loads((root / 'data/metadata.json').read_text(encoding='utf-8'))
    snapshot = root / 'docs/audit_v8/baseline_v7_metadata.json'
    if not snapshot.exists():
        if metadata.get('release_version') != '7.0.0':
            raise ValueError('The V7 metadata snapshot is missing.')
        write(snapshot, metadata)
    metadata['release_version'] = '8.0.0'
    metadata['built_at'] = '2026-10-08'
    metadata['stats'].update(summary)
    metadata['classification_index'] = {
        'version': '1.0.0',
        'release': '8.0.0',
        'method': 'source_bound_classification_index_v8',
        'file': 'data/classification_assertions.json',
        'report': 'docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md',
        'audit': 'docs/audit_v8/classification_enrichment.json',
        'source_list': 'docs/sources/jrc_csp.json',
        'source_list_sha256': source_sha,
        'original_requirements_sha256': requirements_sha,
        'scope_note': 'Klassifikationsbezüge ergänzen bestehende Hauptzuordnungen. Modalität, Mengen, Zeiten und Regelzusammenhänge stammen aus referenzierten Fakten; ein Praxiscode allein behauptet keine Verpflichtung. Zuordnungen bleiben fachliche Vorschläge. Keine neue vollständige PDF- oder Auflagenprüfung.',
    }
    metadata['notes'] = [n for n in metadata.get('notes', []) if not n.startswith('Version 8:')] + [
        'Version 8: CAPRI – Modellkategorien, JRC – Landwirtschaftliche Praktiken und JRC-CSP – Flächen- und Tierkategorien sind getrennte Systeme. Die beigefügte JRC-CSP-Liste mit 14 Codes und Quellenmetadaten bleibt unverändert im Projekt.',
        'Version 8: Quellengebundene Klassifikationsbezüge unterscheiden Tätigkeit, Modalität, Verfahren, Mengen, Zeiten, Häufigkeiten, Ausnahmen und Regelzusammenhänge. Werte und Aussagen werden aus vorhandenen Fakten referenziert und nicht in einem zweiten Datenbestand bearbeitet.',
        'Version 8: Zusätzliche Filter erscheinen nach Auswahl eines Klassifikationscodes und bieten nur belegte Werte. Alle Eigenschaften eines Klassifikationsfilters müssen in demselben Belegzusammenhang vorkommen. Die bisherigen Mengen-, Tier-, Zeit-, Tätigkeits- und UND/ODER-Filter bleiben verfügbar.',
        'Version 8: Der CSV-Export umfasst alle aktuell gefilterten Maßnahmen vor der Seitennavigation und exportiert ausschließlich kurze Felder. Drei getrennte Codespalten enthalten Hauptzuordnungen und belegte Praxisbezüge; lange Auflagentexte und Klassifikationsfacetten werden nicht exportiert.',
    ]
    write(root / 'data/metadata.json', metadata)
    package = json.loads((root / 'package.json').read_text(encoding='utf-8'))
    package['version'] = '8.0.0'
    write(root / 'package.json', package)
    _, target = build(root, verify_pdf=True)
    report = {
        'release': '8.0.0', 'status': 'passed',
        'requirements_byte_identical_to_v7': True,
        'requirements_sha256': requirements_sha,
        'original_csp_source_sha256': source_sha,
        **summary,
    }
    write(root / 'docs/audit_v8/release_summary.json', report)
    return {'catalogue': str(target), **report}


if __name__ == '__main__':
    print(json.dumps(finalize(), ensure_ascii=False, indent=2))
