import test from 'node:test';
import assert from 'node:assert/strict';
import {
  documentMeasureNodes, pageHighlightRectangles, choosePageGrid, layoutPageGrid,
  gridOptions, pageWindow, viewIndexForPage, layoutPerimeter, layoutPageAnchors,
  validateCustomGrid, PDF_GRID_LIMITS, measuresForPages, regionMatchesAssignment, regionNodeId,
} from '../web/js/pdf-atlas-model.js';
import {mergeHighlightRegions} from '../web/js/pdf-highlight-regions.js';

const a4 = count => Array.from({length: count}, (_, index) => ({
  number: index + 1, width: 1, height: Math.SQRT2,
}));
const mark = (id, page, owners, box, extra = {}) => ({
  id, doc: 'doc', page, owners: owners.map(measure_id => ({measure_id})), boxes: [box], ...extra,
});

test('141 A4 pages choose 18 × 8 in an unpadded 16:9 document viewport', () => {
  const pages = a4(141);
  const grid = choosePageGrid(pages, {width: 16, height: 9});
  assert.equal(grid.columns, 18);
  assert.equal(grid.rows, 8);
  assert.equal(grid.capacity - pages.length, 3);
  assert.ok(grid.width * grid.scale <= 16 + 1e-10);
  assert.ok(grid.height * grid.scale <= 9 + 1e-10);
  const options = gridOptions(grid);
  assert.deepEqual(options.map(value => [value.columns, value.rows]), [
    [11, 1], [12, 2], [13, 3], [14, 4], [15, 5], [16, 6], [17, 7], [18, 8],
  ]);
  assert.deepEqual(options.map(value => pageWindow(141, value).count), [13, 6, 4, 3, 2, 2, 2, 1]);
});

test('The usable viewport and actual landscape dimensions change the optimum', () => {
  const portrait = choosePageGrid(a4(40), {width: 16, height: 9});
  const landscape = choosePageGrid(a4(40).map(page => ({...page, width: page.height, height: page.width})), {width: 16, height: 9});
  const narrow = choosePageGrid(a4(40), {width: 7, height: 9});
  assert.ok(portrait.columns > landscape.columns);
  assert.ok(portrait.columns > narrow.columns);
  const withGaps = choosePageGrid(a4(40), {width: 16, height: 9, gap: .2});
  assert.ok(withGaps.scale < portrait.scale);
});

test('Mixed page sizes preserve shape, column widths, row heights and document order', () => {
  const pages = [
    {number: 8, width: 100, height: 200},
    {number: 9, width: 300, height: 100},
    {number: 10, width: 150, height: 200},
  ];
  const layout = layoutPageGrid(pages, {columns: 2, rows: 2, gap: 10});
  assert.equal(layout.width, 460);
  assert.equal(layout.height, 410);
  assert.deepEqual(layout.pages.map(page => [page.number, page.width, page.height]),
    [[8, 100, 200], [9, 300, 100], [10, 150, 200]]);
  assert.deepEqual(layout.pages.map(page => [page.x, page.y]), [[25, 0], [160, 50], [0, 210]]);
  for (const page of layout.pages) {
    assert.ok(page.x >= 0 && page.y >= 0);
    assert.ok(page.x + page.width <= layout.width);
    assert.ok(page.y + page.height <= layout.height);
  }
});

test('The last 24-page view has 21 pages and three empty positions', () => {
  const grid = {columns: 12, rows: 2};
  const view = pageWindow(141, grid, 100);
  assert.deepEqual(view, {index: 5, count: 6, start: 120, end: 141, capacity: 24, empty: 3});
  assert.equal(pageWindow(141, grid, -2).index, 0);
  const oldView = pageWindow(141, grid, 3);
  const nextGrid = {columns: 13, rows: 3};
  const nextView = pageWindow(141, nextGrid, viewIndexForPage(oldView.start + 1, nextGrid, 141));
  assert.equal(nextView.index, 1);
  assert.ok(nextView.start <= oldView.start && nextView.end > oldView.start);
  assert.deepEqual(pageWindow(141, {columns: 18, rows: 8}),
    {index: 0, count: 1, start: 0, end: 141, capacity: 144, empty: 3});
});

