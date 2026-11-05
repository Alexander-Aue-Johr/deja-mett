import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../web/vendor/three/three.module.min.js';
import {PdfAtlasScene} from '../web/js/pdf-atlas-scene.js';
import {layoutPageGrid, validateCustomGrid} from '../web/js/pdf-atlas-model.js';

/** Use the bundled Three.js geometry and cameras with a controlled frame queue.
 * Only WebGL drawing is replaced. Browser checks must separately compile the
 * material and verify its appearance; these tests exercise resource/state rules.
 */
function fixture(t) {
  const originalRequest = globalThis.requestAnimationFrame;
  const originalCancel = globalThis.cancelAnimationFrame;
  const pending = new Map();
  let sequence = 0;
  globalThis.requestAnimationFrame = callback => {
    pending.set(++sequence, callback);
    return sequence;
  };
  globalThis.cancelAnimationFrame = id => pending.delete(id);
  const observations = {renders: 0, labels: [], disposed: 0};
  const scene = Object.create(PdfAtlasScene.prototype);
  Object.assign(scene, {
    disposed: false, paused: false, contextLost: false, frame: null,
    labelsDirty: true, flowing: false, reducedMotion: false,
    flowUniforms: {head: {value: 0}, enabled: {value: 0}},
    projection: 'perspective',
    state: {yaw: 0, pitch: 0.57, distance: 1000, target: {x: 0, y: 0, z: 0}},
    width: 1200, height: 800,
    perspective: new THREE.PerspectiveCamera(42, 1.5, 1, 1000000),
    orthographic: new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 1000000),
    scene: new THREE.Scene(),
    pageGroup: new THREE.Group(), nodeGroup: new THREE.Group(), linkGroup: new THREE.Group(),
    pageGeometry: new THREE.PlaneGeometry(1, 1), pointGeometry: new THREE.SphereGeometry(1, 10, 8),
    pages: new Map(), nodes: new Map(), measureNodes: new Map(), connections: [], listeners: [],
    renderer: {
      render() { observations.renders++; },
      dispose() { observations.disposed++; },
      domElement: {remove() {}},
    },
    callbacks: {onFrame(nodes) { observations.labels.push(nodes); }},
  });
  scene.camera = scene.perspective;
  scene.scene.add(scene.pageGroup, scene.nodeGroup, scene.linkGroup);
  const layout = {
    width: 1220, height: 1000,
    pages: [
      {number: 1, x: 0, y: 100, width: 595, height: 842},
      {number: 2, x: 625, y: 100, width: 595, height: 842},
    ],
  };
  const nodes = [
    {id: 'm1-page1', measureId: 'm1', pageNumber: 1, x: 200, y: 50, z: 120, color: '#23c9c2'},
    {id: 'm1-page2', measureId: 'm1', pageNumber: 2, x: 800, y: 50, color: '#23c9c2'},
    {id: 'm2-page1', measureId: 'm2', pageNumber: 1, x: 350, y: 50, color: '#4ca9ef'},
    {id: 'm3', measureId: 'm3', pageNumber: null, x: -200, y: 500, color: '#ae85e8'},
  ].map(node => ({...node, width: 80, height: 30}));
  scene.setLayout(layout, {nodes});
  const frame = timestamp => {
    const [id, callback] = pending.entries().next().value || [];
    assert.ok(callback, 'Expected a requested animation frame');
    pending.delete(id);
    callback(timestamp);
  };
  t.after(() => {
    scene.dispose();
    if (originalRequest === undefined) delete globalThis.requestAnimationFrame;
    else globalThis.requestAnimationFrame = originalRequest;
    if (originalCancel === undefined) delete globalThis.cancelAnimationFrame;
    else globalThis.cancelAnimationFrame = originalCancel;
  });
  return {scene, layout, nodes, pending, observations, frame};
}

function link(overrides = {}) {
  return {measureId: 'm1', pageNumber: 1, anchor: {x: 100, y: 200}, kind: 'direct', color: '#23c9c2', ...overrides};
}

function curves(scene) {
  return scene.linkGroup.children.filter(object => !object.isInstancedMesh);
}

function ringCentre(geometry, ring) {
  const position = geometry.getAttribute('position');
  const centre = new THREE.Vector3();
  // The sixth vertex repeats the first to close the ring; average distinct ones.
  for (let vertex = 0; vertex < 5; vertex++) centre.add(new THREE.Vector3().fromBufferAttribute(position, ring * 6 + vertex));
  return centre.divideScalar(5);
}

