import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as model from '../web/js/pdf-atlas-model.js';
import {beamFootprintsForPage} from '../web/js/pdf-atlas-beam-footprints.js';
import {overviewLabelMargin} from '../web/js/pdf-atlas-camera.js';
import {mergeHighlightRegions} from '../web/js/pdf-highlight-regions.js';
import {deferred, makePdfFixture} from './helpers/pdf-fixture.mjs';

const source = readFileSync(new URL('../web/js/pdf-atlas.js', import.meta.url), 'utf8')
  .replace(/^import[\s\S]*?;\n/gm, '')
  .replace(/^export \{connectionsPerPage\};\n/m, '')
  .replace(/^export (class|function) /gm, '$1 ');
const flush = () => new Promise(resolve => setImmediate(resolve));

/**
 * Exercise the real controller queue without WebGL or a fabricated PDF renderer.
 * PDF tasks are controllable promises; the canvas double records allocation and
 * release. The painter has its own real-Canvas tests. UI-only methods are skipped.
 */
function fixture(count, {automatic = false, holdGetPage = false, width = 1000, height = 1000} = {}) {
  const stats = {jobs: [], canvases: [], uploads: [], painted: [], clearedTextures: 0, active: 0, maxActive: 0, maxPixels: 0, destroyed: 0, sceneDisposals: 0};
  const pixelCount = () => stats.canvases.reduce((sum, canvas) => sum + canvas.width * canvas.height, 0);
  const makeCanvas = () => {
    const canvas = {width: 0, height: 0};
    canvas.getContext = () => ({canvas});
    stats.canvases.push(canvas);
    return canvas;
  };
  const context = vm.createContext({
    ...model, overviewLabelMargin, mergeHighlightRegions, beamFootprintsForPage,
    paintHighlightRegions(_context, regions) { stats.painted.push(regions.map(region => region.kind)); },
    PdfAtlasScene: class {},
    document: {createElement(tag) { assert.equal(tag, 'canvas'); return makeCanvas(); }},
    window: {devicePixelRatio: 1}, setTimeout, clearTimeout, console,
  });
  vm.runInContext(source + '\nglobalThis.Controller = PdfAtlas; globalThis.groupConnections = connectionsPerPage;', context);
  const atlas = new context.Controller({});
  const retry = {hidden: true};
  atlas.pages = Array.from({length: count}, (_, index) => ({number: index + 1, width, height, x: 0, y: 0}));
  atlas.layout = {pages: atlas.pages, width, height};
  atlas.documentId = 'doc';
  atlas.annotations = [];
  atlas.measures = [];
  atlas.measureById = new Map();
  atlas.visiblePages = new Set(atlas.pages.map(page => page.number));
  atlas.window = {start: 0, end: count, index: 0, count: 1};
  atlas.status = {};
  atlas.dialog = {querySelector() { return retry; }, close() {}, remove() {}};
  atlas.scene = {
    pagePixelSize: () => ({width: 10000, height: 10000, visible: true}),
    setPageTexture(number, canvas) { stats.uploads.push({number, canvas}); },
    setLayout() {},
    clearPageTextures() { stats.clearedTextures++; },
    dispose() { stats.sceneDisposals++; },
  };
  atlas.available = {width: 1000, height: 800};
  atlas.renderCards = atlas.renderControls = atlas.updateActiveMeasure = atlas.updateFilterControls = () => {};
  const pages = atlas.pages.map(info => ({
    getViewport: ({scale}) => ({width: info.width * scale, height: info.height * scale}),
    render({canvasContext}) {
      const result = deferred();
      const job = {number: info.number, cancelled: false, settled: false, canvas: canvasContext.canvas};
      stats.active++;
      stats.maxActive = Math.max(stats.maxActive, stats.active);
      stats.maxPixels = Math.max(stats.maxPixels, pixelCount());
      const finish = (kind, value) => {
        if (job.settled) return;
        job.settled = true;
        stats.active--;
        result[kind](value);
      };
      job.resolve = () => finish('resolve');
      job.reject = error => finish('reject', error);
      stats.jobs.push(job);
      if (automatic) job.resolve();
      // Cancellation deliberately need not settle the promise: generation guards
      // must also reject late successful work from an old page window.
      return {promise: result.promise, cancel() { job.cancelled = true; }};
    },
  }));
  const pageRequests = [];
  atlas.pdf = {
    numPages: count,
    getPage(number) {
      if (!holdGetPage) return Promise.resolve(pages[number - 1]);
      const request = deferred();
      pageRequests.push({number, resolve: () => request.resolve(pages[number - 1])});
      return request.promise;
    },
    destroy() { stats.destroyed++; },
    cleanup() { stats.destroyed++; },
  };
  return {atlas, stats, retry, pageRequests, makeCanvas, groupConnections: context.groupConnections};
}

