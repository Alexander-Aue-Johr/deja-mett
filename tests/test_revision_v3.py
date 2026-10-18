"""Independent release checks for review coverage and repaired source context.

These checks read the integrated canonical data, rather than re-running either
review author or the mutation script. They deliberately follow both direct
source references and fact-anchor ancestry after PDF anchors are regenerated.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


REED_PAIRS = [
    ('req-dbbe813c179012d9', 'req-439cd3f0ebb5bc70', False),
    ('req-533685d4ad4b1e73', 'req-2a9332c23f14cefe', False),
    ('req-404af6b6241afcf2', 'req-2f8cdd6cc764d9de', True),
    ('req-2c6ee9923175691e', 'req-bf6545cbe5d27408', True),
]

APPLICANT_PREFIXES = {
    'Antragsberechtigt sind:': [
        'req-b8e38b4f28027987', 'req-7ba7aaaba5c38d8d',
        'req-a96ecf1b4c5b6a5c', 'req-c61d8c17b88d680d',
        'req-d65f98dddb82a634', 'req-89f5cc09c0665484',
    ],
    '2. Wer kann Antrag stellen?': [
        'req-0eebb997fdfd3e37', 'req-2f55a8c005118c23',
        'req-f3457dd2a3a52c7d', 'req-8fe8bcd39a8f5e9f', 'req-e5380536da38007b',
    ],
    '2. Wer kann am Bayerischen Vertragsnaturschutzprogramm teilnehmen?': [
        'req-90ca0ffb03baebb7', 'req-d3fea71c02148d51', 'req-4473dd616954caf4',
        'req-6743c23b928519e6', 'req-9f3ac7be8c296734',
    ],
    'Förderkriterium ist, dass': [
        'req-f51fd22f103d395c', 'req-34b3acb45b33fb9d',
        'req-89b1dc470133d096', 'req-c2d6186fa1d3bb1c',
        'req-b6e7350a4762de16', 'req-7f0a0e3517978f72',
    ],
    'Voraussetzungen für die Gewährung der Förderung sind, dass': [
        'req-111eb903ca727ddc', 'req-c1a5da5ef743cc3e',
        'req-a29cce4be6801629', 'req-104fe76c14c6df3e',
        'req-444fa9e296885c3f', 'req-c6cebd1c376d4b7f',
    ],
}


class RevisionV3Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = read('data/requirements.json')
        cls.by_req = {r['id']: r for r in cls.requirements}
        cls.annotations = read('data/annotations.json')
        cls.by_ann = {a['id']: a for a in cls.annotations}
        cls.measures = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'data/measures').glob('*.json'))]
        cls.by_measure = {m['id']: m for m in cls.measures}
        cls.review = read('docs/REVIEW_V3.json')
        cls.entries = {e['requirement_id']: e for e in cls.review['entries']}
        cls.repairs = read('docs/CONTEXT_REPAIRS_V3.json')
        cls.retired = cls.repairs['retired']
        cls.fact_requirement = {f['id']: r['id'] for r in cls.requirements
                                for f in r.get('structured', {}).get('facts', [])}

    @classmethod
    def source_closure(cls, refs):
        found=set()
        pending=list(refs)
        while pending:
            ref=pending.pop()
            if ref in found:
                continue
            found.add(ref)
            if ref in cls.by_ann:
                pending.extend(cls.by_ann[ref].get('parent_source_refs', []))
        return found

    def test_all_1191_review_inputs_are_traceable_after_retirement(self):
        self.assertEqual(self.review['input_requirement_count'], 1191)
        self.assertEqual(len(self.review['entries']), 1191)
        self.assertEqual(len(self.entries), 1191)
        self.assertFalse(set(self.by_req) & set(self.retired))
        self.assertEqual(set(self.entries) - set(self.by_req), set(self.retired))
        for rid, entry in self.entries.items():
            with self.subTest(requirement=rid):
                self.assertRegex(entry['input_sha256'], r'^[0-9a-f]{64}$')
                if rid in self.by_req:
                    req=self.by_req[rid]
                    self.assertEqual(req['review']['input_sha256'], entry['input_sha256'])
                    known={sha(req['text'])}
                    known.update(rev['original_sha256'] for rev in req.get('source_revisions', []))
                    self.assertIn(entry['input_sha256'], known)
                else:
                    retired=self.retired[rid]
                    self.assertEqual(retired['review']['input_sha256'], entry['input_sha256'])
                    self.assertEqual(sha(retired['text']), entry['input_sha256'])
                    self.assertTrue(retired['target_requirement_ids'])
                    self.assertTrue(set(retired['target_requirement_ids']) <= set(self.by_req))
                    self.assertTrue(retired['reason'])

    def test_no_fact_free_requirement_is_unreviewed(self):
        for req in self.requirements:
            with self.subTest(requirement=req['id']):
                facts=req.get('structured', {}).get('facts', [])
                review=req.get('review', {})
                if not facts:
                    self.assertIn(review.get('status'), {'reviewed_no_fact', 'reviewed_context', 'reviewed_ambiguous'})
                    self.assertTrue(review.get('method'))
                    self.assertTrue(review.get('reviewed_at'))
                    self.assertGreater(len(review.get('reason', '')), 20)
                if review.get('status') == 'reviewed_context':
                    self.assertEqual(req.get('role'), 'source_context')
                    self.assertFalse(facts)
                if review.get('status') == 'reviewed_structured':
                    self.assertTrue(facts)

    def test_context_changes_preserve_complete_original_text_hash_chains(self):
        edits=defaultdict(list)
        for edit in self.repairs['edits']:
            edits[edit['requirement_id']].append(edit)
        self.assertGreaterEqual(len(self.repairs['edits']), 94)
        for rid, changes in edits.items():
            with self.subTest(requirement=rid):
                req=self.by_req[rid]
                revisions=req.get('source_revisions', [])
                self.assertEqual(len(revisions), len(changes))
                for index, (change, revision) in enumerate(zip(changes, revisions)):
                    self.assertEqual(sha(revision['original_text']), revision['original_sha256'])
                    self.assertEqual(change['original_sha256'], revision['original_sha256'])
                    next_text=revisions[index+1]['original_text'] if index+1 < len(revisions) else req['text']
                    self.assertEqual(change['new_sha256'], sha(next_text))
                    self.assertTrue(revision['source_refs'])
                    self.assertTrue(revision['source_segments'])

    def test_vnp_applicant_and_criterion_prefixes_keep_both_sources(self):
        for prefix, req_ids in APPLICANT_PREFIXES.items():
            for rid in req_ids:
                with self.subTest(requirement=rid):
                    req=self.by_req[rid]
                    self.assertTrue(req['text'].startswith(prefix+' '))
                    self.assertGreater(len(set(req['source_refs'])), 1)
                    self.assertNotEqual(req.get('role'), 'source_context')
                    matching=[p for p in req.get('context_prefixes', []) if p['text']==prefix]
                    self.assertEqual(len(matching), 1)
                    refs=set(matching[0]['source_refs'])
                    self.assertTrue(refs <= set(req['source_refs']))
                    body_refs={ref for s in req['source_segments'] if s.get('role')!='context' for ref in s['source_refs']}
                    self.assertTrue(body_refs-refs)
                    self.assertTrue(any(s.get('role')=='context' and req['text'][s['start']:s['end']]==prefix
                                        for s in req['source_segments']))
        self.assertIn('Alm- und Weidegenossenschaften', self.by_req['req-b8e38b4f28027987']['text'])
        self.assertNotIn('Almund', self.by_req['req-b8e38b4f28027987']['text'])

    def test_fact_anchors_inherit_the_repaired_introductory_context(self):
        for req in self.requirements:
            prefixes=req.get('context_prefixes', [])
            if not prefixes:
                continue
            required={ref for p in prefixes for ref in p['source_refs']}
            for item in req.get('structured', {}).get('facts', [])+req.get('structured', {}).get('rules', []):
                with self.subTest(requirement=req['id'], item=item['id']):
                    ev=item['evidence']
                    inherited=self.source_closure(ev['source_refs'])
                    self.assertTrue(required <= inherited, (required-inherited, ev))

    def test_verified_list_context_groups_are_all_connected(self):
        groups=read('tools/context_groups_v3.json')
        self.assertEqual(len(groups), 14)
        for group in groups:
            for rid in group['member_requirement_ids']:
                with self.subTest(requirement=rid):
                    req=self.by_req[rid]
                    self.assertTrue(any(p['original_requirement_id']==group['context_requirement_id']
                                        for p in req.get('context_prefixes', [])))
                    self.assertGreaterEqual(len(req['source_refs']), 2)

    def test_question_headings_are_not_standalone_obligations(self):
        pure=re.compile(r'\s*(?:\d+(?:\.\d+)*[.)]?\s*)?Wer kann [^?]+\?\s*(?:Antragsberechtigt sind:\s*)?')
        for req in self.requirements:
            if pure.fullmatch(req['text']):
                self.assertEqual(req.get('role'), 'source_context', req['id'])
        for rid in ['req-cd0ec7c92ea64525', 'req-e4a3c3abcd2351ea',
                    'req-b6574fd78eddec6a', 'req-11f88d54f167a600']:
            self.assertNotIn(rid, self.by_req)
            self.assertIn(rid, self.retired)

    def test_four_reed_continuations_form_scoped_alternative_permissions(self):
        for head, tail, sectionwise in REED_PAIRS:
            with self.subTest(requirement=head):
                req=self.by_req[head]
                self.assertNotIn(tail, self.by_req)
                self.assertEqual(self.retired[tail]['target_requirement_ids'], [head])
                self.assertRegex(req['text'], r'vor dem 01\.03\. und nach dem 30\.09\. eines Jahres')
                self.assertEqual('abschnittweise' in req['text'], sectionwise)
                self.assertGreaterEqual(len(req['source_refs']), 2)
                self.assertTrue(set(self.retired[tail]['source_refs']) <= self.source_closure(req['source_refs']))
                facts=req['structured']['facts']
                dates=[f for f in facts if f['kind']=='date']
                actions=[f for f in facts if f['kind']=='action']
                self.assertEqual({(f['operator'], f['value']) for f in dates}, {('lt','03-01'), ('gt','09-30')})
                self.assertEqual(len(actions), 1)
                self.assertEqual((actions[0]['operator'], actions[0]['modality']), ('permitted','permission'))
                self.assertEqual('abschnittweise' in actions[0]['subject']['label'], sectionwise)
                rules=req['structured']['rules']
                self.assertEqual(len(rules), 1)
                rule=rules[0]
                self.assertEqual((rule['kind'], rule['condition']['op']), ('if','any'))
                self.assertEqual({n['fact_id'] for n in rule['condition']['args']}, {f['id'] for f in dates})
                self.assertEqual(rule['then']['fact_id'], actions[0]['id'])
                self.assertFalse(any(f['operator']=='required' for f in facts))
                self.assertEqual({c['fact_id'] for c in req['constraints']}, {f['id'] for f in dates})
                self.assertTrue(all(rule['id'] in c.get('condition_rule_ids', []) for c in req['constraints']))

    def test_q07_fragment_is_removed_and_g28_retains_the_complete_nc_list(self):
        bad='req-7c833d96ba818721'
        good='req-dc6e7a34d37719cd'
        self.assertNotIn(bad, self.by_req)
        self.assertEqual(self.retired[bad]['target_requirement_ids'], [good])
        self.assertIn(good, self.by_measure['by-2023-g28']['requirement_ids'])
        self.assertNotIn(good, self.by_measure['by-2023-q07']['requirement_ids'])
        text=self.by_req[good]['text']
        self.assertRegex(text, r'Förderfähige NC: 441, 442, 451, 452, 454, 458, 592, 822, 958\.')
        owner_measures={o['measure_id'] for o in self.by_ann['a-bb554b861c9bbde1']['owners']
                        if o.get('kind')=='requirement'}
        self.assertIn('by-2023-g28', owner_measures)
        self.assertNotIn('by-2023-q07', owner_measures)

    def test_k88_missing_first_line_and_distinct_cc_water_classes_are_preserved(self):
        k88=self.by_req['req-dcf13c29b89254f8']
        self.assertTrue(k88['text'].startswith('Fördervoraussetzung ist die Anlage von Struktur- und Landschaftselementen'))
        refs=k88['context_prefixes'][0]['source_refs']
        self.assertTrue(any(self.by_ann[ref].get('locator_status')=='verified_original_pdf_line' for ref in refs))
        classes=self.by_req['req-e55c76ed40db291d']
        self.assertIn('CCWasser1 und CCWasser2', classes['text'])
        self.assertNotIn('CC und CC', classes['text'])
        category=next(f for f in classes['structured']['facts'] if f['kind']=='category')
        self.assertEqual(category['value'], ['CCWasser1','CCWasser2'])
        texts=[run['text'] for ref in classes['source_refs'] for run in self.by_ann[ref].get('text_runs', [])]
        self.assertIn('Wasser1', texts)
        self.assertIn('Wasser2', texts)

    def test_retired_ids_are_absent_from_measure_and_annotation_ownership(self):
        for measure in self.measures:
            self.assertFalse(set(measure['requirement_ids']) & set(self.retired), measure['id'])
            self.assertTrue(set(measure['requirement_ids']) <= set(self.by_req), measure['id'])
        for ann in self.annotations:
            for owner in ann.get('owners', []):
                rid=owner.get('field_id')
                self.assertNotIn(rid, self.retired, ann['id'])
                if owner.get('kind')=='requirement':
                    self.assertIn(rid, self.by_req, ann['id'])
                    self.assertIn(rid, self.by_measure[owner['measure_id']]['requirement_ids'], ann['id'])
                elif owner.get('kind')=='structured_fact':
                    self.assertIn(rid, self.fact_requirement, ann['id'])
                    self.assertIn(self.fact_requirement[rid], self.by_measure[owner['measure_id']]['requirement_ids'], ann['id'])

    def test_every_integrated_fact_and_rule_keeps_an_exact_source_slice(self):
        all_facts=[]
        for req in self.requirements:
            structured=req.get('structured', {})
            facts=structured.get('facts', [])
            all_facts.extend(f['id'] for f in facts)
            fact_ids={f['id'] for f in facts}
            def check_ast(node):
                self.assertIn(node['op'], {'fact','all','any','not'})
                if node['op']=='fact':
                    self.assertIn(node['fact_id'], fact_ids)
                elif node['op']=='not':
                    check_ast(node['arg'])
                else:
                    self.assertTrue(node['args'])
                    for child in node['args']:
                        check_ast(child)
            for item in facts+structured.get('rules', []):
                with self.subTest(requirement=req['id'], item=item['id']):
                    ev=item['evidence']
                    span=ev['source_span']
                    self.assertTrue(0 <= span['start'] < span['end'] <= len(req['text']))
                    self.assertEqual(ev['quote'], req['text'][span['start']:span['end']])
                    self.assertTrue(ev['source_refs'])
                    self.assertTrue(set(ev['source_refs']) <= set(self.by_ann))
            for rule in structured.get('rules', []):
                for field in ['body','condition','then','exception']:
                    if rule.get(field):
                        check_ast(rule[field])
                for node in rule.get('args', []):
                    check_ast(node)
        self.assertEqual(len(all_facts), len(set(all_facts)))

    def test_browser_catalogue_contains_the_integrated_records(self):
        catalog=read('web/data/catalog.json')
        self.assertEqual(catalog['requirements'], self.requirements)
        self.assertEqual(catalog['annotations'], self.annotations)
        by_measure={m['id']: m for m in catalog['measures']}
        self.assertEqual(by_measure, self.by_measure)

    @unittest.skipUnless(shutil.which('node'), 'Node.js is optional and required only for JavaScript integration checks')
    def test_actual_js_semantics_and_numeric_filters_respect_seasonal_alternatives(self):
        script=r'''
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {valueSatisfies,matchingRequirements} from './web/js/model.js';
import {factText,structuredRuleText,evaluateAst} from './web/js/semantics.js';
const rows=JSON.parse(fs.readFileSync('data/requirements.json','utf8'));
const byId=new Map(rows.map(r=>[r.id,r]));
const heads=['req-dbbe813c179012d9','req-533685d4ad4b1e73','req-404af6b6241afcf2','req-2c6ee9923175691e'];
const dates=[['2026-02-28',true],['2026-03-01',false],['2026-07-15',false],['2026-09-30',false],['2026-10-01',true],['2027-01-15',true]];
for(const id of heads){
  const r=byId.get(id),rule=r.structured.rules[0];
  for(const [date,expected] of dates){
    const inputs=Object.fromEntries(r.structured.facts.filter(f=>f.kind==='date').map(f=>[f.id,valueSatisfies(f,date,'date')]));
    assert.equal(evaluateAst(rule.condition,inputs),expected,`${id} ${date}: AST`);
    assert.equal(matchingRequirements({code:'',requirements:[r]},{dimension:'date',unit:'date',value:date}).length,expected?1:0,`${id} ${date}: search`);
  }
}
for(const r of rows){
 for(const f of r.structured?.facts||[])assert.doesNotMatch(factText(f,{structured:r.structured}),/undefined|NaN|\[object Object\]/,r.id);
 for(const rule of r.structured?.rules||[])assert.doesNotMatch(structuredRuleText(rule,r.structured),/Unaufgelöster Faktenverweis|undefined|NaN|\[object Object\]/,r.id);
}
const q=byId.get('req-ba2a19a0dff86112');
assert.equal(matchingRequirements({code:'',requirements:[q]},{dimension:'soil_quality',unit:'EMZ',value:3999}).length,0);
assert.equal(matchingRequirements({code:'',requirements:[q]},{dimension:'soil_quality',unit:'EMZ',value:4000}).length,1);
const cost=byId.get('req-4f461c1653d5a320').structured.facts[0];
assert.equal(cost.kind,'category');assert.equal(cost.modality,'definition');
console.log(JSON.stringify({seasonalCases:heads.length*dates.length,renderedFacts:rows.reduce((n,r)=>n+(r.structured?.facts||[]).length,0)}));
'''
        result=subprocess.run(['node','--input-type=module','-e',script],cwd=ROOT,text=True,capture_output=True,check=False)
        self.assertEqual(result.returncode, 0, result.stdout+'\n'+result.stderr)
        output=json.loads(result.stdout)
        self.assertEqual(output['seasonalCases'],24)
        self.assertEqual(output['renderedFacts'],len(self.fact_requirement))


if __name__=='__main__':
    unittest.main()