function assertMarkerColor(scene, id, intensity = 1) {
  const entry = scene.nodes.get(id);
  const actual = new THREE.Color();
  scene.nodeMarkers.getColorAt(entry.instanceIndex, actual);
  const expected = entry.baseColor.clone().multiplyScalar(intensity);
  for (const channel of ['r', 'g', 'b']) {
    assert.ok(Math.abs(actual[channel] - expected[channel]) < 1e-6);
  }
}

test('page-local nodes preserve canonical selection and resolve each connection to its own page', t => {
  const {scene, frame} = fixture(t);
  assert.equal(scene.nodeForConnection(link()).node.id, 'm1-page1');
  assert.equal(scene.nodeForConnection(link({pageNumber: 2})).node.id, 'm1-page2');
  assert.equal(scene.nodeForConnection(link({nodeId: 'm2-page1'})), undefined);
  assert.equal(scene.nodeForConnection(link({nodeId: 'm1-page2'})), undefined);
  assert.equal(scene.nodeForConnection(link({measureId: 'm3'})).node.id, 'm3');
  scene.setActiveMeasure('m1');
  assertMarkerColor(scene, 'm1-page1');
  assertMarkerColor(scene, 'm1-page2');
  assertMarkerColor(scene, 'm2-page1', 0.45);
  scene.setActiveMeasure(null);
  assertMarkerColor(scene, 'm2-page1');
  scene.setConnections([link(), link({pageNumber: 2})]);
  scene.focusMeasure('m1');
  frame(0);
  const visible = scene.projectNodes().filter(node => node.measureId === 'm1');
  assert.deepEqual(visible.map(node => node.pageNumber), [1, 2]);
  assert.ok(visible.every(node => node.visible && node.x > 0 && node.x < scene.width));
});

test('4,349 local anchors use two node batches and release both when the layout becomes empty', t => {
  const {scene, layout} = fixture(t);
  const nodes = Array.from({length: 4349}, (_, index) => {
    const page = layout.pages[index % 2];
    const anchor = {x: index % 50 * 10, y: Math.floor(index / 50) * 8};
    return {id: `local-${index}`, measureId: `measure-${index % 202}`, pageNumber: page.number,
      anchor, x: page.x + anchor.x, y: page.y + anchor.y,
      width: 25, height: 12, color: '#23c9c2'};
  });
  scene.setLayout(layout, {nodes});
  assert.equal(scene.nodes.size, 4349);
  assert.equal(scene.nodeGroup.children.length, 2);
  const markers = scene.nodeGroup.children.find(object => object.isInstancedMesh);
  const stems = scene.nodeGroup.children.find(object => object.isLineSegments);
  assert.equal(markers.count, 2 * 4349, 'The second half holds the ground pins');
  assert.equal(stems.geometry.getAttribute('position').count, 8698);
  assert.equal(stems.geometry.getAttribute('color').count, 8698);
  scene.setActiveMeasure('measure-0');
  assertMarkerColor(scene, 'local-0');
  assertMarkerColor(scene, 'local-202');
  assertMarkerColor(scene, 'local-4348', 0.45);
  const lastMatrix = new THREE.Matrix4();
  markers.getMatrixAt(4348, lastMatrix);
  assert.ok(new THREE.Vector3().setFromMatrixPosition(lastMatrix)
    .distanceTo(scene.nodes.get('local-4348').position) < 0.001);
  const released = {instances: 0, stemGeometry: 0, materials: 0};
  markers.addEventListener('dispose', () => released.instances++);
  stems.geometry.addEventListener('dispose', () => released.stemGeometry++);
  for (const object of [markers, stems]) object.material.addEventListener('dispose', () => released.materials++);
  scene.setLayout(layout, {nodes: []});
  assert.equal(scene.nodeGroup.children.length, 0);
  assert.equal(scene.nodeMarkers, null);
  assert.equal(scene.nodes.size, 0);
  assert.equal(scene.measureNodes.size, 0);
  assert.deepEqual(released, {instances: 1, stemGeometry: 1, materials: 2});
  assert.doesNotThrow(() => scene.setActiveMeasure('measure-0'));
});