/** Real controller and DOM-building paths, with no browser or graphics engine. */
function controlsFixture(pageCount = 3) {
  const {document, window, Node} = makePdfFixture();
  const documentListeners = [];
  document.addEventListener = (type, listener, options) => {
    documentListeners.push({type, listener, options});
  };
  document.removeEventListener = (type, listener, options) => {
    const index = documentListeners.findIndex(entry => entry.type === type
      && entry.listener === listener && entry.options === options);
    if (index >= 0) documentListeners.splice(index, 1);
  };
  Node.prototype.addEventListener = function() {};
  Node.prototype.removeEventListener = function() {};
  Node.prototype.showModal = function() { this.open = true; };
  Node.prototype.close = function() { this.open = false; };
  Node.prototype.getContext = function() { return {fillRect() {}, strokeRect() {}}; };
  Node.prototype.replaceChildren = function(...children) {
    for (const child of [...this.children]) child.remove();
    this.append(...children);
  };
  document.createDocumentFragment = () => new Node('fragment');
  const measures = ['a', 'b', 'c', 'shared-only'].map(id => ({id, code: id.toUpperCase(), title: `Maßnahme ${id}`}));
  const annotation = (id, page, box, owners) => ({id, doc: 'doc', page, boxes: [box], owners: owners.map(measure_id => ({measure_id}))});
  const annotations = [
    annotation('a1', 1, [10, 10, 80, 30], ['a']),
    annotation('shared1', 1, [100, 70, 160, 90], ['a', 'shared-only']),
    annotation('a2', 2, [10, 10, 80, 30], ['a']),
    annotation('b2', 2, [200, 10, 270, 30], ['b']),
    annotation('shared2', 2, [100, 70, 160, 90], ['a', 'b']),
    annotation('c3', 3, [10, 10, 80, 30], ['c']),
  ].filter(row => row.page <= pageCount);
  const catalogue = {
    annotations, byId: new Map(measures.map(measure => [measure.id, measure])),
    byDoc: new Map([['doc', {id: 'doc', title: 'Dokument'}]]),
  };
  const context = vm.createContext({
    ...model, overviewLabelMargin, mergeHighlightRegions, beamFootprintsForPage, paintHighlightRegions() {},
    PdfAtlasScene: class {}, document, window, setTimeout, clearTimeout, console,
  });
  vm.runInContext(source + '\nglobalThis.Controller = PdfAtlas;', context);
  const stats = {layouts: [], connections: [], renderPlans: 0, regions: [], focusedPages: [], closes: 0};
  const atlas = new context.Controller(catalogue, {
    onOpenRegion: region => stats.regions.push(region),
    onClose: () => { stats.closes++; },
  });
  atlas.pdf = {numPages: pageCount};
  atlas.documentId = 'doc';
  atlas.measures = model.documentMeasureNodes(catalogue, 'doc');
  atlas.measureById = new Map(atlas.measures.map(measure => [measure.id, measure]));
  atlas.annotations = annotations;
  atlas.buildShell();
  atlas.search.value = '';
  atlas.pages = Array.from({length: pageCount}, (_, index) => ({number: index + 1, width: 600, height: 1000}));
  atlas.scene = {
    resize() {},
    setLayout(layout, arrangement) { stats.layouts.push({layout, arrangement}); },
    setMeasureNodes(arrangement) { stats.lastPins = arrangement; },
    setConnections(links, options) { stats.connections.push({links: Array.from(links), options}); },
    setActiveMeasure() {}, clearPageTextures() {},
    focusPage(page) { stats.focusedPages.push(page); },
    dispose() {},
  };
  atlas.queuePageRenders = () => { stats.renderPlans++; };
  atlas.viewport.clientWidth = 1280;
  atlas.viewport.clientHeight = 720;
  atlas.relayout({initial: true});
  return {atlas, stats, document, documentListeners};
}

