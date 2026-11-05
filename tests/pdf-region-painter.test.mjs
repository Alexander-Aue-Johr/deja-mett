import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { mergeHighlightRegions } from '../web/js/pdf-highlight-regions.js';
import { paintHighlightRegions } from '../web/js/pdf-region-painter.js';

// Optional real Canvas raster checks. Production remains dependency-free and
// installations without this test renderer report explicit skips, not passes.
let createCanvas;
try {
  ({ createCanvas } = createRequire(import.meta.url)('@napi-rs/canvas'));
} catch (error) {
  if (error.code !== 'MODULE_NOT_FOUND') throw error;
}
const rasterTest = { skip: createCanvas ? false : '@napi-rs/canvas is not installed; geometry tests remain available' };
const page = { pageWidth: 200, pageHeight: 120 };
const rectangle = (box, key = 'A') => ({ box, key, annotationIds: [key], measureIds: [key] });

function render(rows, { geometry = {}, scale = 1, ...options } = {}) {
  const regions = mergeHighlightRegions(rows, { ...page, ...geometry });
  const canvas = createCanvas(page.pageWidth * scale, page.pageHeight * scale);
  const context = canvas.getContext('2d');
  paintHighlightRegions(context, regions, {
    scale, opacity: 0.5, colorForRegion: region => region.key === 'A' ? '#ff0000' : '#0000ff', createCanvas, ...options,
  });
  return { canvas, context, regions, pixel: (x, y) => [...context.getImageData(Math.floor(x * scale), Math.floor(y * scale), 1, 1).data] };
}

test('merged rectangles and joining gaps have one uniform opacity', rasterTest, () => {
  const result = render([
    rectangle([20, 20, 100, 30]),
    rectangle([20, 33, 100, 43]),
    rectangle([80, 20, 120, 30]),
  ]);
  assert.equal(result.regions.length, 1);
  for (const [x, y] of [[40, 25], [40, 31], [90, 25], [110, 25]]) {
    assert.deepEqual(result.pixel(x, y), [255, 0, 0, 128]);
  }
});

test('a narrow intervening marking prevents a painted bridge including the halo', rasterTest, () => {
  const result = render([
    rectangle([20, 20, 100, 30]),
    rectangle([20, 33, 100, 43]),
    rectangle([60, 31, 62, 32], 'B'),
  ]);
  for (const x of [18, 25, 40, 80, 100, 103]) assert.equal(result.pixel(x, 31)[3], 0);
  assert.deepEqual(result.pixel(60, 31), [0, 0, 255, 128]);
  assert.deepEqual(result.pixel(40, 25), [255, 0, 0, 128]);
  assert.deepEqual(result.pixel(40, 38), [255, 0, 0, 128]);
});

test('rounding and feathering affect the exterior while source text stays fully marked', rasterTest, () => {
  const result = render([rectangle([20, 20, 70, 40])], {
    geometry: { padding: 4 }, feather: 2, cornerRadius: 4,
  });
  assert.deepEqual(result.pixel(40, 30), [255, 0, 0, 128]);
  assert.equal(result.pixel(20, 20)[3], 128);
  assert.ok(result.pixel(15, 30)[3] > 0 && result.pixel(15, 30)[3] < 128);
  assert.ok(result.pixel(16, 16)[3] < 128);
});

test('source overlap survives blocker clipping and scaled rendering keeps the geometry stable', rasterTest, () => {
  const rows = [rectangle([20, 20, 80, 40]), rectangle([40, 25, 50, 35], 'B')];
  const one = render(rows), two = render(rows, { scale: 2 });
  assert.deepEqual(one.regions, two.regions);
  assert.ok(one.pixel(45, 30)[0] > 0 && one.pixel(45, 30)[2] > 0);
  assert.deepEqual(one.pixel(45, 30), two.pixel(45, 30));
});

test('foreign strips cannot strand expansion beyond overlapping or closely adjacent source edges', rasterTest, () => {
  for (const foreign of [[69, 10, 71, 50], [70.75, 10, 71.25, 50]]) {
    for (const scale of [1, 2]) {
      const result = render([
        rectangle([20, 20, 70, 40]), rectangle(foreign, 'B'),
      ], {
        scale, geometry: { padding: 4 }, feather: 2, cornerRadius: 4,
        colorForRegion: region => region.key === 'A' ? '#ff0000' : null,
      });
      assert.deepEqual(result.pixel(40, 30), [255, 0, 0, 128]);
      assert.deepEqual(result.pixel(69, 30), [255, 0, 0, 128]);
      assert.equal(result.pixel(73, 30)[3], 0, 'No detached pad survives beyond the foreign strip');
    }
  }
});

test('temporary masks are bounded to regions and caller canvas state is restored', rasterTest, () => {
  const canvas = createCanvas(1000, 1000), context = canvas.getContext('2d');
  const sizes = [];
  const regions = mergeHighlightRegions([
    rectangle([20, 20, 40, 30]), rectangle([900, 900, 920, 910]),
  ], { pageWidth: 1000, pageHeight: 1000 });
  context.translate(12, 15);
  context.globalAlpha = 0.7;
  context.globalCompositeOperation = 'multiply';
  const previousTransform = context.getTransform();
  const previousAlpha = context.globalAlpha;
  paintHighlightRegions(context, regions, {
    colorForRegion: () => '#00ff00',
    createCanvas: (width, height) => { sizes.push([width, height]); return createCanvas(width, height); },
  });
  assert.equal(sizes.length, 2);
  assert.ok(sizes.every(([width, height]) => width < 100 && height < 100));
  assert.deepEqual(context.getTransform(), previousTransform);
  assert.equal(context.globalAlpha, previousAlpha);
  assert.equal(context.globalCompositeOperation, 'multiply');
});