test('flow geometry starts at the local measure and ends at the original PDF anchor', t => {
  const {scene} = fixture(t);
  const connection = link({pageNumber: 2});
  scene.setConnections([connection], {animateFlow: true});
  const curve = curves(scene)[0];
  const progress = curve.geometry.getAttribute('atlasProgress');
  assert.equal(progress.getX(0), 0);
  assert.equal(progress.getX(progress.count - 1), 1);
  for (let index = 1; index < progress.count; index++) assert.ok(progress.getX(index) >= progress.getX(index - 1));
  assert.ok(ringCentre(curve.geometry, 0).distanceTo(scene.nodes.get('m1-page2').position) < 0.001);
  const page = scene.pages.get(2).page;
  const endpoint = scene.worldPoint(page.x + connection.anchor.x, page.y + connection.anchor.y, 3);
  assert.ok(ringCentre(curve.geometry, 24).distanceTo(endpoint) < 0.001);
  const shader = {uniforms: {}, vertexShader: THREE.ShaderLib.basic.vertexShader, fragmentShader: THREE.ShaderLib.basic.fragmentShader};
  curve.material.onBeforeCompile(shader);
  assert.equal(shader.uniforms.atlasFlowHead, scene.flowUniforms.head);
  assert.equal(shader.uniforms.atlasFlowEnabled, scene.flowUniforms.enabled);
  assert.ok(shader.vertexShader.includes('attribute float atlasProgress;'));
});

test('hundreds of direct connections stay in one curve and one endpoint batch', t => {
  const {scene} = fixture(t);
  const connections = Array.from({length: 200}, (_, index) => link({
    pageNumber: index % 2 + 1, anchor: {x: 40 + index % 20 * 20, y: 100 + Math.floor(index / 20) * 40},
  }));
  scene.setConnections(connections, {animateFlow: true});
  assert.equal(scene.linkGroup.children.length, 2);
  assert.equal(scene.linkGroup.children.find(object => object.isInstancedMesh).count, 200);
  const geometry = curves(scene)[0].geometry;
  assert.ok(geometry.getIndex().array.every(index => index < geometry.getAttribute('position').count));
  scene.setConnections([link(), link({kind: 'shared'}), link({kind: 'global'})]);
  assert.equal(scene.linkGroup.children.length, 6);
  assert.deepEqual(curves(scene).map(mesh => mesh.material.opacity), [0.92, 0.48, 0.3]);
  assert.equal(scene.flowing, false);
});

test('flow updates a uniform while geometry and DOM-label projection remain unchanged', t => {
  const {scene, frame, observations, pending} = fixture(t);
  frame(0);
  scene.setConnections([link()], {animateFlow: true});
  const geometry = curves(scene)[0].geometry;
  frame(1000);
  assert.equal(scene.flowUniforms.head.value, 0.28);
  assert.equal(scene.flowUniforms.enabled.value, 1);
  assert.equal(pending.size, 1);
  frame(1250);
  assert.ok(Math.abs(scene.flowUniforms.head.value - 0.35) < 1e-8);
  assert.equal(curves(scene)[0].geometry, geometry);
  assert.equal(observations.labels.length, 1, 'Static cards are not repositioned on animation frames');
  scene.reducedMotion = true;
  frame(1500);
  assert.equal(scene.flowUniforms.enabled.value, 0);
  assert.equal(pending.size, 0, 'Reduced motion renders static connections without an idle loop');
});

test('pausing, leaving animated mode, context loss and disposal stop the frame loop', t => {
  const {scene, frame, pending, observations} = fixture(t);
  scene.setConnections([link()], {animateFlow: true});
  frame(0);
  scene.pause(true);
  assert.equal(pending.size, 0);
  scene.pause(false);
  frame(500);
  assert.equal(pending.size, 1);
  scene.setConnections([link()]);
  frame(750);
  assert.equal(pending.size, 0);
  scene.setConnections([link()], {animateFlow: true});
  scene.contextLost = true;
  scene.pause(true);
  scene.pause(false);
  assert.equal(pending.size, 0, 'Visibility changes cannot revive a lost WebGL context');
  scene.contextLost = false;
  scene.invalidate();
  assert.equal(pending.size, 1);
  scene.dispose();
  scene.dispose();
  assert.equal(pending.size, 0);
  assert.equal(observations.disposed, 1);
});

