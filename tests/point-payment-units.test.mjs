import assert from 'node:assert/strict';
import test from 'node:test';
import {calculateCombination, convertUnit, paymentText, valueSatisfies} from '../web/js/model.js';

test('GN 4 point-based payments retain their additional denominator', () => {
  const pointRate = {id: 'gn4', amount: 13, currency: 'EUR', unit: 'ha_point', period: 'year', kind: 'base'};
  assert.equal(paymentText(pointRate), '13 € / (ha × Punkt) / Jahr');
  assert.equal(convertUnit(13, 'EUR/ha_point', 'EUR/ha'), null);
  assert.equal(convertUnit(1, 'ha_point', 'ha'), null);
  assert.equal(valueSatisfies({kind: 'quantity', operator: 'eq', value: 13, unit: 'EUR/ha_point'}, 13, 'EUR/ha_point'), true);
  assert.equal(valueSatisfies({kind: 'quantity', operator: 'eq', value: 13, unit: 'EUR/ha_point'}, 13, 'EUR/ha'), false);
  const areaRate = {id: 'other', amount: 100, currency: 'EUR', unit: 'ha', period: 'year', kind: 'base'};
  assert.equal(calculateCombination({type: 'combinable', status: 'documented', combination: {mode: 'sum'}}, pointRate, areaRate).kind, 'unknown');
});

test('The BF 2 seed sample mass is grams, with an ordinary mass conversion', () => {
  assert.equal(convertUnit(50, 'g', 'kg'), 0.05);
  assert.equal(convertUnit(0.05, 'kg', 'g'), 50);
  assert.equal(convertUnit(50, 'g', 'g/m2'), null);
});

test('AN 2 window density retains its area and is not an animal stocking unit', () => {
  assert.equal(convertUnit(2, 'count/ha', 'count'), null);
  assert.equal(convertUnit(2, 'count/ha', 'head/ha'), null);
  assert.equal(valueSatisfies({kind: 'quantity', operator: 'gte', value: 2, unit: 'count/ha'}, 2, 'count/ha'), true);
});
