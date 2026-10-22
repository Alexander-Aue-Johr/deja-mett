/** Real 2021 rate selections must not turn optional bonuses into base rates. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {calculateCombination} from '../web/js/model.js';
const read=name=>JSON.parse(fs.readFileSync(new URL('../data/'+name,import.meta.url),'utf8'));
const relations=read('relations.json');
const mid=code=>'ni-2014-nib-aum-'+code.toLowerCase().replaceAll('.','-')+'-2021';
const measure=code=>read('measures/'+mid(code)+'.json');
const relation=id=>relations.find(r=>r.id===id);
const matrix=(a,b)=>relation('rel-ni-nib-2021-matrix-eler-'+a.toLowerCase()+'-2021-'+b.toLowerCase()+'-2021');
const payment=(code,suffix)=>measure(code).payments.find(p=>p.id.endsWith(suffix));

test('BV1 plus BV3 uses one area rate plus 115; the control-cost bonus cannot replace it',()=>{
  const r=matrix('BV3','BV1'),supplement=payment('BV3','-supplement');
  for(const p of measure('BV1').payments.filter(p=>p.kind==='variant')){
    assert.equal(calculateCombination(r,supplement,p).amount,p.amount+115);
  }
  assert.equal(calculateCombination(r,supplement,payment('BV1','-control')).kind,'unknown');
  assert.equal(measure('BV3').payments.some(p=>['base','variant'].includes(p.kind)),false);
});

test('AL5 accepts the BV1 arable/vegetable rate, never a grassland or permanent-crop rate',()=>{
  const r=matrix('AL5','BV1'),al=payment('AL5','-standard');
  assert.ok(al);
  for(const p of measure('BV1').payments.filter(p=>p.kind==='variant')){
    const result=calculateCombination(r,al,p);
    if(/-(arable|vegetables)$/.test(p.id))assert.equal(result.amount,61+p.amount);
    else assert.equal(result.kind,'unknown');
  }
});

test('BS6 uses its 635 area base and the BV1 arable rate; an optional UNB bonus is not a substitute',()=>{
  const r=matrix('BS6','BV1'),bs=measure('BS6').payments.find(p=>p.kind==='base');
  for(const p of measure('BV1').payments.filter(p=>p.kind==='variant')){
    const result=calculateCombination(r,bs,p);
    if(p.id.endsWith('-arable'))assert.equal(result.amount,635+p.amount);
    else assert.equal(result.kind,'unknown');
  }
  const bonus=measure('BS6').payments.find(p=>p.kind==='addon');
  assert.equal(calculateCombination(r,bonus,payment('BV1','maintenance-arable')).kind,'unknown');
});

test('AL2.2 and BS1.2 add their actual direct-parent base exactly once',()=>{
  const al=relation('rel-ni-nib-2021-al2-2-extends-al2-1');
  assert.equal(calculateCombination(al,payment('AL2.2','-supplement'),payment('AL2.1','-standard')).amount,120);
  assert.equal(calculateCombination(al,payment('AL2.2','-supplement'),payment('AL2.1','-organic')).amount,100);
  const bs=relation('rel-ni21-bs1-2-extends-bs1-1');
  assert.equal(calculateCombination(bs,payment('BS1.2','55-1'),payment('BS1.1','51-1')).amount,875);
  assert.equal(measure('BS1.2').payments.find(p=>p.kind==='cap').amount,975);
  for(const c of ['AL2','BS1','BS7'])assert.deepEqual(measure(c).payments,[]);
});
