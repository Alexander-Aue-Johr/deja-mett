/** Pure ownership and layout decisions for the spatial PDF overview.
 * Coordinates remain in PDF points; camera projection and canvas work belong
 * to the view. The authored annotations and their generated owners are never
 * changed by this module.
 */
import {DEFAULT_PITCH, measureElevation} from './pdf-atlas-camera.js';

export const PDF_MEASURE_COLORS = Object.freeze([
  '#23c9c2', '#4ca9ef', '#ae85e8', '#ef8291', '#8bc98b', '#e5bd59',
  '#69bedb', '#cf9bd5', '#b6cb6f', '#df9b69', '#81c6af', '#8f9fe8',
]);

// The free grid is independent of document length. These generous technical
// limits bound row/column arrays and miniature work, including empty positions.
export const PDF_GRID_LIMITS = Object.freeze({axis: 1024, capacity: 65536});

/** Validate an explicitly requested raster without clamping or changing it. */
export function validateCustomGrid(columns, rows) {
  const parsedColumns = Number(columns);
  const parsedRows = Number(rows);
  if (![parsedColumns, parsedRows].every(value => Number.isInteger(value)
      && value >= 1 && value <= PDF_GRID_LIMITS.axis)) {
    throw new RangeError(`Spalten und Zeilen müssen ganze Zahlen zwischen 1 und ${PDF_GRID_LIMITS.axis} sein.`);
  }
  const capacity = parsedColumns * parsedRows;
  if (capacity > PDF_GRID_LIMITS.capacity) {
    throw new RangeError(`Das Raster darf höchstens ${PDF_GRID_LIMITS.capacity.toLocaleString('de-DE')} Positionen enthalten.`);
  }
  return {columns: parsedColumns, rows: parsedRows, capacity};
}

/** Filter connections by their explicit region kind, never by visible owners.
 * The current catalogue does not assert a global annotation kind. The global
 * mode therefore has no matches until such evidence is actually represented;
 * common/parent applicability and broad owner coverage do not imply it.
 */
export function regionMatchesAssignment(region, mode) {
  const assignedKinds = ['direct', 'shared', 'global'];
  if (!assignedKinds.includes(region.kind)) return false;
  return mode === 'all' || mode === region.kind;
}

/** Keep original measure objects/order/colours when their actual regions occur
 * on the selected page window. Boxless and historical annotation references
 * cannot make a measure visible. The assignment filter is intentionally absent.
 */
export function measuresForPages(measures, pageNumbers, regionsByPage) {
  const present = new Set();
  for (const number of pageNumbers) {
    for (const region of regionsByPage.get(number) || []) {
      for (const id of region.measureIds) present.add(id);
    }
  }
  return measures.filter(measure => present.has(measure.id));
}

const codeOrder = new Intl.Collator('de', {numeric: true, sensitivity: 'base'});

function isActiveAnnotation(annotation) {
  return !annotation.historical_only && annotation.lifecycle?.status !== 'superseded';
}

function validBox(box) {
  return Array.isArray(box) && box.length === 4 && box.every(Number.isFinite)
    && box[2] > box[0] && box[3] > box[1];
}

function ownerIds(annotation) {
  return [...new Set((annotation.owners || []).map(owner => owner.measure_id)
    .filter(id => typeof id === 'string' && id))].sort();
}

function comparePosition(a, b) {
  return a.page - b.page || a.y - b.y || a.x - b.x;
}

/** List all measures owning active evidence anywhere in this document.
 * Selection, camera pose and the visible page window do not change the order
 * or colours. Repeated display codes retain their distinct measure IDs.
 */
