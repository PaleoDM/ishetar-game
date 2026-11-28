// Art R&D, trial 1: Lyra as a posable 3D model built from signed-distance parts.
// Model space: y up, she faces +z, +x is her left. 1 unit = 1 final pixel at scale 1.
// The skeleton is a short FK chain (pelvis, waist, chest, head) plus two-bone IK for the limbs,
// so a pose is a handful of numbers: body angles, hand and foot targets, and the weapon's line.
import {
  add, sub, mul, dot, cross, len, norm, mm, mv, euler, alongY, rotX, frame, child, toWorld, inFrame,
  ellipsoid, roundCone, roundBox, SU, U, X, minus, smin, smax, band, ik2,
} from './sdf.mjs';

export const PROPS = {
  upperArm: 13.2, foreArm: 11.6, thigh: 21.0, shin: 20.2, haft: 74,
};

/** Rodrigues rotation: a matrix turning unit vector a toward unit vector b by fraction t. */
function turnToward(a, b, t) {
  const ax = cross(a, b), s = len(ax), c = dot(a, b);
  if (s < 1e-6) return [1, 0, 0, 0, 1, 0, 0, 0, 1];
  const k = mul(ax, 1 / s), ang = Math.atan2(s, c) * t, cs = Math.cos(ang), sn = Math.sin(ang), v = 1 - cs;
  const [x, y, z] = k;
  return [cs + x * x * v, x * y * v - z * sn, x * z * v + y * sn, y * x * v + z * sn, cs + y * y * v, y * z * v - x * sn, z * x * v - y * sn, z * y * v + x * sn, cs + z * z * v];
}

const part = (name, mat, f, c, r, extra = {}) => ({ name, mat, f, bound: { c, r }, ...extra });

/**
 * Build the list of parts for a pose. Returns { parts, anchors } where anchors are named world
 * points the hand-placed stamps pin to (eyes, mouth, the sun on the back, the weapon's head).
 */
