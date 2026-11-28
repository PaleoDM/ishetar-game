// Ishetar art trial 2 (pxl): Lyra's battle sprite, SF2-scale.
// 96x96 frame, ~90 px tall, three-quarters toward an enemy on the LEFT, seen partly from behind.
// Light from the upper left. 16 colours (the approved Lyra palette, refs/lyra.ts).
//
// Every part is drawn on the full 96x96 frame (one coordinate system) and outlined on its own,
// so a line falls where an arm crosses the torso. Parts are stamped at (-1, -1) because the
// outline grows each part by 1 px on every side.

pal({
  K: "#301820",                                   // warm ink (outline)
  h: "#802010", H: "#c84818", I: "#f07830",        // copper hair
  s: "#e09070", S: "#f8c8a0",                      // skin
  y: "#683018", Y: "#a06828", z: "#d0a040", Z: "#f0e098", // bronze-gold, the sun
  t: "#a8a090", T: "#e0d8c0", U: "#f8f8f0",        // white surcoat
  c: "#585060", C: "#807888",                      // mail
  L: "#784828",                                    // leather: belt, boots, haft
})
ramps("KyYzZ", "KhHI", "KsS", "KyLY", "KctTU", "KcCt")

// ---------------------------------------------------------------- geometry helpers
const LV = (() => { const v = [-0.5, -0.62, 0.6], m = Math.hypot(...v); return v.map((a) => a / m) })()
const FULL = [0, 0, 96, 96]

function seg(px, py, x0, y0, x1, y1) {
  const dx = x1 - x0, dy = y1 - y0, l2 = dx * dx + dy * dy || 1
  let t = ((px - x0) * dx + (py - y0) * dy) / l2
  t = Math.max(0, Math.min(1, t))
  const ex = px - (x0 + t * dx), ey = py - (y0 + t * dy)
  return { t, ex, ey, d: Math.hypot(ex, ey) }
}
// Tapered capsule: region predicate, and the light it gets as a cylinder (-1..1, null outside).
const cap = (x0, y0, x1, y1, r0, r1 = r0) => (x, y) => {
  const s = seg(x + 0.5, y + 0.5, x0, y0, x1, y1)
  return s.d <= r0 + (r1 - r0) * s.t
}
const capLit = (x0, y0, x1, y1, r0, r1 = r0) => (x, y) => {
  const s = seg(x + 0.5, y + 0.5, x0, y0, x1, y1), r = r0 + (r1 - r0) * s.t
  if (s.d > r) return null
  const nx = s.ex / r, ny = s.ey / r, nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny))
  return nx * LV[0] + ny * LV[1] + nz * LV[2]
}
// Ellipsoid blob.
const blob = (cx, cy, rx, ry) => (x, y) => ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1
const blobLit = (cx, cy, rx, ry) => (x, y) => {
  const nx = (x + 0.5 - cx) / rx, ny = (y + 0.5 - cy) / ry, q = nx * nx + ny * ny
  if (q > 1) return null
  return nx * LV[0] + ny * LV[1] + Math.sqrt(1 - q) * LV[2]
}
// Fill a region with one key (clip + rect).
const fillR = (region, key) => clip(region, rect(0, 0, 96, 96, key))
// Band a lit function: shade below `lo`, light above `hi` (pxl's ramps do the stepping).
const bands = (lit, lo, hi, lo2) => [
  shade((x, y) => { const v = lit(x, y); return v !== null && v < lo }),
  ...(lo2 !== undefined ? [shade((x, y) => { const v = lit(x, y); return v !== null && v < lo2 })] : []),
  ...(hi !== undefined ? [light((x, y) => { const v = lit(x, y); return v !== null && v > hi })] : []),
]
const part = (name, ...items) => sprite(name, { w: 96, h: 96, outline: "K" }, ...items)
const put = (name) => stamp(name, -1, -1)