export function documentMeasureNodes(catalogue, documentId) {
  const measures = new Map();
  for (const annotation of catalogue.annotations || []) {
    if (annotation.doc !== documentId || !isActiveAnnotation(annotation)) continue;
    const firstBox = (annotation.boxes || []).filter(validBox)
      .sort((a, b) => a[1] - b[1] || a[0] - b[0])[0];
    const position = {
      page: Number.isInteger(annotation.page) ? annotation.page : Infinity,
      y: firstBox?.[1] ?? Infinity,
      x: firstBox?.[0] ?? Infinity,
    };
    for (const id of ownerIds(annotation)) {
      if (!measures.has(id)) {
        const measure = catalogue.byId.get(id);
        measures.set(id, {
          id, code: measure?.code || id, title: measure?.title || 'Maßnahme ohne Titel',
          first: position, pageNumbers: new Set(), annotationIds: new Set(),
        });
      }
      const node = measures.get(id);
      if (comparePosition(position, node.first) < 0) node.first = position;
      if (Number.isInteger(annotation.page) && annotation.page > 0) {
        node.pageNumbers.add(annotation.page);
      }
      node.annotationIds.add(annotation.id);
    }
  }
  return [...measures.values()]
    .sort((a, b) => comparePosition(a.first, b.first)
      || codeOrder.compare(a.code, b.code) || a.id.localeCompare(b.id))
    .map((node, index) => ({
      id: node.id, code: node.code, title: node.title,
      color: PDF_MEASURE_COLORS[index % PDF_MEASURE_COLORS.length],
      pageNumbers: [...node.pageNumbers].sort((a, b) => a - b),
      annotationIds: [...node.annotationIds].sort(),
    }));
}

/** Prepare exact physical rectangles for the region merger.
 * Pass document-scoped annotations, or provide documentId explicitly. All
 * owners of duplicate rectangles are retained before the semantic merge key
 * is formed. Overlap alone grants no ownership of a neighbouring rectangle.
 *
 * The current catalogue has no annotation-level "global" or "irrelevant"
 * assertion. Even a rectangle owned by every known measure therefore remains
 * shared; an ownerless rectangle is unassigned, never implicitly irrelevant.
 */
export function pageHighlightRectangles(annotations, pageNumber, documentId = null) {
  const boxes = new Map();
  let scopedDocument = documentId;
  for (const annotation of annotations) {
    if (annotation.page !== pageNumber || !isActiveAnnotation(annotation)) continue;
    if (documentId !== null && annotation.doc !== documentId) continue;
    if (scopedDocument === null) scopedDocument = annotation.doc;
    if (annotation.doc !== scopedDocument) {
      throw new RangeError('PDF regions must be scoped to one document.');
    }
    for (const box of annotation.boxes || []) {
      if (!validBox(box)) continue;
      const key = JSON.stringify(box);
      if (!boxes.has(key)) {
        boxes.set(key, {box: box.slice(), annotationIds: new Set(), measureIds: new Set()});
      }
      const target = boxes.get(key);
      target.annotationIds.add(annotation.id);
      for (const id of ownerIds(annotation)) target.measureIds.add(id);
    }
  }
  return [...boxes.values()].map(value => {
    const measureIds = [...value.measureIds].sort();
    const kind = measureIds.length > 1 ? 'shared' : measureIds.length === 1 ? 'direct' : 'unassigned';
    return {
      box: value.box, key: JSON.stringify([kind, measureIds]), kind, measureIds,
      annotationIds: [...value.annotationIds].sort(),
    };
  }).sort((a, b) => a.box[1] - b.box[1] || a.box[0] - b.box[0]
    || a.box[3] - b.box[3] || a.box[2] - b.box[2] || a.key.localeCompare(b.key));
}

function positive(value, name) {
  if (!Number.isFinite(value) || value <= 0) throw new RangeError(`${name} must be positive.`);
  return value;
}

function nonnegative(value, name) {
  if (!Number.isFinite(value) || value < 0) throw new RangeError(`${name} must not be negative.`);
  return value;
}

function gridCapacity(grid) {
  if (!Number.isInteger(grid.columns) || grid.columns < 1
      || !Number.isInteger(grid.rows) || grid.rows < 1) {
    throw new RangeError('Grid rows and columns must be positive integers.');
  }
  return grid.columns * grid.rows;
}

function pageDimensions(pages) {
  return pages.map((page, index) => ({
    number: page.number ?? index + 1,
    width: positive(page.width, 'Page width'),
    height: positive(page.height, 'Page height'),
  }));
}

function gridDimensions(pages, columns, rows, gap, fallbackWidth, fallbackHeight) {
  const widths = Array(columns).fill(0);
  const heights = Array(rows).fill(0);
  for (let index = 0; index < pages.length; index++) {
    const column = index % columns;
    const row = Math.floor(index / columns);
    widths[column] = Math.max(widths[column], pages[index].width);
    heights[row] = Math.max(heights[row], pages[index].height);
  }
  const emptyWidth = fallbackWidth ?? Math.max(...pages.map(page => page.width));
  const emptyHeight = fallbackHeight ?? Math.max(...pages.map(page => page.height));
  for (let index = 0; index < widths.length; index++) widths[index] ||= emptyWidth;
  for (let index = 0; index < heights.length; index++) heights[index] ||= emptyHeight;
  return {
    widths, heights,
    width: widths.reduce((sum, width) => sum + width, 0) + gap * (columns - 1),
    height: heights.reduce((sum, height) => sum + height, 0) + gap * (rows - 1),
  };
}

