import test from 'node:test';
import assert from 'node:assert/strict';
import { mergeHighlightRegions } from '../web/js/pdf-highlight-regions.js';

const page = { pageWidth: 600, pageHeight: 800 };

function rectangle(box, key = 'direct:A', annotationId = 'a') {
  return { box, key, annotationIds: [annotationId], measureIds: [key], kind: key.split(':')[0] };
}

function inside(box, x, y) {
  return x >= box[0] && x <= box[2] && y >= box[1] && y <= box[3];
}

// Independent geometric coverage check: rounded expansion is a rectangle's
// distance neighbourhood; separators may remove added area, never source text.
function coversCore(region, x, y) {
  if (region.boxes.some(box => inside(box, x, y))) return true;
  if (region.blockers.some(box => inside(box, x, y))) return false;
  if (region.barriers.some(barrier => inside(barrier.box, x, y))) return false;
  return [...region.boxes, ...region.bridges].some(box => {
    const dx = Math.max(box[0] - x, x - box[2], 0);
    const dy = Math.max(box[1] - y, y - box[3], 0);
    return Math.hypot(dx, dy) <= region.padding;
  });
}

test('nearby consecutive lines form one region with a fully covered joining gap', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 100, 20], 'direct:A', 'first'),
    rectangle([15, 23, 105, 33], 'direct:A', 'second'),
  ], page);
  assert.equal(regions.length, 1);
  assert.deepEqual(regions[0].annotationIds, ['first', 'second']);
  assert.deepEqual(regions[0].bounds, [10, 10, 105, 33]);
  assert.equal(coversCore(regions[0], 50, 21.5), true);
  assert.equal(regions[0].boxes.some(box => inside(box, regions[0].anchor.x, regions[0].anchor.y)), true);
});

test('overlapping source rectangles merge without duplicate coverage geometry', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 40, 30], 'direct:A', 'a'),
    rectangle([30, 10, 60, 30], 'direct:A', 'b'),
    rectangle([10, 10, 40, 30], 'direct:A', 'c'),
  ], page);
  assert.equal(regions.length, 1);
  assert.equal(regions[0].boxes.length, 2);
  assert.deepEqual(regions[0].annotationIds, ['a', 'b', 'c']);
  assert.deepEqual(regions[0].bridges, []);
});

test('a narrow foreign marking between wide lines prevents joining around it', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 100, 20], 'direct:A', 'top'),
    rectangle([10, 23, 100, 33], 'direct:A', 'bottom'),
    rectangle([45, 20.5, 46, 22.5], 'direct:B', 'foreign'),
  ], page);
  const a = regions.filter(region => region.key === 'direct:A');
  assert.equal(a.length, 2);
  assert.equal(a.every(region => region.bridges.length === 0), true);
  for (let x = 5; x <= 105; x += 0.5) {
    assert.equal(a.some(region => coversCore(region, x, 21.5)), false, 'A bridges the foreign row at x=' + x);
  }
  const b = regions.find(region => region.key === 'direct:B');
  assert.equal(coversCore(b, 45.5, 21.5), true);
});

test('a short inline foreign marking blocks horizontal joining above and below it', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 40, 30], 'direct:A', 'left'),
    rectangle([43, 10, 80, 30], 'direct:A', 'right'),
    rectangle([41, 18, 42, 20], 'direct:B', 'foreign'),
  ], page);
  const a = regions.filter(region => region.key === 'direct:A');
  assert.equal(a.length, 2);
  for (let y = 5; y <= 35; y += 0.5) {
    assert.equal(a.some(region => coversCore(region, 41.5, y)), false, 'A bridges the foreign word at y=' + y);
  }
});

test('foreign annotations beside, rather than between, lines do not split them', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 90, 20]),
    rectangle([10, 23, 90, 33]),
    rectangle([120, 19, 150, 25], 'direct:B'),
  ], page);
  assert.equal(regions.filter(region => region.key === 'direct:A').length, 1);
});

test('different columns and distant paragraphs remain separate', () => {
  const regions = mergeHighlightRegions([
    rectangle([20, 20, 250, 30], 'direct:A', 'left-1'),
    rectangle([20, 33, 240, 43], 'direct:A', 'left-2'),
    rectangle([280, 20, 550, 30], 'direct:A', 'right-1'),
    rectangle([280, 33, 540, 43], 'direct:A', 'right-2'),
    rectangle([20, 90, 250, 100], 'direct:A', 'later'),
  ], page);
  assert.equal(regions.length, 3);
  assert.equal(regions.some(region => coversCore(region, 265, 25)), false);
  assert.deepEqual(regions.map(region => region.annotationIds), [
    ['left-1', 'left-2'], ['right-1', 'right-2'], ['later'],
  ]);
});

test('near diagonal boxes do not form a false cross-column connection', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 30, 20]),
    rectangle([31, 21, 51, 31]),
  ], page);
  assert.equal(regions.length, 2);
  assert.equal(regions.some(region => coversCore(region, 30.5, 20.5)), false);
});

test('source rectangles that already touch do not acquire duplicate region anchors', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 30, 20]),
    rectangle([30, 20, 50, 30]),
  ], page);
  assert.equal(regions.length, 1);
  assert.equal(regions[0].boxes.length, 2);
});