// Shading passes (function items). They read the part's own pixels and step them along pxl's
// ramps with c.shade / c.light, so every result stays in the palette.
const stepAt = (c, x, y, n) => { if (n < 0) c.shade([x, y, 1, 1], -n); else if (n > 0) c.light([x, y, 1, 1], n) }
// lit(x, y) -> -1..1; cuts = [[threshold, steps], ...]: the first threshold the value is below wins;
// `hi` lights above it.
const tone = (keys, lit, cuts, hi) => (c) => {
  const todo = []
  for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) {
    if (!c.is(x, y, keys)) continue
    const v = lit(x, y); if (v === null) continue
    let n = 0
    for (const [t, k] of cuts) if (v < t) { n = k; break }
    if (n === 0 && hi !== undefined && v > hi) n = 1
    if (n) todo.push([x, y, n])
  }
  for (const [x, y, n] of todo) stepAt(c, x, y, n)
}
// A slab: each row of `keys` pixels is an upright cylinder (torsos, skirts). tilt < 0 faces up.
const slabTone = (keys, cuts, hi, tilt = 0, where) => (c) => {
  const lit = new Map()
  for (let y = 0; y < 96; y++) {
    let xl = -1, xr = -1
    for (let x = 0; x < 96; x++) if (c.is(x, y, keys) && (!where || where(x, y))) { if (xl < 0) xl = x; xr = x }
    if (xl < 0) continue
    for (let x = xl; x <= xr; x++) {
      const u = ((x + 0.5 - xl) / (xr + 1 - xl)) * 2 - 1, ty = typeof tilt === "function" ? tilt(y) : tilt
      const nz = Math.sqrt(Math.max(0, 1 - u * u - ty * ty))
      lit.set(y * 96 + x, u * LV[0] + ty * LV[1] + nz * LV[2])
    }
  }
  return tone(keys, (x, y) => lit.get(y * 96 + x) ?? null, cuts, hi)(c)
}

// Mail: rings as a staggered dot grid, one step darker; only on the mail keys.
const mail = (where) => (c) => {
  for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++)
    if ((x + (y % 4 < 2 ? 0 : 1)) % 2 === 0 && y % 2 === 0 && c.is(x, y, "Ct") && (!where || where(x, y))) c.shade([x, y, 1, 1])
}

// ---------------------------------------------------------------- joints (idle)
// ~70 px tall (SF2 native: 66-72 standing). Hair top y 21, soles y 90.
const J = {
  shN: [47, 42], elN: [42, 51], wrN: [35, 55],      // near (left) arm
  elF: [45, 47], wrF: [34, 47],                      // far (right) forearm, seen past the chest
  hipN: [49, 60], knN: [42, 73], anN: [38, 85],      // near (left) leg, forward
  hipF: [57, 60], knF: [62, 73], anF: [65, 85],      // far (right) leg, back
  sun: [28.5, 27],
}

// ---------------------------------------------------------------- parts
part("_legF",
  fillR(cap(...J.hipF, ...J.knF, 4, 3.2), "C"),
  fillR(cap(...J.knF, ...J.anF, 3.4, 2.4), "L"),
  poly([62, 84, 68, 84, 70, 90, 60, 90, 60, 88], "L"),
  tone("C", capLit(...J.hipF, ...J.knF, 4, 3.2), [[0.05, -2], [0.45, -1]]),
  tone("L", capLit(...J.knF, ...J.anF, 3.4, 2.4), [[0.0, -2], [0.45, -1]]),
  shade([60, 88, 11, 3]), mail(),
  recolor({ L: "Y", y: "L" }, cap(61.5, 75, 62.5, 76, 3.4)))     // the boot's turned-down cuff      // foot: toe left, heel showing

part("_legN",
  fillR(cap(...J.hipN, ...J.knN, 4.4, 3.2), "C"),
  fillR(cap(...J.knN, ...J.anN, 3.6, 2.4), "L"),
  poly([35, 84, 41, 84, 41, 90, 30, 90, 31, 87], "L"),
  tone("C", capLit(...J.hipN, ...J.knN, 4.4, 3.2), [[0.0, -2], [0.4, -1]], 0.8),
  tone("L", capLit(...J.knN, ...J.anN, 3.6, 2.4), [[0.0, -2], [0.35, -1]], 0.78),
  shade([30, 89, 12, 2]), mail(),
  recolor({ L: "Y", y: "L" }, cap(41.5, 75, 42, 76, 3.7)),          // cuff
  px(36, 79, "Y"), px(36, 80, "Y"), px(35, 86, "Y"))                // lit edge down the shin

