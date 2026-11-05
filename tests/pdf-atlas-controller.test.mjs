import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as model from '../web/js/pdf-atlas-model.js';
import {overviewLabelMargin} from '../web/js/pdf-atlas-camera.js';
import {mergeHighlightRegions} from '../web/js/pdf-highlight-regions.js';
import {deferred} from './helpers/pdf-fixture.mjs';

const source = readFileSync(new URL('../web/js/pdf-atlas.js', import.meta.url), 'utf8')
  .replace(/^import[\s\S]*?;\n/gm, '')
  .replace(/^export (class|function) /gm, '$1 ');
const flush = () => new Promise(resolve => setImmediate(resolve));

/**
 * Exercise the real controller queue without WebGL or a fabricated PDF renderer.
 * PDF tasks are controllable promises; the canvas double records allocation and
 * release. The painter has its own real-Canvas tests. UI-only methods are skipped.
 */
function fixture(count, {automatic = false, holdGetPage = false, width = 1000, height = 1000} = {}) {
  const stats = {jobs: [], canvases: [], uploads: [], active: 0, maxActive: 0, maxPixels: 0, destroyed: 0, sceneDisposals: 0};
  const pixelCount = () => stats.canvases.reduce((sum, canvas) => sum + canvas.width * canvas.height, 0);
  const makeCanvas = () => {
    const canvas = {width: 0, height: 0};
    canvas.getContext = () => ({canvas});
    stats.canvases.push(canvas);
    return canvas;
  };
  const context = vm.createContext({
    ...model, overviewLabelMargin, mergeHighlightRegions, paintHighlightRegions() {}, PdfAtlasScene: class {},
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
    dispose() { stats.sceneDisposals++; },
  };
  atlas.available = {width: 1000, height: 800};
  atlas.renderCards = atlas.renderControls = atlas.updateActiveMeasure = () => {};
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