export function buildLyra(pose) {
  const P = [];
  const A = {};
  // ---- trunk (FK) -------------------------------------------------------------------------------
  const pel = frame(pose.pelvis.pos, euler(...pose.pelvis.rot));
  const waist = child(pel, [0, 6, 0], euler(...pose.spine));
  const chest = child(waist, [0, 8.5, 0], euler(...pose.chest));
  const head = child(chest, [0, 13.2, 0.3], euler(...pose.head));
  A.frames = { pel, waist, chest, head };

  // Pelvis and mail skirt (mail), the waist and belt.
  const pelvisSdf = ellipsoid(0, -0.6, -0.4, 7.0, 5.4, 5.0);
  P.push(part('pelvis', 'mail', inFrame(pel, pelvisSdf), pel.o, 9));
  const skirt = X(ellipsoid(0, -2.5, -0.4, 7.9, 9.5, 5.9), (x, y) => -9.0 - y, 1.2);
  P.push(part('mailskirt', 'mail', inFrame(pel, skirt), toWorld(pel, [0, -4, 0]), 11));

  const waistSdf = ellipsoid(0, 1.2, -0.2, 5.0, 5.4, 3.8);
  P.push(part('waist', 'mail', inFrame(waist, waistSdf), waist.o, 7));
  P.push(part('belt', 'leather', inFrame(waist, band(waistSdf, 1.05, -1.6, 0.6)), waist.o, 8));

  // Ribcage, shoulders and a gentle bust, then the white surcoat over the middle of it.
  const torso = SU(2.6,
    ellipsoid(0, 2.8, -0.3, 6.8, 7.0, 4.5),
    ellipsoid(0, 5.8, -0.6, 8.2, 3.4, 4.1),
    ellipsoid(2.8, 1.8, 2.0, 2.9, 2.7, 2.5),
    ellipsoid(-2.8, 1.8, 2.0, 2.9, 2.7, 2.5),
    (x, y, z) => waistSdf(x, y + 8.5, z) + 0.2,
  );
  P.push(part('torso', 'mail', inFrame(chest, torso), chest.o, 12));
  const surcoatTop = X((x, y, z) => torso(x, y, z) - 0.6, (x, y) => Math.max(Math.abs(x) - 5.7, y - 7.4, -8.6 - y), 0.6);
  P.push(part('surcoat', 'white', inFrame(chest, surcoatTop), chest.o, 12));
  A.sunBack = toWorld(chest, [0, 2.6, -5.0]);
  A.sunFront = toWorld(chest, [0, 2.6, 5.0]);
  A.chestBackN = mv(chest.m, [0, 0, -1]);
  A.chestFrontN = mv(chest.m, [0, 0, 1]);

  // Surcoat skirt panels, front and back, hung from the waist and tilted by the pose.
  const panel = (zSide, tilt) => {
    const f = child(pel, [0, 1.0, zSide * 4.7], rotX(tilt));
    const sdf = (x, y, z) => {
      const w = 5.0 + Math.max(0, -y) * 0.07; // flares toward the hem
      return roundBox(0, -10, 0, w, 10.5, 0.55, 0.5)(x * (5.0 / w), y, z);
    };
    return part(zSide > 0 ? 'panelF' : 'panelB', 'white', inFrame(f, sdf), toWorld(f, [0, -10, 0]), 12.5);
  };
  P.push(panel(1, pose.panelTilt?.[0] ?? 0));
  P.push(panel(-1, pose.panelTilt?.[1] ?? 0));

  // Gold gorget round the neck base, then the neck.
  P.push(part('gorget', 'gold', inFrame(chest, X(roundCone([0, 6.9, -0.5], [0, 9.6, -0.5], 3.9, 3.0), (x, y) => Math.max(6.9 - y, y - 9.7))), toWorld(chest, [0, 8, 0]), 5));
  P.push(part('neck', 'skin', roundCone(toWorld(chest, [0, 8.0, -0.6]), toWorld(head, [0, 1.6, -0.9]), 2.1, 1.8), toWorld(chest, [0, 11, 0]), 5));

  // ---- head ------------------------------------------------------------------------------------
  const skull = SU(2.6,
    ellipsoid(0, 8.6, -0.5, 6.2, 7.0, 6.8),
    ellipsoid(0, 4.9, 1.8, 4.5, 5.0, 4.6),
    ellipsoid(0, 1.8, 3.3, 2.3, 1.9, 2.3),
  );
  const faceSdf = (x, y, z) => smin(skull(x, y, z), ellipsoid(0, 6.0, 6.2, 0.9, 1.4, 1.0)(x, y, z), 1.0);
  P.push(part('head', 'skin', inFrame(head, faceSdf), toWorld(head, [0, 8, 0]), 10));
  // Long elf ears, rising back through the hair.
  for (const sx of [1, -1]) {
    P.push(part(sx > 0 ? 'earL' : 'earR', 'skin', inFrame(head, roundCone([sx * 6.2, 7.4, -0.4], [sx * 9.4, 13.6, -7.4], 1.6, 0.45)), toWorld(head, [sx * 8, 10, -2]), 7));
  }
  // The bob: a cap and a lower mass that curls under at the jaw, open at the face, with a fringe.
  const hairMass = SU(3.2,
    ellipsoid(0, 9.4, -0.9, 7.3, 7.8, 7.8),
    ellipsoid(0, 5.4, -1.3, 7.9, 6.6, 7.5),
  );
  const hairCut = X(hairMass, (x, y) => 1.9 - y, 1.8);
  const faceHole = roundBox(0, 4.4, 7.8, 5.1, 7.9, 7.4, 2.4);
  const fringe = ellipsoid(1.2, 12.9, 3.4, 5.9, 2.7, 4.0);
  const locks = (x, y, z) => 0.2 * Math.sin(Math.atan2(x, z) * 7 + y * 0.12) * Math.min(1, Math.max(0, (13 - y) / 4));
  const hairSdf = (x, y, z) => smin(smax(hairCut(x, y, z), -faceHole(x, y, z), 1.0), fringe(x, y, z), 2.2) + locks(x, y, z);
  P.push(part('hair', 'hair', inFrame(head, hairSdf), toWorld(head, [0, 8.5, -1]), 12));
  A.eyeL = toWorld(head, [2.5, 8.1, 5.6]);
  A.eyeR = toWorld(head, [-2.5, 8.1, 5.6]);
  A.mouth = toWorld(head, [0, 3.9, 5.9]);
  A.nose = toWorld(head, [0, 6.0, 7.1]);
  A.headUp = mv(head.m, [0, 1, 0]);
  A.headFwd = mv(head.m, [0, 0, 1]);

  // ---- arms (IK) -------------------------------------------------------------------------------
  const weapon = pose.weapon;
  const D = norm(weapon.dir);
  const haftPt = (s) => add(weapon.base, mul(D, s));
  for (const side of ['L', 'R']) {
    const sx = side === 'L' ? 1 : -1;
    const sh = toWorld(chest, [sx * 7.6, 6.2, -0.4]);
    const fist = pose['hand' + side].onHaft != null ? haftPt(pose['hand' + side].onHaft) : pose['hand' + side].pos;
    const toSh = norm(sub(sh, fist));
    const wrist = add(fist, mul(toSh, 1.7));
    const { mid: elbow, end: wristR } = ik2(sh, wrist, PROPS.upperArm, PROPS.foreArm, pose['hand' + side].pole);
    const foreDir = norm(sub(wristR, elbow));
    const upDir = norm(sub(elbow, sh));
    P.push(part('upper' + side, 'mail', roundCone(sh, elbow, 2.3, 1.85), mul(add(sh, elbow), 0.5), 9.5));
    P.push(part('fore' + side, 'mail', roundCone(elbow, wristR, 1.85, 1.45), mul(add(elbow, wristR), 0.5), 8.5));
    P.push(part('vamb' + side, 'gold', roundCone(sub(wristR, mul(foreDir, 0.6)), sub(wristR, mul(foreDir, 6.6)), 2.0, 2.3), sub(wristR, mul(foreDir, 3.6)), 6));
    const hf = frame(wristR, alongY(foreDir, D));
    P.push(part('hand' + side, 'skin', inFrame(hf, ellipsoid(0, 1.7, 0, 1.55, 1.95, 1.6)), toWorld(hf, [0, 1.7, 0]), 3.5));
    // Pauldron: two slim plates, turning half as far as the upper arm does.
    const rest = mv(chest.m, [0, -1, 0]);
    const pf = frame(sh, mm(turnToward(rest, upDir, 0.55), chest.m));
    const plate1 = X(ellipsoid(sx * 0.5, 0.6, 0, 3.3, 2.5, 3.8), (x, y) => -0.9 - y, 0.5);
    const plate2 = X(ellipsoid(sx * 1.4, -1.3, 0, 3.2, 2.2, 3.55), (x, y) => -2.9 - y, 0.5);
    P.push(part('paul1' + side, 'gold', inFrame(pf, plate1), sh, 5, { rim: true }));
    P.push(part('paul2' + side, 'gold', inFrame(pf, plate2), toWorld(pf, [sx, -1.5, 0]), 5, { rim: true }));
    A['shoulder' + side] = sh;
  }

  // ---- legs (IK) -------------------------------------------------------------------------------
  for (const side of ['L', 'R']) {
    const sx = side === 'L' ? 1 : -1;
    const hip = toWorld(pel, [sx * 3.9, -1.8, -0.2]);
    const ft = pose['foot' + side];
    const fwd = mv(euler(ft.yaw, 0, 0), [0, 0, 1]);
    const { mid: knee, end: ankle } = ik2(hip, ft.pos, PROPS.thigh, PROPS.shin, add(fwd, [0, 0.2, 0]));
    const shinUp = norm(sub(knee, ankle));
    P.push(part('thigh' + side, 'mail', roundCone(hip, knee, 3.2, 2.3), mul(add(hip, knee), 0.5), 13.5));
    P.push(part('shin' + side, 'mail', roundCone(knee, ankle, 2.2, 1.6), mul(add(knee, ankle), 0.5), 12.5));
    const kf = frame(knee, alongY(shinUp, fwd));
    P.push(part('knee' + side, 'gold', inFrame(kf, ellipsoid(0, 0.3, 1.5, 2.25, 2.5, 1.45)), knee, 3.5));
    // Boot: shaft, a turned cuff and the foot.
    P.push(part('boot' + side, 'leather', roundCone(ankle, add(ankle, mul(shinUp, 8.2)), 2.15, 2.5), add(ankle, mul(shinUp, 4)), 7));
    P.push(part('cuff' + side, 'leather', roundCone(add(ankle, mul(shinUp, 8.0)), add(ankle, mul(shinUp, 9.8)), 2.8, 2.85), add(ankle, mul(shinUp, 9)), 4));
    const ff = frame(ankle, euler(ft.yaw, 0, 0));
    P.push(part('foot' + side, 'leather', inFrame(ff, roundBox(0, -1.7, 1.6, 1.85, 1.65, 3.5, 1.3)), toWorld(ff, [0, -1.5, 1.6]), 5.2));
  }

  // ---- the morningstar ---------------------------------------------------------------------------
  const top = haftPt(PROPS.haft);
  P.push(part('haft', 'wood', roundCone(weapon.base, top, 0.8, 0.75), haftPt(PROPS.haft / 2), PROPS.haft / 2 + 1, { thin: true }));
  P.push(part('collar', 'gold', roundCone(sub(top, mul(D, 2.2)), add(top, mul(D, 0.3)), 1.25, 1.25), top, 3.5, { thin: true }));
  const ballC = add(top, mul(D, 3.1));
  P.push(part('mace', 'gold', roundCone(ballC, add(ballC, mul(D, 0.01)), 3.0, 3.0), ballC, 3.6));
  P.push(part('pommel', 'gold', roundCone(weapon.base, add(weapon.base, mul(D, 0.01)), 1.15, 1.15), weapon.base, 1.6, { thin: true }));
  A.maceC = ballC;
  A.maceDir = D;
  A.haftA = weapon.base; A.haftB = sub(top, mul(D, 1.0));
  return { parts: P, anchors: A };
}