async function settle(atlas) {
  for (let attempt = 0; attempt < 50; attempt++) {
    await flush();
    if (!atlas.workers && !atlas.renderQueue.length) return;
  }
  assert.fail('Controller did not drain its bounded render queue');
}

test('PDF rendering uses at most two concurrent jobs and eventually uploads every requested page', async () => {
  const {atlas, stats} = fixture(5);
  atlas.queuePageRenders();
  await flush();
  assert.equal(stats.jobs.length, 2);
  for (let attempt = 0; attempt < 5; attempt++) {
    for (const job of stats.jobs.filter(job => !job.settled)) job.resolve();
    await flush();
  }
  await settle(atlas);
  assert.equal(stats.maxActive, 2);
  assert.equal(stats.uploads.length, 5);
  assert.equal(atlas.textures.size, 5);
  assert.equal(atlas.reservations.size, 0);
  atlas.dispose();
});

test('changing the grid cancels old jobs and retains a replacement queued for the same page', async () => {
  const {atlas, stats} = fixture(2);
  atlas.queuePageRenders();
  await flush();
  const oldJobs = stats.jobs.slice();
  atlas.grids = [{columns: 1, rows: 1, capacity: 1}];
  atlas.gridIndex = atlas.viewIndex = 0;
  atlas.displayWindow();
  assert.ok(oldJobs.every(job => job.cancelled));
  for (const job of oldJobs) job.resolve();
  await flush();
  assert.equal(stats.uploads.length, 0, 'Old successful promises must not update the new scene');
  assert.ok(oldJobs.every(job => job.canvas.width === 0 && job.canvas.height === 0));
  const replacement = stats.jobs.find(job => !oldJobs.includes(job));
  assert.ok(replacement, 'A reserved old job must not consume the replacement request');
  assert.equal(replacement.number, 1);
  replacement.resolve();
  await settle(atlas);
  assert.deepEqual(stats.uploads.map(upload => upload.number), [1]);
  atlas.dispose();
});

test('dispose ignores pending page fetches and leaves the shared PDF alive', async () => {
  const {atlas, stats, pageRequests} = fixture(3, {holdGetPage: true});
  atlas.queuePageRenders();
  assert.equal(pageRequests.length, 2);
  atlas.dispose();
  atlas.dispose();
  for (const request of pageRequests) request.resolve();
  await settle(atlas);
  assert.equal(stats.jobs.length, 0);
  assert.equal(stats.canvases.length, 0);
  assert.equal(stats.sceneDisposals, 1);
  assert.equal(stats.destroyed, 0);
  assert.equal(atlas.reservations.size, 0);
});

test('dispose cancels active rendering and clears late canvases without uploading them', async () => {
  const {atlas, stats} = fixture(1);
  atlas.queuePageRenders();
  await flush();
  atlas.dispose();
  assert.equal(stats.jobs[0].cancelled, true);
  stats.jobs[0].resolve();
  await settle(atlas);
  assert.equal(stats.uploads.length, 0);
  assert.equal(stats.jobs[0].canvas.width, 0);
  assert.equal(stats.jobs[0].canvas.height, 0);
  assert.equal(stats.destroyed, 0);
});

