#!/usr/bin/env python3
"""Run the real starter and verify the 10.1.0 / catalogue 0.10 HTTP release.

The V10 runner retains its historical defaults. This entry point adds only the
developer assets, the Changelog and exact catalogue-version contracts.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

try:
    from .verify_runtime_v10 import verify as verify_v10
except ImportError:
    from verify_runtime_v10 import verify as verify_v10

ROOT = Path(__file__).resolve().parents[1]


def verify_catalogue_version(catalogue, root):
    measures = catalogue['measures']
    assert measures, 'No measures were delivered.'
    canonical_paths = sorted((root / 'data/measures').glob('*.json'))
    canonical = [json.loads(path.read_text(encoding='utf-8')) for path in canonical_paths]
    assert Counter(row['id'] for row in measures) == Counter(row['id'] for row in canonical)
    assert all(isinstance(row.get('version'), str) and row['version'] == '0.10' for row in measures)
    assert all(isinstance(row.get('version'), str) and row['version'] == '0.10' for row in canonical)
    assert catalogue['catalog_version'] == '0.10'
    metadata = json.loads((root / 'data/metadata.json').read_text(encoding='utf-8'))
    assert metadata['catalog_version'] == '0.10'
    changelog = catalogue['changelog']
    assert changelog == json.loads((root / 'data/changelog.json').read_text(encoding='utf-8'))
    assert changelog['current_version'] == '0.10' and changelog['version_scheme'] == 'catalog'
    expected = [f'0.{number}' for number in range(1, 11)]
    versions = [entry['version'] for entry in changelog['entries']]
    assert all(isinstance(version, str) for version in versions)
    assert Counter(versions) == Counter(expected), 'Exactly the ten historical catalogue versions are required.'
    assert all(entry.get('title') and entry.get('summary') and entry.get('changes') for entry in changelog['entries'])
    current = next(entry for entry in changelog['entries'] if entry['version'] == '0.10')
    assert current.get('addendum', {}).get('changes'), 'The maintenance addendum must be distinct from original V10.'
    assert 'data/changelog.json' in catalogue['canonicalFiles']
    return {
        'catalogue_version': '0.10',
        'all_measure_versions_are_exact_strings': True,
        'runtime_measure_count': len(measures),
        'canonical_measure_count': len(canonical),
        'historical_changelog_versions': expected,
        'changelog_entry_count': len(versions),
        'current_addendum_is_separate': True,
        'published_changelog_matches_canonical_object': True,
        'synthetic_versions_in_runtime_catalogue': False,
    }


def verify(root=ROOT):
    report = verify_v10(root, expected_release='10.1.0',
                       extra_static=('developer-controls.css', 'js/developer-filters.js',
                                     'data/canonical/changelog.json'),
                       extra_stylesheets=('developer-controls.css',),
                       validate_catalogue=verify_catalogue_version)
    report['catalogue_version_checks'] = report.pop('extension_checks')
    report['developer_assets_and_changelog_http_byte_verified'] = True
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--report', type=Path, help='Default: <root>/docs/qa/http-runtime-v10-1.json')
    args = parser.parse_args()
    report = verify(args.root)
    target = args.report or args.root / 'docs/qa/http-runtime-v10-1.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'http_checks'}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