// ---- poses ---------------------------------------------------------------------------------------

/** A: battle idle. Ready stance toward the enemy, the morningstar upright in her left hand. */
export const POSE_IDLE = {
  pelvis: { pos: [0, 44.6, 0], rot: [-8, 0, 2] },
  spine: [4, 3, -1],
  chest: [6, 0, -1],
  head: [46, -4, 2],
  footL: { pos: [5.2, 3.3, -6.2], yaw: 28 },
  footR: { pos: [-3.6, 3.3, 7.0], yaw: -6 },
  weapon: { base: [6.5, 4.5, 2.5], dir: [0.22, 1, 0.04] },
  handL: { onHaft: 46, pole: [0.6, -0.4, -0.8] },
  handR: { pos: [-8.0, 47.5, 7.0], pole: [-0.5, -0.2, -0.8] },
  panelTilt: [-10, 6],
};

/** B: attack key pose. The wind-up: both hands high over her right shoulder, the head cocked back. */
export const POSE_ATTACK = {
  pelvis: { pos: [0.5, 43.0, -0.5], rot: [-18, -4, 3] },
  spine: [-8, -6, 2],
  chest: [-14, -6, 3],
  head: [62, 2, -2],
  footL: { pos: [5.8, 3.3, -9.0], yaw: 30 },
  footR: { pos: [-4.0, 3.3, 10.5], yaw: -4 },
  // choked up on the haft and cocked back over her right shoulder, the head high behind her
  weapon: { base: [5.0, 59.0, 30.0], dir: [-0.2, 0.35, -0.9] },
  handL: { onHaft: 30, pole: [0.7, -0.6, 0.2] },
  handR: { onHaft: 25, pole: [-0.9, -0.4, 0.1] },
  panelTilt: [-16, 10],
};