test('clearing obsolete page textures disposes maps and preserves camera and page meshes', t => {
  const {scene} = fixture(t);
  const mesh = scene.pages.get(1).mesh;
  scene.setPageTexture(1, {width: 20, height: 30});
  let disposed = 0;
  mesh.material.map.addEventListener('dispose', () => disposed++);
  const state = structuredClone(scene.state);
  scene.clearPageTextures();
  assert.equal(disposed, 1);
  assert.equal(mesh.material.map, null);
  assert.equal(scene.pages.get(1).mesh, mesh);
  assert.deepEqual(scene.state, state);
});

test('valid wide and tall free grids remain within camera depth limits after fitting, zooming and panning', t => {
  const {scene} = fixture(t);
  scene.updateCamera();
  assert.equal(scene.camera.far, 1_000_000, 'Ordinary views retain their original depth range');
  for (const [columns, rows] of [[1, 1024], [1024, 1]]) {
    const layout = layoutPageGrid([{number: 1, width: 595, height: 842}], {
      ...validateCustomGrid(columns, rows), gap: 18,
    });
    for (const projection of ['perspective', 'orthographic']) {
      scene.setLayout(layout, {nodes: []});
      scene.setProjection(projection);
      for (const navigation of ['fit', 'zoom-out', 'pan']) {
        if (navigation === 'zoom-out') scene.zoom(1 / 8);
        if (navigation === 'pan') {
          scene.state.target.x += layout.width * 2;
          scene.state.target.y += layout.height * 2;
        }
        scene.updateCamera();
        const page = scene.pages.get(1).page;
        for (const x of [page.x, page.x + page.width]) {
          for (const y of [page.y, page.y + page.height]) {
            const projected = scene.worldPoint(x, y).project(scene.camera);
            assert.ok(projected.z >= -1 && projected.z <= 1,
              `${columns}×${rows} ${projection} ${navigation}: page clipped at depth ${projected.z}`);
          }
        }
      }
    }
  }
});

test('shared pins keep one physical root and support every owner, including repeated owners on a page', t => {
  const {scene, layout, frame} = fixture(t);
  const page = layout.pages[0];
  const shared = {
    id: 'shared-ink', measureId: 'm1', measureIds: ['m1', 'm2'], pageNumber: 1, regionIndex: 0,
    anchor: {x: 110, y: 90}, x: page.x + 110, y: page.y + 90, z: 120,
    width: 80, height: 30, color: '#b2a3d7',
  };
  const other = {...shared, id: 'other-ink', measureId: 'm2', measureIds: ['m2'], regionIndex: 1,
    anchor: {x: 160, y: 90}, x: page.x + 160};
  scene.setMeasureNodes({nodes: [shared, other]});
  const entry = scene.nodes.get(shared.id);
  assert.equal(scene.nodes.size, 2);
  assert.equal(scene.measureNodes.get('m1').length, 1);
  assert.equal(scene.measureNodes.get('m2').length, 2);
  assert.equal(scene.nodeForConnection(link({measureId: 'm2', nodeId: shared.id})), entry);
  assert.equal(scene.nodeForConnection(link({measureId: 'm2', regionIndex: 1})).node.id, other.id);
  assert.equal(scene.nodeForConnection(link({measureId: 'm2'})), undefined, 'No guessed root for ambiguous links');
  const footMatrix = new THREE.Matrix4();
  scene.nodeMarkers.getMatrixAt(entry.footIndex, footMatrix);
  const foot = new THREE.Vector3().setFromMatrixPosition(footMatrix);
  assert.ok(foot.distanceTo(scene.worldPoint(page.x + shared.anchor.x, page.y + shared.anchor.y)) < 1e-7);
  scene.setActiveMeasure('m2');
  assertMarkerColor(scene, shared.id);
  scene.focusMeasure('m2');
  frame(0);
  assert.deepEqual(scene.projectNodes().find(node => node.id === shared.id).measureIds, ['m1', 'm2']);
});

test('updating pins preserves the board, textures and orbit and releases obsolete connections', t => {
  const {scene, nodes, frame} = fixture(t);
  frame(0);
  scene.setPageTexture(1, {width: 20, height: 30});
  const mesh = scene.pages.get(1).mesh;
  const texture = mesh.material.map;
  let textureDisposals = 0;
  texture.addEventListener('dispose', () => textureDisposals++);
  scene.state.yaw = 0.35;
  scene.state.target.x += 70;
  const orbit = structuredClone(scene.state);
  scene.setConnections([link()], {animateFlow: true});
  let released = 0;
  curves(scene)[0].geometry.addEventListener('dispose', () => released++);
  scene.setMeasureNodes({nodes: [nodes[0]]});
  assert.equal(released, 1);
  assert.equal(scene.flowing, false);
  assert.equal(scene.linkGroup.children.length, 0);
  assert.equal(scene.labelsDirty, true);
  assert.deepEqual(scene.state, orbit);
  assert.equal(scene.pages.get(1).mesh, mesh);
  assert.equal(mesh.material.map, texture);
  assert.equal(textureDisposals, 0);
});