test('direct, shared and global ownership stay distinct and block intermediate joins', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 90, 20], 'direct:A', 'a'),
    rectangle([10, 23, 90, 33], 'direct:A', 'b'),
    { ...rectangle([10, 21, 90, 22], 'shared:A,B', 'shared'), measureIds: ['B', 'A'] },
    { ...rectangle([10, 35, 90, 45], 'global', 'all'), measureIds: [] },
  ], page);
  assert.equal(regions.length, 4);
  const shared = regions.find(region => region.kind === 'shared');
  assert.deepEqual(shared.measureIds, ['A', 'B']);
  assert.equal(regions.filter(region => region.key === 'direct:A').length, 2);
});

test('unassigned and irrelevant markings can also separate attributed text', () => {
  for (const key of ['unassigned', 'irrelevant']) {
    const regions = mergeHighlightRegions([
      rectangle([10, 10, 90, 20]),
      rectangle([10, 23, 90, 33]),
      rectangle([30, 21, 60, 22], key),
    ], page);
    assert.equal(regions.filter(region => region.key === 'direct:A').length, 2);
  }
});

test('source overlaps are preserved rather than silently resolving conflicting assignments', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 90, 40], 'direct:A'),
    rectangle([40, 20, 50, 30], 'direct:B'),
  ], page);
  assert.equal(regions.length, 2);
  assert.equal(regions.every(region => coversCore(region, 45, 25)), true);
});

test('the representative anchor stays on source text for an L-shaped region', () => {
  const regions = mergeHighlightRegions([
    rectangle([10, 10, 25, 110], 'direct:A', 'vertical'),
    rectangle([25, 95, 110, 110], 'direct:A', 'horizontal'),
  ], page);
  assert.equal(regions.length, 1);
  const { anchor, boxes } = regions[0];
  assert.equal(boxes.some(box => inside(box, anchor.x, anchor.y)), true);
  assert.notDeepEqual(anchor, { x: 60, y: 60 });
});

test('clamping does not mutate inputs or create regions outside the page', () => {
  const input = [
    rectangle([-5, -3, 20, 15], 'direct:A'),
    rectangle([590, 790, 610, 810], 'direct:B'),
    rectangle([700, 900, 710, 910], 'direct:C'),
  ];
  const original = structuredClone(input);
  const regions = mergeHighlightRegions(input, page);
  assert.deepEqual(input, original);
  assert.deepEqual(regions.map(region => region.boxes[0]), [[0, 0, 20, 15], [590, 790, 600, 800]]);
  for (const region of regions) {
    assert.ok(region.anchor.x >= 0 && region.anchor.x <= 600);
    assert.ok(region.anchor.y >= 0 && region.anchor.y <= 800);
  }
});

test('region membership, IDs, masks and anchors are independent of input ordering', () => {
  const input = [
    rectangle([10, 10, 100, 20], 'direct:A', 'b'),
    rectangle([12, 23, 100, 33], 'direct:A', 'a'),
    rectangle([10, 36, 100, 46], 'direct:A', 'c'),
    rectangle([45, 33.5, 46, 35.5], 'direct:B', 'foreign'),
    rectangle([200, 10, 300, 20], 'direct:A', 'other-column'),
    rectangle([10, 10, 100, 20], 'direct:A', 'duplicate'),
  ];
  const expected = mergeHighlightRegions(input, page);
  for (let offset = 0; offset < input.length; offset++) {
    const rotated = [...input.slice(offset), ...input.slice(0, offset)];
    assert.deepEqual(mergeHighlightRegions(rotated, page), expected);
    assert.deepEqual(mergeHighlightRegions(rotated.reverse(), page), expected);
  }
});

test('maximum joining distance and expansion remain separate explicit controls', () => {
  const input = [rectangle([10, 10, 50, 20]), rectangle([10, 23, 50, 33])];
  const separate = mergeHighlightRegions(input, { ...page, padding: 4, maxGap: 1 });
  assert.equal(separate.length, 2);
  assert.equal(separate.some(region => coversCore(region, 30, 21.5)), false);
  assert.equal(mergeHighlightRegions(input, { ...page, padding: 1, maxGap: 4 }).length, 1);
});

test('invalid geometry fails explicitly; an empty page has no regions', () => {
  assert.deepEqual(mergeHighlightRegions([], page), []);
  for (const box of [[0, 0, 0, 10], [10, 0, 0, 10], [0, 0, Infinity, 10], [0, 0, 10]]) {
    assert.throws(() => mergeHighlightRegions([rectangle(box)], page), /four finite, ordered coordinates/);
  }
  assert.throws(() => mergeHighlightRegions([rectangle([0, 0, 10, 10], '')], page), /semantic key/);
  assert.throws(() => mergeHighlightRegions([], { ...page, pageWidth: 0 }), /pageWidth/);
  assert.throws(() => mergeHighlightRegions([], { ...page, padding: -1 }), /padding/);
});

test('many text boxes reduce to their page-local paragraphs without losing provenance', () => {
  const input = [];
  for (let column = 0; column < 2; column++) {
    for (let line = 0; line < 60; line++) {
      for (let word = 0; word < 8; word++) {
        const x = 20 + column * 280 + word * 25;
        const y = 20 + line * 12;
        input.push(rectangle([x, y, x + 23, y + 10], 'direct:A', column + ':' + line + ':' + word));
      }
    }
  }
  const regions = mergeHighlightRegions(input, page);
  assert.equal(regions.length, 2);
  assert.equal(regions.reduce((count, region) => count + region.annotationIds.length, 0), 960);
  assert.equal(regions.some(region => coversCore(region, 265, 300)), false);
});
