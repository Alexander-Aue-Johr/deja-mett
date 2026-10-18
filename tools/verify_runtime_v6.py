#!/usr/bin/env python3
"""Run the existing real starter/HTTP checks with the V6 browser modules."""
import json
from pathlib import Path
from verify_runtime_v5 import verify

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    report = verify(ROOT, extra_static_files=('js/pdf-viewer.js', 'js/pdf-highlight-index.js', 'js/requirement-lifecycle.js'))
    assert report['release'] == '6.0.0', report['release']
    path = ROOT / 'docs/qa/http-runtime-v6.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'http_checks'}, ensure_ascii=False, indent=2))
