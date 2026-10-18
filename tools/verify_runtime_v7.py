#!/usr/bin/env python3
"""Exercise the actual starter and HTTP delivery including the V7 filter module."""
import json
from pathlib import Path
from verify_runtime_v5 import verify

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    report = verify(ROOT, extra_static_files=(
        'js/pdf-viewer.js', 'js/pdf-highlight-index.js', 'js/requirement-lifecycle.js',
        'js/filter-model.js',
    ))
    assert report['release'] == '7.0.0', report['release']
    target = ROOT / 'docs/qa/http-runtime-v7.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='http_checks'}, ensure_ascii=False, indent=2))
