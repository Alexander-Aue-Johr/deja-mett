import {
  choosePageGrid, connectionsPerPage, documentMeasureNodes, gridOptions, layoutPageGrid,
  layoutPageAnchors, layoutPerimeter, measuresForPages, pageHighlightRectangles,
  pageWindow, PDF_GRID_LIMITS, regionMatchesAssignment, validateCustomGrid,
  regionNodeId, regionWeight, viewIndexForPage,
} from './pdf-atlas-model.js';
import {beamFootprintsForPage} from './pdf-atlas-beam-footprints.js';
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

export {connectionsPerPage};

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
    this.beamBases = new WeakMap();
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
    this.connectionShape = 'line';
    this.assignmentMode = 'direct';
    this.onlyVisibleMeasures = true;
    this.showAllDirect = false;
    this.layoutMode = 'perimeter';
    this.customGrid = null;
    this.layoutNodes = [];
    this.currentLinks = [];
    this.currentConnections = [];
    this.hoveredMeasure = null;
    this.pinnedMeasure = null;
    this.hoveredNodeId = null;
    this.pinnedNodeId = null;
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
      <section class="pdf-atlas-options" aria-label="Anordnung und Zuordnungsfilter">
        <div class="pdf-atlas-option">
          <span>Anordnung</span>
          <div class="pdf-atlas-segment" role="group" aria-label="Räumliche Anordnung">
            <button type="button" data-action="layout-perimeter" aria-pressed="true">B · Am Rand</button>
            <button type="button" data-action="layout-pages" aria-pressed="false">C · Über den Textstellen</button>
          </div>
        </div>
        <div class="pdf-atlas-option">
          <span>Maßnahmen</span>
          <div class="pdf-atlas-segment" role="group" aria-label="Angezeigte Maßnahmen">
            <button type="button" data-action="measures-visible" aria-pressed="true">Auf diesen Seiten</button>
            <button type="button" data-action="measures-all" aria-pressed="false">Im ganzen Dokument</button>
          </div>
        </div>
        <div class="pdf-atlas-option">
          <span>Zuordnungen</span>
          <div class="pdf-atlas-segment" role="group" aria-label="Art der Zuordnung">
            <button type="button" data-action="assignment-direct" aria-pressed="true">Direkt</button>
            <button type="button" data-action="assignment-shared" aria-pressed="false">Gemeinsam</button>
            <button type="button" data-action="assignment-global" aria-pressed="false">Für alle</button>
            <button type="button" data-action="assignment-all" aria-pressed="false">Alle Zuordnungen</button>
          </div>
        </div>
        <button type="button" class="pdf-atlas-all-direct" data-action="all-direct" aria-pressed="false"
          title="Direkte Verbindungen aller angezeigten Maßnahmen, mit Bewegung von der Maßnahme zum Text">Alle Direktverbindungen</button>
        <p class="pdf-atlas-assignment-note" role="status" hidden></p>
      </section>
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
          <span><i class="pdf-atlas-key-global"></i>Für alle</span>
          <span class="pdf-atlas-fallback-key" hidden><i></i>Randkarte ohne passenden Textanker</span>
        </div>
        <div class="pdf-atlas-link-controls">
          <span>Verbindungen</span>
          <div class="pdf-atlas-segment" role="group" aria-label="Form der Verbindungen">
            <button type="button" data-action="shape-line" aria-pressed="true">Linie</button>
            <button type="button" data-action="shape-beam" aria-pressed="false"
              title="Gebogener, transparenter Lichtkegel mit Grundfläche auf dem markierten Text">Lichtkegel</button>
          </div>
          <div class="pdf-atlas-segment" role="group" aria-label="Verbindungslinien zusammenfassen">
            <button type="button" data-action="links-page" aria-pressed="true" title="Je Maßnahme und Zuordnungsart eine repräsentative Textstelle pro Seite">Je Seite</button>
            <button type="button" data-action="links-region" aria-pressed="false" title="Jeden zusammenhängenden markierten Textbereich einzeln verbinden">Je Bereich</button>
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
        <form class="pdf-atlas-custom-grid" aria-label="Eigenes Seitenraster">
          <label>Spalten<input name="columns" type="number" inputmode="numeric" min="1" max="${PDF_GRID_LIMITS.axis}" step="1" required value="1"></label>
          <span class="pdf-atlas-grid-times" aria-hidden="true">×</span>
          <label>Zeilen<input name="rows" type="number" inputmode="numeric" min="1" max="${PDF_GRID_LIMITS.axis}" step="1" required value="1"></label>
          <button type="submit">Übernehmen</button>
          <button type="button" data-action="grid-auto" title="Automatisch optimiertes Gesamtraster">Auto</button>
          <span class="pdf-atlas-grid-state"></span>
        </form>
        <div class="pdf-atlas-grids" role="group" aria-label="Seitenraster"></div>
        <p class="pdf-atlas-grid-error" role="alert" hidden></p>
      </footer>`;
    this.viewport = this.dialog.querySelector('.pdf-atlas-stage');
    this.labelLayer = this.dialog.querySelector('.pdf-atlas-labels');
    this.loading = this.dialog.querySelector('.pdf-atlas-loading');
    this.detail = this.dialog.querySelector('.pdf-atlas-detail');
    this.status = this.dialog.querySelector('.pdf-atlas-status');
    this.search = this.dialog.querySelector('.pdf-atlas-search input');
    this.searchResults = this.dialog.querySelector('.pdf-atlas-search-results');
    this.gridForm = this.dialog.querySelector('.pdf-atlas-custom-grid');
    this.columnsInput = this.gridForm.querySelector('[name="columns"]');
    this.rowsInput = this.gridForm.querySelector('[name="rows"]');
    this.gridError = this.dialog.querySelector('.pdf-atlas-grid-error');
    const documentInfo = this.catalogue.byDoc.get(this.documentId);
    this.dialog.querySelector('.pdf-atlas-document').textContent =
      `${documentInfo?.short_title || documentInfo?.title || this.documentId} · ${this.pdf.numPages} Seiten · ${this.measures.length} Maßnahmen`;
    this.listen(this.dialog, 'cancel', event => { event.preventDefault(); this.close(); });
    // A focused pagination button can become disabled and leave focus outside
    // the dialog. Capture Escape before SourceViewer's document-level handler.
    this.listen(document, 'keydown', event => {
      if (event.key !== 'Escape' || this.disposed || !this.dialog.open) return;
      event.preventDefault();
      event.stopPropagation();
      if (!this.searchResults.hidden) {
        this.search.value = '';
        this.searchResults.hidden = true;
        this.search.focus({preventScroll: true});
        return;
      }
      this.close();
    }, {capture: true});
    this.listen(this.dialog, 'click', event => {
      const button = event.target.closest('button[data-action]');
      if (button) this.action(button.dataset.action);
      const grid = event.target.closest('button[data-grid]');
      if (grid) this.selectGrid(Number(grid.dataset.grid));
    });
    this.listen(this.gridForm, 'submit', event => {
      event.preventDefault();
      this.applyCustomGrid(Number(this.columnsInput.value), Number(this.rowsInput.value));
    });
    this.listen(this.search, 'input', () => this.searchMeasures());
    this.listen(this.search, 'keydown', event => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        this.searchResults.querySelector('button')?.focus();
      }
    });
    this.listen(this.searchResults, 'click', event => {
      const result = event.target.closest('button[data-measure]');
      if (!result) return;
      this.pinnedMeasure = result.dataset.measure;
      this.pinnedNodeId = this.ownerPickerNodeId || null;
      this.ownerPickerNodeId = null;
      this.hoveredMeasure = null;
      this.hoveredNodeId = null;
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
      this.selectCard(event.target.closest('.pdf-atlas-card'));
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
    const reservePerimeter = this.layoutMode === 'perimeter';
    const available = {
      width: Math.max(120, this.viewport.clientWidth - (reservePerimeter ? card.width * 2 : 0) - 64),
      height: Math.max(120, this.viewport.clientHeight - (reservePerimeter ? card.height * 2 : 0) - 74),
      gap: PAGE_GAP,
    };
    const wasOverview = initial || (!this.customGrid && this.gridIndex === this.grids?.length - 1);
    const optimum = choosePageGrid(this.pages, available);
    this.grids = gridOptions(optimum);
    this.gridIndex = wasOverview ? this.grids.length - 1 : Math.min(this.gridIndex, this.grids.length - 1);
    this.available = available;
    const grid = this.currentGrid();
    this.viewIndex = viewIndexForPage(anchorPage, grid, this.pages.length);
    this.displayWindow();
  }

  cardSize() {
    return this.titleLabels ? {width: 190, height: 44} : {width: 78, height: 28};
  }

  searchMeasures() {
    this.ownerPickerNodeId = null;
    const query = this.search.value.trim().toLocaleLowerCase('de');
    this.searchResults.hidden = !query;
    if (!query) return;
    const matches = (this.shownMeasures || this.measures).filter(measure =>
      `${measure.code} ${measure.title} ${measure.id}`.toLocaleLowerCase('de').includes(query));
    this.showMeasureChoices(matches.slice(0, 30), matches.length > 30
      ? `${matches.length} Treffer · erste 30, Suche weiter eingrenzen`
      : `${matches.length} Treffer`);
  }

  showMeasureChoices(measures, caption) {
    const fragment = document.createDocumentFragment();
    fragment.append(element('p', '', caption));
    for (const measure of measures) {
      const button = element('button', '', `${measure.code} · ${measure.title}`);
      button.type = 'button';
      button.dataset.measure = measure.id;
      fragment.append(button);
    }
    this.searchResults.replaceChildren(fragment);
    this.searchResults.hidden = false;
  }

  /** A shared physical pin offers all measures it represents at this scale. */
  selectCard(card) {
    if (!card) return;
    const node = this.nodesById.get(card.dataset.node);
    if (node?.measureIds?.length > 1) {
      this.ownerPickerNodeId = node.id;
      this.search.value = '';
      this.showMeasureChoices(node.measureIds.map(id => this.measureById.get(id)),
        `Maßnahme an dieser Textstelle auswählen · Seite ${node.pageNumber}`);
      this.searchResults.querySelector('button')?.focus({preventScroll: true});
      return;
    }
    const localId = node?.pageNumber != null ? node.id : null;
    const unpin = this.pinnedMeasure === card.dataset.measure && this.pinnedNodeId === localId;
    this.pinnedMeasure = unpin ? null : card.dataset.measure;
    this.pinnedNodeId = unpin ? null : localId;
    this.updateActiveMeasure();
  }

  selectGrid(index) {
    if (!this.grids?.[index] || (!this.customGrid && index === this.gridIndex)) return;
    const anchorPage = this.window.start + 1;
    this.customGrid = null;
    this.gridIndex = index;
    this.viewIndex = viewIndexForPage(anchorPage, this.grids[index], this.pages.length);
    this.displayWindow();
  }

  currentGrid() {
    return this.customGrid || this.grids?.[this.gridIndex];
  }

  /** Commit a manual raster without losing the current place in the document. */
  applyCustomGrid(columns, rows) {
    if (!this.pages?.length) return false;
    let grid;
    try {
      grid = validateCustomGrid(columns, rows, this.pages.length);
    } catch (error) {
      if (this.gridError) {
        this.gridError.textContent = error.message;
        this.gridError.hidden = false;
      }
      return false;
    }
    const anchorPage = (this.window?.start || 0) + 1;
    this.customGrid = grid;
    this.viewIndex = viewIndexForPage(anchorPage, grid, this.pages.length);
    this.displayWindow();
    return true;
  }

  displayWindow() {
    if (this.disposed) return;
    this.reflowing = true;
    this.epoch++;
    clearTimeout(this.refineTimer);
    for (const task of this.renderTasks.values()) task.cancel();
    this.renderQueue = [];
    const grid = this.currentGrid();
    this.window = pageWindow(this.pages.length, grid, this.viewIndex);
    this.viewIndex = this.window.index;
    const pages = this.pages.slice(this.window.start, this.window.end);
    this.visiblePages = new Set(pages.map(page => page.number));
    for (const page of pages) this.regionsForPage(page.number);
    this.shownMeasures = this.onlyVisibleMeasures
      ? measuresForPages(this.measures, this.visiblePages, this.regions)
      : this.measures;
    this.shownMeasureIds = new Set(this.shownMeasures.map(measure => measure.id));
    if (!this.shownMeasureIds.has(this.hoveredMeasure)) this.hoveredMeasure = null;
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
    const arrangement = this.measureArrangement();
    this.renderCards(arrangement.nodes);
    this.scene.setLayout(this.layout, arrangement);
    for (const [number, texture] of this.textures) this.scene.setPageTexture(number, texture.canvas);
    this.renderControls();
    if (this.search?.value.trim()) this.searchMeasures();
    this.updateActiveMeasure();
    this.reflowing = false;
    this.queuePageRenders();
  }

  measureArrangement() {
    const card = this.cardSize();
    const units = Math.max(this.layout.width / this.available.width, this.layout.height / this.available.height);
    const options = {
      cardWidth: card.width * units,
      cardHeight: card.height * units,
      assignmentMode: this.assignmentMode,
      connectionMode: this.connectionMode,
      gap: 12 * units,
      margin: overviewLabelMargin({
        pageHeight: this.layout.pages[0]?.height || 842,
        labelHeight: card.height * units,
        gap: 25 * units,
      }),
    };
    return this.layoutMode === 'pages'
      ? layoutPageAnchors(this.shownMeasures, this.layout, this.regions, options)
      : layoutPerimeter(this.shownMeasures, this.layout, options);
  }

  /** A different set of painted regions needs different pins, on the same PDF board. */
  refreshSourcePins() {
    if (this.layoutMode !== 'pages' || !this.layout) return;
    const arrangement = this.measureArrangement();
    this.renderCards(arrangement.nodes);
    this.scene.setMeasureNodes(arrangement);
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

  displayedRegionsForPage(number) {
    return this.regionsForPage(number).filter(region => regionMatchesAssignment(region, this.assignmentMode));
  }

  renderCards(nodes) {
    const fragment = document.createDocumentFragment();
    this.layoutNodes = nodes;
    this.nodesById = new Map(nodes.map(node => [node.id, node]));
    this.hoveredNodeId = this.hoveredMeasure = this.ownerPickerNodeId = null;
    this.cards.clear();
    for (const node of this.layoutNodes) {
      const measure = this.measureById.get(node.measureId || node.id);
      if (!measure) continue;
      const card = element('button', 'pdf-atlas-card');
      card.type = 'button';
      card.dataset.measure = measure.id;
      card.dataset.node = node.id;
      if (node.pageNumber != null) card.dataset.page = node.pageNumber;
      card.style.setProperty('--measure-color', measure.color);
      const ownerCount = node.measureIds?.length || 1;
      const group = ownerCount > 1;
      let location = node.pageNumber == null ? '' : ` · Seite ${node.pageNumber}`;
      if (node.fallbackReason) {
        card.classList.add('is-unanchored');
        location = node.fallbackReason === 'filtered'
          ? ' · Keine Textstelle im gewählten Zuordnungsfilter'
          : ' · Fundstellen außerhalb dieser Seitenansicht';
      }
      if (group) card.setAttribute('aria-haspopup', 'true');
      card.setAttribute('aria-pressed', 'false');
      card.title = group ? `${ownerCount} Maßnahmen an dieser Textstelle${location} · Zum Auswählen klicken`
        : `${measure.code} · ${measure.title}${location}`;
      card.setAttribute('aria-label', card.title);
      card.append(element('strong', '', group ? `${measure.code} +${ownerCount - 1}` : measure.code));
      if (this.titleLabels) card.append(element('span', '', group ? `${ownerCount} Maßnahmen · auswählen` : measure.title));
      fragment.append(card);
      this.cards.set(node.id, card);
    }
    this.labelLayer.classList.toggle('has-titles', this.titleLabels);
    this.labelLayer.replaceChildren(fragment);
    this.dialog.querySelector('.pdf-atlas-fallback-key').hidden = !nodes.some(node => node.fallbackReason);
    // A picker from a previous filter or page may refer to a vanished source.
    if (!this.search.value) this.searchResults.hidden = true;
  }

  positionCards(nodes) {
    if (this.disposed) return;
    const cardSize = this.cardSize();
    const sourceLayout = this.layoutMode === 'pages';
    const activeId = this.hoveredMeasure || this.pinnedMeasure;
    if (sourceLayout && activeId) {
      const selected = [], others = [];
      for (const node of nodes) {
        const active = node.measureId === activeId || node.measureIds?.includes(activeId);
        (active ? selected : others).push(node);
      }
      nodes = selected.concat(others);
    }
    // Reserve screen space for readable source labels, without moving their
    // actual pins. Each label touches a bounded number of small screen cells.
    const occupied = new Set();
    function reserveLabel(left, top, width, height) {
      const cells = [];
      const unit = 12;
      for (let y = Math.floor(top / unit); y < Math.ceil((top + height) / unit); y++) {
        for (let x = Math.floor(left / unit); x < Math.ceil((left + width) / unit); x++) {
          const cell = x + ':' + y;
          if (occupied.has(cell)) return false;
          cells.push(cell);
        }
      }
      for (const cell of cells) occupied.add(cell);
      return true;
    }
    for (const node of nodes) {
      const card = this.cards.get(node.id);
      if (!card) continue;
      card.hidden = !node.visible;
      if (!node.visible) continue;
      card.style.left = `${node.x}px`;
      card.style.top = `${node.y}px`;
      const scale = Math.min(node.width / cardSize.width, node.height / cardSize.height);
      if (!sourceLayout || node.pageNumber == null) {
        card.style.transform = `translate(-50%, -50%) scale(${scale})`;
        continue;
      }
      const readableScale = Math.max(0.85, Math.min(1, scale));
      const width = cardSize.width * readableScale, height = cardSize.height * readableScale;
      const expanded = reserveLabel(node.x - width / 2, node.y - height - 3, width, height);
      card.classList.add('is-source-label');
      card.classList.toggle('is-pin-dot', !expanded);
      card.style.transform = expanded
        ? `translate(-50%, -100%) translateY(-3px) scale(${readableScale})`
        : 'translate(-50%, -50%)';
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
      button.setAttribute('aria-pressed', String(!this.customGrid && index === this.gridIndex));
      const view = pageWindow(this.pages.length, grid, viewIndexForPage(start + 1, grid, this.pages.length));
      const label = `${grid.columns} × ${grid.rows}`;
      button.setAttribute('aria-label', `${label}, höchstens ${grid.capacity} Seiten, ${view.count} Ansichten`);
      button.title = `${label} · ${view.count} Ansichten · ${view.empty} freie Positionen in der zugehörigen Ansicht`;
      const miniature = this.gridMiniature(grid, view, !this.customGrid && index === this.gridIndex);
      button.append(miniature, element('span', '', label));
      fragment.append(button);
    });
    if (this.customGrid) {
      const preview = element('span', 'pdf-atlas-grid pdf-atlas-custom-preview');
      preview.setAttribute('aria-label', `Eigenes Raster: ${this.customGrid.columns} Spalten, ${this.customGrid.rows} Zeilen`);
      preview.append(this.gridMiniature(this.customGrid, this.window, true),
        element('span', '', `${this.customGrid.columns} × ${this.customGrid.rows}`));
      fragment.prepend(preview);
    }
    this.dialog.querySelector('.pdf-atlas-grids').replaceChildren(fragment);
    const current = this.currentGrid();
    this.columnsInput.value = current.columns;
    this.rowsInput.value = current.rows;
    this.gridForm.classList.toggle('is-custom', Boolean(this.customGrid));
    this.dialog.querySelector('.pdf-atlas-grid-state').textContent = this.customGrid ? 'Eigenes Raster aktiv' : 'Rastervorgabe';
    this.gridError.hidden = true;
    this.updateFilterControls();
  }

  /** Large custom grids use a raster preview, keeping the DOM bounded. */
  gridMiniature(grid, view, active) {
    const large = grid.capacity > 512 || grid.columns > 24 || grid.rows > 12;
    const miniature = element(large ? 'canvas' : 'span', 'pdf-atlas-grid-mini');
    miniature.setAttribute('aria-hidden', 'true');
    miniature.style.setProperty('--columns', grid.columns);
    miniature.style.setProperty('--rows', grid.rows);
    const used = view.end - view.start;
    if (!large) {
      for (let cell = 0; cell < grid.capacity; cell++) {
        miniature.append(element('i', cell >= used ? 'is-empty' : ''));
      }
      return miniature;
    }
    miniature.classList.add('is-raster');
    miniature.width = grid.columns * 3;
    miniature.height = grid.rows * 3;
    const context = miniature.getContext('2d');
    context.fillStyle = active ? '#6de2d7' : '#a3becf';
    context.strokeStyle = '#c4d6e1';
    for (let cell = 0; cell < grid.capacity; cell++) {
      const x = cell % grid.columns * 3;
      const y = Math.floor(cell / grid.columns) * 3;
      context.globalAlpha = cell < used ? 1 : 0.2;
      if (cell < used) context.fillRect(x, y, 2, 2);
      else context.strokeRect(x + 0.5, y + 0.5, 1, 1);
    }
    return miniature;
  }

  updateFilterControls() {
    const groups = [
      ['layout-', ['perimeter', 'pages'], this.layoutMode],
      ['measures-', ['visible', 'all'], this.onlyVisibleMeasures ? 'visible' : 'all'],
      ['assignment-', ['direct', 'shared', 'global', 'all'], this.assignmentMode],
    ];
    for (const [prefix, values, selected] of groups) {
      for (const value of values) {
        this.dialog.querySelector(`[data-action="${prefix}${value}"]`)
          .setAttribute('aria-pressed', String(value === selected));
      }
    }
    const allDirect = this.dialog.querySelector('[data-action="all-direct"]');
    allDirect.disabled = this.assignmentMode !== 'direct';
    allDirect.setAttribute('aria-pressed', String(this.showAllDirect));
    allDirect.title = this.assignmentMode === 'direct'
      ? 'Direkte Verbindungen aller angezeigten Maßnahmen, mit Bewegung von der Maßnahme zum Text'
      : 'Alle Direktverbindungen sind im Zuordnungsfilter „Direkt“ verfügbar.';
    const note = this.dialog.querySelector('.pdf-atlas-assignment-note');
    const noGlobal = this.assignmentMode === 'global' && this.visiblePages
      && ![...this.visiblePages].some(number => this.displayedRegionsForPage(number).length);
    note.hidden = !noGlobal;
    note.textContent = noGlobal
      ? 'Auf diesen Seiten sind keine ausdrücklich für alle Maßnahmen gültigen Zuordnungen hinterlegt.' : '';
    const currentCount = this.shownMeasures?.length ?? this.measures.length;
    this.dialog.querySelector('[aria-label="Angezeigte Maßnahmen"]').title =
      `${currentCount} von ${this.measures.length} Maßnahmen angezeigt. Der Seitenfilter berücksichtigt alle Zuordnungsarten.`;
  }

  hoverCard(target) {
    const card = target?.closest?.('.pdf-atlas-card');
    const node = card && this.nodesById?.get(card.dataset.node);
    const next = node?.measureIds?.includes(this.pinnedMeasure)
      ? this.pinnedMeasure : card?.dataset.measure || null;
    const nodeId = node?.pageNumber != null ? node.id : null;
    if (next === this.hoveredMeasure && nodeId === this.hoveredNodeId) return;
    this.hoveredMeasure = next;
    this.hoveredNodeId = nodeId;
    this.updateActiveMeasure();
  }

  activeMeasure() {
    const id = this.hoveredMeasure || this.pinnedMeasure;
    if (this.shownMeasureIds && !this.shownMeasureIds.has(id)) return null;
    return this.measureById?.get(id) || null;
  }

  linksForMeasures(measures) {
    const wanted = new Map(measures.map(measure => [measure.id, measure]));
    const links = [];
    if (wanted.size && this.window) {
      for (let page = this.window.start + 1; page <= this.window.end; page++) {
        for (const [regionIndex, region] of this.regionsForPage(page).entries()) {
          if (!regionMatchesAssignment(region, this.assignmentMode)) continue;
          for (const measureId of region.measureIds) {
            const measure = wanted.get(measureId);
            if (!measure) continue;
            const nodeId = this.layoutMode === 'pages' ? regionNodeId(page, regionIndex) : measureId;
            links.push({nodeId, measureId, pageNumber: page, regionIndex, anchor: region.anchor,
              kind: region.kind, color: measure.color,
              weight: regionWeight(region)});
          }
        }
      }
    }
    return links;
  }

  /** Compute footprints only for beam mode; hidden assignments still obstruct the base. */
  withBeamFootprints(links) {
    const beams = [];
    for (const link of links) {
      const regions = this.regionsForPage(link.pageNumber);
      let bases = this.beamBases.get(regions);
      if (!bases) {
        bases = beamFootprintsForPage(regions);
        this.beamBases.set(regions, bases);
      }
      const footprints = bases.get(regions[link.regionIndex]);
      if (footprints?.length) beams.push({...link, footprints});
    }
    return beams;
  }

  updateActiveMeasure() {
    if (this.disposed) return;
    const measure = this.activeMeasure();
    const allDirect = this.showAllDirect && this.assignmentMode === 'direct';
    // An explicitly chosen C pin is the origin for that measure's other
    // occurrences. The all-measure overview retains each target's local pin.
    const origin = !allDirect && this.layoutMode === 'pages' && measure
      ? this.nodesById?.get(this.hoveredMeasure ? this.hoveredNodeId : this.pinnedNodeId) : null;
    const sourceNodeId = origin?.measureIds?.includes(measure?.id) ? origin.id : null;
    const signature = JSON.stringify([this.epoch, this.assignmentMode, this.connectionMode, this.connectionShape,
      allDirect ? 'all-direct' : measure?.id || null, sourceNodeId]);
    // Hover still updates card emphasis and detail text in the all-measures
    // view, but does not rebuild the unchanged set of animated connections.
    if (signature !== this.connectionSignature) {
      this.currentLinks = this.linksForMeasures(allDirect
        ? this.shownMeasures || this.measures
        : measure ? [measure] : []);
      const targets = this.connectionMode === 'page'
        ? connectionsPerPage(this.currentLinks) : this.currentLinks;
      this.currentConnections = this.connectionShape === 'beam' ? this.withBeamFootprints(targets) : targets;
      if (sourceNodeId) this.currentConnections = this.currentConnections.map(link => ({...link, sourceNodeId}));
      this.occludedBaseCount = targets.length - this.currentConnections.length;
      this.scene?.setConnections(this.currentConnections, {animateFlow: allDirect, shape: this.connectionShape});
      this.connectionSignature = signature;
    }
    this.scene?.setActiveMeasure(allDirect ? null : measure?.id);
    for (const [nodeId, card] of this.cards) {
      const owners = this.nodesById.get(nodeId).measureIds;
      const belongsTo = id => owners ? owners.includes(id) : id === card.dataset.measure;
      card.classList.toggle('is-active', belongsTo(measure?.id));
      card.classList.toggle('is-pinned', belongsTo(this.pinnedMeasure));
      card.setAttribute('aria-pressed', String(belongsTo(this.pinnedMeasure)));
    }
    const title = this.detail.querySelector('strong');
    const description = this.detail.querySelector('.pdf-atlas-detail-text span');
    title.textContent = measure ? `${measure.code} · ${measure.title}`
      : allDirect ? 'Direkte Zuordnungen aller angezeigten Maßnahmen' : 'Maßnahme berühren oder auswählen';
    const remaining = measure?.pageNumbers.filter(number => !this.visiblePages?.has(number)).length || 0;
    if (allDirect) {
      const connectedMeasures = new Set(this.currentLinks.map(link => link.measureId)).size;
      description.textContent = `${connectedMeasures} Maßnahmen · ${this.currentLinks.length} direkte Bereiche · ${this.currentConnections.length} Verbindungen · Flussrichtung: Maßnahme → Text`;
    } else if (measure) {
      description.textContent = `${this.currentLinks.length} Bereiche · ${this.currentConnections.length} Verbindungen in dieser Ansicht${remaining ? ` · Fundstellen auf ${remaining} weiteren Seiten` : ''}${this.pinnedMeasure === measure.id ? ' · Auswahl angeheftet' : ''}`;
    } else if (this.pinnedMeasure && this.shownMeasureIds && !this.shownMeasureIds.has(this.pinnedMeasure)) {
      description.textContent = 'Die angeheftete Maßnahme hat auf diesen Seiten keine markierten Fundstellen. Ihre Auswahl bleibt für die Rückkehr erhalten.';
    } else {
      description.textContent = 'Der vollständige Titel erscheint hier. Ein Klick heftet die Auswahl an; die Seiten behalten ihre ursprüngliche Reihenfolge.';
    }
    if (this.occludedBaseCount) {
      description.textContent += ` · ${this.occludedBaseCount} ohne eindeutige Kegelgrundfläche`;
    }
    this.detail.style.setProperty('--measure-color', measure?.color || '#60788d');
    for (const name of ['focus-measure', 'open-measure']) {
      this.detail.querySelector(`[data-action="${name}"]`).disabled = !measure;
    }
    this.detail.querySelector('[data-action="read"]').disabled = !this.readableRegion(measure?.id);
    this.detail.querySelector('[data-action="unpin"]').disabled = !this.pinnedMeasure && !this.hoveredMeasure;
  }

  /** A source jump follows the same page window and assignment filter as the view. */
  readableRegion(measureId) {
    if (!measureId || !this.window) return null;
    const target = (page, region) => ({
      page, annotationIds: region.annotationIds.slice(),
      box: region.boxes.find(box => contains(box, region.anchor))?.slice(),
    });
    const origin = this.nodesById?.get(this.hoveredMeasure ? this.hoveredNodeId : this.pinnedNodeId);
    if (origin?.pageNumber != null && origin.measureIds.includes(measureId)) {
      return target(origin.pageNumber, this.regionsForPage(origin.pageNumber)[origin.regionIndex]);
    }
    for (let page = this.window.start + 1; page <= this.window.end; page++) {
      const region = this.displayedRegionsForPage(page)
        .find(candidate => candidate.measureIds.includes(measureId));
      if (!region) continue;
      return target(page, region);
    }
    return null;
  }

  /** Only an assignment change invalidates painted page textures; hover does not. */
  changeAssignmentMode(mode) {
    if (!['direct', 'shared', 'global', 'all'].includes(mode) || mode === this.assignmentMode) return;
    this.assignmentMode = mode;
    if (mode !== 'direct') this.showAllDirect = false;
    this.epoch++;
    this.renderQueue = [];
    for (const task of this.renderTasks.values()) task.cancel();
    this.scene?.clearPageTextures?.();
    for (const texture of this.textures.values()) texture.canvas.width = texture.canvas.height = 0;
    this.textures.clear();
    this.renderErrors.clear();
    this.refreshSourcePins();
    this.updateFilterControls();
    this.updateActiveMeasure();
    this.queuePageRenders();
  }

  /** Keep the selection aligned when SourceViewer changes measure context. */
  setSelection(measureId, annotationIds = []) {
    this.annotationIds = annotationIds.slice();
    this.pinnedMeasure = this.measureById?.has(measureId) ? measureId : null;
    this.hoveredMeasure = this.hoveredNodeId = this.pinnedNodeId = null;
    this.updateActiveMeasure();
  }

  openRegion({pageNumber, point}) {
    const regions = this.displayedRegionsForPage(pageNumber);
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
    if (name === 'layout-perimeter' || name === 'layout-pages') {
      this.layoutMode = name === 'layout-pages' ? 'pages' : 'perimeter';
      this.updateFilterControls();
      this.relayout();
      return;
    }
    if (name === 'measures-visible' || name === 'measures-all') {
      this.onlyVisibleMeasures = name === 'measures-visible';
      this.updateFilterControls();
      this.relayout();
      return;
    }
    if (name.startsWith('assignment-')) {
      this.changeAssignmentMode(name.slice('assignment-'.length));
      return;
    }
    if (name === 'all-direct') {
      if (this.assignmentMode !== 'direct') return;
      this.showAllDirect = !this.showAllDirect;
      this.updateFilterControls();
      this.updateActiveMeasure();
      return;
    }
    if (name === 'grid-auto') {
      if (!this.grids?.length) return;
      this.selectGrid(this.grids.length - 1);
      return;
    }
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
    if (name === 'shape-line' || name === 'shape-beam') {
      this.connectionShape = name === 'shape-beam' ? 'beam' : 'line';
      for (const value of ['line', 'beam']) {
        this.dialog.querySelector(`[data-action="shape-${value}"]`).setAttribute('aria-pressed', String(value === this.connectionShape));
      }
      this.updateActiveMeasure();
      return;
    }
    if (name === 'links-page' || name === 'links-region') {
      if (this.connectionMode === name.slice('links-'.length)) return;
      this.connectionMode = name === 'links-page' ? 'page' : 'region';
      for (const value of ['links-page', 'links-region']) {
        this.dialog.querySelector(`[data-action="${value}"]`).setAttribute('aria-pressed', String(value === name));
      }
      this.refreshSourcePins();
      this.updateActiveMeasure();
      return;
    }
    if (name === 'focus-measure' && measure) return this.scene?.focusMeasure?.(measure.id);
    if (name === 'open-measure' && measure) return this.callbacks.onOpenMeasure?.(measure);
    if (name === 'read' && measure) {
      const target = this.readableRegion(measure.id);
      if (target) this.callbacks.onOpenRegion?.(target);
      return;
    }
    if (name === 'unpin') {
      this.pinnedMeasure = this.hoveredMeasure = null;
      this.pinnedNodeId = this.hoveredNodeId = null;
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
      paintHighlightRegions(context, this.displayedRegionsForPage(request.number), {
        scale: request.scale,
        opacity: region => region.kind === 'global' ? 0.13 : region.kind === 'shared' ? 0.18 : 0.22,
        colorForRegion: region => region.kind === 'shared' ? '#b2a3d7'
          : region.kind === 'global' ? '#98abc0'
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
