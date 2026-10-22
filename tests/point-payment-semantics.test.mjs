import test from 'node:test';
import assert from 'node:assert/strict';
import {isPayable, mainPayments, paymentSummary, paymentText, calculateCombination} from '../web/js/model.js';

const coefficient={id:'coefficient',amount:13,currency:'EUR',unit:'ha_point',period:'year',kind:'calculation_coefficient'};
const calculated={id:'calculated',amount:null,currency:'EUR',unit:'ha',period:'year',kind:'calculated'};
const autumn={id:'autumn',amount:85,currency:'EUR',unit:'ha',period:'year',kind:'addon'};

test('point coefficient stays visible with its denominator but is not a payment',()=>{
 assert.equal(isPayable(coefficient),false);
 assert.match(paymentText(coefficient),/13.*ha.*Punkt.*Jahr/);
 assert.match(paymentText(calculated),/individueller Berechnung/);
});

test('an uncalculated principal grant does not turn an optional cut into its base rate',()=>{
 const measure={payments:[coefficient,calculated,autumn]};
 assert.deepEqual(mainPayments(measure),[]);
 assert.deepEqual(paymentSummary(measure),['Förderbetrag nach Berechnung']);
 assert.equal(isPayable(autumn),true);
});

test('even same-unit coefficients cannot be added as payments',()=>{
 const relation={type:'compatible',status:'documented',combination:{mode:'sum'}};
 const result=calculateCombination(relation,coefficient,{...coefficient,id:'other'});
 assert.equal(result.kind,'unknown');
 assert.equal(result.amount,undefined);
});
