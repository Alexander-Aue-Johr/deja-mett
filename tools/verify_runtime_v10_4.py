#!/usr/bin/env python3
"""Verify real server delivery separately from the native renderer fixture."""
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.verify_runtime_v10 import verify
from tools.verify_runtime_v10_1 import verify_catalogue_version
from tools.verify_runtime_v10_3 import verify_secure

def run(root,secure=True):
    result=verify(root,expected_release='10.4.0',extra_static=('taxonomy.css','developer-controls.css','js/taxonomy-model.js','js/taxonomy-dialog.js','data/canonical/taxonomies.json','data/canonical/changelog.json'),extra_stylesheets=('taxonomy.css','developer-controls.css'),validate_catalogue=verify_catalogue_version)
    if secure:result['secure_deployment_checks']=verify_secure(root)
    result['renderer_fixture_report']='docs/qa/native-v10_4/results.json'
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--report',type=Path);p.add_argument('--http-only',action='store_true');a=p.parse_args()
    d=run(a.root.resolve(),not a.http_only);target=a.report or a.root/'docs/qa/http-https-runtime-v10_4.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'result':d['result'],'canonical_files':d['canonical_files_byte_verified'],'requests':len(d['http_checks'])}))
