import {
  choosePageGrid, documentMeasureNodes, gridOptions, layoutPageGrid,
  layoutPerimeter, pageHighlightRectangles, pageWindow, viewIndexForPage,
} from './pdf-atlas-model.js';
import {mergeHighlightRegions} from './pdf-highlight-regions.js';
import {paintHighlightRegions} from './pdf-region-painter.js';
import {PdfAtlasScene} from './pdf-atlas-scene.js';
import {overviewLabelMargin} from './pdf-atlas-camera.js';

const PAGE_GAP = 18;
const MAX_PAGE_PIXELS = 1_000_000;
const CACHE_PIXELS = 12_000_000;
const TARGET_PIXELS = 10_000_000;
const RENDER_WORKERS = 2;

function rasterPixels(page, scale) {
  return Math.ceil(page.width * scale) * Math.ceil(page.height * scale);
}

function limitedRasterScale(page, desired) {
  if (rasterPixels(page, desired) <= MAX_PAGE_PIXELS) return desired;
  let lower = 0, upper = desired;
  for (let step = 0; step < 24; step++) {
    const middle = (lower + upper) / 2;
    if (rasterPixels(page, middle) <= MAX_PAGE_PIXELS) lower = middle;
    else upper = middle;
  }
  return lower;
}

function contains(box, point) {
  return point.x >= box[0] && point.x <= box[2]
    && point.y >= box[1] && point.y <= box[3];
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

/** Pick an existing region anchor near the area-weighted centre on each page.
 * Shared and direct evidence remain separate; no line ends in empty page space.
 */
export function connectionsPerPage(links) {
  const groups = new Map();
  for (const link of links) {
    const key = `${link.pageNumber}:${link.kind}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(link);
  }
  return [...groups.values()].map(group => {
    const weight = group.reduce((sum, link) => sum + link.weight, 0);
    const centre = {
      x: group.reduce((sum, link) => sum + link.anchor.x * link.weight, 0) / weight,
      y: group.reduce((sum, link) => sum + link.anchor.y * link.weight, 0) / weight,
    };
    return group.reduce((best, link) => {
      const distance = Math.hypot(link.anchor.x - centre.x, link.anchor.y - centre.y);
      const previous = Math.hypot(best.anchor.x - centre.x, best.anchor.y - centre.y);
      return distance < previous ? link : best;
    });
  });
}

/**
 * Modal spatial companion to SourceViewer. The shared PDF and catalogue stay
 * owned by SourceViewer; this class owns only its dialog, canvas textures and
 * cancellable render tasks. Source annotations never change during grouping.
 *
 * @see PdfAtlasScene for camera/GPU ownership.
 * @see mergeHighlightRegions for the page-local display regions.
 */
export class PdfAtlas {
  constructor(catalogue, callbacks = {}) {
    this.catalogue = catalogue;
    this.callbacks = callbacks;
    this.disposed = false;
    this.listeners = [];
    this.regions = new Map();
    this.textures = new Map();
    this.renderTasks = new Map();
    this.reservations = new Map();
    this.renderQueue = [];
    this.renderErrors = new Map();
    this.workers = 0;
    this.epoch = 0;
    this.cards = new Map();
    this.titleLabels = false;
    this.connectionMode = 'page';
    this.hoveredMeasure = null;
    this.pinnedMeasure = null;
  }

  /** Opens the overlay. Resolves once page sizes and the first layout are ready. */
  async open({documentId, pdf, pageNumber = 1, measureId = null, annotationIds = []}) {
    if (this.disposed) return;
    this.documentId = documentId;
    this.pdf = pdf;
    this.pageNumber = Math.max(1, Math.min(pdf.numPages, pageNumber));
    this.annotationIds = annotationIds.slice();
    this.measures = documentMeasureNodes(this.catalogue, documentId);
    this.measureById = new Map(this.measures.map(measure => [measure.id, measure]));
    this.annotations = (this.catalogue.annotations || []).filter(row => row.doc === documentId);
    this.pinnedMeasure = this.measureById.has(measureId) ? measureId : null;
    this.buildShell();
    this.scene = new PdfAtlasScene(this.viewport, {
      onFrame: nodes => this.positionCards(nodes),
      onCameraChange: () => this.cameraChanged(),
      onPageClick: hit => this.openRegion(hit),
      onPageDoubleClick: hit => this.callbacks.onOpenPage?.(hit.pageNumber),
      onContextLost: () => this.contextLost(),
    });
    this.listen(document, 'visibilitychange', () => this.scene?.pause(document.hidden));
    this.observer = new ResizeObserver(() => this.scheduleResize());
    this.observer.observe(this.viewport);
    this.pages = await this.readPageSizes();
    if (this.disposed) return;
    this.relayout({anchorPage: this.pageNumber, initial: true});
    this.loading.hidden = true;
    this.dialog.querySelector('[data-action="close"]').focus({preventScroll: true});
  }

  listen(target, type, listener, options) {
    target.addEventListener(type, listener, options);
    this.listeners.push(() => target.removeEventListener(type, listener, options));
  }

  buildShell() {
    this.returnFocus = document.activeElement;
    this.dialog = element('dialog', 'pdf-atlas');
    this.dialog.setAttribute('aria-labelledby', 'pdf-atlas-title');
    this.dialog.innerHTML = `
      <header class="pdf-atlas-head">
        <div class="pdf-atlas-heading">
          <span class="pdf-atlas-eyebrow">QUELLEN · RÄUMLICHE ÜBERSICHT</span>
          <h2 id="pdf-atlas-title">Maßnahmen &amp; PDF</h2>
          <p class="pdf-atlas-document"></p>
        </div>
        <div class="pdf-atlas-tools">
          <div class="pdf-atlas-search">
            <input type="search" aria-label="Maßnahme nach Code oder Titel suchen" placeholder="Maßnahme suchen …" autocomplete="off">
            <div class="pdf-atlas-search-results" hidden></div>
          </div>
          <div class="pdf-atlas-segment" role="group" aria-label="Kameraprojektion">
            <button type="button" data-action="perspective" aria-pressed="true">Perspektive</button>
            <button type="button" data-action="orthographic" aria-pressed="false">Draufsicht</button>
          </div>
          <div class="pdf-atlas-segment" role="group" aria-label="Beschriftung der Maßnahmen">
            <button type="button" data-action="codes" aria-pressed="true">Code</button>
            <button type="button" data-action="titles" aria-pressed="false">Code + Titel</button>
          </div>
          <button type="button" data-action="fit" title="Gesamtansicht (Pos1)">Einpassen</button>
          <button type="button" data-action="close" class="pdf-atlas-close" aria-label="3D-Übersicht schließen">×</button>
        </div>
      </header>
      <section class="pdf-atlas-stage" aria-label="PDF und Maßnahmen">
        <div class="pdf-atlas-labels"></div>
        <div class="pdf-atlas-loading" role="status">Seitengrößen werden geladen …</div>
        <div class="pdf-atlas-zoom" role="group" aria-label="Vergrößerung">
          <button type="button" data-action="zoom-in" aria-label="Vergrößern">+</button>
          <button type="button" data-action="zoom-out" aria-label="Verkleinern">−</button>
        </div>
        <p class="pdf-atlas-navigation">Ziehen: drehen · Umschalt + ziehen: verschieben · Mausrad: zoomen · Doppelklick: Seite lesen</p>
      </section>
      <section class="pdf-atlas-detail" aria-label="Ausgewählte Maßnahme">
        <span class="pdf-atlas-detail-swatch" aria-hidden="true"></span>
        <div class="pdf-atlas-detail-text"><strong></strong><span></span></div>
        <button type="button" data-action="focus-measure">Fokussieren</button>
        <button type="button" data-action="read">Fundstelle lesen</button>
        <button type="button" data-action="open-measure">Maßnahme öffnen</button>
        <button type="button" data-action="unpin" aria-label="Maßnahmenauswahl aufheben">×</button>
      </section>
      <div class="pdf-atlas-feedback">
        <div class="pdf-atlas-legend" aria-label="Markierungen">
          <span><i class="pdf-atlas-key-direct"></i>Maßnahmenspezifisch</span>
          <span><i class="pdf-atlas-key-shared"></i>Gemeinsam</span>
          <span><i class="pdf-atlas-key-unassigned"></i>Noch ohne Zuordnung</span>
        </div>
        <div class="pdf-atlas-link-controls">
          <span>Verbindungen</span>
          <div class="pdf-atlas-segment" role="group" aria-label="Verbindungslinien zusammenfassen">
            <button type="button" data-action="links-page" aria-pressed="true">Je Seite</button>
            <button type="button" data-action="links-region" aria-pressed="false">Je Bereich</button>
          </div>
        </div>
        <span class="pdf-atlas-status" role="status"></span>
        <button type="button" data-action="retry" hidden>Erneut laden</button>
      </div>
      <footer class="pdf-atlas-footer">
        <nav class="pdf-atlas-pagination" aria-label="Seitenansichten">
          <button type="button" data-action="first" aria-label="Erste Ansicht">|‹</button>
          <button type="button" data-action="previous" aria-label="Vorherige Ansicht">‹</button>
          <span class="pdf-atlas-page-count"></span>
          <button type="button" data-action="next" aria-label="Nächste Ansicht">›</button>
          <button type="button" data-action="last" aria-label="Letzte Ansicht">›|</button>
        </nav>
        <div class="pdf-atlas-grids" role="group" aria-label="Seitenraster"></div>
      </footer>`;
    this.viewport = this.dialog.querySelector('.pdf-atlas-stage');
    this.labelLayer = this.dialog.querySelector('.pdf-atlas-labels');
    this.loading = this.dialog.querySelector('.pdf-atlas-loading');
    this.detail = this.dialog.querySelector('.pdf-atlas-detail');
    this.status = this.dialog.querySelector('.pdf-atlas-status');
    this.search = this.dialog.querySelector('.pdf-atlas-search input');
    this.searchResults = this.dialog.querySelector('.pdf-atlas-search-results');
    const documentInfo = this.catalogue.byDoc.get(this.documentId);
    this.dialog.querySelector('.pdf-atlas-document').textContent =
      `${documentInfo?.short_title || documentInfo?.title || this.documentId} · ${this.pdf.numPages} Seiten · ${this.measures.length} Maßnahmen`;
    this.listen(this.dialog, 'cancel', event => { event.preventDefault(); this.close(); });
    this.listen(this.dialog, 'keydown', event => {
      if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); this.close(); }
    });
    this.listen(this.dialog, 'click', event => {
      const button = event.target.closest('button[data-action]');
      if (button) this.action(button.dataset.action);
      const grid = event.target.closest('button[data-grid]');
      if (grid) this.selectGrid(Number(grid.dataset.grid));
    });
    this.listen(this.search, 'input', () => this.searchMeasures());
    this.listen(this.search, 'keydown', event => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        this.searchResults.querySelector('button')?.focus();
      }
      if (event.key === 'Escape' && !this.searchResults.hidden) {
        event.preventDefault();
        event.stopPropagation();
        this.search.value = '';
        this.searchResults.hidden = true;
      }
    });
    this.listen(this.searchResults, 'click', event => {
      const result = event.target.closest('button[data-measure]');
      if (!result) return;
      this.pinnedMeasure = result.dataset.measure;
      this.hoveredMeasure = null;
      this.search.value = '';
      this.searchResults.hidden = true;
      this.updateActiveMeasure();
      this.search.focus({preventScroll: true});
    });
    this.listen(this.labelLayer, 'pointerover', event => this.hoverCard(event.target));
    this.listen(this.labelLayer, 'pointerout', event => {
      if (!event.relatedTarget?.closest?.('.pdf-atlas-card')) this.hoverCard(null);
    });
    this.listen(this.labelLayer, 'focusin', event => this.hoverCard(event.target));
    this.listen(this.labelLayer, 'focusout', event => {
      if (!event.relatedTarget?.closest?.('.pdf-atlas-card')) this.hoverCard(null);
    });
    this.listen(this.labelLayer, 'click', event => {
      const card = event.target.closest('.pdf-atlas-card');
      if (!card) return;
      this.pinnedMeasure = this.pinnedMeasure === card.dataset.measure ? null : card.dataset.measure;
      this.updateActiveMeasure();
    });
    document.body.append(this.dialog);
    this.dialog.showModal();
    this.updateActiveMeasure();
  }

  async readPageSizes() {
    const pages = Array(this.pdf.numPages);
    let next = 0;
    const worker = async () => {
      while (!this.disposed && next < pages.length) {
        const index = next++;
        const page = await this.pdf.getPage(index + 1);
        if (this.disposed) return;
        const viewport = page.getViewport({scale: 1});
        pages[index] = {number: index + 1, width: viewport.width, height: viewport.height};
      }
    };
    await Promise.all(Array.from({length: RENDER_WORKERS}, worker));
    return pages;
  }

  scheduleResize() {
    if (this.disposed || !this.pages?.length) return;
    clearTimeout(this.resizeTimer);
    this.resizeTimer = setTimeout(() => this.relayout(), 120);
  }

  /** Reserve actual screen space for the perimeter before optimising the grid. */
  relayout({anchorPage = (this.window?.start || 0) + 1, initial = false} = {}) {
    if (this.disposed || !this.pages?.length) return;
    this.scene.resize();
    const card = this.cardSize();
    const available = {
      width: Math.max(120, this.viewport.clientWidth - card.width * 2 - 64),
      height: Math.max(120, this.viewport.clientHeight - card.height * 2 - 74),
      gap: PAGE_GAP,
    };
    const wasOverview = initial || this.gridIndex === this.grids?.length - 1;
    const optimum = choosePageGrid(this.pages, available);
    this.grids = gridOptions(optimum);
    this.gridIndex = wasOverview ? this.grids.length - 1 : Math.min(this.gridIndex, this.grids.length - 1);
    this.available = available;
    const grid = this.grids[this.gridIndex];
    this.viewIndex = viewIndexForPage(anchorPage, grid, this.pages.length);
    this.displayWindow();
  }

  cardSize() {
    return this.titleLabels ? {width: 190, height: 44} : {width: 78, height: 28};
  }

  searchMeasures() {
    const query = this.search.value.trim().toLocaleLowerCase('de');
    this.searchResults.hidden = !query;
    if (!query) return;
    const matches = this.measures.filter(measure =>
      `${measure.code} ${measure.title} ${measure.id}`.toLocaleLowerCase('de').includes(query));
    const fragment = document.createDocumentFragment();
    fragment.append(element('p', '', matches.length > 30
      ? `${matches.length} Treffer · erste 30, Suche weiter eingrenzen`
      : `${matches.length} Treffer`));
    for (const measure of matches.slice(0, 30)) {
      const button = element('button', '', `${measure.code} · ${measure.title}`);
      button.type = 'button';
      button.dataset.measure = measure.id;
      fragment.append(button);
    }
    this.searchResults.replaceChildren(fragment);
  }

  selectGrid(index) {
    if (!this.grids?.[index] || index === this.gridIndex) return;
    const anchorPage = this.window.start + 1;
    this.gridIndex = index;
    this.viewIndex = viewIndexForPage(anchorPage, this.grids[index], this.pages.length);
    this.displayWindow();
  }

  displayWindow() {
    if (this.disposed) return;
    this.reflowing = true;
    this.epoch++;
    clearTimeout(this.refineTimer);
    for (const task of this.renderTasks.values()) task.cancel();
    this.renderQueue = [];
    const grid = this.grids[this.gridIndex];
    this.window = pageWindow(this.pages.length, grid, this.viewIndex);
    this.viewIndex = this.window.index;
    const pages = this.pages.slice(this.window.start, this.window.end);
    this.visiblePages = new Set(pages.map(page => page.number));
    this.renderErrors.clear();
    for (const [number, texture] of this.textures) {
      if (!this.visiblePages.has(number)) {
        texture.canvas.width = texture.canvas.height = 0;
        this.textures.delete(number);
      }
    }
    this.layout = layoutPageGrid(pages, {
      ...grid, gap: PAGE_GAP,
      fallbackWidth: Math.max(...this.pages.map(page => page.width)),
      fallbackHeight: Math.max(...this.pages.map(page => page.height)),
    });
    const card = this.cardSize();
    const units = Math.max(this.layout.width / this.available.width, this.layout.height / this.available.height);
    const perimeter = layoutPerimeter(this.measures, this.layout, {
      cardWidth: card.width * units,
      cardHeight: card.height * units,
      gap: 12 * units,
      margin: overviewLabelMargin({
        pageHeight: this.layout.pages[0]?.height || 842,
        labelHeight: card.height * units,
        gap: 25 * units,
      }),
    });
    for (const page of pages) this.regionsForPage(page.number);
    this.renderCards();
    this.scene.setLayout(this.layout, perimeter);
    for (const [number, texture] of this.textures) this.scene.setPageTexture(number, texture.canvas);
    this.renderControls();
    this.updateActiveMeasure();
    this.reflowing = false;
    this.queuePageRenders();
  }

  regionsForPage(number) {
    if (this.regions.has(number)) return this.regions.get(number);
    const page = this.pages[number - 1];
    const regions = mergeHighlightRegions(pageHighlightRectangles(this.annotations, number, this.documentId), {
      pageWidth: page.width, pageHeight: page.height,
    });
    this.regions.set(number, regions);
    return regions;
  }

  renderCards() {
    const fragment = document.createDocumentFragment();
    this.cards.clear();
    for (const measure of this.measures) {
      const card = element('button', 'pdf-atlas-card');
      card.type = 'button';
      card.dataset.measure = measure.id;
      card.style.setProperty('--measure-color', measure.color);
      card.setAttribute('aria-label', `${measure.code}: ${measure.title}`);
      card.setAttribute('aria-pressed', 'false');
      card.title = `${measure.code} · ${measure.title}`;
      card.append(element('strong', '', measure.code));
      if (this.titleLabels) card.append(element('span', '', measure.title));
      fragment.append(card);
      this.cards.set(measure.id, card);
    }
    this.labelLayer.classList.toggle('has-titles', this.titleLabels);
    this.labelLayer.replaceChildren(fragment);
  }

  positionCards(nodes) {
    if (this.disposed) return;
    const cardSize = this.cardSize();
    for (const node of nodes) {
      const card = this.cards.get(node.id);
      if (!card) continue;
      card.hidden = !node.visible;
      card.style.left = `${node.x}px`;
      card.style.top = `${node.y}px`;
      const scale = Math.min(node.width / cardSize.width, node.height / cardSize.height);
      card.style.transform = `translate(-50%, -50%) scale(${scale})`;
    }
  }

  renderControls() {
    const {index, count, start, end} = this.window;
    this.dialog.querySelector('.pdf-atlas-page-count').textContent = `Ansicht ${index + 1} von ${count}`;
    this.dialog.querySelector('.pdf-atlas-pagination').title = `PDF-Seiten ${start + 1}–${end} von ${this.pages.length}`;
    for (const name of ['first', 'previous']) this.dialog.querySelector(`[data-action="${name}"]`).disabled = index === 0;
    for (const name of ['next', 'last']) this.dialog.querySelector(`[data-action="${name}"]`).disabled = index >= count - 1;
    const fragment = document.createDocumentFragment();
    this.grids.forEach((grid, index) => {
      const button = element('button', 'pdf-atlas-grid');
      button.type = 'button';
      button.dataset.grid = index;
      button.setAttribute('aria-pressed', String(index === this.gridIndex));
      const view = pageWindow(this.pages.length, grid, viewIndexForPage(start + 1, grid, this.pages.length));
      const label = `${grid.columns} × ${grid.rows}`;
      button.setAttribute('aria-label', `${label}, höchstens ${grid.capacity} Seiten, ${view.count} Ansichten`);
      button.title = `${label} · ${view.count} Ansichten · ${view.empty} freie Positionen in der zugehörigen Ansicht`;
      const miniature = element('span', 'pdf-atlas-grid-mini');
      miniature.setAttribute('aria-hidden', 'true');
      miniature.style.setProperty('--columns', grid.columns);
      miniature.style.setProperty('--rows', grid.rows);
      for (let cell = 0; cell < grid.capacity; cell++) {
        miniature.append(element('i', cell >= view.end - view.start ? 'is-empty' : ''));
      }
      button.append(miniature, element('span', '', label));
      fragment.append(button);
    });
    this.dialog.querySelector('.pdf-atlas-grids').replaceChildren(fragment);
  }

  hoverCard(target) {
    const next = target?.closest?.('.pdf-atlas-card')?.dataset.measure || null;
    if (next === this.hoveredMeasure) return;
    this.hoveredMeasure = next;
    this.updateActiveMeasure();
  }

  activeMeasure() {
    return this.measureById?.get(this.hoveredMeasure || this.pinnedMeasure) || null;
  }

  updateActiveMeasure() {
    if (this.disposed) return;
    const measure = this.activeMeasure();
    const links = [];
    if (measure && this.window) {
      for (let page = this.window.start + 1; page <= this.window.end; page++) {
        for (const region of this.regionsForPage(page)) {
          if (region.measureIds.includes(measure.id)) {
            links.push({measureId: measure.id, pageNumber: page, anchor: region.anchor,
              kind: region.kind, color: measure.color,
              weight: region.boxes.reduce((sum, box) => sum + (box[2] - box[0]) * (box[3] - box[1]), 0)});
          }
        }
      }
    }
    const connections = this.connectionMode === 'page' ? connectionsPerPage(links) : links;
    this.scene?.setActiveMeasure(measure?.id);
    this.scene?.setConnections(connections);
    for (const [id, card] of this.cards) {
      card.classList.toggle('is-active', id === measure?.id);
      card.classList.toggle('is-pinned', id === this.pinnedMeasure);
      card.setAttribute('aria-pressed', String(id === this.pinnedMeasure));
    }
    const title = this.detail.querySelector('strong');
    const description = this.detail.querySelector('.pdf-atlas-detail-text span');
    title.textContent = measure ? `${measure.code} · ${measure.title}` : 'Maßnahme berühren oder auswählen';
    const remaining = measure?.pageNumbers.filter(number => !this.visiblePages?.has(number)).length || 0;
    description.textContent = measure
      ? `${links.length} Bereiche · ${connections.length} Verbindungen in dieser Ansicht${remaining ? ` · Fundstellen auf ${remaining} weiteren Seiten` : ''}${this.pinnedMeasure === measure.id ? ' · Auswahl angeheftet' : ''}`
      : 'Der vollständige Titel erscheint hier. Ein Klick heftet die Auswahl an; die Seiten behalten ihre ursprüngliche Reihenfolge.';
    this.detail.style.setProperty('--measure-color', measure?.color || '#60788d');
    for (const name of ['focus-measure', 'read', 'open-measure', 'unpin']) {
      this.detail.querySelector(`[data-action="${name}"]`).disabled = !measure;
    }
  }

  /** Keep the selection aligned when SourceViewer changes measure context. */
  setSelection(measureId, annotationIds = []) {
    this.annotationIds = annotationIds.slice();
    this.pinnedMeasure = this.measureById?.has(measureId) ? measureId : null;
    this.hoveredMeasure = null;
    this.updateActiveMeasure();
  }

  openRegion({pageNumber, point}) {
    const regions = this.regionsForPage(pageNumber);
    let hits = regions.filter(region => region.boxes.some(box => contains(box, point)));
    if (!hits.length) hits = regions.filter(region => region.bridges.some(box => contains(box, point)));
    if (!hits.length) {
      this.pageNumber = pageNumber;
      this.scene.focusPage(pageNumber);
      return;
    }
    const representative = hits[0];
    const box = representative.boxes.find(value => contains(value, representative.anchor));
    this.callbacks.onOpenRegion?.({
      page: pageNumber,
      annotationIds: [...new Set(hits.flatMap(region => region.annotationIds))],
      box: box?.slice(),
    });
  }

  action(name) {
    if (this.disposed) return;
    const measure = this.activeMeasure();
    if (name === 'close') return this.close();
    if (name === 'fit') return this.scene?.fit();
    if (name === 'zoom-in') return this.scene?.zoom(1.25);
    if (name === 'zoom-out') return this.scene?.zoom(0.8);
    if (name === 'perspective' || name === 'orthographic') {
      this.scene?.setProjection(name);
      for (const value of ['perspective', 'orthographic']) {
        this.dialog.querySelector(`[data-action="${value}"]`).setAttribute('aria-pressed', String(value === name));
      }
      return;
    }
    if (name === 'codes' || name === 'titles') {
      this.titleLabels = name === 'titles';
      for (const value of ['codes', 'titles']) {
        this.dialog.querySelector(`[data-action="${value}"]`).setAttribute('aria-pressed', String(value === name));
      }
      this.relayout();
      return;
    }
    if (name === 'links-page' || name === 'links-region') {
      this.connectionMode = name === 'links-page' ? 'page' : 'region';
      for (const value of ['links-page', 'links-region']) {
        this.dialog.querySelector(`[data-action="${value}"]`).setAttribute('aria-pressed', String(value === name));
      }
      this.updateActiveMeasure();
      return;
    }
    if (name === 'focus-measure' && measure) return this.scene?.focusMeasure?.(measure.id);
    if (name === 'open-measure' && measure) return this.callbacks.onOpenMeasure?.(measure);
    if (name === 'read' && measure) {
      const page = measure.pageNumbers.find(number => this.visiblePages?.has(number)) || measure.pageNumbers[0];
      const annotation = this.annotations.find(row => row.page === page && measure.annotationIds.includes(row.id));
      return annotation
        ? this.callbacks.onOpenRegion?.({page, annotationIds: [annotation.id], box: annotation.boxes?.[0]?.slice()})
        : this.callbacks.onOpenPage?.(page || this.pageNumber);
    }
    if (name === 'unpin') {
      this.pinnedMeasure = this.hoveredMeasure = null;
      this.updateActiveMeasure();
      return;
    }
    if (name === 'retry') {
      this.renderErrors.clear();
      this.queuePageRenders();
      return;
    }
    if (!this.window) return;
    const indices = {first: 0, previous: this.viewIndex - 1, next: this.viewIndex + 1, last: this.window.count - 1};
    if (name in indices) {
      this.viewIndex = indices[name];
      this.displayWindow();
    }
  }

  cameraChanged() {
    if (this.disposed || this.reflowing) return;
    clearTimeout(this.refineTimer);
    this.refineTimer = setTimeout(() => this.queuePageRenders(), 180);
  }

  /** Plan all current textures together so zooming cannot grow an unbounded cache. */
  queuePageRenders() {
    if (this.disposed || !this.layout || this.contextUnavailable) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    let requests = this.layout.pages.map(page => {
      const size = this.scene.pagePixelSize(page.number);
      const desired = size.visible ? Math.max(size.width / page.width, size.height / page.height) * ratio : 0;
      const scale = limitedRasterScale(page, Math.max(0.14, desired));
      return {number: page.number, scale, pixels: rasterPixels(page, scale)};
    });
    const total = requests.reduce((sum, request) => sum + request.pixels, 0);
    if (total > TARGET_PIXELS) {
      const factor = Math.sqrt(TARGET_PIXELS / total) * 0.998;
      requests = requests.map(request => {
        const scale = request.scale * factor;
        return {...request, scale, pixels: rasterPixels(this.pages[request.number - 1], scale)};
      });
    }
    const needsResolutionChange = (texture, request) => !texture
      || texture.scale < request.scale * 0.85 || texture.scale > request.scale * 1.8;
    const retainedPixels = requests.reduce((sum, request) => {
      const texture = this.textures.get(request.number);
      return sum + (needsResolutionChange(texture, request) ? request.pixels : texture.pixels);
    }, 0);
    const enforceBudget = retainedPixels > TARGET_PIXELS;
    this.renderQueue = requests.filter(request => {
      const texture = this.textures.get(request.number);
      const mustShrink = enforceBudget && texture?.pixels > request.pixels;
      return !this.renderErrors.has(request.number) && (mustShrink || needsResolutionChange(texture, request));
    }).sort((a, b) => {
      const deltaA = a.pixels - (this.textures.get(a.number)?.pixels || 0);
      const deltaB = b.pixels - (this.textures.get(b.number)?.pixels || 0);
      return deltaA - deltaB;
    }).map(request => ({...request, epoch: this.epoch}));
    this.pumpRenders();
    this.updateStatus();
  }

  allocatedPixels() {
    return [...this.textures.values()].reduce((sum, texture) => sum + texture.pixels, 0)
      + [...this.reservations.values()].reduce((sum, pixels) => sum + pixels, 0);
  }

  pumpRenders() {
    if (this.disposed || this.contextUnavailable) return;
    while (this.workers < RENDER_WORKERS && this.renderQueue.length) {
      const next = this.renderQueue.findIndex(request => !this.reservations.has(request.number));
      if (next < 0) return;
      const request = this.renderQueue[next];
      const cached = this.textures.get(request.number);
      if (cached && Math.abs(cached.scale - request.scale) < 1e-8) {
        this.renderQueue.splice(next, 1);
        continue;
      }
      const page = this.pages[request.number - 1];
      const pixels = Math.ceil(page.width * request.scale) * Math.ceil(page.height * request.scale);
      // A replacement keeps the old texture until upload completes. The spare
      // two million pixels cover both workers without clearing a visible page.
      if (this.allocatedPixels() + pixels > CACHE_PIXELS) {
        if (this.workers) return;
        this.renderQueue.splice(next, 1);
        if (!cached) this.renderErrors.set(request.number,
          'Für diese Seite reicht der Texturspeicher nicht aus. Bitte ein kleineres Seitenraster wählen.');
        continue;
      }
      this.renderQueue.splice(next, 1);
      this.reservations.set(request.number, pixels);
      this.workers++;
      void this.renderPage(request).finally(() => {
        this.workers--;
        this.reservations.delete(request.number);
        this.renderTasks.delete(request.number);
        this.pumpRenders();
        this.updateStatus();
      });
    }
  }

  async renderPage(request) {
    let canvas;
    try {
      const page = await this.pdf.getPage(request.number);
      if (this.disposed || request.epoch !== this.epoch) return;
      const viewport = page.getViewport({scale: request.scale});
      canvas = document.createElement('canvas');
      canvas.width = Math.ceil(viewport.width);
      canvas.height = Math.ceil(viewport.height);
      const context = canvas.getContext('2d');
      if (!context) throw new Error('Kein Canvas-Kontext verfügbar.');
      const task = page.render({canvasContext: context, viewport, background: '#ffffff'});
      this.renderTasks.set(request.number, task);
      await task.promise;
      if (this.disposed || request.epoch !== this.epoch) return;
      paintHighlightRegions(context, this.regionsForPage(request.number), {
        scale: request.scale,
        opacity: region => region.kind === 'shared' ? 0.18 : 0.22,
        colorForRegion: region => region.kind === 'shared' ? '#b2a3d7'
          : region.kind === 'unassigned' ? '#e9b85f'
            : this.measureById.get(region.measureIds[0])?.color || '#23c9c2',
      });
      this.scene.setPageTexture(request.number, canvas);
      const previous = this.textures.get(request.number);
      this.textures.set(request.number, {
        canvas, scale: request.scale, pixels: canvas.width * canvas.height,
      });
      if (previous) previous.canvas.width = previous.canvas.height = 0;
      canvas = null;
    } catch (error) {
      if (!this.disposed && request.epoch === this.epoch && error.name !== 'RenderingCancelledException') {
        this.renderErrors.set(request.number, error.message || 'Unbekannter Darstellungsfehler');
      }
    } finally {
      if (canvas) canvas.width = canvas.height = 0;
    }
  }

  updateStatus() {
    if (this.disposed || !this.window || this.contextUnavailable) return;
    const loaded = [...this.visiblePages].filter(number => this.textures.has(number)).length;
    const total = this.window.end - this.window.start;
    const errors = this.renderErrors.size;
    this.status.textContent = errors
      ? `${errors} Seite${errors === 1 ? '' : 'n'} konnten nicht dargestellt werden.`
      : this.workers || this.renderQueue.length ? `PDF-Seiten werden geladen · ${loaded} / ${total}`
        : `Seiten ${this.window.start + 1}–${this.window.end} von ${this.pages.length}`;
    this.status.title = errors ? [...this.renderErrors].map(([page, error]) => `Seite ${page}: ${error}`).join('\n') : '';
    this.dialog.querySelector('[data-action="retry"]').hidden = !errors;
  }

  contextLost() {
    if (this.disposed) return;
    this.contextUnavailable = true;
    this.epoch++;
    this.renderQueue = [];
    for (const task of this.renderTasks.values()) task.cancel();
    this.status.textContent = 'Die 3D-Darstellung wurde unterbrochen. Bitte die Übersicht schließen und erneut öffnen.';
    this.dialog.querySelector('[data-action="retry"]').hidden = true;
  }

  close() {
    if (this.disposed) return;
    this.dispose();
    this.callbacks.onClose?.();
  }

  /** Release only owned resources; never destroy or clean up the shared PDF. */
  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this.epoch++;
    clearTimeout(this.resizeTimer);
    clearTimeout(this.refineTimer);
    this.observer?.disconnect();
    for (const task of this.renderTasks.values()) task.cancel();
    this.renderQueue = [];
    this.scene?.dispose();
    this.scene = null;
    for (const texture of this.textures.values()) texture.canvas.width = texture.canvas.height = 0;
    this.textures.clear();
    this.regions.clear();
    for (const remove of this.listeners) remove();
    this.listeners = [];
    this.dialog?.close();
    this.dialog?.remove();
    if (this.returnFocus?.isConnected) this.returnFocus.focus({preventScroll: true});
  }
}
