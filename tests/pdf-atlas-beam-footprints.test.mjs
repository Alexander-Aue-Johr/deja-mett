import test from 'node:test';
import assert from 'node:assert/strict';
import {beamFootprintsForPage} from '../web/js/pdf-atlas-beam-footprints.js';
import {mergeHighlightRegions} from '../web/js/pdf-highlight-regions.js';

function regions(boxesA, boxesB = [], options = {}) {
  return mergeHighlightRegions([
    ...boxesA.map(box => ({key: 'A', kind: 'direct', measureIds: ['a'], box})),
    ...boxesB.map(box => ({key: 'BC', kind: 'shared', measureIds: ['b', 'c'], box})),
  ], {pageWidth: 100, pageHeight: 100, blockerGap: 0, ...options});
}

function area(polygon) {
  return polygon.reduce((sum, p, i) => {
    const q = polygon[(i + 1) % polygon.length];
    return sum + p.x * q.y - p.y * q.x;
  }, 0) / 2;
}

function covers(polygons, x, y) {
  return polygons.some(polygon => polygon.every((p, i) => {
    const q = polygon[(i + 1) % polygon.length];
    return (q.x - p.x) * (y - p.y) >= (q.y - p.y) * (x - p.x);
  }));
}

test('a connected passage makes one true convex rim, dropping duplicate and collinear corners', () => {
  const boxes = [[2, 2, 12, 6], [5, 7, 14, 10], [6, 7, 9, 10], [2, 2, 12, 6]];
  const page = regions(boxes);
  const original = JSON.stringify(page);
  const result = beamFootprintsForPage(page).get(page[0]);
  assert.deepEqual(result.map(ring => ring.map(p => [p.x, p.y])), [
    [[2, 2], [12, 2], [14, 7], [14, 10], [5, 10], [2, 6]],
  ]);
  assert.ok(covers(result, 9, 6.5), 'the accepted inter-line gap is filled');
  assert.ok(!covers(result, 2.1, 9.9), 'the bounding rectangle is too broad');
  assert.equal(JSON.stringify(page), original);
  const reversed = regions(boxes.toReversed());
  assert.deepEqual(beamFootprintsForPage(reversed).get(reversed[0]), result);
});

test('unconnected passages of the same measure remain separate footprints', () => {
  const page = regions([[2, 2, 8, 8], [42, 2, 48, 8]]);
  assert.equal(page.length, 2);
  const result = beamFootprintsForPage(page);
  assert.deepEqual([...result.keys()], page);
  for (const pieces of result.values()) {
    assert.equal(pieces.length, 1);
    assert.equal(area(pieces[0]), 36);
    assert.ok(!covers(pieces, 25, 5));
  }
});

test('a hidden shared marking in the hollow of a direct passage splits its beam base', () => {
  const page = regions([[0, 0, 20, 4], [0, 4, 4, 20]], [[8, 8, 10, 10]]);
  const selected = page.find(region => region.kind === 'direct');
  const pieces = beamFootprintsForPage(page).get(selected);
  assert.ok(pieces.length > 1);
  for (const [x, y] of [[1, 18], [18, 2], [3, 3]]) assert.ok(covers(pieces, x, y));
  assert.ok(!covers(pieces, 9, 9));
  // A foreign box inside the bounding rectangle but outside the actual hull
  // must leave the beam in one piece.
  const clear = regions(selected.boxes, [[16, 16, 18, 18]]);
  assert.equal(beamFootprintsForPage(clear).get(clear[0]).length, 1);
});

test('a foreign painted bridge remains clear even between its actual source rectangles', () => {
  const page = regions([[0, 0, 20, 3], [0, 3, 3, 17], [0, 17, 20, 20]],
    [[8, 8, 10, 10], [12, 8, 14, 10]]);
  const shared = page.find(region => region.kind === 'shared');
  assert.deepEqual(shared.bridges, [[10, 8, 12, 10]]);
  const direct = page.find(region => region.kind === 'direct');
  const pieces = beamFootprintsForPage(page).get(direct);
  for (const x of [9, 11, 13]) assert.ok(!covers(pieces, x, 9));
  assert.ok(covers(pieces, 11, 2));
  assert.ok(covers(pieces, 11, 18));
});

test('true source overlap is excluded from both beam bases, preserving the unambiguous paper', () => {
  const page = regions([[4, 4, 14, 14]], [[0, 8, 20, 10]]);
  const original = JSON.stringify(page);
  const result = beamFootprintsForPage(page);
  for (const region of page) {
    const pieces = result.get(region);
    assert.ok(!covers(pieces, 9, 9));
    const total = pieces.reduce((sum, piece) => sum + area(piece), 0);
    assert.equal(total, region.kind === 'direct' ? 80 : 20);
  }
  assert.equal(JSON.stringify(page), original);
  const covered = regions([[4, 4, 6, 6]], [[0, 0, 10, 10]]);
  const direct = covered.find(region => region.kind === 'direct');
  assert.deepEqual(beamFootprintsForPage(covered).get(direct), []);
});

test('touching at an edge has zero area and does not split the source footprint', () => {
  const page = regions([[10, 10, 20, 20]], [[20, 10, 40, 20]]);
  const direct = page.find(region => region.kind === 'direct');
  const parts = beamFootprintsForPage(page).get(direct);
  assert.equal(parts.length, 1);
  assert.equal(area(parts[0]), 100);
});
