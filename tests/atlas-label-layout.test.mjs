import test from 'node:test';
import assert from 'node:assert/strict';
import {projectedLabelMetrics,segmentDistance} from '../web/js/atlas-label-layout.js';

test('zoom scales complete labels without changing the width at which words wrap',()=>{
 const normal=projectedLabelMetrics(320,150,320),far=projectedLabelMetrics(320,150,64);
 assert.equal(normal.naturalWidth,far.naturalWidth);
 assert.equal(normal.naturalHeight,far.naturalHeight);
 assert.equal(far.scale,normal.scale*.2);
 assert.equal(projectedLabelMetrics(320,150,640).scale,2);
});

test('bridge hover measures the full segment, including short and diagonal lines',()=>{
 assert.equal(segmentDistance({x:50,y:4},{x:0,y:0},{x:100,y:0}),4);
 assert.equal(segmentDistance({x:-3,y:4},{x:0,y:0},{x:100,y:0}),5);
 assert.equal(segmentDistance({x:3,y:4},{x:0,y:0},{x:0,y:0}),5);
 assert.ok(segmentDistance({x:50,y:50},{x:0,y:0},{x:100,y:100})<.001);
});