test('context loss invalidates both active renders and pending page fetches', async () => {
  const {atlas, stats, pageRequests} = fixture(2, {holdGetPage: true});
  atlas.queuePageRenders();
  pageRequests[0].resolve();
  await flush();
  atlas.contextLost();
  assert.equal(stats.jobs[0].cancelled, true);
  stats.jobs[0].resolve();
  pageRequests[1].resolve();
  await settle(atlas);
  assert.equal(stats.jobs.length, 1, 'A late page fetch must not start rendering into a lost context');
  assert.equal(stats.uploads.length, 0);
  assert.equal(stats.jobs[0].canvas.width, 0);
  assert.equal(atlas.reservations.size, 0);
  assert.match(atlas.status.textContent, /unterbrochen/);
  atlas.dispose();
});

test('a failed render exposes retry and a successful retry supplies the missing texture', async () => {
  const {atlas, stats, retry} = fixture(1);
  atlas.queuePageRenders();
  await flush();
  stats.jobs[0].reject(new Error('PDF-Testfehler'));
  await settle(atlas);
  assert.equal(atlas.renderErrors.get(1), 'PDF-Testfehler');
  assert.equal(retry.hidden, false);
  assert.match(atlas.status.title, /Seite 1: PDF-Testfehler/);
  atlas.action('retry');
  await flush();
  assert.equal(stats.jobs.length, 2);
  stats.jobs[1].resolve();
  await settle(atlas);
  assert.equal(atlas.textures.size, 1);
  assert.equal(atlas.renderErrors.size, 0);
  assert.equal(retry.hidden, true);
  atlas.dispose();
});

test('expanding a view downsizes retained textures when needed instead of leaving new pages blank', async () => {
  const {atlas, stats, makeCanvas} = fixture(20, {automatic: true});
  for (let number = 1; number <= 10; number++) {
    const canvas = makeCanvas();
    canvas.width = canvas.height = 1000;
    atlas.textures.set(number, {canvas, scale: 1, pixels: 1_000_000});
  }
  atlas.queuePageRenders();
  await settle(atlas);
  assert.equal(atlas.textures.size, 20, 'Retained high-resolution pages must not starve newly visible pages');
  assert.ok(stats.maxPixels <= 12_000_000, 'Simultaneous old, new and in-flight canvases stay bounded');
  assert.ok(atlas.allocatedPixels() <= 12_000_000);
  atlas.dispose();
});

test('rounded canvas dimensions respect the per-page pixel cap', async () => {
  const {atlas, stats} = fixture(3, {automatic: true, width: 613.3, height: 859.7});
  atlas.queuePageRenders();
  await settle(atlas);
  assert.equal(atlas.textures.size, 3);
  for (const {canvas} of stats.uploads) assert.ok(canvas.width * canvas.height <= 1_000_000);
  atlas.dispose();
});

test('page connections preserve direct/shared distinctions and choose an actual weighted representative anchor', () => {
  const {groupConnections} = fixture(0);
  const links = [
    {pageNumber: 1, kind: 'direct', anchor: {x: 0, y: 0}, weight: 1},
    {pageNumber: 1, kind: 'direct', anchor: {x: 100, y: 100}, weight: 9},
    {pageNumber: 1, kind: 'shared', anchor: {x: 50, y: 20}, weight: 2},
    {pageNumber: 2, kind: 'direct', anchor: {x: 10, y: 15}, weight: 1},
  ];
  const result = Array.from(groupConnections(links));
  assert.deepEqual(result, [links[1], links[2], links[3]]);
  assert.ok(result.every(link => links.includes(link)), 'No new anchor is invented between text regions');
});

