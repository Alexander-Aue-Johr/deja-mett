/**
 * Paint cached highlight geometry onto a page canvas, leaving its state intact.
 *
 * Each region is first drawn as an opaque union into a tightly bounded mask.
 * Its exterior receives a soft halo, then the union is tinted and composited
 * once. Joined lines therefore have uniform colour, without additive overlap
 * or a faded seam. Expansion shrinks near foreign boxes so clipping cannot
 * leave detached colour islands beyond them. Blockers/separators also clip the
 * halo; source boxes remain intact when the source annotations already overlap.
 *
 * Coordinates are page units. Scale converts them to target canvas pixels and
 * the page origin is canvas pixel (0, 0); a caller transform is not applied again.
 * Two temporary canvases are reused for all regions during this call. Cache the
 * resulting page texture at the caller, rather than repainting during hover.
 * Feather is capped at half the region padding so the geometry's blocker search
 * covers its complete visible extent. Colour strings should be opaque CSS colours.
 *
 * @param {CanvasRenderingContext2D} context
 * @param {Array} regions Result of mergeHighlightRegions.
 * @param {{scale?:number,colorForRegion:Function,opacity?:number|Function,feather?:number,cornerRadius?:number,createCanvas?:Function}} options
 * @see mergeHighlightRegions in pdf-highlight-regions.js
 */
export function paintHighlightRegions(context, regions, {
  scale = 1,
  colorForRegion,
  opacity = 0.22,
  feather = 1,
  cornerRadius = 2,
  createCanvas = makeCanvas,
} = {}) {
  if (!Number.isFinite(scale) || scale <= 0) throw new RangeError('Highlight scale must be positive and finite');
  for (const [name, value] of [['feather', feather], ['cornerRadius', cornerRadius]]) {
    if (!Number.isFinite(value) || value < 0) throw new RangeError(name + ' must be non-negative and finite');
  }
  if (typeof colorForRegion !== 'function') throw new TypeError('colorForRegion must be a function');

  let core, softened;
  context.save();
  try {
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.globalCompositeOperation = 'source-over';
    for (const region of regions) {
      const colour = colorForRegion(region);
      const alpha = typeof opacity === 'function' ? opacity(region) : opacity;
      if (!Number.isFinite(alpha) || alpha < 0 || alpha > 1) throw new RangeError('Highlight opacity must be between zero and one');
      if (!colour || alpha === 0) continue;

      const requestedEdge = Math.min(feather, region.padding / 2);
      const requestedReach = region.padding + requestedEdge * 4;
      const clearance = exteriorClearance(region);
      const expansionScale = requestedReach ? Math.min(1, clearance / requestedReach) : 1;
      const padding = region.padding * expansionScale;
      const softEdge = requestedEdge * expansionScale;
      const margin = padding + softEdge * 4;
      const left = Math.max(0, Math.floor((region.bounds[0] - margin) * scale));
      const top = Math.max(0, Math.floor((region.bounds[1] - margin) * scale));
      const right = Math.min(context.canvas.width, Math.ceil((region.bounds[2] + margin) * scale));
      const bottom = Math.min(context.canvas.height, Math.ceil((region.bounds[3] + margin) * scale));
      if (right <= left || bottom <= top) continue;

      core = prepareCanvas(core, right - left, bottom - top, createCanvas);
      softened = prepareCanvas(softened, right - left, bottom - top, createCanvas);
      const coreContext = core.getContext('2d');
      const softContext = softened.getContext('2d');
      if (!coreContext || !softContext) throw new Error('A 2D canvas context is required for highlight masks');
      const position = { scale, left, top };

      coreContext.fillStyle = '#fff';
      coreContext.beginPath();
      for (const box of [...region.boxes, ...region.bridges]) {
        addRoundedBox(coreContext, box, padding, Math.min(cornerRadius, padding), position);
      }
      coreContext.fill();
      clipAddedArea(coreContext, region, position, softEdge);

      // Shadowing the finished union, instead of its individual rectangles,
      // keeps internal joins fully opaque. The source image restores the core.
      softContext.shadowColor = '#fff';
      softContext.shadowBlur = softEdge * scale * 2;
      softContext.drawImage(core, 0, 0);
      softContext.shadowColor = 'transparent';
      softContext.shadowBlur = 0;
      clipAddedArea(softContext, region, position, softEdge);
      softContext.globalCompositeOperation = 'source-in';
      softContext.fillStyle = colour;
      softContext.fillRect(0, 0, softened.width, softened.height);
      softContext.globalCompositeOperation = 'source-over';

      context.globalAlpha = alpha;
      context.drawImage(softened, left, top);
    }
  } finally {
    context.restore();
  }
}

