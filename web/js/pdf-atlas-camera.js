/** Pure camera fitting shared by the spatial renderer and its geometry tests. */
export const DEFAULT_PITCH = 0.57;

export function measureElevation(pageHeight) {
  return Math.max(45, pageHeight * 0.16);
}

/** Keep elevated, camera-facing cards clear of the page field in the overview.
 * The lower edge needs extra room for the projected elevation and the label's
 * full upright height. gap remains the desired separation in document units.
 */
export function overviewLabelMargin({pageHeight, labelHeight, gap}) {
  return gap + measureElevation(pageHeight) * Math.tan(DEFAULT_PITCH)
    + labelHeight / 2 * (1 / Math.cos(DEFAULT_PITCH) - 1);
}

export function orbitBasis(yaw, pitch) {
  const sinYaw = Math.sin(yaw), cosYaw = Math.cos(yaw);
  const sinPitch = Math.sin(pitch), cosPitch = Math.cos(pitch);
  return {
    right: {x: cosYaw, y: 0, z: -sinYaw},
    up: {x: sinYaw * sinPitch, y: cosPitch, z: cosYaw * sinPitch},
    outward: {x: sinYaw * cosPitch, y: -sinPitch, z: cosYaw * cosPitch},
  };
}

export function dot(a, b) {
  return a.x * b.x + a.y * b.y + a.z * b.z;
}

/** Include the actual camera-facing label corners, not just their anchors. */
export function billboardCorners(centre, width, height, basis) {
  const corners = [];
  for (const horizontal of [-1, 1]) {
    for (const vertical of [-1, 1]) {
      corners.push({
        x: centre.x + horizontal * width / 2 * basis.right.x + vertical * height / 2 * basis.up.x,
        y: centre.y + horizontal * width / 2 * basis.right.y + vertical * height / 2 * basis.up.y,
        z: centre.z + horizontal * width / 2 * basis.right.z + vertical * height / 2 * basis.up.z,
      });
    }
  }
  return corners;
}

/** Smallest distance containing all corners in the projected viewport.
 * fov is vertical, in radians. Orthographic height uses the same distance/fov
 * convention as the renderer, so switching projection preserves scale.
 */
export function fitCameraDistance(points, target, basis, {
  aspect, fov, projection = 'perspective', padding = 1.08, minimum = 20,
}) {
  if (!(aspect > 0) || !(fov > 0 && fov < Math.PI) || !(padding >= 1)) {
    throw new RangeError('Invalid camera fitting dimensions.');
  }
  const tangent = Math.tan(fov / 2);
  let distance = minimum;
  for (const point of points) {
    const relative = {x: point.x - target.x, y: point.y - target.y, z: point.z - target.z};
    const horizontal = Math.abs(dot(relative, basis.right)) * padding / (tangent * aspect);
    const vertical = Math.abs(dot(relative, basis.up)) * padding / tangent;
    const depth = dot(relative, basis.outward);
    distance = Math.max(distance, Math.max(horizontal, vertical) + (projection === 'perspective' ? depth : 0), depth + minimum);
  }
  return distance;
}
