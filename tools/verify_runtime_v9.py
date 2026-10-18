#!/usr/bin/env python3
"""Check the V9 starter and HTTP delivery, also from an extracted release ZIP.

Uses the existing real-process runtime checks; it does not claim a native
browser or a Windows execution environment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from verify_runtime_v5 import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    report = verify(root, extra_static_files=(
        'js/pdf-viewer.js', 'js/pdf-highlight-index.js', 'js/requirement-lifecycle.js',
        'js/filter-model.js', 'js/classification-model.js', 'js/csv-export.js',
        'data/canonical/classification_assertions.json',
    ))
    assert report['release'] == '9.0.0', report['release']
    delivered = next(item for item in report['http_checks']
                     if item['path'] == 'data/canonical/classification_assertions.json')
    assert delivered['bytes'] == (root / 'data/classification_assertions.json').stat().st_size
    report['classification_index_http_delivered'] = True
    report['canonical_requirements_sha256'] = hashlib.sha256(
        (root / 'data/requirements.json').read_bytes()).hexdigest()
    report['classification_index_sha256'] = hashlib.sha256(
        (root / 'data/classification_assertions.json').read_bytes()).hexdigest()
    target = args.report or root / 'docs/qa/http-runtime-v9.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'http_checks'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
