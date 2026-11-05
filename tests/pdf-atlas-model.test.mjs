import test from 'node:test';
import assert from 'node:assert/strict';
import {
  documentMeasureNodes, pageHighlightRectangles, choosePageGrid, layoutPageGrid,
  gridOptions, pageWindow, viewIndexForPage, layoutPerimeter, layoutPageAnchors,
  validateCustomGrid, PDF_GRID_LIMITS, measuresForPages, regionMatchesAssignment,
} from '../web/js/pdf-atlas-model.js';
import {
  billboardCorners, DEFAULT_PITCH, dot, fitCameraDistance, orbitBasis,
  overviewLabelMargin,
} from '../web/js/pdf-atlas-camera.js';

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

function labelRectangle(node) {
  return {x: node.x - node.width / 2, y: node.y - node.height / 2, width: node.width, height: node.height};
}

function assertLocalLayoutClear(result) {
  const rectangles = result.nodes.map(labelRectangle);
  for (let index = 0; index < rectangles.length; index++) {
    const rectangle = rectangles[index];
    assert.ok(rectangle.x >= result.bounds.minX - 1e-8 && rectangle.y >= result.bounds.minY - 1e-8);
    assert.ok(rectangle.x + rectangle.width <= result.bounds.maxX + 1e-8);
    assert.ok(rectangle.y + rectangle.height <= result.bounds.maxY + 1e-8);
    for (const page of result.layout.pages) {
      assert.equal(intersects(rectangle, page), false, `Card ${index} covers page ${page.number}`);
    }
    for (let other = index + 1; other < rectangles.length; other++) {
      assert.equal(intersects(rectangle, rectangles[other]), false, `Cards ${index} and ${other} overlap`);
    }
  }
}

test('Variant C repeats measures per page with unique card IDs and reserves page-local bands', () => {
  const pages = [
    {number: 49, width: 595, height: 842},
    {number: 50, width: 842, height: 595},
    {number: 51, width: 595, height: 842},
    {number: 52, width: 500, height: 700},
  ];
  const layout = layoutPageGrid(pages, {columns: 2, rows: 2, gap: 18});
  const original = structuredClone(layout);
  const measures = ['a', 'b', 'c', 'off-page'].map((id, index) => ({id, code: 'Same code', color: 'colour-' + index}));
  const region = (measureIds, anchor = {x: 10, y: 20}) => ({measureIds, anchor});
  const regions = new Map([[49, [region(['a', 'b'])]], [50, [region(['a'])]], [52, [region(['c'])]]]);
  const result = layoutPageAnchors(measures, layout, regions);
  assert.deepEqual(layout, original, 'Local layout never mutates the base raster');
  assert.deepEqual(result.layout.pages.map(({number, width, height}) => ({number, width, height})), pages);
  assert.deepEqual(result.nodes.map(node => [node.measureId, node.pageNumber]),
    [['a', 49], ['b', 49], ['a', 50], ['c', 52], ['off-page', null]]);
  assert.equal(new Set(result.nodes.map(node => node.id)).size, result.nodes.length);
  assert.equal(result.nodes[0].color, result.nodes[2].color);
  assert.deepEqual(result.nodes[0].anchor, {x: 10, y: 20});
  assert.notEqual(result.nodes[0].anchor, regions.get(49)[0].anchor);
  assert.ok(result.layout.headerHeights.every(height => height > 0));
  assertLocalLayoutClear(result);
  const reordered = new Map([...regions].toReversed().map(([number, values]) => [number, values.toReversed()]));
  assert.deepEqual(layoutPageAnchors(measures, layout, reordered), result);
});

test('Dense variant C pages keep all 202 identities without covering any page or card', () => {
  const measures = Array.from({length: 202}, (_, index) => ({id: `m-${index}`, code: `M${index}`, color: `colour-${index}`}));
  const pages = [
    {number: 1, width: 595, height: 842},
    {number: 2, width: 595, height: 842},
    {number: 3, width: 842, height: 595},
  ];
  const layout = layoutPageGrid(pages, {columns: 2, rows: 2, gap: 18});
  const regions = new Map([
    [1, [{measureIds: measures.map(measure => measure.id), anchor: {x: 100, y: 200}}]],
    [2, [{measureIds: ['m-0'], anchor: {x: 20, y: 40}}]],
  ]);
  const result = layoutPageAnchors(measures, layout, regions, {cardWidth: 780, cardHeight: 280, gap: 120, margin: 400});
  assert.equal(result.nodes.length, 203);
  assert.equal(result.nodes.filter(node => node.pageNumber === 1).length, 202);
  assert.equal(new Set(result.nodes.map(node => node.id)).size, 203);
  assert.ok(result.nodes.filter(node => node.pageNumber === 1).every(node => node.height <= 842 / 12 + 1e-8));
  assert.ok(result.nodes.filter(node => node.pageNumber === 2).every(node => node.height <= 842 / 4 + 1e-8));
  assertLocalLayoutClear(result);
  const empty = layoutPageAnchors([], layout, new Map());
  assert.equal(empty.nodes.length, 0);
  assert.deepEqual(empty.layout.pages, layout.pages);
  assert.equal(empty.layout.capacity, layout.capacity);
});