test('the initial controls select visible measures, direct assignments and B with all-measure flow off', () => {
  const {atlas} = controlsFixture();
  assert.equal(atlas.onlyVisibleMeasures, true);
  assert.equal(atlas.assignmentMode, 'direct');
  assert.equal(atlas.layoutMode, 'perimeter');
  assert.equal(atlas.showAllDirect, false);
  for (const action of ['measures-visible', 'assignment-direct', 'layout-perimeter']) {
    assert.equal(atlas.dialog.querySelector(`[data-action="${action}"]`).getAttribute('aria-pressed'), 'true');
  }
  assert.equal(atlas.dialog.querySelector('[data-action="all-direct"]').getAttribute('aria-pressed'), 'false');
  atlas.dispose();
});

test('a custom grid preserves the page anchor, survives resizing and reports invalid input without changing the view', () => {
  const {atlas} = controlsFixture(141);
  assert.equal(atlas.applyCustomGrid(12, 2), true);
  atlas.viewIndex = 5;
  atlas.displayWindow();
  assert.equal(atlas.window.start, 120);
  assert.equal(atlas.applyCustomGrid(3, 2), true);
  assert.equal(atlas.window.start, 120);
  assert.equal(atlas.window.end, 126);
  atlas.viewport.clientWidth = 700;
  atlas.relayout();
  assert.equal(atlas.currentGrid().columns, 3);
  assert.equal(atlas.currentGrid().rows, 2);
  assert.equal(atlas.window.start, 120);
  const previous = atlas.customGrid;
  for (const invalid of [[0, 2], [2.5, 2], [Infinity, 1], [1024, 1024]]) {
    assert.equal(atlas.applyCustomGrid(...invalid), false);
    assert.equal(atlas.customGrid, previous);
    assert.equal(atlas.gridError.hidden, false);
  }
  atlas.viewIndex = 23;
  atlas.displayWindow();
  assert.equal(atlas.window.end, 141);
  assert.equal(atlas.dialog.querySelectorAll('.pdf-atlas-custom-preview .is-empty').length, 3);
  atlas.action('grid-auto');
  assert.equal(atlas.customGrid, null);
  assert.equal(atlas.window.start, 0);
  assert.equal(atlas.window.end, 141);
  atlas.dispose();
});

test('visible-measure filtering follows all current source regions independently of assignment mode', () => {
  const {atlas} = controlsFixture();
  atlas.applyCustomGrid(1, 1);
  assert.deepEqual(Array.from(atlas.shownMeasureIds).sort(), ['a', 'shared-only']);
  atlas.setSelection('a');
  assert.ok(atlas.currentLinks.every(link => link.kind === 'direct'));
  assert.ok(atlas.shownMeasureIds.has('shared-only'), 'The direct filter must not hide a measure present through shared evidence');
  atlas.action('next');
  assert.deepEqual(Array.from(atlas.shownMeasureIds).sort(), ['a', 'b']);
  atlas.action('next');
  assert.deepEqual(Array.from(atlas.shownMeasureIds), ['c']);
  assert.equal(atlas.activeMeasure(), null);
  assert.equal(atlas.pinnedMeasure, 'a', 'A temporary page filter does not discard the pinned identity');
  assert.equal(atlas.currentLinks.length, 0);
  atlas.action('measures-all');
  assert.equal(atlas.shownMeasureIds.size, 4);
  assert.equal(atlas.activeMeasure().id, 'a');
  atlas.action('measures-visible');
  atlas.action('first');
  assert.equal(atlas.activeMeasure().id, 'a');
  atlas.dispose();
});