test('A nearly empty final view reserves its selected raster instead of collapsing', () => {
  const layout = layoutPageGrid([{number: 141, width: 100, height: 140}], {
    columns: 3, rows: 2, gap: 10, fallbackWidth: 100, fallbackHeight: 140,
  });
  assert.equal(layout.width, 320);
  assert.equal(layout.height, 290);
  assert.equal(layout.pages.length, 1);
  assert.equal(layout.capacity, 6);
});

test('Tall grids keep positive column counts; empty documents have no fabricated pages', () => {
  assert.deepEqual(gridOptions({columns: 2, rows: 5}), [
    {columns: 1, rows: 1, capacity: 1}, {columns: 1, rows: 2, capacity: 2},
    {columns: 1, rows: 3, capacity: 3}, {columns: 1, rows: 4, capacity: 4},
    {columns: 2, rows: 5, capacity: 10},
  ]);
  assert.deepEqual(gridOptions(choosePageGrid([], {width: 10, height: 10})), []);
  assert.equal(pageWindow(0, {columns: 1, rows: 1}).count, 0);
  assert.throws(() => choosePageGrid([{width: 0, height: 10}], {width: 10, height: 10}), RangeError);
  assert.throws(() => layoutPageGrid(a4(3), {columns: 1, rows: 2}), RangeError);
});

test('Document measures come from active owners on every page, not document membership or code equality', () => {
  const measures = [
    {id: 'a', code: 'D.1', title: 'Erste Fassung'},
    {id: 'b', code: 'D.1', title: 'Zweite Fassung'},
    {id: 'c', code: 'C', title: 'Historisch'},
    {id: 'd', code: 'D', title: 'Nur Dokumentmitglied', source_documents: ['doc']},
  ];
  const catalogue = {byId: new Map(measures.map(measure => [measure.id, measure])), annotations: [
    mark('late', 141, ['b'], [1, 1, 3, 3]),
    mark('early', 1, ['a', 'a'], [1, 1, 3, 3]),
    mark('old', 2, ['c'], [1, 1, 3, 3], {historical_only: true}),
    mark('retired', 2, ['c'], [1, 1, 3, 3], {lifecycle: {status: 'superseded'}}),
    mark('foreign', 1, ['d'], [1, 1, 3, 3], {doc: 'different-doc'}),
  ]};
  const nodes = documentMeasureNodes(catalogue, 'doc');
  assert.deepEqual(nodes.map(node => node.id), ['a', 'b']);
  assert.notEqual(nodes[0].color, nodes[1].color);
  assert.deepEqual(nodes[1].pageNumbers, [141]);
  assert.deepEqual(nodes[0].annotationIds, ['early']);
  assert.deepEqual(documentMeasureNodes({...catalogue, annotations: catalogue.annotations.toReversed()}, 'doc'), nodes);
});

test('Exact shared rectangles retain every evidence ID and union owners before merging', () => {
  const annotations = [
    mark('a', 2, ['m1'], [10, 10, 40, 20]),
    mark('b', 2, ['m2', 'm1'], [10, 10, 40, 20]),
    mark('c', 2, ['m1'], [10, 23, 40, 33]),
    mark('unknown', 2, [], [10, 40, 40, 50]),
    mark('different-page', 3, ['m3'], [10, 10, 40, 20]),
    mark('retired', 2, ['m3'], [10, 10, 40, 20], {historical_only: true}),
  ];
  const rows = pageHighlightRectangles(annotations, 2);
  assert.equal(rows.length, 3);
  assert.equal(rows[0].kind, 'shared');
  assert.deepEqual(rows[0].measureIds, ['m1', 'm2']);
  assert.deepEqual(rows[0].annotationIds, ['a', 'b']);
  assert.equal(rows[1].kind, 'direct');
  assert.notEqual(rows[0].key, rows[1].key);
  assert.equal(rows[2].kind, 'unassigned');
  assert.deepEqual(pageHighlightRectangles(annotations.toReversed(), 2), rows);
  assert.notEqual(rows[0].box, annotations[0].boxes[0]);
});