/** Find the largest uniform scale for an axis-aligned overview.
 * width/height are the usable document area, already excluding controls and
 * measure labels. gap is in PDF points and scales with the pages. Variable
 * page sizes use each column's maximum width and each row's maximum height.
 * Equal-scale candidates prefer fewer empty cells.
 */
export function choosePageGrid(pages, {width, height, gap = 0}) {
  positive(width, 'Available width');
  positive(height, 'Available height');
  nonnegative(gap, 'Page gap');
  const dimensions = pageDimensions(pages);
  if (!dimensions.length) return {columns: 0, rows: 0, capacity: 0, scale: 0, width: 0, height: 0};
  let best = null;
  for (let columns = 1; columns <= dimensions.length; columns++) {
    const rows = Math.ceil(dimensions.length / columns);
    const size = gridDimensions(dimensions, columns, rows, gap);
    const candidate = {
      columns, rows, capacity: columns * rows,
      width: size.width, height: size.height,
      scale: Math.min(width / size.width, height / size.height),
    };
    const tolerance = 1e-10 * Math.max(candidate.scale, best?.scale || 0);
    if (!best || candidate.scale > best.scale + tolerance
        || (Math.abs(candidate.scale - best.scale) <= tolerance && candidate.capacity < best.capacity)) {
      best = candidate;
    }
  }
  return best;
}

/** Place one visible page window in document order without changing page shape.
 * Returned page x/y are top-left coordinates. Empty trailing rows or columns
 * use fallbackWidth/fallbackHeight, or the largest visible page dimensions.
 */
export function layoutPageGrid(pages, {
  columns, rows, gap = 18, fallbackWidth, fallbackHeight,
}) {
  const capacity = gridCapacity({columns, rows});
  nonnegative(gap, 'Page gap');
  if (fallbackWidth !== undefined) positive(fallbackWidth, 'Fallback width');
  if (fallbackHeight !== undefined) positive(fallbackHeight, 'Fallback height');
  if (pages.length > capacity) throw new RangeError('Page window exceeds grid capacity.');
  const dimensions = pageDimensions(pages);
  if (!dimensions.length) return {columns, rows, capacity, width: 0, height: 0, pages: []};
  const size = gridDimensions(dimensions, columns, rows, gap, fallbackWidth, fallbackHeight);
  const lefts = [0];
  const tops = [0];
  for (let index = 1; index < columns; index++) lefts.push(lefts[index - 1] + size.widths[index - 1] + gap);
  for (let index = 1; index < rows; index++) tops.push(tops[index - 1] + size.heights[index - 1] + gap);
  return {
    columns, rows, capacity, width: size.width, height: size.height,
    columnWidths: size.widths, rowHeights: size.heights, gap,
    pages: dimensions.map((page, index) => {
      const column = index % columns;
      const row = Math.floor(index / columns);
      return {
        ...page,
        x: lefts[column] + (size.widths[column] - page.width) / 2,
        y: tops[row] + (size.heights[row] - page.height) / 2,
      };
    }),
  };
}

/** Ascending grid sizes, subtracting a column and row at each step.
 * Tall narrow viewports keep one column until the sequence reaches one row.
 */
export function gridOptions(grid) {
  if (!grid.columns && !grid.rows) return [];
  gridCapacity(grid);
  const options = [];
  for (let step = grid.rows - 1; step >= 0; step--) {
    const columns = Math.max(1, grid.columns - step);
    const rows = grid.rows - step;
    options.push({columns, rows, capacity: columns * rows});
  }
  return options;
}

/** Pagination uses zero-based view/start indices and an exclusive end index. */
export function pageWindow(pageCount, grid, index = 0) {
  if (!Number.isInteger(pageCount) || pageCount < 0) throw new RangeError('Invalid page count.');
  const capacity = gridCapacity(grid);
  const count = Math.ceil(pageCount / capacity);
  const requested = Number.isFinite(index) ? Math.floor(index) : 0;
  const current = Math.max(0, Math.min(Math.max(0, count - 1), requested));
  const start = current * capacity;
  const end = Math.min(pageCount, start + capacity);
  return {index: current, count, start, end, capacity, empty: capacity - (end - start)};
}