test('all-direct mode keeps each measure link, animates the full plan and does not rebuild it on hover', () => {
  const {atlas, stats} = controlsFixture();
  atlas.setSelection('a');
  assert.deepEqual([...new Set(atlas.currentLinks.map(link => link.measureId))], ['a']);
  atlas.action('all-direct');
  assert.equal(atlas.showAllDirect, true);
  assert.deepEqual([...new Set(atlas.currentLinks.map(link => link.measureId))].sort(), ['a', 'b', 'c']);
  assert.ok(atlas.currentLinks.every(link => link.kind === 'direct'));
  assert.equal(atlas.currentConnections.length, 4, 'Page-level reduction retains A and B as separate links on page 2');
  assert.equal(stats.connections.at(-1).options.animateFlow, true);
  const beforeHover = stats.connections.length;
  atlas.hoverCard([...atlas.cards.values()].find(card => card.dataset.measure === 'b'));
  assert.equal(stats.connections.length, beforeHover);
  atlas.action('assignment-shared');
  assert.equal(atlas.showAllDirect, false);
  assert.equal(atlas.dialog.querySelector('[data-action="all-direct"]').disabled, true);
  assert.ok(atlas.currentLinks.every(link => link.kind === 'shared'));
  assert.equal(stats.connections.at(-1).options.animateFlow, false);
  atlas.action('all-direct');
  assert.equal(atlas.showAllDirect, false);
  atlas.dispose();
});

test('C repeats a measure per page with unique node identities and retains the selected custom grid across B/C switches', () => {
  const {atlas} = controlsFixture();
  atlas.applyCustomGrid(3, 1);
  atlas.setSelection('a');
  atlas.action('layout-pages');
  const nodes = atlas.layoutNodes.filter(node => node.measureId === 'a');
  assert.equal(nodes.length, 2);
  assert.equal(new Set(nodes.map(node => node.id)).size, 2);
  assert.deepEqual(Array.from(nodes, node => node.pageNumber).sort(), [1, 2]);
  assert.ok(atlas.currentConnections.every(link => nodes.some(node => node.id === link.nodeId && node.pageNumber === link.pageNumber)));
  assert.equal([...atlas.cards.values()].filter(card => card.dataset.measure === 'a').length, 2);
  atlas.action('layout-perimeter');
  assert.equal(atlas.layoutNodes.filter(node => node.measureId === 'a').length, 1);
  assert.equal(atlas.currentGrid().columns, 3);
  assert.equal(atlas.currentGrid().rows, 1);
  assert.equal(atlas.pinnedMeasure, 'a');
  atlas.dispose();
});

test('beam shape targets only safe regions, without scheduling PDF renders or replacing the board', () => {
  const {atlas, stats} = controlsFixture();
  atlas.setSelection('a');
  const before = stats.renderPlans;
  const layouts = stats.layouts.length;
  assert.equal(atlas.connectionShape, 'line');
  atlas.action('shape-beam');
  assert.equal(stats.connections.at(-1).options.shape, 'beam');
  assert.ok(atlas.currentConnections.length > 0);
  const pageOne = atlas.currentConnections.find(link => link.pageNumber === 1);
  assert.deepEqual(pageOne.footprints[0], [
    {x: 10, y: 10}, {x: 80, y: 10}, {x: 80, y: 30}, {x: 10, y: 30},
  ]);
  atlas.action('all-direct');
  assert.equal(stats.connections.at(-1).options.animateFlow, true);
  atlas.action('shape-line');
  assert.ok(atlas.currentConnections.every(link => !link.footprints));
  assert.equal(stats.connections.at(-1).options.animateFlow, true);
  assert.equal(stats.renderPlans, before);
  assert.equal(stats.layouts.length, layouts);
  atlas.dispose();
});

