import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {
  calculateCombination,
  mainPayments,
  measureHasRegion,
  pairState,
  paymentSummary,
} from '../web/js/model.js';

const relations = JSON.parse(readFileSync(new URL('../data/relations.json', import.meta.url), 'utf8'));

function measure(code) {
  return JSON.parse(readFileSync(
    new URL(`../data/measures/hh-2023-aukm-${code}-2026.json`, import.meta.url), 'utf8'));
}

function payment(code, number) {
  return measure(code).payments.find(item => item.id === `pay-hh-${code}-${number}-2026`);
}

function matrix(left, right) {
  const relation = relations.find(item => item.id === `rel-hh-aukm-matrix-${left}-${right}`);
  assert.ok(relation, `${left}/${right}: source matrix relation is required`);
  return relation;
}

test('Hamburg records using the shared NI PDFs remain Hamburg-only in region filters', () => {
  for (const code of ['bv1', 'an2', 'an3', 'an8', 'bf1', 'bf2', 'bk1', 'gn5']) {
    assert.equal(measureHasRegion(measure(code), 'HH'), true, code);
    assert.equal(measureHasRegion(measure(code), 'NI'), false, code);
    assert.equal(measureHasRegion(measure(code), 'HB'), false, code);
  }
});

test('BV1 and BF1 use only the higher eligible organic rate, without adding both rates', () => {
  const relation = matrix('bv1', 'bf1');
  const result = calculateCombination(relation, payment('bv1', 5), payment('bf1', 2));
  assert.equal(result.kind, 'value');
  assert.equal(result.amount, 1320);
  assert.equal(result.unit, 'ha');
  assert.equal(result.period, 'year');
  assert.equal(pairState([relation]), 'conditional');
});

test('The higher-rate rule rejects conventional alternatives, BV1 grassland and BF2 supplements', () => {
  assert.equal(calculateCombination(matrix('bv1', 'bf1'), payment('bv1', 5), payment('bf1', 1)).kind, 'unknown');
  assert.equal(calculateCombination(matrix('bv1', 'bf1'), payment('bv1', 6), payment('bf1', 2)).kind, 'unknown');
  assert.equal(calculateCombination(matrix('bv1', 'bf2'), payment('bv1', 5), payment('bf2', 5)).kind, 'unknown');
});

test('AN8 keeps its two organic management alternatives separate in BV1 combinations', () => {
  const relation = matrix('bv1', 'an8');
  assert.equal(calculateCombination(relation, payment('bv1', 5), payment('an8', 2)).amount, 1165);
  assert.equal(calculateCombination(relation, payment('bv1', 5), payment('an8', 4)).amount, 1341);
  assert.equal(calculateCombination(relation, payment('bv1', 5), payment('an8', 1)).kind, 'unknown');
});

test('Explicit BK1 additional payment uses its organic rate and the matching BV1 grassland rate', () => {
  const relation = matrix('bv1', 'bk1');
  assert.equal(calculateCombination(relation, payment('bv1', 2), payment('bk1', 2)).amount, 1045);
  assert.equal(calculateCombination(relation, payment('bv1', 6), payment('bk1', 2)).amount, 720);
  assert.equal(calculateCombination(relation, payment('bv1', 6), payment('bk1', 1)).kind, 'unknown');
  assert.equal(calculateCombination(relation, payment('bv1', 1), payment('bk1', 2)).kind, 'unknown');
});

test('A simple plus and a non-quantified ÖR deduction do not manufacture a total payment', () => {
  const example = {id: 'external-oer5', amount: 240, currency: 'EUR', unit: 'ha', period: 'year'};
  assert.equal(calculateCombination(matrix('bv1', 'an2'), payment('bv1', 5), payment('an2', 1)).kind, 'unknown');
  assert.equal(calculateCombination(matrix('gn5', 'oer5'), measure('gn5').payments[0], example).kind, 'unknown');
});

test('AN3 and GN5 remain excluded on the same area despite both combining with BK1', () => {
  const relation = matrix('an3', 'gn5');
  assert.equal(relation.scope, 'same_area');
  assert.equal(pairState([relation]), 'no');
  assert.equal(calculateCombination(relation, measure('an3').payments[0], measure('gn5').payments[0]).kind, 'blocked');
  assert.equal(matrix('an3', 'bk1').type, 'combinable');
  assert.equal(matrix('bk1', 'gn5').type, 'combinable');
});

test('The unresolved BV1/ÖR1d source difference cannot produce a numeric grant', () => {
  const relation = matrix('bv1', 'oer1d');
  assert.equal(relation.conflict_group, 'conflict-hh-aukm-bv1-oer1d');
  assert.match(relation.combination.note, /Quellenabweichung/);
  assert.equal(pairState([relation]), 'conditional');
  const example = {id: 'external-oer1d', amount: 900, currency: 'EUR', unit: 'ha', period: 'year'};
  assert.equal(calculateCombination(relation, payment('bv1', 6), example).kind, 'unknown');
});

test('Hamburg EA excludes simultaneous AUKM or VNS payment on the same area, not the whole farm', () => {
  const exclusions = relations.filter(item => item.id.startsWith('rel-hh-ea-aukm-exclusion-'));
  assert.equal(exclusions.length, 9);
  for (const relation of exclusions) {
    assert.equal(relation.scope, 'same_area');
    assert.equal(pairState([relation]), 'no');
    assert.equal(calculateCombination(relation, null, null).kind, 'blocked');
  }
  assert.equal(exclusions.some(item => item.to === 'hh-2023-sommerweide-milchkuehe-2025'), false);
});

test('VNS premium filters see the four full contract rates, excluding bonuses and Natura components', () => {
  const vns = JSON.parse(readFileSync(
    new URL('../data/measures/hh-2023-vns-2024.json', import.meta.url), 'utf8'));
  assert.deepEqual(mainPayments(vns).map(item => item.amount).sort((a, b) => a - b),
    [440.17, 512.66, 521.75, 637.31]);
  assert.equal(vns.payments.filter(item => item.kind === 'addon').length, 4);
  assert.deepEqual(paymentSummary(vns), ['440,17–637,31 € / ha / Jahr']);
});
