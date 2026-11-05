import assert from 'node:assert/strict';
import {
  billboardCorners, DEFAULT_PITCH, dot, fitCameraDistance, measureElevation,
  orbitBasis, overviewLabelMargin,
} from '../web/js/pdf-atlas-camera.js';
import {choosePageGrid, layoutPageGrid, layoutPerimeter} from '../web/js/pdf-atlas-model.js';

for (const yaw of [-1, 0, 0.8]) {
  for (const pitch of [0, 0.57, 1.1]) {
    const basis = orbitBasis(yaw, pitch);
    for (const vector of Object.values(basis)) assert.ok(Math.abs(dot(vector, vector) - 1) < 1e-12);
    assert.ok(Math.abs(dot(basis.right, basis.up)) < 1e-12);
    assert.ok(Math.abs(dot(basis.right, basis.outward)) < 1e-12);
    assert.ok(Math.abs(dot(basis.up, basis.outward)) < 1e-12);
    const target = {x: 80, y: -30, z: 0};
    const points = [{x: -3000, y: -4000, z: 0}, {x: 3000, y: 4000, z: 0},
      ...billboardCorners({x: -3300, y: 4300, z: 180}, 950, 140, basis)];
    const fov = 42 * Math.PI / 180;
    for (const aspect of [0.55, 16 / 9, 3]) {
      for (const projection of ['perspective', 'orthographic']) {
        const distance = fitCameraDistance(points, target, basis, {aspect, fov, projection});
        for (const point of points) {
          const relative = {x: point.x - target.x, y: point.y - target.y, z: point.z - target.z};
          const visibleDepth = projection === 'perspective' ? distance - dot(relative, basis.outward) : distance;
          const halfHeight = visibleDepth * Math.tan(fov / 2);
          assert.ok(Math.abs(dot(relative, basis.right)) < halfHeight * aspect);
          assert.ok(Math.abs(dot(relative, basis.up)) < halfHeight);
        }
      }
    }
  }
}
assert.throws(() => fitCameraDistance([], {}, orbitBasis(0, 0), {aspect: 0, fov: 0.8}), RangeError);

function polygonsOverlap(a, b) {
  for (const polygon of [a, b]) {
    for (let index = 0; index < polygon.length; index++) {
      const first = polygon[index], second = polygon[(index + 1) % polygon.length];
      const axis = {x: second.y - first.y, y: first.x - second.x};
      const project = points => points.map(point => point.x * axis.x + point.y * axis.y);
      const valuesA = project(a), valuesB = project(b);
      if (Math.max(...valuesA) <= Math.min(...valuesB) + 1e-12
          || Math.max(...valuesB) <= Math.min(...valuesA) + 1e-12) return false;
    }
  }
  return true;
}

// Real screen-space overlap, including perspective depth, is the contract:
// small documents need more clearance than a fixed screen gap alone provides.
for (const pageCount of [1, 98]) {
  for (const card of [{width: 78, height: 28}, {width: 190, height: 44}]) {
    for (const viewport of [{width: 1280, height: 640}, {width: 640, height: 360}]) {
      const pages = Array.from({length: pageCount}, (_, index) => ({number: index + 1, width: 595, height: 842}));
      const available = {
        width: Math.max(120, viewport.width - card.width * 2 - 64),
        height: Math.max(120, viewport.height - card.height * 2 - 74), gap: 18,
      };
      const grid = choosePageGrid(pages, available);
      const layout = layoutPageGrid(pages, {...grid, gap: 18});
      const unit = Math.max(layout.width / available.width, layout.height / available.height);
      const measures = Array.from({length: pageCount === 1 ? 4 : 202}, (_, index) => ({id: String(index)}));
      const perimeter = layoutPerimeter(measures, layout, {
        cardWidth: card.width * unit, cardHeight: card.height * unit,
        gap: 12 * unit,
        margin: overviewLabelMargin({pageHeight: 842, labelHeight: card.height * unit, gap: 25 * unit}),
      });
      const basis = orbitBasis(0, DEFAULT_PITCH);
      const world = (x, y, z = 0) => ({x: x - layout.width / 2, y: layout.height / 2 - y, z});
      const pageCorners = [[0, 0], [layout.width, 0], [layout.width, layout.height], [0, layout.height]]
        .map(([x, y]) => world(x, y));
      const labels = perimeter.nodes.map(node => {
        const corners = billboardCorners(world(node.x, node.y, measureElevation(842)), node.width, node.height, basis);
        return [corners[0], corners[1], corners[3], corners[2]];
      });
      const points = [...pageCorners, ...labels.flat()];
      const target = {
        x: (Math.min(...points.map(point => point.x)) + Math.max(...points.map(point => point.x))) / 2,
        y: (Math.min(...points.map(point => point.y)) + Math.max(...points.map(point => point.y))) / 2,
        z: 0,
      };
      const distance = fitCameraDistance(points, target, basis, {
        aspect: viewport.width / viewport.height, fov: 42 * Math.PI / 180, padding: 1.1,
      });
      const project = point => {
        const relative = {x: point.x - target.x, y: point.y - target.y, z: point.z};
        const depth = distance - dot(relative, basis.outward);
        return {x: dot(relative, basis.right) / depth, y: dot(relative, basis.up) / depth};
      };
      for (const label of labels) {
        assert.equal(polygonsOverlap(label.map(project), pageCorners.map(project)), false,
          `Card covers document in ${pageCount}-page ${viewport.width}px overview`);
      }
    }
  }
}
console.log('PDF atlas camera: 54 fitting cases and eight projected overview-clearance scenarios passed.');