test('C chooses a physical origin, keeps disjoint regions separate and lets shared owners use one pin', () => {
  const {atlas, stats} = controlsFixture();
  atlas.annotations.push({id: 'a1-later', doc: 'doc', page: 1,
    boxes: [[10, 280, 80, 300]], owners: [{measure_id: 'a'}]});
  atlas.regions.delete(1);
  atlas.action('layout-pages');
  const board = atlas.layout;
  atlas.action('links-region');
  atlas.setSelection('a');
  const sources = atlas.layoutNodes.filter(node => node.pageNumber === 1 && node.measureIds.includes('a'));
  assert.equal(sources.length, 2);
  assert.ok(sources.every(node => atlas.currentConnections.some(link => link.nodeId === node.id
    && link.anchor.x === node.anchor.x && link.anchor.y === node.anchor.y)));
  const first = atlas.cards.get(sources[0].id);
  atlas.hoverCard(first);
  assert.ok(atlas.currentConnections.some(link => link.pageNumber === 2 && link.sourceNodeId === sources[0].id));
  atlas.selectCard(first);
  atlas.hoverCard(null);
  assert.equal(atlas.pinnedNodeId, sources[0].id);
  atlas.selectCard(atlas.cards.get(sources[1].id));
  atlas.action('read');
  assert.deepEqual([...stats.regions.at(-1).annotationIds], ['a1-later']);
  atlas.action('all-direct');
  assert.ok(atlas.currentConnections.every(link => !link.sourceNodeId));

  atlas.action('assignment-shared');
  atlas.setSelection('shared-only');
  assert.equal(atlas.layout, board);
  const shared = atlas.layoutNodes.filter(node => node.pageNumber === 1);
  assert.equal(shared.length, 1);
  assert.deepEqual([...shared[0].measureIds].sort(), ['a', 'shared-only']);
  assert.equal(atlas.currentConnections[0].nodeId, shared[0].id);
  const card = atlas.cards.get(shared[0].id);
  assert.ok(card.classList.contains('is-active'));
  atlas.selectCard(card);
  assert.equal(atlas.searchResults.hidden, false);
  assert.equal(atlas.searchResults.querySelectorAll('button[data-measure]').length, 2);
  assert.equal(stats.lastPins.nodes, atlas.layoutNodes);
  atlas.dispose();
});

test('assignment filtering controls painting and hit testing while preserving cached source regions', async () => {
  const {atlas, stats} = fixture(1, {automatic: true});
  atlas.annotations = [
    {id: 'direct', doc: 'doc', page: 1, boxes: [[10, 10, 80, 30]], owners: [{measure_id: 'a'}]},
    {id: 'shared', doc: 'doc', page: 1, boxes: [[10, 70, 80, 90]], owners: [{measure_id: 'a'}, {measure_id: 'b'}]},
  ];
  atlas.queuePageRenders();
  await settle(atlas);
  const original = atlas.regions.get(1);
  assert.deepEqual(Array.from(stats.painted.at(-1)), ['direct']);
  atlas.changeAssignmentMode('shared');
  await settle(atlas);
  assert.deepEqual(Array.from(stats.painted.at(-1)), ['shared']);
  assert.equal(atlas.regions.get(1), original);
  assert.equal(stats.clearedTextures, 1);
  atlas.changeAssignmentMode('global');
  await settle(atlas);
  assert.deepEqual(Array.from(stats.painted.at(-1)), []);
  atlas.dispose();

  const controls = controlsFixture();
  controls.atlas.openRegion({pageNumber: 1, point: {x: 120, y: 80}});
  assert.equal(controls.stats.regions.length, 0, 'A shared area hidden by the direct filter must not be hit');
  assert.deepEqual(controls.stats.focusedPages, [1]);
  controls.atlas.openRegion({pageNumber: 1, point: {x: 20, y: 20}});
  assert.deepEqual(Array.from(controls.stats.regions[0].annotationIds), ['a1']);
  controls.atlas.action('assignment-global');
  assert.equal(controls.atlas.currentLinks.length, 0);
  const note = controls.atlas.dialog.querySelector('.pdf-atlas-assignment-note');
  assert.equal(note.hidden, false);
  assert.match(note.textContent, /keine ausdrücklich/);
  controls.atlas.dispose();
});