test('convex footprints form disjoint, closed, curved shells from one exact apex to the paper', t => {
  const {scene, layout} = fixture(t);
  const page = layout.pages[0];
  const anchor = {x: 100, y: 200};
  const node = {id: 'ink', measureId: 'm1', pageNumber: 1, regionIndex: 0,
    x: page.x + anchor.x, y: page.y + anchor.y, z: 120, anchor, width: 80, height: 30, color: '#23c9c2'};
  scene.setMeasureNodes({nodes: [node]});
  const footprints = [
    [{x: 80, y: 185}, {x: 120, y: 185}, {x: 120, y: 215}, {x: 80, y: 215}],
    [{x: 155, y: 230}, {x: 190, y: 240}, {x: 165, y: 258}],
  ];
  const connection = link({nodeId: node.id, anchor, footprints});
  scene.setConnections([connection], {shape: 'beam', animateFlow: true});
  assert.equal(scene.linkGroup.children.length, 1, 'One shell mesh for both pieces; no point targets');
  const {geometry, material} = scene.linkGroup.children[0];
  assert.equal(material.transparent, true);
  assert.equal(material.depthWrite, false);
  assert.equal(material.side, THREE.DoubleSide);
  assert.ok(material.opacity > 0 && material.opacity < 0.5);
  const positions = geometry.getAttribute('position');
  const progress = geometry.getAttribute('atlasProgress');
  const vertex = index => new THREE.Vector3().fromBufferAttribute(positions, index);
  const apex = scene.nodes.get(node.id).position;
  let start = 0;
  for (const polygon of footprints) {
    assert.ok(vertex(start).distanceTo(apex) < 1e-6);
    assert.equal(progress.getX(start), 0);
    const mid = new THREE.Vector3();
    for (let i = 0; i < polygon.length; i++) {
      const middleIndex = start + 1 + 11 * polygon.length + i;
      assert.equal(progress.getX(middleIndex), 0.5);
      mid.add(vertex(middleIndex));
      const baseIndex = start + 1 + 23 * polygon.length + i;
      assert.equal(progress.getX(baseIndex), 1);
      assert.ok(vertex(baseIndex).distanceTo(scene.worldPoint(page.x + polygon[i].x, page.y + polygon[i].y)) < 1e-6);
    }
    mid.divideScalar(polygon.length);
    if (start === 0) assert.ok(mid.x > apex.x + 3, 'The coaxial beam has a lateral bend, not a straight pyramid');
    start += 1 + 24 * polygon.length;
  }
  const edges = new Map();
  const indices = geometry.getIndex().array;
  for (let i = 0; i < indices.length; i += 3) {
    const triangle = [indices[i], indices[i + 1], indices[i + 2]];
    for (let j = 0; j < 3; j++) {
      const a = triangle[j], b = triangle[(j + 1) % 3];
      const key = a < b ? `${a}-${b}` : `${b}-${a}`;
      edges.set(key, (edges.get(key) || 0) + 1);
    }
    const [a, b, c] = triangle.map(vertex);
    assert.ok(b.sub(a).cross(c.sub(a)).lengthSq() > 1e-8, 'No zero-area apex or cap triangles');
    assert.equal(triangle.every(v => v < 97) || triangle.every(v => v >= 97), true, 'No bridge between the separate pieces');
  }
  assert.ok([...edges.values()].every(count => count === 2), 'Every edge belongs to two faces');
  let disposed = 0;
  geometry.addEventListener('dispose', () => disposed++);
  material.addEventListener('dispose', () => disposed++);
  scene.setConnections([link({footprints: []})], {shape: 'beam', animateFlow: true});
  assert.equal(disposed, 2);
  assert.equal(scene.linkGroup.children.length, 0);
  assert.equal(scene.flowing, false, 'No fabricated beam or idle animation without a safe footprint');
});