test('Overlapping different rectangles retain distinct semantic keys; geometry is document scoped', () => {
  const annotations = [
    mark('a', 1, ['m1'], [1, 1, 20, 10]),
    mark('b', 1, ['m2'], [10, 1, 30, 10]),
    mark('foreign', 1, ['m3'], [1, 1, 20, 10], {doc: 'foreign'}),
    mark('invalid', 1, ['m4'], [3, 4, 2, 5]),
  ];
  assert.throws(() => pageHighlightRectangles(annotations, 1), RangeError);
  const rows = pageHighlightRectangles(annotations, 1, 'doc');
  assert.equal(rows.length, 2);
  assert.deepEqual(rows.map(row => row.measureIds), [['m1'], ['m2']]);
  assert.notEqual(rows[0].key, rows[1].key);
});

function intersects(a, b) {
  return a.x < b.x + b.width && a.x + a.width > b.x
    && a.y < b.y + b.height && a.y + a.height > b.y;
}

test('Perimeter labels occupy all four edges and every label stays outside the page field', () => {
  const measures = Array.from({length: 12}, (_, id) => ({id: String(id)}));
  const board = {width: 1600, height: 900};
  const layout = layoutPerimeter(measures, board, {cardWidth: 220, cardHeight: 50, margin: 80});
  assert.equal(layout.nodes.length, measures.length);
  assert.deepEqual(layout.nodes.map(node => node.id), measures.map(measure => measure.id));
  assert.equal(new Set(layout.nodes.map(node => node.side)).size, 4);
  for (const node of layout.nodes) {
    const rect = {x: node.x - node.width / 2, y: node.y - node.height / 2, width: node.width, height: node.height};
    assert.equal(intersects(rect, {x: 0, y: 0, ...board}), false);
    assert.ok(rect.x >= layout.bounds.minX && rect.y >= layout.bounds.minY);
    assert.ok(rect.x + rect.width <= layout.bounds.maxX);
    assert.ok(rect.y + rect.height <= layout.bounds.maxY);
  }
});

test('202 and 240 measures fill compact outward lanes without losing identity or overlapping', () => {
  const board = {width: 600, height: 800};
  for (const count of [202, 240]) {
    const measures = Array.from({length: count}, (_, id) => ({id: String(id), code: 'M' + id, color: 'colour-' + id}));
    const layout = layoutPerimeter(measures, board);
    assert.deepEqual(layout.nodes.map(({id, code, color}) => ({id, code, color})), measures);
    assert.ok(new Set(layout.nodes.map(node => node.lane)).size > 1);
    assert.ok(layout.width < 3200 && layout.height < 1800, 'Dense measures remain near the page field');
    const rectangles = layout.nodes.map(node => ({
      x: node.x - node.width / 2, y: node.y - node.height / 2, width: node.width, height: node.height,
    }));
    for (let i = 0; i < rectangles.length; i++) {
      const rectangle = rectangles[i];
      assert.equal(intersects(rectangle, {x: 0, y: 0, ...board}), false);
      assert.ok(rectangle.x >= layout.bounds.minX && rectangle.y >= layout.bounds.minY);
      assert.ok(rectangle.x + rectangle.width <= layout.bounds.maxX);
      assert.ok(rectangle.y + rectangle.height <= layout.bounds.maxY);
      for (let j = i + 1; j < rectangles.length; j++) {
        assert.equal(intersects(rectangle, rectangles[j]), false, `${count} measures: labels ${i} and ${j}`);
      }
    }
  }
  assert.deepEqual(layoutPerimeter([], {width: 600, height: 800}), {
    nodes: [], bounds: {minX: 0, minY: 0, maxX: 600, maxY: 800}, width: 600, height: 800,
  });
});

test('Free grids preserve requested dimensions, including empty cells, and reject invalid work sizes', () => {
  assert.deepEqual(validateCustomGrid('7', '2'), {columns: 7, rows: 2, capacity: 14});
  const four = validateCustomGrid(2, 2);
  assert.equal(pageWindow(1, four).empty, 3, 'A one-page document may still use a 2×2 raster');
  const custom = validateCustomGrid(3, 2);
  const previous = pageWindow(141, {columns: 12, rows: 2}, 4);
  const next = pageWindow(141, custom, viewIndexForPage(previous.start + 1, custom, 141));
  assert.ok(next.start <= previous.start && next.end > previous.start);
  assert.equal(validateCustomGrid(256, 256).capacity, PDF_GRID_LIMITS.capacity);
  for (const [columns, rows] of [[0, 2], [2, -1], [2.5, 1], ['x', 1], [Infinity, 1], [1025, 1], [1024, 65]]) {
    assert.throws(() => validateCustomGrid(columns, rows), RangeError);
  }
});