part("_torso",
  // mail under everything
  poly([47, 37, 55, 36, 61, 38, 64, 41, 63, 46, 60, 51, 58, 55, 61, 59, 61, 63, 46, 63, 45, 59, 45, 55, 43, 50, 42, 46, 43, 41], "C"),
  // white surcoat body
  poly([48, 38, 55, 37, 60, 39, 62, 42, 62, 46, 60, 51, 59, 55, 45, 55, 44, 50, 43, 46, 44, 41], "U"),
  // back panel of the tabard, to just below the knee
  poly([47, 56, 59, 56, 61, 61, 62, 68, 49, 70, 47, 63], "U"),
  // front panel, seen past the near thigh
  poly([45, 56, 47, 56, 47, 63, 44, 69, 42, 68, 44, 61], "U"),
  // belt
  poly([45, 54, 59, 54, 59, 57, 45, 57], "L"),
  slabTone("C", [[-0.1, -2], [0.4, -1]], 0.85),
  slabTone("U", [[0.0, -2], [0.5, -1]], undefined, (y) => (y < 42 ? -0.45 : 0.05)),
  slabTone("L", [[0.2, -1]], 0.75),
  shade([45, 57, 17, 2]),                                   // the belt's shadow on the skirt
  mail(),
  // drape folds in the tabard: dark fold lines falling from the belt, a lit ridge beside each
  ...[[51, 58, 50, 69], [55, 58, 56, 68], [46, 59, 44, 68]].map(([x0, y0, x1, y1]) => (c) => {
    for (let y = y0; y <= y1; y++) {
      const x = Math.round(x0 + ((x1 - x0) * (y - y0)) / (y1 - y0))
      if (c.is(x, y, "UTt")) c.shade([x, y, 1, 1]); if (c.is(x - 1, y, "UT") && y > y0 + 1) c.light([x - 1, y, 1, 1])
    }
  }),
  // the Dawnfather's sun on the back of the surcoat
  (c) => {
    const cx = 53, cy = 45
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2, r = i % 2 ? 3 : 4
      c.line(cx, cy, Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r), "z")
    }
    c.clip(blob(cx + 0.5, cy + 0.5, 1.9, 1.9), () => c.rect(0, 0, 96, 96, "z"))
    c.px(cx - 1, cy - 1, "Z"); c.px(cx, cy - 1, "Z"); c.px(cx - 1, cy, "Z")
    c.shade([cx + 1, cy + 1, 3, 3])
  },
  // gold hem trim on the tabard
  (c) => { for (let x = 40; x < 64; x++) for (let y = 95; y > 55; y--) if (c.is(x, y, "UTt")) { c.px(x, y, x > 55 ? "Y" : "z"); break } })

part("_paulF", fillR(blob(60, 40, 4, 3.2), "z"), tone("z", blobLit(60, 40, 4, 3.2), [[0.1, -2], [0.5, -1]], 0.85))
part("_paulN",
  fillR(blob(46.5, 40.5, 4.6, 3.2), "z"), tone("z", blobLit(46.5, 40.5, 4.6, 3.2), [[0.1, -2], [0.45, -1]], 0.82),
  fillR(blob(45.5, 43.2, 4.6, 2.3), "z"), tone("z", blobLit(45.5, 43.2, 4.6, 2.3), [[0.1, -2], [0.5, -1]], 0.86, ))

// The head is one authored grid (hair, face, ear) so only its outer edge gets an outline.
// Profile to the left: fringe, lash + eye with its catchlight on the lit side, nose, a one-pixel
// mouth, freckles under the eye, the long ear rising back through the bob, the curl under.
part("_head", grid(43, 21, `
  .....HIIIHHH.....S.
  ...HIIHHHHHHHh..Ss.
  ..HIHHHHHHHHHhhSs..
  .HIHHHHHhHHHHhSs...
  .IHHHHHHhHHhSSs....
  .HHHHHHHhHhSSsh....
  .SSSSHHHhHhSSshh...
  .SKKSSSSHSSsshhh...
  .SUySSSsSssHHhhh...
  SSsSsSssssShHhhh...
  .sSSsSSshHHHHhhh...
  .ShSSSSshHHHHhhh...
  .SSSSssshHHHHhhh...
  ..SSsssshHHHHhhh...
  ...sssshHHHHHhh....
  ....ssshhHHHhh.....
  ....sss.hhhhh......`),
  // patches: strand highlights down the bob, a quieter mouth
  ...[[53, 24], [52, 25], [56, 30], [55, 31], [55, 32], [54, 33], [52, 35], [53, 35], [50, 22], [49, 23]].map(([x, y]) => px(x, y, "I")),
  ...[[57, 27], [57, 28], [55, 35], [56, 34]].map(([x, y]) => px(x, y, "h")),
  px(45, 32, "s"))