test('line and beam pulses pass the destination by a full tail before recycling', t => {
  const {scene, frame, pending} = fixture(t);
  const footprints = [[{x: 40, y: 40}, {x: 80, y: 40}, {x: 52, y: 70}]];
  for (const shape of ['line', 'beam']) {
    scene.setConnections([link({footprints})], {shape, animateFlow: true});
    const shader = {uniforms: {}, vertexShader: THREE.ShaderLib.basic.vertexShader, fragmentShader: THREE.ShaderLib.basic.fragmentShader};
    curves(scene)[0].material.onBeforeCompile(shader);
    const head = shader.uniforms.atlasFlowHead;
    assert.equal(head, scene.flowUniforms.head);
    // After the front arrives, the illuminated interval (head−0.18, head)
    // must shrink on the actual path. At 1.19 it lies entirely past the target.
    for (const distance of [1, 1.09, 1.17, 1.19, 1.215]) {
      frame(distance / 0.28 * 1000);
      assert.ok(Math.abs(head.value - distance) < 1e-6, 'The head is allowed past 1');
    }
    frame(1.225 / 0.28 * 1000);
    assert.ok(Math.abs(head.value - 0.005) < 1e-6);
    scene.reducedMotion = true;
    frame(5000);
    assert.equal(shader.uniforms.atlasFlowEnabled.value, 0);
    assert.equal(pending.size, 0);
    scene.reducedMotion = false;
  }
});

test('a chosen C pin can emit across pages for its own measures in both shapes', t => {
  const {scene, nodes, layout} = fixture(t);
  const first = {...nodes[0], anchor: {x: 200, y: 230}, x: 200, y: 330, measureIds: ['m1', 'shared-owner']};
  const second = {...nodes[1], anchor: {x: 100, y: 200}, x: layout.pages[1].x + 100, y: layout.pages[1].y + 200};
  scene.setMeasureNodes({nodes: [first, second]});
  const connection = link({pageNumber: 2, sourceNodeId: first.id, nodeId: second.id,
    footprints: [[{x: 92, y: 189}, {x: 112, y: 192}, {x: 96, y: 215}]]});
  assert.equal(scene.nodeForConnection(connection).node.id, first.id);
  assert.equal(scene.nodeForConnection({...connection, measureId: 'unrelated'}), undefined);
  assert.equal(scene.nodeForConnection({...connection, sourceNodeId: 'missing'}), undefined);
  for (const shape of ['line', 'beam']) {
    scene.setConnections([connection], {shape});
    const geometry = curves(scene)[0].geometry;
    const pos = geometry.getAttribute('position');
    const start = shape === 'line' ? ringCentre(geometry, 0) : new THREE.Vector3().fromBufferAttribute(pos, 0);
    assert.ok(start.distanceTo(scene.nodes.get(first.id).position) < 1e-4);
    let peak = -Infinity;
    for (let i = 0; i < pos.count; i++) peak = Math.max(peak, pos.getZ(i));
    assert.ok(peak > start.z + 10, 'Connections to a different occurrence arch over the board');
    const ground = scene.worldPoint(second.x, second.y);
    if (shape === 'line') {
      ground.z = 3;
      assert.ok(ringCentre(geometry, 24).distanceTo(ground) < 1e-4);
    } else {
      const base = connection.footprints[0][0];
      const page = layout.pages[1];
      assert.ok(new THREE.Vector3().fromBufferAttribute(pos, pos.count - 3)
        .distanceTo(scene.worldPoint(page.x + base.x, page.y + base.y)) < 1e-6);
    }
  }
});

test('a broad footprint on a low pin stays above the paper along its entire curved shell', t => {
  const {scene, nodes, layout} = fixture(t);
  const anchor = {x: 290, y: 400};
  const page = layout.pages[0];
  const pin = {...nodes[0], anchor, x: page.x + anchor.x, y: page.y + anchor.y, z: 75};
  const polygon = [{x: 60, y: 160}, {x: 530, y: 163}, {x: 545, y: 650}, {x: 40, y: 660}];
  scene.setMeasureNodes({nodes: [pin]});
  scene.setConnections([link({nodeId: pin.id, anchor, footprints: [polygon]})], {shape: 'beam'});
  const geometry = curves(scene)[0].geometry;
  const position = geometry.getAttribute('position'), progress = geometry.getAttribute('atlasProgress');
  for (let i = 0; i < position.count; i++) {
    if (progress.getX(i) < 1) assert.ok(position.getZ(i) > 0);
    else assert.equal(position.getZ(i), 0);
  }
});