test('Visible measures follow actual current-page regions and retain stable identities and colours', () => {
  const measures = [
    {id: 'a', code: 'A', color: 'red', pageNumbers: [1]},
    {id: 'b', code: 'B', color: 'blue', pageNumbers: [1]},
    {id: 'c', code: 'C', color: 'green', pageNumbers: [2]},
    {id: 'boxless', code: 'D', color: 'orange', pageNumbers: [1]},
  ];
  const regions = new Map([
    [1, [{kind: 'direct', measureIds: ['a']}, {kind: 'shared', measureIds: ['a', 'b']}]],
    [2, [{kind: 'direct', measureIds: ['c']}]],
  ]);
  const visible = measuresForPages(measures, new Set([1]), regions);
  assert.deepEqual(visible.map(measure => measure.id), ['a', 'b']);
  assert.equal(visible[0], measures[0]);
  assert.equal(visible[1], measures[1], 'A shared-only measure remains a visible card in direct-link mode');
  assert.deepEqual(measuresForPages(measures, [2], regions), [measures[2]]);
  assert.deepEqual(measuresForPages(measures, [3], regions), []);
});

test('Assignment filters distinguish explicit kinds without promoting shared coverage to global', () => {
  const kinds = ['direct', 'shared', 'global', 'unassigned'];
  for (const mode of ['direct', 'shared', 'global']) {
    assert.deepEqual(kinds.filter(kind => regionMatchesAssignment({kind}, mode)), [mode]);
  }
  assert.deepEqual(kinds.filter(kind => regionMatchesAssignment({kind}, 'all')), ['direct', 'shared', 'global']);
  const rows = pageHighlightRectangles([mark('all-known-owners', 1, ['a', 'b'], [1, 1, 5, 5])], 1, 'doc');
  assert.equal(rows[0].kind, 'shared');
  assert.equal(regionMatchesAssignment(rows[0], 'global'), false);
  assert.equal(regionMatchesAssignment(rows[0], 'unexpected'), false);
});

test('C suspends a pin directly above each original connected text region without moving the grid', () => {
  const pages = [{number: 49, width: 595, height: 842}, {number: 50, width: 842, height: 595}];
  const layout = layoutPageGrid(pages, {columns: 2, rows: 1, gap: 30});
  const originalLayout = structuredClone(layout);
  const measures = ['a', 'b'].map(id => ({id, code: 'same code', color: id === 'a' ? 'red' : 'blue'}));
  const marks = [
    mark('a-first-line', 49, ['a'], [10, 20, 100, 30]),
    mark('a-next-line', 49, ['a'], [10, 32, 90, 42]),
    mark('b-between', 49, ['b'], [10, 48, 100, 58]),
    mark('a-after-break', 49, ['a'], [10, 65, 100, 75]),
    mark('a-second-page', 50, ['a'], [300, 200, 390, 212]),
  ];
  const regions = new Map(pages.map(page => [page.number,
    mergeHighlightRegions(pageHighlightRectangles(marks, page.number, 'doc'), {
      pageWidth: page.width, pageHeight: page.height,
    }),
  ]));
  const result = layoutPageAnchors(measures, layout, regions, {connectionMode: 'region'});
  assert.equal(result.layout, layout);
  assert.deepEqual(layout, originalLayout, 'The original board is used, including its offsets and empty space');
  assert.equal(result.nodes.length, 4, 'Joined lines share a pin; separate regions on the same page do not');
  assert.equal(new Set(result.nodes.map(node => node.id)).size, 4);
  for (const node of result.nodes) {
    const page = layout.pages.find(page => page.number === node.pageNumber);
    const source = regions.get(node.pageNumber)[node.regionIndex];
    assert.equal(node.id, regionNodeId(page.number, node.regionIndex));
    assert.deepEqual(node.measureIds, source.measureIds);
    assert.deepEqual(node.anchor, source.anchor);
    assert.notEqual(node.anchor, source.anchor);
    assert.equal(node.x, page.x + source.anchor.x);
    assert.equal(node.y, page.y + source.anchor.y);
    assert.ok(node.z > 0);
    assert.ok(source.boxes.some(([x0, y0, x1, y1]) => node.anchor.x >= x0 && node.anchor.x <= x1
      && node.anchor.y >= y0 && node.anchor.y <= y1), 'Stem meets real evidence, not a whitespace centroid');
  }
});