test('Read follows the visible assignment filter, keeps every region reference and is disabled for empty results', () => {
  const {atlas, stats} = controlsFixture();
  atlas.annotations.push({
    id: 'shared-copy', doc: 'doc', page: 1, boxes: [[100, 70, 160, 90]],
    owners: [{measure_id: 'a'}, {measure_id: 'shared-only'}],
  });
  atlas.regions.delete(1);
  atlas.displayWindow();
  atlas.setSelection('a');
  atlas.action('read');
  assert.deepEqual(Array.from(stats.regions.at(-1).annotationIds), ['a1']);
  atlas.action('assignment-shared');
  atlas.action('read');
  assert.equal(stats.regions.at(-1).page, 1);
  assert.deepEqual(Array.from(stats.regions.at(-1).annotationIds).sort(), ['shared-copy', 'shared1']);
  assert.deepEqual(Array.from(stats.regions.at(-1).box), [100, 70, 160, 90]);
  atlas.action('assignment-global');
  assert.equal(atlas.detail.querySelector('[data-action="read"]').disabled, true);
  assert.equal(atlas.detail.querySelector('[data-action="open-measure"]').disabled, false);
  const reads = stats.regions.length;
  atlas.action('read');
  assert.equal(stats.regions.length, reads, 'An empty global result must not fall back to an unrelated source');
  atlas.action('assignment-direct');
  atlas.applyCustomGrid(1, 1);
  atlas.action('measures-all');
  atlas.action('last');
  assert.equal(atlas.activeMeasure().id, 'a');
  assert.equal(atlas.detail.querySelector('[data-action="read"]').disabled, true);
  assert.equal(atlas.detail.querySelector('[data-action="open-measure"]').disabled, false);
  atlas.dispose();
});

test('Escape is captured outside the dialog, clears search first and removes its listener when closing', () => {
  const {atlas, stats, document, documentListeners} = controlsFixture(15);
  atlas.applyCustomGrid(7, 2);
  atlas.action('last');
  assert.equal(atlas.dialog.querySelector('[data-action="last"]').disabled, true);
  // Disabling the focused Last button can move real browser focus to the body.
  document.activeElement = document.body;
  const capture = documentListeners.find(entry => entry.type === 'keydown' && entry.options?.capture);
  assert.ok(capture, 'Modal Escape must be owned at document capture phase');
  const escape = () => {
    const event = {
      key: 'Escape', target: document.body, defaultPrevented: false, propagationStopped: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() { this.propagationStopped = true; },
    };
    capture.listener(event);
    return event;
  };
  atlas.search.value = 'a';
  atlas.searchMeasures();
  assert.equal(atlas.searchResults.hidden, false);
  const first = escape();
  assert.equal(first.defaultPrevented, true);
  assert.equal(first.propagationStopped, true);
  assert.equal(atlas.searchResults.hidden, true);
  assert.equal(atlas.search.value, '');
  assert.equal(atlas.disposed, false);
  assert.equal(stats.closes, 0);
  document.activeElement = document.body;
  const second = escape();
  assert.equal(second.defaultPrevented, true);
  assert.equal(second.propagationStopped, true);
  assert.equal(atlas.disposed, true);
  assert.equal(stats.closes, 1);
  assert.equal(documentListeners.some(entry => entry.listener === capture.listener), false);
  const afterClose = escape();
  assert.equal(afterClose.defaultPrevented, false);
  assert.equal(stats.closes, 1);
});

test('tall, wide and large custom-grid previews stay within one canvas instead of overflowing miniature tracks', () => {
  const {atlas} = controlsFixture();
  for (const [columns, rows] of [[1, 20], [50, 1], [256, 256]]) {
    const capacity = columns * rows;
    const preview = atlas.gridMiniature({columns, rows, capacity}, {start: 0, end: 3}, true);
    assert.equal(preview.tagName, 'CANVAS');
    assert.equal(preview.children.length, 0);
    assert.equal(preview.width, columns * 3);
    assert.equal(preview.height, rows * 3);
  }
  const small = atlas.gridMiniature({columns: 2, rows: 3, capacity: 6}, {start: 0, end: 3}, true);
  assert.equal(small.tagName, 'SPAN');
  assert.equal(small.children.length, 6);
  assert.equal(small.querySelectorAll('.is-empty').length, 3);
  atlas.dispose();
});
