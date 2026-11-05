import * as THREE from '../vendor/three/three.module.min.js';
import {billboardCorners, DEFAULT_PITCH, fitCameraDistance, measureElevation, orbitBasis} from './pdf-atlas-camera.js';

const FIELD_OF_VIEW = 42;

/** On-demand WebGL surface. It owns GPU resources, never the shared PDF.
 * Page and perimeter positions use the model's top-left PDF coordinates;
 * worldPoint is the only conversion into Three.js coordinates.
 */
export class PdfAtlasScene {
  constructor(host, callbacks = {}) {
    this.host = host;
    this.callbacks = callbacks;
    this.disposed = false;
    this.paused = false;
    this.frame = null;
    this.projection = 'perspective';
    this.state = {yaw: 0, pitch: DEFAULT_PITCH, distance: 1000, target: {x: 0, y: 0, z: 0}};
    this.renderer = new THREE.WebGLRenderer({antialias: true, powerPreference: 'low-power'});
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.domElement.className = 'pdf-atlas-canvas';
    this.renderer.domElement.setAttribute('aria-label', 'PDF-Seiten im dreidimensionalen Raum');
    this.renderer.domElement.tabIndex = 0;
    host.prepend(this.renderer.domElement);
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x101d29);
    this.perspective = new THREE.PerspectiveCamera(FIELD_OF_VIEW, 1, 1, 1000000);
    this.orthographic = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 1000000);
    this.camera = this.perspective;
    this.pageGroup = new THREE.Group();
    this.nodeGroup = new THREE.Group();
    this.linkGroup = new THREE.Group();
    this.scene.add(this.pageGroup, this.nodeGroup, this.linkGroup);
    this.pageGeometry = new THREE.PlaneGeometry(1, 1);
    this.pointGeometry = new THREE.SphereGeometry(1, 10, 8);
    this.pages = new Map();
    this.nodes = new Map();
    this.connections = [];
    this.raycaster = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.listeners = [];
    this.bindNavigation();
    this.listen(this.renderer.domElement, 'webglcontextlost', event => {
      event.preventDefault();
      this.pause(true);
      this.callbacks.onContextLost?.();
    });
    this.resize();
  }

  listen(target, type, callback, options) {
    target.addEventListener(type, callback, options);
    this.listeners.push(() => target.removeEventListener(type, callback, options));
  }

  worldPoint(x, y, z = 0) {
    return new THREE.Vector3(x - (this.layout?.width || 0) / 2, (this.layout?.height || 0) / 2 - y, z);
  }

  setLayout(layout, perimeter) {
    this.clearGroup(this.linkGroup);
    this.clearGroup(this.pageGroup);
    this.clearGroup(this.nodeGroup);
    this.pages.clear();
    this.nodes.clear();
    this.connections = [];
    this.layout = layout;
    this.perimeter = perimeter;
    const pageHeight = layout.pages[0]?.height || 842;
    this.nodeHeight = measureElevation(pageHeight);
    for (const page of layout.pages) {
      const material = new THREE.MeshBasicMaterial({color: 0xf8fafb, side: THREE.DoubleSide});
      const mesh = new THREE.Mesh(this.pageGeometry, material);
      mesh.scale.set(page.width, page.height, 1);
      mesh.position.copy(this.worldPoint(page.x + page.width / 2, page.y + page.height / 2));
      mesh.userData.pageNumber = page.number;
      this.pageGroup.add(mesh);
      this.pages.set(page.number, {page, mesh});
    }
    for (const node of perimeter.nodes) {
      const position = this.worldPoint(node.x, node.y, this.nodeHeight);
      const material = new THREE.MeshBasicMaterial({color: node.color});
      const marker = new THREE.Mesh(this.pointGeometry, material);
      marker.position.copy(position);
      marker.scale.setScalar(Math.max(4, node.height * 0.08));
      this.nodeGroup.add(marker);
      const stem = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints([this.worldPoint(node.x, node.y, 0), position]),
        new THREE.LineBasicMaterial({color: node.color, transparent: true, opacity: 0.35}),
      );
      this.nodeGroup.add(stem);
      this.nodes.set(node.id, {node, position, marker});
    }
    this.fit();
  }

  setPageTexture(pageNumber, canvas) {
    const entry = this.pages.get(pageNumber);
    if (!entry || this.disposed) return;
    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.generateMipmaps = false;
    texture.minFilter = THREE.LinearFilter;
    entry.mesh.material.map?.dispose();
    entry.mesh.material.map = texture;
    entry.mesh.material.needsUpdate = true;
    this.invalidate();
  }

  setActiveMeasure(id) {
    for (const [measureId, entry] of this.nodes) {
      entry.marker.material.opacity = !id || id === measureId ? 1 : 0.45;
      entry.marker.material.transparent = true;
    }
    this.invalidate();
  }

  /** A link ends inside an original text rectangle chosen by region geometry. */
  setConnections(links) {
    this.clearGroup(this.linkGroup);
    this.connections = links.slice();
    if (!this.layout) return;
    const unit = this.unitsPerPixel();
    const batches = new Map();
    for (const link of links) {
      const node = this.nodes.get(link.measureId);
      const page = this.pages.get(link.pageNumber)?.page;
      if (!node || !page) continue;
      const start = node.position;
      const end = this.worldPoint(page.x + link.anchor.x, page.y + link.anchor.y, 3);
      const distance = start.distanceTo(end);
      const height = Math.min(Math.max(page.height * 0.32, distance * 0.2), page.height * 1.8);
      const first = start.clone().lerp(end, 0.28);
      const second = start.clone().lerp(end, 0.72);
      first.z = this.nodeHeight + height;
      second.z = height;
      const curve = new THREE.CubicBezierCurve3(start, first, second, end);
      const shared = link.kind === 'shared';
      const kind = shared ? 'shared' : 'direct';
      if (!batches.has(kind)) {
        batches.set(kind, {positions: [], colors: [], indices: [], endpoints: [], shared});
      }
      const batch = batches.get(kind);
      const color = new THREE.Color(shared ? 0xb2a3d7 : link.color);
      const tube = new THREE.TubeGeometry(curve, 24, unit * (shared ? 0.65 : 1.25), 5, false);
      const positions = tube.getAttribute('position');
      const offset = batch.positions.length / 3;
      for (let index = 0; index < positions.count; index++) {
        batch.positions.push(positions.getX(index), positions.getY(index), positions.getZ(index));
        batch.colors.push(color.r, color.g, color.b);
      }
      for (const index of tube.getIndex().array) batch.indices.push(offset + index);
      batch.endpoints.push({position: end, color});
      tube.dispose();
    }
    // A dense measure can have hundreds of regions. Two curve batches and two
    // instanced endpoint batches keep GPU draw calls independent of that count.
    for (const batch of batches.values()) {
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(batch.positions, 3));
      geometry.setAttribute('color', new THREE.Float32BufferAttribute(batch.colors, 3));
      geometry.setIndex(batch.indices);
      const material = new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: batch.shared ? 0.48 : 0.92,
        depthWrite: false,
      });
      this.linkGroup.add(new THREE.Mesh(geometry, material));
      const endpoints = new THREE.InstancedMesh(this.pointGeometry,
        new THREE.MeshBasicMaterial({transparent: true, opacity: batch.shared ? 0.6 : 1, depthWrite: false}),
        batch.endpoints.length);
      const transform = new THREE.Object3D();
      transform.scale.setScalar(unit * (batch.shared ? 2 : 2.7));
      for (let index = 0; index < batch.endpoints.length; index++) {
        const endpoint = batch.endpoints[index];
        transform.position.copy(endpoint.position);
        transform.updateMatrix();
        endpoints.setMatrixAt(index, transform.matrix);
        endpoints.setColorAt(index, endpoint.color);
      }
      endpoints.instanceMatrix.needsUpdate = true;
      endpoints.instanceColor.needsUpdate = true;
      // Instances share one small sphere, so its own bounds do not describe
      // the complete page-spanning endpoint set.
      endpoints.frustumCulled = false;
      this.linkGroup.add(endpoints);
    }
    this.invalidate();
  }

  fittingPoints() {
    if (!this.layout) return [];
    const basis = orbitBasis(this.state.yaw, this.state.pitch);
    const points = [];
    for (const x of [0, this.layout.width]) {
      for (const y of [0, this.layout.height]) points.push(this.worldPoint(x, y));
    }
    for (const {node, position} of this.nodes.values()) {
      points.push(...billboardCorners(position, node.width, node.height, basis));
    }
    return points;
  }

  fit() {
    if (!this.layout) return;
    this.state.yaw = 0;
    this.state.pitch = this.projection === 'orthographic' ? 0 : DEFAULT_PITCH;
    const points = this.fittingPoints();
    const bounds = new THREE.Box3().setFromPoints(points.map(point => new THREE.Vector3(point.x, point.y, point.z)));
    const centre = bounds.getCenter(new THREE.Vector3());
    this.state.target = {x: centre.x, y: centre.y, z: 0};
    this.state.distance = fitCameraDistance(points, this.state.target, orbitBasis(this.state.yaw, this.state.pitch), {
      aspect: this.width / this.height,
      fov: FIELD_OF_VIEW * Math.PI / 180,
      projection: this.projection,
      padding: 1.1,
    });
    this.overviewDistance = this.state.distance;
    this.changed();
  }

  focusPage(number) {
    const entry = this.pages.get(number);
    if (!entry) return;
    this.state.target = {...entry.mesh.position};
    const {page} = entry;
    const corners = [];
    for (const x of [page.x, page.x + page.width]) {
      for (const y of [page.y, page.y + page.height]) corners.push(this.worldPoint(x, y));
    }
    this.state.distance = fitCameraDistance(corners, this.state.target, orbitBasis(this.state.yaw, this.state.pitch), {
      aspect: this.width / this.height,
      fov: FIELD_OF_VIEW * Math.PI / 180,
      projection: this.projection,
      padding: 1.2,
    });
    this.changed();
  }

  /** Frame one measure and its connected visible pages without changing the orbit. */
  focusMeasure(id) {
    const entry = this.nodes.get(id);
    if (!entry) return;
    const basis = orbitBasis(this.state.yaw, this.state.pitch);
    const points = billboardCorners(entry.position, entry.node.width, entry.node.height, basis);
    const pageNumbers = new Set(this.connections
      .filter(link => link.measureId === id).map(link => link.pageNumber));
    for (const number of pageNumbers) {
      const page = this.pages.get(number)?.page;
      if (!page) continue;
      for (const x of [page.x, page.x + page.width]) {
        for (const y of [page.y, page.y + page.height]) points.push(this.worldPoint(x, y));
      }
    }
    const bounds = new THREE.Box3().setFromPoints(points.map(point => new THREE.Vector3(point.x, point.y, point.z)));
    const centre = bounds.getCenter(new THREE.Vector3());
    this.state.target = {x: centre.x, y: centre.y, z: centre.z};
    this.state.distance = fitCameraDistance(points, this.state.target, basis, {
      aspect: this.width / this.height,
      fov: FIELD_OF_VIEW * Math.PI / 180,
      projection: this.projection,
      padding: 1.15,
    });
    this.changed();
  }

  setProjection(projection) {
    this.projection = projection === 'orthographic' ? 'orthographic' : 'perspective';
    this.camera = this.projection === 'orthographic' ? this.orthographic : this.perspective;
    this.fit();
  }

  unitsPerPixel() {
    return Math.max(0.01, 2 * this.state.distance * Math.tan(FIELD_OF_VIEW * Math.PI / 360) / this.height);
  }

  zoom(factor) {
    if (!(factor > 0) || !Number.isFinite(factor)) return;
    this.state.distance = Math.max(40, Math.min((this.overviewDistance || 10000) * 8, this.state.distance / factor));
    this.changed();
  }

  resize() {
    this.width = Math.max(1, this.host.clientWidth);
    this.height = Math.max(1, this.host.clientHeight);
    this.renderer.setSize(this.width, this.height, false);
    this.invalidate();
  }

  updateCamera() {
    const basis = orbitBasis(this.state.yaw, this.state.pitch);
    const {distance, target} = this.state;
    this.camera.position.set(
      target.x + basis.outward.x * distance,
      target.y + basis.outward.y * distance,
      target.z + basis.outward.z * distance,
    );
    this.camera.up.set(0, 1, 0);
    this.camera.lookAt(target.x, target.y, target.z);
    const halfHeight = distance * Math.tan(FIELD_OF_VIEW * Math.PI / 360);
    const aspect = this.width / this.height;
    this.perspective.aspect = aspect;
    this.orthographic.left = -halfHeight * aspect;
    this.orthographic.right = halfHeight * aspect;
    this.orthographic.top = halfHeight;
    this.orthographic.bottom = -halfHeight;
    this.camera.updateProjectionMatrix();
    this.camera.updateMatrixWorld();
  }

  screenPoint(point) {
    const projected = new THREE.Vector3(point.x, point.y, point.z).project(this.camera);
    return {x: (projected.x + 1) * this.width / 2, y: (1 - projected.y) * this.height / 2, depth: projected.z};
  }

  projectNodes() {
    const basis = orbitBasis(this.state.yaw, this.state.pitch);
    return [...this.nodes.values()].map(({node, position}) => {
      const centre = this.screenPoint(position);
      const corners = billboardCorners(position, node.width, node.height, basis).map(point => this.screenPoint(point));
      const width = Math.max(...corners.map(p => p.x)) - Math.min(...corners.map(p => p.x));
      const height = Math.max(...corners.map(p => p.y)) - Math.min(...corners.map(p => p.y));
      return {id: node.id, x: centre.x, y: centre.y, width, height,
        visible: centre.depth >= -1 && centre.depth <= 1 && centre.x + width / 2 >= 0 && centre.x - width / 2 <= this.width && centre.y + height / 2 >= 0 && centre.y - height / 2 <= this.height};
    });
  }

  pagePixelSize(number) {
    const page = this.pages.get(number)?.page;
    if (!page) return {width: 0, height: 0, visible: false};
    this.updateCamera();
    const points = [];
    for (const x of [page.x, page.x + page.width]) {
      for (const y of [page.y, page.y + page.height]) points.push(this.screenPoint(this.worldPoint(x, y)));
    }
    const left = Math.min(...points.map(p => p.x)), right = Math.max(...points.map(p => p.x));
    const top = Math.min(...points.map(p => p.y)), bottom = Math.max(...points.map(p => p.y));
    return {width: right - left, height: bottom - top,
      visible: points.some(p => p.depth >= -1 && p.depth <= 1) && right >= 0 && left <= this.width && bottom >= 0 && top <= this.height};
  }

  pickPage(event) {
    const rectangle = this.renderer.domElement.getBoundingClientRect();
    this.pointer.set(2 * (event.clientX - rectangle.left) / rectangle.width - 1, 1 - 2 * (event.clientY - rectangle.top) / rectangle.height);
    this.updateCamera();
    this.raycaster.setFromCamera(this.pointer, this.camera);
    const hit = this.raycaster.intersectObjects(this.pageGroup.children, false)[0];
    if (!hit) return null;
    const entry = this.pages.get(hit.object.userData.pageNumber);
    return {pageNumber: entry.page.number, point: {
      x: hit.point.x - entry.mesh.position.x + entry.page.width / 2,
      y: entry.mesh.position.y + entry.page.height / 2 - hit.point.y,
    }};
  }

  bindNavigation() {
    const canvas = this.renderer.domElement;
    this.listen(canvas, 'contextmenu', event => event.preventDefault());
    this.listen(canvas, 'pointerdown', event => {
      if (![0, 1, 2].includes(event.button)) return;
      canvas.focus({preventScroll: true});
      canvas.setPointerCapture(event.pointerId);
      this.drag = {id: event.pointerId, x: event.clientX, y: event.clientY, moved: false,
        pan: event.shiftKey || event.button !== 0};
    });
    this.listen(canvas, 'pointermove', event => {
      const drag = this.drag;
      if (!drag || event.pointerId !== drag.id) return;
      const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) < 3) return;
      drag.moved = true;
      drag.x = event.clientX;
      drag.y = event.clientY;
      if (drag.pan) {
        const basis = orbitBasis(this.state.yaw, this.state.pitch), unit = this.unitsPerPixel();
        for (const axis of ['x', 'y', 'z']) this.state.target[axis] += (-dx * basis.right[axis] + dy * basis.up[axis]) * unit;
      } else {
        this.state.yaw -= dx * 0.006;
        this.state.pitch = Math.max(-0.12, Math.min(1.18, this.state.pitch + dy * 0.006));
      }
      this.changed();
    });
    const release = event => {
      const drag = this.drag;
      if (!drag || drag.id !== event.pointerId) return;
      this.drag = null;
      if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId);
      if (!drag.moved && event.type === 'pointerup' && event.button === 0) {
        const hit = this.pickPage(event);
        if (hit) this.callbacks.onPageClick?.(hit);
      }
    };
    this.listen(canvas, 'pointerup', release);
    this.listen(canvas, 'pointercancel', release);
    this.listen(canvas, 'dblclick', event => {
      const hit = this.pickPage(event);
      if (hit) this.callbacks.onPageDoubleClick?.(hit);
    });
    this.listen(canvas, 'wheel', event => {
      event.preventDefault();
      this.zoom(Math.exp(-Math.max(-500, Math.min(500, event.deltaY)) * 0.0015));
    }, {passive: false});
    this.listen(canvas, 'keydown', event => {
      if (event.key === 'Home') { event.preventDefault(); this.fit(); }
      if (['+', '='].includes(event.key)) { event.preventDefault(); this.zoom(1.2); }
      if (event.key === '-') { event.preventDefault(); this.zoom(1 / 1.2); }
      if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(event.key)) return;
      event.preventDefault();
      const dx = event.key === 'ArrowLeft' ? -1 : event.key === 'ArrowRight' ? 1 : 0;
      const dy = event.key === 'ArrowUp' ? -1 : event.key === 'ArrowDown' ? 1 : 0;
      if (event.shiftKey) {
        const basis = orbitBasis(this.state.yaw, this.state.pitch), step = this.unitsPerPixel() * 35;
        for (const axis of ['x', 'y', 'z']) this.state.target[axis] += (dx * basis.right[axis] - dy * basis.up[axis]) * step;
      } else {
        this.state.yaw += dx * 0.07;
        this.state.pitch = Math.max(-0.12, Math.min(1.18, this.state.pitch + dy * 0.07));
      }
      this.changed();
    });
  }

  changed() {
    this.invalidate();
    this.callbacks.onCameraChange?.();
  }

  invalidate() {
    if (this.disposed || this.paused || this.frame !== null) return;
    this.frame = requestAnimationFrame(() => {
      this.frame = null;
      if (this.disposed || this.paused) return;
      this.updateCamera();
      this.renderer.render(this.scene, this.camera);
      this.callbacks.onFrame?.(this.projectNodes());
    });
  }

  pause(paused) {
    this.paused = Boolean(paused);
    if (this.paused && this.frame !== null) { cancelAnimationFrame(this.frame); this.frame = null; }
    if (!this.paused) this.invalidate();
  }

  clearGroup(group) {
    for (const object of [...group.children]) {
      object.traverse(child => {
        if (child.isInstancedMesh) child.dispose();
        if (child.geometry && child.geometry !== this.pageGeometry && child.geometry !== this.pointGeometry) child.geometry.dispose();
        for (const material of child.material ? (Array.isArray(child.material) ? child.material : [child.material]) : []) {
          material.map?.dispose();
          material.dispose();
        }
      });
      group.remove(object);
    }
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this.pause(true);
    for (const remove of this.listeners) remove();
    this.listeners = [];
    this.clearGroup(this.linkGroup);
    this.clearGroup(this.nodeGroup);
    this.clearGroup(this.pageGroup);
    this.pages.clear();
    this.nodes.clear();
    this.connections = [];
    this.pageGeometry.dispose();
    this.pointGeometry.dispose();
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}