function pinRegion(x, measureIds, span = 10) {
  return {
    kind: measureIds.length > 1 ? 'shared' : 'direct', measureIds,
    anchor: {x, y: 100}, boxes: [[x - span / 2, 95, x + span / 2, 105]],
  };
}

test('C page mode chooses a real representative per measure AND kind; shared pins combine only participating owners', () => {
  const layout = layoutPageGrid([{number: 7, width: 595, height: 842}], {columns: 1, rows: 1});
  const measures = ['a', 'b', 'c'].map(id => ({id}));
  const regions = new Map([[7, [
    pinRegion(30, ['a']), pinRegion(90, ['a', 'b']), pinRegion(380, ['a'], 100),
    pinRegion(460, ['b', 'c'], 100),
  ]]]);
  const result = layoutPageAnchors(measures, layout, regions, {assignmentMode: 'all', connectionMode: 'page'});
  assert.deepEqual(result.nodes.map(node => [node.regionIndex, node.measureIds]), [
    [1, ['a']], [2, ['a']], [3, ['b', 'c']],
  ]);
  assert.deepEqual(result.nodes.map(node => node.x), [90, 380, 460]);
  const detail = layoutPageAnchors(measures, layout, regions, {assignmentMode: 'shared', connectionMode: 'region'});
  assert.deepEqual(detail.nodes.map(node => [node.regionIndex, node.measureIds]), [[1, ['a', 'b']], [3, ['b', 'c']]]);
  assert.equal(detail.nodes[0].id, result.nodes[0].id, 'Filtering must not renumber physical regions');
});

test('Dense common evidence needs one physical pin, while all owners remain available for selection', () => {
  const measures = Array.from({length: 202}, (_, index) => ({id: 'm-' + index, code: 'M' + index}));
  const layout = layoutPageGrid([{number: 1, width: 595, height: 842}], {columns: 1, rows: 1});
  const owners = measures.map(measure => measure.id);
  const regions = new Map([[1, [pinRegion(300, [...owners, owners[0]])]]]);
  for (const connectionMode of ['region', 'page']) {
    const result = layoutPageAnchors(measures, layout, regions, {
      assignmentMode: 'shared', connectionMode, cardWidth: 780, cardHeight: 280,
    });
    assert.equal(result.nodes.length, 1);
    assert.deepEqual(result.nodes[0].measureIds, owners, 'No loss or repetition of canonical owners');
    assert.equal(result.nodes[0].x, 300);
    assert.ok(result.nodes[0].width < layout.pages[0].width);
  }
});

test('C distinguishes filtered evidence from off-page measures and never pins either to a blank spot', () => {
  const layout = layoutPageGrid([{number: 1, width: 595, height: 842}], {columns: 2, rows: 2});
  const measures = ['a', 'b', 'off-page'].map(id => ({id}));
  const regions = new Map([[1, [pinRegion(300, ['a', 'b'])]]]);
  const result = layoutPageAnchors(measures, layout, regions); // Default direct / page mode.
  assert.deepEqual(result.nodes.map(node => [node.measureId, node.pageNumber, node.fallbackReason]), [
    ['a', null, 'filtered'], ['b', null, 'filtered'], ['off-page', null, 'off-page'],
  ]);
  for (const node of result.nodes) {
    const rectangle = {x: node.x - node.width / 2, y: node.y - node.height / 2, width: node.width, height: node.height};
    assert.equal(intersects(rectangle, {x: 0, y: 0, width: layout.width, height: layout.height}), false);
  }
  assert.equal(result.layout.capacity, 4);
  assert.deepEqual(layoutPageAnchors([], layout, new Map()).nodes, []);
});
