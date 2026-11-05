/** Source-viewer integration checks with controlled module/PDF promises.
 * These exercise lifecycle and navigation, not WebGL or browser layout.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {deferred, makePdfFixture} from './helpers/pdf-fixture.mjs';

function atlasModule({openResult = null} = {}) {
  const instances = [];
  class PdfAtlas {
    constructor(data, callbacks) {
      this.data = data;
      this.callbacks = callbacks;
      this.disposed = false;
      this.selections = [];
      instances.push(this);
    }

    async open(options) {
      this.options = options;
      if (openResult) await openResult.promise;
    }

    dispose() {
      this.disposed = true;
    }

    setSelection(id, annotationIds) {
      this.selections.push({id, annotationIds});
    }
  }
  return {PdfAtlas, instances};
}

async function openedViewer() {
  const fixture = makePdfFixture();
  await fixture.viewer.open({measureId: 'm1', refs: ['prefix', 'body']});
  return fixture;
}

test('3D overview reuses the loaded PDF and leaves the reading position intact', async () => {
  const {viewer, data, stats} = await openedViewer();
  const module = atlasModule();
  viewer.options.loadAtlas = async () => module;
  const pdf = viewer.pdfDocument;
  const scrollTop = viewer.scroll.scrollTop;
  const pdfRequests = stats.pdfRequests;
  let destroyed = 0;
  pdf.destroy = () => { destroyed++; };
  const cached = Promise.resolve(pdf);
  viewer.pdfCache.set('a', cached);

  assert.equal(await viewer.showAtlas(), true);
  const atlas = module.instances[0];
  assert.equal(atlas.data, data);
  assert.equal(atlas.options.pdf, pdf);
  assert.equal(atlas.options.documentId, 'a');
  assert.equal(atlas.options.pageNumber, 10);
  assert.equal(atlas.options.measureId, 'm1');
  assert.deepEqual([...atlas.options.annotationIds], ['prefix', 'body']);
  assert.notEqual(atlas.options.annotationIds, viewer.selectedIds);
  assert.equal(stats.pdfRequests, pdfRequests);
  assert.equal(viewer.scroll.scrollTop, scrollTop);

  atlas.dispose();
  atlas.callbacks.onClose();
  assert.equal(viewer.atlas, null);
  assert.equal(viewer.opened, true);
  assert.equal(viewer.pdfDocument, pdf);
  assert.equal(viewer.scroll.scrollTop, scrollTop);
  assert.equal(viewer.pdfCache.get('a'), cached);
  viewer.close();
  assert.equal(destroyed, 0);
});

test('late module imports cannot reopen an overview after close, hide, or document change', async t => {
  for (const action of ['close', 'hide', 'document']) {
    await t.test(action, async () => {
      const {viewer} = await openedViewer();
      const loading = deferred();
      const module = atlasModule();
      viewer.options.loadAtlas = () => loading.promise;
      const launch = viewer.showAtlas();

      if (action === 'close') viewer.close();
      if (action === 'hide') viewer.setVisible(false);
      if (action === 'document') await viewer.loadDocument('b', 2);
      loading.resolve(module);

      assert.equal(await launch, false);
      assert.equal(module.instances.length, 0);
      assert.equal(viewer.atlas, null);
      if (action === 'document') assert.equal(viewer.pdfDocument.id, 'b');
      viewer.close();
    });
  }
});

test('hiding the workspace PDF disposes a loading overview without closing the source', async () => {
  const fixture = makePdfFixture();
  const workspace = fixture.createWorkspace();
  await workspace.open({measureId: 'm1', refs: ['body']});
  const opened = deferred();
  const module = atlasModule({openResult: opened});
  workspace.pdf.options.loadAtlas = async () => module;
  const launch = workspace.pdf.showAtlas();
  await fixture.flush();
  assert.equal(module.instances.length, 1);
  const atlas = module.instances[0];
  const pdf = workspace.pdf.pdfDocument;

  workspace.setVisible('pdf', false);
  assert.equal(atlas.disposed, true);
  assert.equal(workspace.pdf.atlas, null);
  assert.equal(workspace.pdf.opened, true);
  assert.equal(workspace.pdf.pdfDocument, pdf);
  opened.resolve();
  assert.equal(await launch, false);
  workspace.setVisible('pdf', true);
  assert.equal(workspace.pdf.pdfDocument, pdf);
  workspace.close();
});

test('an old launch cannot reenable the launcher or replace a newer launch', async () => {
  const {viewer, host} = await openedViewer();
  const firstImport = deferred();
  const secondImport = deferred();
  const oldModule = atlasModule();
  const latestModule = atlasModule();
  let loads = 0;
  viewer.options.loadAtlas = () => (++loads === 1 ? firstImport.promise : secondImport.promise);
  const first = viewer.showAtlas();
  const second = viewer.showAtlas();
  const launcher = host.querySelector('[data-pdf="atlas"]');

  firstImport.resolve(oldModule);
  assert.equal(await first, false);
  assert.equal(oldModule.instances.length, 0);
  assert.equal(launcher.disabled, true, 'The latest launch is still loading.');
  secondImport.resolve(latestModule);
  assert.equal(await second, true);
  assert.equal(viewer.atlas, latestModule.instances[0]);
  assert.equal(launcher.disabled, false);
  viewer.close();
});

test('closing a still-loading overview restores the launcher without closing the PDF', async () => {
  const {viewer, host, flush} = await openedViewer();
  const opened = deferred();
  const module = atlasModule({openResult: opened});
  viewer.options.loadAtlas = async () => module;
  const launch = viewer.showAtlas();
  await flush();
  const atlas = module.instances[0];
  atlas.dispose();
  atlas.callbacks.onClose();

  assert.equal(host.querySelector('[data-pdf="atlas"]').disabled, false);
  assert.equal(viewer.atlas, null);
  assert.equal(viewer.opened, true);
  opened.resolve();
  assert.equal(await launch, false);
  viewer.close();
});

test('failed initialization cleans up the overview and supports retry in the same PDF', async () => {
  const {viewer, host} = await openedViewer();
  const failedOpen = deferred();
  const failingModule = atlasModule({openResult: failedOpen});
  viewer.options.loadAtlas = async () => failingModule;
  const pdf = viewer.pdfDocument;
  const launch = viewer.showAtlas();
  failedOpen.reject(new Error('WebGL unavailable'));

  assert.equal(await launch, false);
  assert.equal(failingModule.instances[0].disposed, true);
  assert.equal(viewer.atlas, null);
  assert.equal(viewer.pdfDocument, pdf);
  assert.equal(viewer.opened, true);
  const notice = host.querySelector('.pdf-atlas-error');
  assert.equal(notice.getAttribute('role'), 'alert');
  assert.match(notice.textContent, /WebGL unavailable/);
  assert.equal(host.querySelector('[data-pdf="atlas"]').disabled, false);

  const retryModule = atlasModule();
  viewer.options.loadAtlas = async () => retryModule;
  assert.equal(await viewer.showAtlas(), true);
  assert.equal(host.querySelector('.pdf-atlas-error'), null);
  assert.equal(retryModule.instances[0].options.pdf, pdf);
  viewer.close();
});

test('region navigation retains all source IDs and uses the representative source rectangle', async () => {
  const {viewer, data} = await openedViewer();
  const module = atlasModule();
  viewer.options.loadAtlas = async () => module;
  await viewer.showAtlas();
  const atlas = module.instances[0];
  const ids = ['prefix', 'body'];
  const box = data.annotationById.get('body').boxes[1];
  const navigated = [];
  const shown = [];
  viewer.goAnnotation = (annotation, targetBox) => navigated.push({annotation, box: targetBox});
  viewer.showAnnotation = annotationIds => shown.push(annotationIds);

  atlas.callbacks.onOpenRegion({page: 10, annotationIds: ids, box});

  assert.equal(atlas.disposed, true);
  assert.equal(viewer.atlas, null);
  assert.equal(viewer.opened, true);
  assert.equal(navigated.length, 1);
  assert.equal(navigated[0].annotation.doc, 'a');
  assert.equal(navigated[0].annotation.page, 10);
  assert.equal(navigated[0].box, box);
  assert.equal(shown[0], ids);
  viewer.close();
});

test('page and measure navigation use the existing viewer routes', async () => {
  const {viewer} = await openedViewer();
  const module = atlasModule();
  viewer.options.loadAtlas = async () => module;
  const visitedPages = [];
  const owners = [];
  viewer.goPage = page => visitedPages.push(page);
  viewer.navigateOwner = owner => owners.push(owner);

  await viewer.showAtlas();
  module.instances[0].callbacks.onOpenPage(11);
  assert.deepEqual(visitedPages, [11]);
  assert.equal(module.instances[0].disposed, true);

  await viewer.showAtlas();
  const measure = {id: 'm2', title: 'Zweite Maßnahme', annotationIds: ['other']};
  module.instances[1].callbacks.onOpenMeasure(measure);
  assert.equal(module.instances[1].disposed, true);
  assert.equal(owners[0].measure_id, 'm2');
  assert.equal(owners[0].label, measure.title);
  assert.equal(owners[0].annotationIds, measure.annotationIds);
  viewer.close();
});

test('measure-context changes update an open overview and an old close cannot discard its replacement', async () => {
  const {viewer} = await openedViewer();
  const module = atlasModule();
  viewer.options.loadAtlas = async () => module;
  await viewer.showAtlas();
  const first = module.instances[0];
  viewer.setMeasureContext('m2');
  assert.equal(first.selections.length, 1);
  assert.equal(first.selections[0].id, 'm2');
  assert.deepEqual([...first.selections[0].annotationIds], []);

  await viewer.showAtlas();
  const second = module.instances[1];
  assert.equal(first.disposed, true);
  const obsoleteNavigation = [];
  viewer.goPage = value => obsoleteNavigation.push(value);
  viewer.goAnnotation = value => obsoleteNavigation.push(value);
  viewer.showAnnotation = value => obsoleteNavigation.push(value);
  viewer.navigateOwner = value => obsoleteNavigation.push(value);
  first.callbacks.onClose();
  first.callbacks.onOpenPage(11);
  first.callbacks.onOpenRegion({page: 10, annotationIds: ['body']});
  first.callbacks.onOpenMeasure({id: 'm1', annotationIds: ['body']});
  assert.deepEqual(obsoleteNavigation, []);
  assert.equal(viewer.atlas, second);
  assert.equal(second.disposed, false);
  viewer.close();
  assert.equal(second.disposed, true);
});