/** Select the new view containing the old first visible physical PDF page. */
export function viewIndexForPage(pageNumber, grid, pageCount) {
  const capacity = gridCapacity(grid);
  const page = Math.max(1, Math.min(Math.max(1, pageCount), Math.floor(pageNumber) || 1));
  return pageWindow(pageCount, grid, Math.floor((page - 1) / capacity)).index;
}

/** Place every document measure outside the rectangular document field.
 * Labels are camera-facing in the renderer. Here their conservative world
 * rectangles fill successive lanes around all four sides. A full lane starts
 * another just outside it, keeping large measure sets close to the page field
 * instead of stretching one sparse ring far away from the document.
 * Node x/y are centres in the same coordinate system as layoutPageGrid.
 * Input order runs clockwise within each lane, from the innermost outward.
 */
export function layoutPerimeter(measures, board, {
  cardWidth = 210, cardHeight = 44, gap = 16, margin = 70,
} = {}) {
  nonnegative(board.width, 'Board width');
  nonnegative(board.height, 'Board height');
  positive(cardWidth, 'Card width');
  positive(cardHeight, 'Card height');
  nonnegative(gap, 'Card gap');
  nonnegative(margin, 'Perimeter margin');
  const centerX = board.width / 2;
  const centerY = board.height / 2;
  let innerWidth = Math.max(board.width + 2 * margin, cardWidth + 2 * gap);
  let innerHeight = Math.max(board.height + 2 * margin, cardHeight + 2 * gap);
  const nodes = [];
  const sides = ['top', 'right', 'bottom', 'left'];
  let lane = 0;
  while (nodes.length < measures.length) {
    const horizontal = Math.max(1, Math.floor((innerWidth + gap) / (cardWidth + gap)));
    const vertical = Math.max(1, Math.floor((innerHeight + gap) / (cardHeight + gap)));
    const limits = [horizontal, vertical, horizontal, vertical];
    const laneCount = Math.min(measures.length - nodes.length, 2 * (horizontal + vertical));
    const counts = [0, 0, 0, 0];
    for (let index = 0; index < laneCount; index++) {
      let side = 0;
      for (let candidate = 1; candidate < 4; candidate++) {
        if (counts[candidate] / limits[candidate] < counts[side] / limits[side]) side = candidate;
      }
      counts[side]++;
    }
    for (let side = 0; side < 4; side++) {
      for (let index = 0; index < counts[side]; index++) {
        let along = counts[side] === 1 ? 0 : index / (counts[side] - 1) - .5;
        if (side >= 2) along = -along;
        const horizontalSide = side % 2 === 0;
        const x = horizontalSide
          ? centerX + along * (innerWidth - cardWidth)
          : centerX + (side === 1 ? 1 : -1) * (innerWidth + cardWidth) / 2;
        const y = horizontalSide
          ? centerY + (side === 2 ? 1 : -1) * (innerHeight + cardHeight) / 2
          : centerY + along * (innerHeight - cardHeight);
        nodes.push({
          ...measures[nodes.length], measureId: measures[nodes.length].id,
          x, y, width: cardWidth, height: cardHeight,
          side: sides[side], lane,
        });
      }
    }
    // The next lane's inner rectangle encloses this lane's complete exterior.
    innerWidth += 2 * (cardWidth + gap);
    innerHeight += 2 * (cardHeight + gap);
    lane++;
  }
  return measureArrangement(nodes, board);
}

function measureArrangement(nodes, board) {
  const bounds = {minX: 0, minY: 0, maxX: board.width, maxY: board.height};
  for (const node of nodes) {
    bounds.minX = Math.min(bounds.minX, node.x - node.width / 2);
    bounds.minY = Math.min(bounds.minY, node.y - node.height / 2);
    bounds.maxX = Math.max(bounds.maxX, node.x + node.width / 2);
    bounds.maxY = Math.max(bounds.maxY, node.y + node.height / 2);
  }
  return {nodes, bounds, width: bounds.maxX - bounds.minX, height: bounds.maxY - bounds.minY};
}

