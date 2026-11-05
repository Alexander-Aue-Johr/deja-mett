const MIN_VERTICAL_OVERLAP = 0.25;
const MIN_HORIZONTAL_OVERLAP = 0.5;

/**
 * Derive connected display regions from one page's annotation rectangles.
 *
 * Coordinates are PDF page units, with the origin at the upper left. The caller
 * supplies the exact semantic key; direct, shared and global assignments must
 * have different keys. Short joins never cross a differently keyed rectangle.
 * Source boxes are copied and clamped to the page, never changed in the input.
 * Invalid coordinates/options throw; boxes wholly outside the page are omitted.
 *
 * The returned bounds enclose the original boxes, without padding. The painter
 * uses padding, blockers and axis-aligned barriers to add rounded expansion
 * without reconnecting separately grouped regions. An anchor always lies inside
 * an original box. Results, including anchors and ID lists, are shuffle-invariant.
 *
 * @param {Array<{box:number[],key:string,annotationIds?:string[],measureIds?:string[],kind?:string}>} rectangles
 * @param {{pageWidth:number,pageHeight:number,padding?:number,maxGap?:number,blockerGap?:number}} options
 * @returns {Array<{key:string,kind:string|undefined,boxes:number[][],bridges:number[][],bounds:number[],anchor:{x:number,y:number},annotationIds:string[],measureIds:string[],padding:number,blockers:number[][],barriers:Array<{axis:string,box:number[]}>}>}
 * @see paintHighlightRegions in pdf-region-painter.js
 */
export function mergeHighlightRegions(rectangles, options) {
  const settings = {
    padding: 2,
    maxGap: 4,
    blockerGap: 0.5,
    ...options,
  };
  validateOptions(settings);
  const rows = normaliseRectangles(rectangles, settings);
  if (!rows.length) return [];

  const cellSize = Math.max(16, settings.maxGap * 4, settings.padding * 4);
  const index = rectangleIndex(rows, cellSize);
  const reach = Math.max(settings.maxGap, settings.padding * 2);
  const neighbours = [];
  const joins = [];
  const rejected = [];

  for (let a = 0; a < rows.length; a++) {
    for (const b of index.query(expand(rows[a].box, reach))) {
      if (b <= a || rows[a].key !== rows[b].key) continue;
      neighbours.push([a, b]);
      const join = proposedJoin(rows[a].box, rows[b].box, settings.maxGap);
      if (!join) continue;
      if (!join.bridge) {
        joins.push({ a, b, bridge: null });
        continue;
      }
      const corridor = expand(join.corridor, settings.blockerGap);
      const blocked = index.query(corridor).some(other =>
        rows[other].key !== rows[a].key && intersects(rows[other].box, corridor)
      );
      if (blocked) {
        rejected.push({
          key: rows[a].key,
          axis: join.axis,
          box: separationStrip(rows[a].box, rows[b].box, join.axis, settings.padding),
        });
      } else {
        joins.push({ a, b, bridge: join.bridge });
      }
    }
  }

  // A rejected gap must not be reintroduced by a neighbouring accepted bridge.
  const rejectedIndex = rectangleIndex(rejected, cellSize);
  const groups = disjointSets(rows.length);
  const accepted = [];
  for (const join of joins) {
    const blocked = join.bridge && rejectedIndex.query(join.bridge).some(i =>
      rejected[i].key === rows[join.a].key && intersects(rejected[i].box, join.bridge)
    );
    if (blocked) continue;
    groups.join(join.a, join.b);
    if (join.bridge) accepted.push(join);
  }

  const members = new Map();
  rows.forEach((row, i) => {
    const root = groups.root(i);
    if (!members.has(root)) members.set(root, []);
    members.get(root).push(row);
  });
  const regions = new Map([...members].map(([root, group]) => [root, {
    key: group[0].key,
    kind: group[0].kind,
    boxes: group.map(row => row.box.slice()),
    bridges: [],
    bounds: enclosingBox(group.map(row => row.box)),
    anchor: representativeAnchor(group.map(row => row.box)),
    annotationIds: uniqueIds(group.flatMap(row => row.annotationIds)),
    measureIds: uniqueIds(group.flatMap(row => row.measureIds)),
    padding: settings.padding,
    blockers: [],
    barriers: [],
  }]));
  for (const join of accepted) regions.get(groups.root(join.a)).bridges.push(join.bridge);

  // Even rounded expansion must respect a rejected join. Without this strip,
  // two wide A boxes could reconnect around a short intervening B rectangle.
  for (const [a, b] of neighbours) {
    if (groups.root(a) === groups.root(b)) continue;
    if (!intersects(expand(rows[a].box, settings.padding), expand(rows[b].box, settings.padding))) continue;
    const axis = separationAxis(rows[a].box, rows[b].box);
    if (!axis) continue;
    const barrier = { axis, box: separationStrip(rows[a].box, rows[b].box, axis, settings.padding) };
    regions.get(groups.root(a)).barriers.push(barrier);
    regions.get(groups.root(b)).barriers.push(barrier);
  }

  for (const region of regions.values()) {
    const visualBounds = expand(region.bounds, settings.padding * 3 + settings.blockerGap);
    region.blockers = uniqueBoxes(index.query(visualBounds)
      .filter(i => rows[i].key !== region.key && intersects(rows[i].box, visualBounds))
      .map(i => clampBox(expand(rows[i].box, settings.blockerGap), settings)));
    for (const i of rejectedIndex.query(visualBounds)) {
      if (rejected[i].key === region.key && intersects(rejected[i].box, visualBounds)) {
        region.barriers.push({ axis: rejected[i].axis, box: rejected[i].box });
      }
    }
    region.bridges = uniqueBoxes(region.bridges);
    region.barriers = uniqueBarriers(region.barriers, settings);
  }
  return [...regions.values()].sort((a, b) => compareBoxes(a.bounds, b.bounds) || compareText(a.key, b.key));
}

