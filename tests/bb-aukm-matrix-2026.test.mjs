import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {calculateCombination, pairState} from '../web/js/model.js';

const relations = JSON.parse(readFileSync(new URL('../data/relations.json', import.meta.url), 'utf8'))
  .filter(relation => relation.id.startsWith('rel-bb-matrix-2026-'));
const firstPayment = {id: 'first', amount: 100, currency: 'EUR', unit: 'ha', period: 'year'};
const secondPayment = {...firstPayment, id: 'second', amount: 200};

test('Brandenburg positive matrix symbols do not calculate a total even with matching payment bases', () => {
  const positives = relations.filter(relation => relation.type === 'combinable');
  assert.ok(positives.length > 0);
  for (const relation of positives) {
    assert.equal(pairState([relation]), 'conditional', relation.id);
    const result = calculateCombination(relation, firstPayment, secondPayment);
    assert.equal(result.kind, 'unknown', relation.id);
    assert.equal(Object.hasOwn(result, 'amount'), false, relation.id);
  }
});

test('Brandenburg blank cells do not become a whole-programme or whole-farm rejection', () => {
  const exclusions = relations.filter(relation => relation.type === 'incompatible');
  assert.ok(exclusions.length > 0);
  for (const relation of exclusions) {
    assert.equal(relation.scope, 'same_area');
    assert.equal(pairState([relation]), 'conditional', relation.id);
    const result = calculateCombination(relation, firstPayment, secondPayment);
    assert.equal(result.kind, 'conditional', relation.id);
    assert.equal(Object.hasOwn(result, 'amount'), false, relation.id);
  }
});

test('Brandenburg triangle marker does not automatically select the higher payment', () => {
  const triangles = relations.filter(relation => relation.matrix_symbol === '▲');
  assert.equal(triangles.length, 2);
  for (const relation of triangles) {
    assert.match(relation.eligibility_conditions[0].condition, /Beide Verpflichtungen/);
    assert.match(relation.eligibility_conditions[0].condition, /beantragen/);
    const result = calculateCombination(relation, firstPayment, secondPayment);
    assert.equal(result.kind, 'unknown');
    assert.equal(Object.hasOwn(result, 'amount'), false);
  }
});

test('3216 and ÖR 5 remain conditional after the transition phase with no calculated payment', () => {
  const relation = relations.find(record => record.matrix_symbol === 'x2)');
  assert.ok(relation);
  assert.deepEqual(relation.eligibility_conditions[0].from_bindings, ['3216']);
  assert.deepEqual(relation.eligibility_conditions[0].target_bindings, ['ÖR5']);
  assert.match(relation.eligibility_conditions[0].condition, /nach der Übergangsphase/);
  assert.equal(pairState([relation]), 'conditional');
  assert.equal(calculateCombination(relation, firstPayment, secondPayment).kind, 'unknown');
});