/** Source area used for the representative anchor, independent of the camera. */
export function regionWeight(region) {
  return region.boxes.reduce((sum, box) => sum + (box[2] - box[0]) * (box[3] - box[1]), 0);
}

/** Pick an existing region anchor near the area-weighted centre on each page.
 * Ties retain document order. Keeping this decision common to the cards and
 * the connections ensures both refer to the exact same physical text region.
 */
export function connectionsPerPage(links) {
  const groups = new Map();
  for (const link of links) {
    const key = JSON.stringify([link.measureId, link.pageNumber, link.kind]);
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

/** Index in the unfiltered, deterministically ordered region list of this page. */
export function regionNodeId(pageNumber, regionIndex) {
  return JSON.stringify(['region', pageNumber, regionIndex]);
}

/** Select physical pins, with all canonical owners that use each pin. */
function pinsForPage(pageNumber, regions, measures, present, assignmentMode, connectionMode) {
  const pins = new Map();
  const candidates = [];
  regions.forEach((region, regionIndex) => {
    const owners = [...new Set(region.measureIds)].filter(id => measures.has(id));
    for (const id of owners) present.add(id);
    if (!owners.length || !regionMatchesAssignment(region, assignmentMode)) return;
    if (connectionMode === 'region') {
      pins.set(regionIndex, owners);
      return;
    }
    const weight = regionWeight(region);
    for (const measureId of owners) {
      candidates.push({pageNumber, regionIndex, measureId, kind: region.kind, anchor: region.anchor, weight});
    }
  });
  for (const {regionIndex, measureId} of connectionsPerPage(candidates)) {
    if (!pins.has(regionIndex)) pins.set(regionIndex, []);
    pins.get(regionIndex).push(measureId);
  }
  return [...pins].sort(([left], [right]) => left - right);
}

/** Variant C: suspend each local pin vertically above its selected region.
 * x/y are the text anchor itself, translated only by its page's board position.
 * The PDF grid is unchanged. A shared location has one physical pin with all
 * of its participating measureIds; measureId is its first owner for display.
 * A visible measure with no eligible source stays on the perimeter with an
 * explicit reason, never above a blank page or a filtered-out highlight.
 *
 * @see connectionsPerPage for the shared selection rule in "Je Seite".
 */
export function layoutPageAnchors(measures, layout, regionsByPage, {
  cardWidth = 210, cardHeight = 44, gap = 16, margin = 70,
  assignmentMode = 'direct', connectionMode = 'page',
} = {}) {
  positive(cardWidth, 'Card width');
  positive(cardHeight, 'Card height');
  const byId = new Map(measures.map(measure => [measure.id, measure]));
  const present = new Set(), anchored = new Set();
  const nodes = [];
  for (const page of layout.pages) {
    const regions = regionsByPage.get(page.number) || [];
    const pins = pinsForPage(page.number, regions, byId, present, assignmentMode, connectionMode);
    // A local label retains its aspect ratio and is bounded by its own page,
    // even when the caller fits an extremely wide or mostly empty custom grid.
    const scale = Math.min(1, page.width * 0.75 / cardWidth, page.height / (5 * cardHeight));
    const width = cardWidth * scale, height = cardHeight * scale;
    // Leave a visible stem below the label in the default angled view.
    const z = Math.max(measureElevation(page.height), height / Math.sin(DEFAULT_PITCH));
    for (const [regionIndex, measureIds] of pins) {
      const region = regions[regionIndex];
      const primary = byId.get(measureIds[0]);
      for (const id of measureIds) anchored.add(id);
      nodes.push({
        ...primary, id: regionNodeId(page.number, regionIndex), measureId: primary.id, measureIds,
        pageNumber: page.number, regionIndex, kind: region.kind, side: 'page',
        x: page.x + region.anchor.x, y: page.y + region.anchor.y, z,
        anchor: {...region.anchor}, width, height,
      });
    }
  }
  const unanchored = measures.filter(measure => !anchored.has(measure.id));
  const perimeter = layoutPerimeter(unanchored, layout, {cardWidth, cardHeight, gap, margin});
  for (const node of perimeter.nodes) {
    const fallbackReason = present.has(node.measureId) ? 'filtered' : 'off-page';
    nodes.push({
      ...node, id: JSON.stringify([fallbackReason, node.measureId]),
      measureIds: [node.measureId], pageNumber: null, fallbackReason,
    });
  }
  return {...measureArrangement(nodes, layout), layout};
}