function polygonOverlap(a, b) {
  for (const polygon of [a, b]) {
    for (let index = 0; index < polygon.length; index++) {
      const first = polygon[index], second = polygon[(index + 1) % polygon.length];
      const axis = {x: second.y - first.y, y: first.x - second.x};
      const project = points => points.map(point => point.x * axis.x + point.y * axis.y);
      const aa = project(a), bb = project(b);
      if (Math.max(...aa) <= Math.min(...bb) + 1e-8
          || Math.max(...bb) <= Math.min(...aa) + 1e-8) return false;
    }
  }
  return true;
}

test('Ten local cards on six ordinary pages remain readable at overview scale', () => {
  // Mirrors the real page-31–36 density, not its dataset-specific identifiers.
  // A 12px code font on a 28px CSS card previously projected to about 4.6px.
  const pages = Array.from({length: 6}, (_, index) => ({number: 31 + index, width: 595, height: 842}));
  const measures = Array.from({length: 6}, (_, index) => ({id: `m${index}`}));
  const members = [['m0', 'm1', 'm2', 'm3'], ['m0'], ['m1'], ['m1'], ['m4', 'm5'], ['m5']];
  const regions = new Map(pages.map((page, index) => [page.number, [{measureIds: members[index], anchor: {x: 20, y: 20}}]]));
  const base = layoutPageGrid(pages, {columns: 2, rows: 3, gap: 18});
  const viewport = {width: 1280, height: 640};
  const unit = Math.max(base.width / 1216, base.height / 566);
  const result = layoutPageAnchors(measures, base, regions, {
    cardWidth: 78 * unit, cardHeight: 28 * unit, gap: 12 * unit,
    margin: overviewLabelMargin({pageHeight: 842, labelHeight: 28 * unit, gap: 25 * unit}),
  });
  assert.equal(result.nodes.length, 10);
  assertLocalLayoutClear(result);
  const {layout} = result;
  const basis = orbitBasis(0, DEFAULT_PITCH);
  const world = (x, y, z = 0) => ({x: x - layout.width / 2, y: layout.height / 2 - y, z});
  const rectangle = (x, y, width, height) => [[x, y], [x + width, y], [x + width, y + height], [x, y + height]]
    .map(([x, y]) => world(x, y));
  const labels = result.nodes.map(node => {
    const corners = billboardCorners(world(node.x, node.y, node.z), node.width, node.height, basis);
    return [corners[0], corners[1], corners[3], corners[2]];
  });
  const points = [...rectangle(0, 0, layout.width, layout.height), ...labels.flat()];
  const target = {
    x: (Math.min(...points.map(point => point.x)) + Math.max(...points.map(point => point.x))) / 2,
    y: (Math.min(...points.map(point => point.y)) + Math.max(...points.map(point => point.y))) / 2, z: 0,
  };
  const distance = fitCameraDistance(points, target, basis, {
    aspect: viewport.width / viewport.height, fov: 42 * Math.PI / 180, padding: 1.1,
  });
  const project = point => {
    const relative = {x: point.x - target.x, y: point.y - target.y, z: point.z};
    const halfHeight = (distance - dot(relative, basis.outward)) * Math.tan(42 * Math.PI / 360);
    return {
      x: viewport.width / 2 + dot(relative, basis.right) / halfHeight * viewport.height / 2,
      y: viewport.height / 2 - dot(relative, basis.up) / halfHeight * viewport.height / 2,
    };
  };
  const projectedLabels = labels.map(label => label.map(project));
  const fonts = projectedLabels.map(label => (Math.max(...label.map(point => point.y))
    - Math.min(...label.map(point => point.y))) * 12 / 28).sort((a, b) => a - b);
  assert.ok(fonts[0] >= 9, 'Even the distant row should keep a usable code label');
  assert.ok(fonts[Math.floor(fonts.length / 2)] >= 10, 'Ordinary local labels should not collapse into subpixel text');
  for (const label of projectedLabels) {
    for (const page of layout.pages) {
      assert.equal(polygonOverlap(label, rectangle(page.x, page.y, page.width, page.height).map(project)), false);
    }
  }
});