function validateOptions(options) {
  for (const key of ['pageWidth', 'pageHeight']) {
    if (!Number.isFinite(options[key]) || options[key] <= 0) throw new RangeError(key + ' must be positive and finite');
  }
  for (const key of ['padding', 'maxGap', 'blockerGap']) {
    if (!Number.isFinite(options[key]) || options[key] < 0) throw new RangeError(key + ' must be non-negative and finite');
  }
}

function normaliseRectangles(rectangles, settings) {
  const rows = new Map();
  for (const rectangle of rectangles) {
    const box = rectangle.box;
    if (!Array.isArray(box) || box.length !== 4 || !box.every(Number.isFinite) || box[2] <= box[0] || box[3] <= box[1]) {
      throw new TypeError('Highlight boxes must contain four finite, ordered coordinates');
    }
    if (typeof rectangle.key !== 'string' || !rectangle.key) throw new TypeError('Highlight rectangles need a semantic key');
    const clamped = clampBox(box, settings);
    if (clamped[2] <= clamped[0] || clamped[3] <= clamped[1]) continue;
    const identity = JSON.stringify([rectangle.key, ...clamped]);
    const annotationIds = uniqueIds(rectangle.annotationIds || []);
    const measureIds = uniqueIds(rectangle.measureIds || []);
    if (rows.has(identity)) {
      const row = rows.get(identity);
      if (row.kind !== rectangle.kind) throw new TypeError('One semantic key cannot have conflicting kinds');
      row.annotationIds = uniqueIds([...row.annotationIds, ...annotationIds]);
      row.measureIds = uniqueIds([...row.measureIds, ...measureIds]);
    } else {
      rows.set(identity, { box: clamped, key: rectangle.key, kind: rectangle.kind, annotationIds, measureIds });
    }
  }
  return [...rows.values()].sort((a, b) => compareBoxes(a.box, b.box) || compareText(a.key, b.key));
}

function proposedJoin(a, b, maxGap) {
  const overlapX = Math.min(a[2], b[2]) - Math.max(a[0], b[0]);
  const overlapY = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
  if (overlapX >= 0 && overlapY >= 0) return { bridge: null };
  if (overlapX > 0 && -overlapY <= maxGap && overlapX >= Math.min(a[2] - a[0], b[2] - b[0]) * MIN_VERTICAL_OVERLAP) {
    const upper = a[1] < b[1] ? a : b;
    const lower = upper === a ? b : a;
    return {
      axis: 'y',
      bridge: [Math.max(a[0], b[0]), upper[3], Math.min(a[2], b[2]), lower[1]],
      corridor: [Math.min(a[0], b[0]), upper[3], Math.max(a[2], b[2]), lower[1]],
    };
  }
  if (overlapY > 0 && -overlapX <= maxGap && overlapY >= Math.min(a[3] - a[1], b[3] - b[1]) * MIN_HORIZONTAL_OVERLAP) {
    const left = a[0] < b[0] ? a : b;
    const right = left === a ? b : a;
    return {
      axis: 'x',
      bridge: [left[2], Math.max(a[1], b[1]), right[0], Math.min(a[3], b[3])],
      corridor: [left[2], Math.min(a[1], b[1]), right[0], Math.max(a[3], b[3])],
    };
  }
  return null;
}

