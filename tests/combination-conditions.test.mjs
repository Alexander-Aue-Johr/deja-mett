import test from 'node:test';
import assert from 'node:assert/strict';
import {calculateCombination, pairState, relationLabel} from '../web/js/model.js';

// NiB-AUM water-combination matrix, January 2021: the asterisk limits both
// symbols to an FV-I.J agreement that excludes autumn tillage.
const conditionalExclusions = [
  {matrix_symbol:'-*', description:'AL2 / FV-I.J: Die Maßnahmen schließen sich gegenseitig aus, wenn die Freiwillige Vereinbarung Bodenbearbeitung im Herbst ausschließt.', combination:{mode:'not_determined', note:'Die Maßnahmen schließen sich gegenseitig aus, wenn die Freiwillige Vereinbarung Bodenbearbeitung im Herbst ausschließt.'}},
  {matrix_symbol:'DF*', description:'AL5 / FV-I.J: Doppelförderung liegt nur vor, wenn die Freiwillige Vereinbarung Bodenbearbeitung im Herbst ausschließt.', combination:{mode:'not_determined', note:'Doppelförderung liegt nur vor, wenn die Freiwillige Vereinbarung Bodenbearbeitung im Herbst ausschließt.'}},
].map(r=>({type:'incompatible', status:'documented', scope:'same_area', conditional:true, ...r}));
const base={id:'base',amount:75,currency:'EUR',unit:'ha',period:'year'};
const supplement={...base,id:'supplement',amount:45};

for(const relation of conditionalExclusions){
  test(`${relation.matrix_symbol}: source condition remains conditional in status, label and payment result`,()=>{
    assert.equal(pairState([relation]),'conditional');
    assert.equal(relationLabel(relation),'Bedingter Ausschluss');
    const result=calculateCombination(relation,base,supplement);
    assert.equal(result.kind,'conditional');
    assert.equal(result.condition,relation.combination.note);
    assert.ok(result.label.includes(relation.combination.note));
    assert.equal(Object.hasOwn(result,'amount'),false);
    assert.notEqual(result.kind,'blocked');
  });
}

test('An exclusion condition cannot become a grant or a total when a payment formula is present',()=>{
  const relation=conditionalExclusions[0];
  for(const combination of [{mode:'sum'},{mode:'explicit_total',total:120,unit:'ha',period:'year'}]){
    const result=calculateCombination({...relation,combination},base,supplement);
    assert.equal(result.kind,'conditional');
    assert.equal(result.condition,relation.description);
    assert.equal(Object.hasOwn(result,'amount'),false);
  }
});

test('Unconditional exclusion remains blocked; a conditional record does not erase it',()=>{
  for(const matrix_symbol of ['-','DF']){
    const relation={...conditionalExclusions[0],conditional:false,matrix_symbol};
    assert.equal(pairState([relation]),'no');
    assert.equal(pairState([conditionalExclusions[0],relation]),'no');
    assert.equal(relationLabel(relation),'Nicht kombinierbar');
    assert.equal(calculateCombination(relation,base,supplement).kind,'blocked');
  }
});

test('Coexisting permission and exclusion remain conditional, and missing rules stay unknown',()=>{
  const permission={type:'combinable',status:'documented',combination:{mode:'sum'}};
  assert.equal(pairState([permission,conditionalExclusions[0]]),'conditional');
  assert.equal(pairState([permission,{...conditionalExclusions[0],conditional:false}]),'conditional');
  assert.equal(pairState([permission]),'yes');
  assert.equal(pairState([{...permission,conditional:true}]),'conditional');
  assert.equal(pairState([]),'unknown');
  assert.equal(calculateCombination(permission,base,supplement).amount,120);
});

test('A conditional exclusion without a captured condition requests the source and never claims permission',()=>{
  const relation={type:'incompatible',status:'documented',conditional:true};
  assert.equal(pairState([relation]),'conditional');
  const result=calculateCombination(relation,base,supplement);
  assert.equal(result.kind,'conditional');
  assert.match(result.label,/Quellenbedingung prüfen/);
  assert.equal(Object.hasOwn(result,'amount'),false);
});
