/**
 * Build beam bases in upper-left page coordinates, keyed by the original
 * objects from mergeHighlightRegions(). Pass the complete, unfiltered page:
 * hidden assignments still obstruct a base. This is display geometry only.
 *
 * Each connected region normally has one convex hull through its source-box
 * corners. If that hull crosses a foreign box or a rejected join, split it
 * into disjoint convex footprints. Even a pre-existing ambiguous overlap is
 * omitted from the beam base; the original 2D highlights are untouched.
 * A fully obstructed region has no footprint.
 *
 * @param {ReturnType<typeof import('./pdf-highlight-regions.js').mergeHighlightRegions>} regions
 * @returns {Map<object, Array<Array<{x:number,y:number}>>>} Outer points in
 * positive signed-area order, without a repeated closing point.
 */
export function beamFootprintsForPage(regions) {
  const footprints = new Map();
  // mergeHighlightRegions already indexed foreign source boxes on the full
  // page. Its short painted bridges are additional obstacles, not source text.
  const bridges = regions.flatMap(region =>
    region.bridges.map(box => ({key: region.key, box})));
  for (const region of regions) {
    const obstacles = [
      ...region.blockers,
      ...region.barriers.map(barrier => barrier.box),
    ];
    for (const bridge of bridges) {
      if (bridge.key !== region.key && overlaps(region.bounds, bridge.box)) {
        obstacles.push(bridge.box);
      }
    }
    footprints.set(region, unobstructedHulls(region.boxes, obstacles));
  }
  return footprints;
}

function corners([left, top, right, bottom]) {
  return [{x: left, y: top}, {x: right, y: top},
    {x: right, y: bottom}, {x: left, y: bottom}];
}

function cross(a, b, p) {
  return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);
}

function convexHull(boxes) {
  if (boxes.length === 1) return corners(boxes[0]);
  const points = boxes.flatMap(corners).sort((a, b) => a.x - b.x || a.y - b.y);
  const unique = points.filter((p, i) =>
    !i || p.x !== points[i - 1].x || p.y !== points[i - 1].y);
  function chain(ordered) {
    const rim = [];
    for (const p of ordered) {
      while (rim.length >= 2 && cross(rim.at(-2), rim.at(-1), p) <= 0) rim.pop();
      rim.push(p);
    }
    rim.pop(); // The other chain contributes the shared end point.
    return rim;
  }
  return [...chain(unique), ...chain(unique.reverse())];
}

function overlaps(a, b) {
  return a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
}

function clipBox(a, b) {
  if (!overlaps(a, b)) return null;
  return [Math.max(a[0], b[0]), Math.max(a[1], b[1]),
    Math.min(a[2], b[2]), Math.min(a[3], b[3])];
}

// The caller already tested the two axes of the rectangle. Only the hull's
// edge normals remain as possible separating axes. Mere edge contact is safe.
function crossesHull(hull, box) {
  const points = corners(box);
  return hull.every((a, i) => {
    const b = hull[(i + 1) % hull.length];
    return points.some(p => cross(a, b, p) > 0);
  });
}

function unobstructedHulls(sourceBoxes, obstacles) {
  const result = [];
  const pending = [{boxes: sourceBoxes, obstacles}];
  while (pending.length) {
    const part = pending.pop();
    const hull = convexHull(part.boxes);
    if (!part.obstacles.length) {
      result.push(hull);
      continue;
    }
    const bounds = hull.reduce((b, p) => [
      Math.min(b[0], p.x), Math.min(b[1], p.y),
      Math.max(b[2], p.x), Math.max(b[3], p.y),
    ], [Infinity, Infinity, -Infinity, -Infinity]);
    const nearby = part.obstacles.filter(box => overlaps(bounds, box));
    const obstruction = nearby.find(box => crossesHull(hull, box));
    if (!obstruction) {
      result.push(hull);
      continue;
    }

    // Partition the paper around this rectangle. Re-hulling clipped *source*
    // boxes, rather than clipping the old hull, discards empty slivers that
    // would otherwise give the impression of an additional text passage.
    const [left, top, right, bottom] = clipBox(bounds, obstruction);
    const slices = [
      [bounds[0], bounds[1], left, bounds[3]],
      [right, bounds[1], bounds[2], bounds[3]],
      [left, bounds[1], right, top],
      [left, bottom, right, bounds[3]],
    ];
    for (const slice of slices) {
      if (slice[0] >= slice[2] || slice[1] >= slice[3]) continue;
      const boxes = part.boxes.map(box => clipBox(box, slice)).filter(Boolean);
      if (boxes.length) {
        pending.push({boxes, obstacles: nearby.filter(box => overlaps(box, slice))});
      }
    }
  }
  return result;
}