function separationAxis(a, b) {
  const gapX = Math.max(a[0] - b[2], b[0] - a[2], 0);
  const gapY = Math.max(a[1] - b[3], b[1] - a[3], 0);
  if (gapX > 0 && gapX >= gapY) return 'x';
  return gapY > 0 ? 'y' : null;
}

function separationStrip(a, b, axis, padding) {
  if (axis === 'y') {
    const upper = a[1] < b[1] ? a : b;
    const lower = upper === a ? b : a;
    return [Math.min(a[0], b[0]) - padding, upper[3], Math.max(a[2], b[2]) + padding, lower[1]];
  }
  const left = a[0] < b[0] ? a : b;
  const right = left === a ? b : a;
  return [left[2], Math.min(a[1], b[1]) - padding, right[0], Math.max(a[3], b[3]) + padding];
}

function representativeAnchor(boxes) {
  let weight = 0, weightedX = 0, weightedY = 0;
  for (const box of boxes) {
    const area = (box[2] - box[0]) * (box[3] - box[1]);
    weight += area;
    weightedX += area * (box[0] + box[2]) / 2;
    weightedY += area * (box[1] + box[3]) / 2;
  }
  const centre = { x: weightedX / weight, y: weightedY / weight };
  let best, distance = Infinity;
  for (const box of boxes) {
    const point = { x: (box[0] + box[2]) / 2, y: (box[1] + box[3]) / 2 };
    const candidateDistance = (point.x - centre.x) ** 2 + (point.y - centre.y) ** 2;
    if (candidateDistance < distance) { best = point; distance = candidateDistance; }
  }
  return best;
}

function rectangleIndex(rows, size) {
  const cells = new Map();
  function visit(box, callback) {
    for (let y = Math.floor(box[1] / size); y <= Math.floor(box[3] / size); y++) {
      for (let x = Math.floor(box[0] / size); x <= Math.floor(box[2] / size); x++) callback(x + ':' + y);
    }
  }
  rows.forEach((row, index) => visit(row.box, key => {
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(index);
  }));
  return { query(box) {
    const found = new Set();
    visit(box, key => { for (const index of cells.get(key) || []) found.add(index); });
    return [...found].sort((a, b) => a - b);
  } };
}

function disjointSets(size) {
  const parents = Array.from({ length: size }, (_, i) => i);
  function root(i) {
    while (parents[i] !== i) { parents[i] = parents[parents[i]]; i = parents[i]; }
    return i;
  }
  return { root, join(a, b) {
    const left = root(a), right = root(b);
    parents[Math.max(left, right)] = Math.min(left, right);
  } };
}

function enclosingBox(boxes) {
  return boxes.reduce((bounds, box) => [Math.min(bounds[0], box[0]), Math.min(bounds[1], box[1]), Math.max(bounds[2], box[2]), Math.max(bounds[3], box[3])], boxes[0].slice());
}

function clampBox(box, options) {
  return [Math.max(0, box[0]), Math.max(0, box[1]), Math.min(options.pageWidth, box[2]), Math.min(options.pageHeight, box[3])];
}

function expand(box, margin) {
  return [box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin];
}

function intersects(a, b) {
  return a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
}

function compareText(a, b) {
  return a < b ? -1 : a > b ? 1 : 0;
}

function compareBoxes(a, b) {
  return a[1] - b[1] || a[0] - b[0] || a[3] - b[3] || a[2] - b[2];
}

function uniqueIds(values) {
  if (!Array.isArray(values) || values.some(value => typeof value !== 'string')) throw new TypeError('Highlight IDs must be string arrays');
  return [...new Set(values)].sort(compareText);
}

function uniqueBoxes(boxes) {
  return [...new Map(boxes.map(box => [JSON.stringify(box), box.slice()])).values()].sort(compareBoxes);
}

function uniqueBarriers(barriers, options) {
  const unique = new Map();
  for (const barrier of barriers) {
    const box = clampBox(barrier.box, options);
    unique.set(JSON.stringify([barrier.axis, ...box]), { axis: barrier.axis, box });
  }
  return [...unique.values()].sort((a, b) => compareBoxes(a.box, b.box) || compareText(a.axis, b.axis));
}