// ---------------------------------------------------------------- arms and weapon, per pose
// The morningstar: a sun disc with eight spikes on a haft. `head` is the disc centre, `dir` the unit
// vector from the butt to the head, `len` the haft length.
const sunHead = (cx, cy) => (c) => {
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 - Math.PI / 2, r1 = i % 2 ? 6.2 : 7.6
    c.line(Math.round(cx), Math.round(cy), Math.round(cx + Math.cos(a) * r1), Math.round(cy + Math.sin(a) * r1), "z", i % 2 ? 1 : 2)
  }
  c.clip(blob(cx + 0.5, cy + 0.5, 4.1, 4.1), () => c.rect(0, 0, 96, 96, "z"))
}
function weapon(name, head, dir, len = 47) {
  const [hx, hy] = head, [dx, dy] = dir
  const top = [hx - dx * 3.5, hy - dy * 3.5], butt = [hx - dx * len, hy - dy * len]
  part(name + "_haft", line(...top, ...butt, "L", 2),
    tone("L", capLit(...top, ...butt, 1.2), [[0.3, -1]], 0.7),
    // the flanged collar under the head
    fillR(cap(hx - dx * 4.5, hy - dy * 4.5, hx - dx * 6.5, hy - dy * 6.5, 1.6), "Y"))
  part(name + "_sun", sunHead(hx, hy),
    tone("z", blobLit(hx, hy, 7.5, 7.5), [[0.2, -2], [0.5, -1]], 0.78),
    fillR(blob(hx - 0.6, hy - 0.6, 1.5, 1.5), "Z"))                 // the boss catches the light
  return (t) => [hx - dx * t, hy - dy * t]                         // point t px down the haft from the head
}
// Arm pieces: mail upper arm, gold vambrace, a skin fist.
function arm(name, sh, el, wr, fist, { upper = true } = {}) {
  part(name,
    ...(upper ? [fillR(cap(...sh, ...el, 2.9, 2.6), "C"), tone("C", capLit(...sh, ...el, 2.9, 2.6), [[0.05, -2], [0.45, -1]], 0.85)] : []),
    fillR(cap(...el, ...wr, 2.6, 2.1), "z"),
    tone("z", capLit(...el, ...wr, 2.6, 2.1), [[0.05, -2], [0.45, -1]], 0.82),
    mail(), (c) => { const [x, y] = [Math.round((el[0] * 2 + wr[0]) / 3 - 1), Math.round((el[1] * 2 + wr[1]) / 3 - 1)]; if (c.is(x, y, "zZ")) c.px(x, y, "U") },
    fillR(blob(...fist, 2.5, 2.7), "S"),
    tone("S", blobLit(...fist, 2.5, 2.7), [[0.35, -1]]))
}

// A: idle. The haft stands nearly upright in both hands, the sun at her head's height.
const gripA = weapon("_wA", J.sun, [-0.106, -0.994])
arm("_armFA", null, J.elF, J.wrF, gripA(14).map((v, i) => v + [0.5, 0][i]), { upper: false })
arm("_armNA", J.shN, J.elN, J.wrN, gripA(23).map((v, i) => v + [0.5, 0][i]))

// B: attack key pose. The morningstar raised up and back over her head, ready to come down.
const dB = [0.5, -0.866], headB = [48, 7.5]
const gripB = weapon("_wB", headB, dB)
const nB = gripB(23), fB = gripB(18.5)
arm("_armNB", J.shN, [38, 38], [nB[0] + 0.8, nB[1] + 3], nB)
arm("_armFB", null, [45, 30], [fB[0] + 1.5, fB[1] + 2.5], fB, { upper: false })

// ---------------------------------------------------------------- the battle sheet
// One anim: legs, torso, head and pauldrons are shared; each frame patches in its arms and weapon.
anim("lyra_battle", { w: 96, h: 96, fps: 2 },
  put("_legF"),
  layer("behindBody", frame(put("_wA_haft"), put("_wA_sun"), put("_armFA")), frame()),
  put("_torso"), put("_legN"), put("_paulF"),
  layer("behindHead", frame(), frame(put("_wB_haft"), put("_wB_sun"), put("_armFB"))),
  put("_head"), put("_paulN"),
  layer("nearArm", frame(put("_armNA")), frame(put("_armNB"))))

sprite("lyra_idle", { w: 96, h: 96 }, stamp("lyra_battle", 0, 0, { frame: 0 }))
sprite("lyra_attack", { w: 96, h: 96 }, stamp("lyra_battle", 0, 0, { frame: 1 }))

// Silhouette check: every key to ink.
sprite("lyra_sil", { base: "lyra_idle", swap: { h: "K", H: "K", I: "K", s: "K", S: "K", y: "K", Y: "K", z: "K", Z: "K", t: "K", T: "K", U: "K", c: "K", C: "K", L: "K" } })
