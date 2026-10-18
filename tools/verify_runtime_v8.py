#!/usr/bin/env python3
"""Exercise the real starter and HTTP delivery, including V8 modules and index."""
import json
from pathlib import Path
from verify_runtime_v5 import verify

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    report = verify(ROOT, extra_static_files=(
        'js/pdf-viewer.js', 'js/pdf-highlight-index.js', 'js/requirement-lifecycle.js',
        'js/filter-model.js', 'js/classification-model.js', 'js/csv-export.js',
        'data/canonical/classification_assertions.json',
    ))
    assert report['release'] == '8.0.0', report['release']
    delivered = next(c for c in report['http_checks'] if c['path'] == 'data/canonical/classification_assertions.json')
    assert delivered['bytes'] == (ROOT / 'data/classification_assertions.json').stat().st_size
    report['new_classification_index_http_delivered'] = True
    target = ROOT / 'docs/qa/http-runtime-v8.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='http_checks'}, ensure_ascii=False, indent=2))
