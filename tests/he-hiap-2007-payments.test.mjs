import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {mainPayments, paymentSummary, paymentText, convertUnit, calculateCombination} from '../web/js/model.js';

const read = name => JSON.parse(readFileSync(new URL('../data/' + name, import.meta.url), 'utf8'));

test('HIAP B1 control supplement and holding cap do not become the area-rate range', () => {
  const m = read('measures/he-2007-hiap-b1-2007.json');
  const addon = m.payments.find(p => p.id === 'pay-he-hiap-2007-b1-control');
  const cap = m.payments.find(p => p.id === 'pay-he-hiap-2007-b1-control-cap');
  assert.equal(paymentText(addon), '35 € / ha / Jahr');
  assert.equal(paymentText(cap), '530 € / Betrieb / Jahr');
  assert.equal(mainPayments(m).length, 6);
  assert.deepEqual(paymentSummary(m), ['120–560 € / ha / Jahr']);
  assert.equal(convertUnit(530, 'operation', 'ha'), null);
});

test('HIAP scope conflict cannot silently add B2 and the B3 special-mixture premium', () => {
  const relations = read('relations.json');
  const b2 = read('measures/he-2007-hiap-b2-2007.json').payments.find(p => p.amount === 70);
  const b3 = read('measures/he-2007-hiap-b3-2007.json').payments.find(p => p.amount === 372);
  const main = relations.find(r => r.id === 'rel-he-hiap07-b2-b3-special-same-plot');
  const matrix = relations.find(r => r.id === 'rel-he-hiap07-b2-b3-special');
  const result = calculateCombination(main, b2, b3);
  assert.equal(result.amount, 372);
  assert.notEqual(calculateCombination(matrix, b2, b3).amount, 442);
});

test('HIAP matrix sums only the named B3 and B5 payment variants', () => {
  const relations = read('relations.json');
  const payment = (code, suffix) => read(`measures/he-2007-hiap-${code}-2007.json`).payments
    .find(p => p.id === `pay-he-hiap-2007-${code}-${suffix}`);
  const nsl = relations.find(r => r.id === 'rel-he-hiap07-b1-b5-nsl');
  const organicGrass = payment('b1', 'grass');
  assert.equal(calculateCombination(nsl, organicGrass, payment('b5', 'nsl-first-use-1')).amount, 185);
  assert.equal(calculateCombination(nsl, organicGrass, payment('b5', 'grazing')).kind, 'unknown');
  assert.equal(calculateCombination(nsl, organicGrass, payment('b5', 'mowing')).kind, 'unknown');

  const sameCrop = relations.find(r => r.id === 'rel-he-hiap07-b2-b3-same');
  const winterCover = payment('b2', 'other');
  assert.equal(calculateCombination(sameCrop, winterCover, payment('b3', 'same-crop')).amount, 522);
  assert.equal(calculateCombination(sameCrop, winterCover, payment('b3', 'mixture')).kind, 'unknown');
  assert.equal(calculateCombination(sameCrop, winterCover, payment('b3', 'flowers')).kind, 'unknown');

  const flowersExcluded = relations.find(r => r.id === 'rel-he-hiap07-b2-b3-flowers');
  assert.equal(calculateCombination(flowersExcluded, winterCover, payment('b3', 'flowers')).kind, 'blocked');
  assert.equal(calculateCombination(flowersExcluded, winterCover, payment('b3', 'same-crop')).kind, 'unknown');
  assert.equal(calculateCombination(flowersExcluded, null, null).kind, 'blocked');
});

test('HIAP B1 plus B2 uses the winter-cover rate for organic holdings', () => {
  const relation = read('relations.json').find(r => r.id === 'rel-he-hiap07-b1-b2');
  const b1 = read('measures/he-2007-hiap-b1-2007.json').payments.find(p => p.id === 'pay-he-hiap-2007-b1-arable');
  const b2 = read('measures/he-2007-hiap-b2-2007.json').payments;
  assert.equal(calculateCombination(relation, b1, b2.find(p => p.id === 'pay-he-hiap-2007-b2-organic')).amount, 205);
  assert.equal(calculateCombination(relation, b1, b2.find(p => p.id === 'pay-he-hiap-2007-b2-other')).kind, 'unknown');
});

test('Payment scope guards precede exclusions and explicit totals without relaxing unselected exclusions', () => {
  const p = {id:'allowed-a', amount:100, currency:'EUR', unit:'ha', period:'year', kind:'base'};
  const q = {...p, id:'allowed-b', amount:50};
  const outside = {...q, id:'outside'};
  const excluded = {type:'incompatible', status:'documented', combination:{mode:'not_determined', payment_ids:[p.id,q.id]}};
  assert.equal(calculateCombination(excluded, p, q).kind, 'blocked');
  assert.equal(calculateCombination(excluded, p, outside).kind, 'unknown');
  assert.equal(calculateCombination(excluded, null, null).kind, 'blocked');
  const fixed = {type:'combinable', status:'documented', combination:{mode:'explicit_total', total:130, unit:'EUR/ha', period:'year', payment_ids:[p.id,q.id]}};
  assert.equal(calculateCombination(fixed, p, q).amount, 130);
  assert.equal(calculateCombination(fixed, p, outside).kind, 'unknown');
});

test('AGZ ceilings retain their known maximum without an individual-amount label', () => {
  const m = read('measures/he-2007-agz-2007.json');
  const caps = m.payments.filter(p => p.kind === 'cap');
  assert.equal(caps.length, 4);
  for (const cap of caps) {
    assert.equal(cap.amount, null);
    assert.ok(cap.amount_max > 0);
    assert.match(paymentText(cap), /^Bis zu /);
    assert.doesNotMatch(paymentText(cap), /Einzelfallbetrag/);
  }
  assert.deepEqual(paymentSummary(m), ['25–146 € / ha / Jahr']);
  assert.ok(mainPayments(m).every(p => p.kind !== 'cap'));
});

test('B6 contract calculation stays unpriced and actual individual upper bounds keep their label', () => {
  const m = read('measures/he-2007-hiap-b6-2007.json');
  assert.equal(m.payments.length, 1);
  assert.equal(m.payments[0].amount, null);
  assert.equal(m.payments[0].amount_max, undefined);
  assert.doesNotMatch(paymentText(m.payments[0]), /\b0\s*€/);
  assert.equal(mainPayments(m).length, 0);
  assert.equal(paymentText({amount: null, amount_max: 100, unit: 'ha', period: 'year', kind: 'base'}), 'Bis zu 100 € / ha / Jahr · Einzelfallbetrag');
});
