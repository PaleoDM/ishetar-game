// Art R&D, trial 1 ("sculpt and render"): the maths of the 3D model.
// Signed-distance primitives, smooth blends, frames (a joint's position and rotation) and a
// two-bone IK solver. Units are final-sprite pixels at scale 1.

export const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a) => Math.hypot(a[0], a[1], a[2]);
export const norm = (a) => mul(a, 1 / (len(a) || 1));
export const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const D2R = Math.PI / 180;

/** 3×3 rotation matrices, row-major. Column i is local axis i expressed in the parent frame. */
export const I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
export function rotX(deg) { const c = Math.cos(deg * D2R), s = Math.sin(deg * D2R); return [1, 0, 0, 0, c, -s, 0, s, c]; }
export function rotY(deg) { const c = Math.cos(deg * D2R), s = Math.sin(deg * D2R); return [c, 0, s, 0, 1, 0, -s, 0, c]; }
export function rotZ(deg) { const c = Math.cos(deg * D2R), s = Math.sin(deg * D2R); return [c, -s, 0, s, c, 0, 0, 0, 1]; }
export function mm(a, b) {
  const r = new Array(9);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
  return r;
}
export const mv = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2], m[6] * v[0] + m[7] * v[1] + m[8] * v[2]];
/** Yaw (about y), then pitch (about x), then roll (about z), all in degrees. */
export const euler = (yaw = 0, pitch = 0, roll = 0) => mm(rotY(yaw), mm(rotX(pitch), rotZ(roll)));
/** A rotation whose local y axis points along `dir` (used for limbs and the haft). */
export function alongY(dir, hint = [0, 0, 1]) {
  const y = norm(dir);
  let x = cross(y, hint);
  if (len(x) < 1e-4) x = cross(y, [1, 0, 0]);
  x = norm(x);
  const z = cross(x, y);
  return [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]];
}

/** A frame: origin `o` and rotation `m` (local to parent). */
export const frame = (o, m = I3) => ({ o, m });
export const child = (f, off, m = I3) => ({ o: add(f.o, mv(f.m, off)), m: mm(f.m, m) });
export const toWorld = (f, p) => add(f.o, mv(f.m, p));

/** Wrap a local-space SDF so it can be evaluated with world coordinates. */
export function inFrame(f, fn) {
  const [ox, oy, oz] = f.o, m = f.m;
  return (x, y, z) => {
    const dx = x - ox, dy = y - oy, dz = z - oz;
    return fn(m[0] * dx + m[3] * dy + m[6] * dz, m[1] * dx + m[4] * dy + m[7] * dz, m[2] * dx + m[5] * dy + m[8] * dz);
  };
}

// ---- primitives (local space) -------------------------------------------------------------------

export function ellipsoid(cx, cy, cz, rx, ry, rz) {
  return (x, y, z) => {
    const px = (x - cx) / rx, py = (y - cy) / ry, pz = (z - cz) / rz;
    const k0 = Math.sqrt(px * px + py * py + pz * pz);
    const qx = px / rx, qy = py / ry, qz = pz / rz;
    const k1 = Math.sqrt(qx * qx + qy * qy + qz * qz);
    return k1 < 1e-9 ? -Math.min(rx, ry, rz) : (k0 * (k0 - 1)) / k1;
  };
}

/** iq's round cone between points a and b with radii r1 and r2 (any space). */
export function roundCone(a, b, r1, r2) {
  const ba = sub(b, a), l2 = dot(ba, ba), rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1 / l2;
  return (x, y, z) => {
    const pax = x - a[0], pay = y - a[1], paz = z - a[2];
    const yv = pax * ba[0] + pay * ba[1] + paz * ba[2];
    const zv = yv - l2;
    const wx = pax * l2 - ba[0] * yv, wy = pay * l2 - ba[1] * yv, wz = paz * l2 - ba[2] * yv;
    const x2 = wx * wx + wy * wy + wz * wz, y2 = yv * yv * l2, z2 = zv * zv * l2;
    const k = Math.sign(rr) * rr * rr * x2;
    if (Math.sign(zv) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
    if (Math.sign(yv) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
    return (Math.sqrt(x2 * a2 * il2) + yv * rr) * il2 - r1;
  };
}

export function roundBox(cx, cy, cz, bx, by, bz, r) {
  return (x, y, z) => {
    const qx = Math.abs(x - cx) - bx + r, qy = Math.abs(y - cy) - by + r, qz = Math.abs(z - cz) - bz + r;
    const ox = Math.max(qx, 0), oy = Math.max(qy, 0), oz = Math.max(qz, 0);
    return Math.hypot(ox, oy, oz) + Math.min(Math.max(qx, qy, qz), 0) - r;
  };
}

/** A capped cylinder along local y. */
export function cylinder(cx, cy, cz, r, h) {
  return (x, y, z) => {
    const dx = Math.hypot(x - cx, z - cz) - r, dy = Math.abs(y - cy) - h;
    return Math.min(Math.max(dx, dy), 0) + Math.hypot(Math.max(dx, 0), Math.max(dy, 0));
  };
}

export const plane = (nx, ny, nz, d) => (x, y, z) => x * nx + y * ny + z * nz - d;

// ---- combinators --------------------------------------------------------------------------------

export function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; }
export function smax(a, b, k) { return -smin(-a, -b, k); }
export const U = (...fs) => (x, y, z) => { let d = 1e9; for (const f of fs) { const v = f(x, y, z); if (v < d) d = v; } return d; };
export const SU = (k, ...fs) => (x, y, z) => { let d = fs[0](x, y, z); for (let i = 1; i < fs.length; i++) d = smin(d, fs[i](x, y, z), k); return d; };
export const X = (a, b, k = 0) => (x, y, z) => (k ? smax(a(x, y, z), b(x, y, z), k) : Math.max(a(x, y, z), b(x, y, z)));
export const minus = (a, b, k = 0) => (x, y, z) => (k ? smax(a(x, y, z), -b(x, y, z), k) : Math.max(a(x, y, z), -b(x, y, z)));
export const inflate = (f, r) => (x, y, z) => f(x, y, z) - r;
/** A band of a shape between two heights (local y), e.g. a belt round a waist. */
export const band = (f, r, y0, y1) => (x, y, z) => Math.max(f(x, y, z) - r, y0 - y, y - y1);

// ---- IK ------------------------------------------------------------------------------------------

/** Two-bone IK: returns the middle joint for a chain a→(mid)→target with lengths l1, l2, bending toward `pole`. */
export function ik2(a, target, l1, l2, pole) {
  let d = sub(target, a);
  let dl = len(d);
  const maxl = (l1 + l2) * 0.999;
  if (dl > maxl) { d = mul(d, maxl / dl); dl = maxl; }
  const dir = norm(d);
  const cosA = (l1 * l1 + dl * dl - l2 * l2) / (2 * l1 * dl);
  const ang = Math.acos(Math.max(-1, Math.min(1, cosA)));
  let side = sub(pole, mul(dir, dot(pole, dir)));
  side = norm(side);
  const mid = add(a, add(mul(dir, Math.cos(ang) * l1), mul(side, Math.sin(ang) * l1)));
  return { mid, end: add(a, d) };
}