/**
 * Bound the entire exterior, including its halo, by the nearest foreign box.
 * A foreign box cutting through an existing source box reduces expansion to
 * zero; restoring the original then cannot strand a padded fragment beyond it.
 * Bridges count as source geometry because they already passed the join checks.
 */
function exteriorClearance(region) {
  let clearance = Infinity;
  const sourceBoxes = [...region.boxes, ...region.bridges];
  for (const blocker of region.blockers) {
    for (const box of sourceBoxes) {
      const horizontal = Math.max(blocker[0] - box[2], box[0] - blocker[2], 0);
      const vertical = Math.max(blocker[1] - box[3], box[1] - blocker[3], 0);
      clearance = Math.min(clearance, Math.max(horizontal, vertical));
      if (clearance === 0) return 0;
    }
  }
  return clearance;
}

function makeCanvas(width, height) {
  if (typeof OffscreenCanvas === 'function') return new OffscreenCanvas(width, height);
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

function prepareCanvas(canvas, width, height, createCanvas) {
  if (!canvas) canvas = createCanvas(width, height);
  // Resizing clears pixels and state even for an otherwise equally sized mask.
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

function addRoundedBox(context, box, padding, radius, { scale, left, top }) {
  const x = (box[0] - padding) * scale - left;
  const y = (box[1] - padding) * scale - top;
  const right = (box[2] + padding) * scale - left;
  const bottom = (box[3] + padding) * scale - top;
  const r = Math.min(radius * scale, (right - x) / 2, (bottom - y) / 2);
  context.moveTo(x + r, y);
  context.lineTo(right - r, y);
  context.quadraticCurveTo(right, y, right, y + r);
  context.lineTo(right, bottom - r);
  context.quadraticCurveTo(right, bottom, right - r, bottom);
  context.lineTo(x + r, bottom);
  context.quadraticCurveTo(x, bottom, x, bottom - r);
  context.lineTo(x, y + r);
  context.quadraticCurveTo(x, y, x + r, y);
  context.closePath();
}

function clipAddedArea(context, region, position, softEdge) {
  context.globalCompositeOperation = 'destination-out';
  context.fillStyle = '#fff';
  for (const box of region.blockers) fillBox(context, box, position, true);
  for (const barrier of region.barriers) {
    const box = barrier.box.slice();
    // Extend across the halo, but do not widen the gap into original text.
    if (barrier.axis === 'y') { box[0] -= softEdge * 4; box[2] += softEdge * 4; }
    else { box[1] -= softEdge * 4; box[3] += softEdge * 4; }
    fillBox(context, box, position, true);
  }
  context.globalCompositeOperation = 'source-over';
  for (const box of region.boxes) fillBox(context, box, position, false);
}

function fillBox(context, box, { scale, left, top }, snapOutward) {
  let x = box[0] * scale - left, y = box[1] * scale - top;
  let right = box[2] * scale - left, bottom = box[3] * scale - top;
  if (snapOutward) {
    x = Math.floor(x);
    y = Math.floor(y);
    right = Math.ceil(right);
    bottom = Math.ceil(bottom);
  }
  context.fillRect(x, y, right - x, bottom - y);
}
