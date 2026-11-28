// Ishetar art trial 2, PASS 2 (pxl): Lyra's battle idle and attack key pose.
// 96x96 frame, about 70 px tall (SF2 native). True three-quarters from behind, facing an enemy on
// the LEFT, as Shining Force II draws its allies. One light, from the top left.
//
// Pass 2 applies the critic's six fixes (.snaps/art/rnd/critique-trials-1-2.md): drapery on the
// surcoat, a smaller head and jointed legs, one light with 3-step ramps, a clumped bob, real fists
// and a symmetric sun mace, then a cleanup pass and a lit-side sel-out.
//
// Parts are drawn on the full frame (one coordinate system) and outlined on their own, so a line
// falls where an arm crosses the torso; they are stamped at (-1, -1) since outlining grows a part
// by 1 px on every side.

// 16 colours: 1 outline, 3 hair, 2 skin, 3 gold, 3 cloth, 2 leather, 2 mail.
pal({
  K: "#2a1620",                                    // warm ink
  h: "#7a2414", H: "#c4501c", I: "#f08838",         // copper hair
  s: "#d88a6a", S: "#f8c8a0",                       // skin
  Y: "#9a6424", z: "#d4a43c", Z: "#f8e8a0",         // bronze-gold
  t: "#8288a8", T: "#d0d4e4", U: "#fbfbf4",         // surcoat: grey-blue fold, light, near-white
  y: "#5a2c18", L: "#8c5830",                       // leather (y doubles as gold's deepest shadow)
  c: "#4c5264", C: "#9aa0b0",                       // mail steel
})
ramps("KyYzZ", "KhHI", "KsS", "KyLY", "KcC", "KtTU")
const DOWN = { h: "K", H: "h", I: "H", s: "K", S: "s", y: "K", Y: "y", z: "Y", Z: "z", L: "y", c: "K", C: "c", t: "K", T: "t", U: "T" }
const UP = { h: "H", H: "I", s: "S", y: "Y", Y: "z", z: "Z", L: "Y", c: "C", T: "U", t: "T" }
// The sel-out: on the lit side, the outline takes the darkest tone of the material it wraps.
const SELOUT = { h: "h", H: "h", I: "h", s: "s", S: "s", Y: "Y", z: "Y", Z: "Y", t: "t", T: "t", U: "t", L: "y", y: "y", c: "c", C: "c" }

// ---------------------------------------------------------------- geometry helpers
const LV = (() => { const v = [-0.5, -0.62, 0.6], m = Math.hypot(...v); return v.map((a) => a / m) })()
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
const bayer = (x, y) => BAYER[(y & 3) * 4 + (x & 3)] / 16

function seg(px, py, x0, y0, x1, y1) {
  const dx = x1 - x0, dy = y1 - y0, l2 = dx * dx + dy * dy || 1
  let t = ((px - x0) * dx + (py - y0) * dy) / l2
  t = Math.max(0, Math.min(1, t))
  const ex = px - (x0 + t * dx), ey = py - (y0 + t * dy)
  return { t, ex, ey, d: Math.hypot(ex, ey) }
}
const cap = (x0, y0, x1, y1, r0, r1 = r0) => (x, y) => {
  const s = seg(x + 0.5, y + 0.5, x0, y0, x1, y1)
  return s.d <= r0 + (r1 - r0) * s.t
}
const capLit = (x0, y0, x1, y1, r0, r1 = r0) => (x, y) => {
  const s = seg(x + 0.5, y + 0.5, x0, y0, x1, y1), r = r0 + (r1 - r0) * s.t
  if (s.d > r + 0.75) return null
  const k = Math.min(1, s.d / r), nx = (s.ex / (s.d || 1)) * k, ny = (s.ey / (s.d || 1)) * k
  return nx * LV[0] + ny * LV[1] + Math.sqrt(Math.max(0, 1 - k * k)) * LV[2]
}
const blob = (cx, cy, rx, ry) => (x, y) => ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1
const blobLit = (cx, cy, rx, ry) => (x, y) => {
  const nx = (x + 0.5 - cx) / rx, ny = (y + 0.5 - cy) / ry, q = Math.min(1, nx * nx + ny * ny), m = Math.sqrt(nx * nx + ny * ny) || 1
  return (nx / m) * Math.sqrt(q) * LV[0] + (ny / m) * Math.sqrt(q) * LV[1] + Math.sqrt(1 - q) * LV[2]
}
const fillR = (region, key) => clip(region, rect(0, 0, 96, 96, key))
const part = (name, ...items) => sprite(name, { w: 96, h: 96, outline: "K" }, ...items)
const put = (name) => stamp(name, -1, -1)

// Tone pass: for pixels of `keys`, lit(x, y) picks a band. cuts = [[below, steps], ...] (first match),
// hi = light one step above it. Steps follow the ramps (DOWN / UP), so it stays in the palette.
const step = (k, n) => { for (; n < 0 && DOWN[k]; n++) k = DOWN[k]; for (; n > 0 && UP[k]; n--) k = UP[k]; return k }
const tone = (keys, lit, cuts, hi) => (c) => {
  const todo = []
  for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) {
    const k = c.key(x, y); if (!keys.includes(k)) continue
    const v = lit(x, y); if (v === null) continue
    let n = 0
    for (const [t, d] of cuts) if (v < t) { n = d; break }
    if (n === 0 && hi !== undefined && v > hi) n = 1
    if (n) todo.push([x, y, step(k, n)])
  }
  for (const [x, y, k] of todo) c.px(x, y, k)
}
// Shift every pixel of `keys` inside `where` by n ramp steps (deep shadows, rims).
const nudge = (keys, where, n) => (c) => {
  const todo = []
  for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) {
    const k = c.key(x, y)
    if (keys.includes(k) && where(x, y)) todo.push([x, y, step(k, n)])
  }
  for (const [x, y, k] of todo) c.px(x, y, k)
}
// Mail: rows of ring dots (c on C), sparse on the lit side and dense on the shade side, with a
// bright strip down the lit edge, as on Sarah's monk legs.
const mail = (lit) => (c) => {
  const todo = []
  for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) {
    if (!c.is(x, y, "C")) continue
    const v = lit(x, y); if (v === null) continue
    if (v > 0.86) { todo.push([x, y, "T"]); continue }
    const dens = v > 0.66 ? 0.12 : v > 0.42 ? 0.38 : v > 0.15 ? 0.62 : 0.9
    const ring = (y % 2 === 0) && ((x + (y >> 1)) % 2 === 0)
    if ((ring && bayer(x, y) < dens * 1.6) || bayer(x, y) < dens - 0.45) todo.push([x, y, "c"])
  }
  for (const [x, y, k] of todo) c.px(x, y, k)
}
const lineKeys = (pts, key, only) => (c) => {
  for (let i = 0; i + 3 < pts.length; i += 2) {
    const [x0, y0, x1, y1] = pts.slice(i, i + 4), n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))
    for (let j = 0; j <= n; j++) {
      const x = Math.round(x0 + ((x1 - x0) * j) / n), y = Math.round(y0 + ((y1 - y0) * j) / n)
      if (!only || c.is(x, y, only)) c.px(x, y, key)
    }
  }
}

// ---------------------------------------------------------------- joints
// Hair top y 22, soles y 90 (about 69 px). The near (left) leg steps toward the enemy.
const J = {
  shN: [44.5, 41], shF: [61, 41],
  hipN: [49, 59], knN: [43, 72], anN: [40, 84],
  hipF: [57, 59], knF: [61, 72], anF: [63, 84],
}

// ---------------------------------------------------------------- legs
// Thigh (mail), a dark line at the back of the knee, shin, then the boot with a lit cuff fold.
function leg(name, hip, kn, an, foot, { near }) {
  const thigh = capLit(...hip, ...kn, 3.8, 3), shin = capLit(...kn, ...an, 3, 2)
  const bootTop = kn[1] + 5
  part(name,
    fillR(cap(...hip, ...kn, 3.8, 3), "C"),
    fillR(cap(...kn, ...an, 3, 2), "C"),
    clip((x, y) => y >= bootTop, fillR(cap(...kn, ...an, 3, 2), "L")),
    poly(foot, "L"),
    mail((x, y) => (y < kn[1] ? thigh(x, y) : shin(x, y))),
    // the knee: a dark crease line across the back of the leg
    lineKeys([kn[0] - 3, kn[1] + 0.5, kn[0] + 3, kn[1] - 0.5], "c", "CcT"),
    tone("L", (x, y) => shin(x, y) ?? 0.2, [[0.05, -1]], near ? 0.8 : undefined),
    // boot cuff: a turned-down fold, lit on top with a shadow line under it
    lineKeys([kn[0] - 3, bootTop, kn[0] + 3, bootTop], "Y", "LyY"),
    lineKeys([kn[0] - 3, bootTop + 1, kn[0] + 3, bootTop + 1], "y", "LyY"),
    nudge("L", (x, y) => y >= 88, -1))                               // the sole
}
leg("_legF", J.hipF, J.knF, J.anF, [60, 84, 66, 84, 67, 90, 59, 90], { near: false })
leg("_legN", J.hipN, J.knN, J.anN, [37, 84, 43, 84, 43, 90, 34, 90, 35, 87], { near: true })

// ---------------------------------------------------------------- torso and surcoat
// The back of the surcoat; the hem breaks into three points with a gold trim line.
const HEM = [44, 58, 47, 73, 50, 70, 54, 75, 58, 70, 61, 73, 63, 58]
part("_torso",
  poly([47, 36, 56, 36, 62, 38, 63, 44, 61, 50, 59, 55, 46, 55, 44, 50, 43, 44, 44, 38], "U"),
  poly(HEM, "U"),
  // one light across the back: lit left, shade right
  (c) => {
    for (let y = 36; y < 77; y++) {
      let a = -1, b = -1
      for (let x = 0; x < 96; x++) if (c.is(x, y, "U")) { if (a < 0) a = x; b = x }
      if (a < 0) continue
      for (let x = a; x <= b; x++) {
        const u = (x - a) / Math.max(1, b - a)
        if (u > 0.8) c.px(x, y, "t"); else if (u > 0.5) c.px(x, y, "T")
      }
    }
  },
  // drape folds from the belt to the hem: a grey-blue line, the near-white ridge on its lit left
  ...[[49, 58, 47, 72], [52, 58, 51, 72], [55, 58, 56, 73], [58, 58, 60, 71]].map(([x0, y0, x1, y1]) => (c) => {
    for (let y = y0; y <= y1; y++) {
      const x = Math.round(x0 + ((x1 - x0) * (y - y0)) / (y1 - y0))
      if (c.is(x, y, "UTt")) c.px(x, y, y > y0 + 3 && x > 55 ? "c" : "t")
      if (c.is(x - 1, y, "UTt") && y > y0 + 1) c.px(x - 1, y, x < 56 ? "U" : "T")
    }
  }),
  // gold trim along the broken hem
  (c) => { for (let x = 40; x < 66; x++) for (let y = 80; y > 60; y--) if (c.is(x, y, "UTtc")) { c.px(x, y, x < 52 ? "z" : "Y"); break } },
  // belt, its lit top edge, and the deep shadow it throws on the skirt
  poly([45, 55, 60, 55, 60, 58, 45, 58], "L"),
  lineKeys([45, 55, 52, 55], "Y", "L"), lineKeys([45, 57, 60, 57], "y", "L"),
  nudge("UT", (x, y) => y === 58, -1), nudge("UTt", (x, y) => y === 58 && x > 56, -1),
  // the Dawnfather's sun on the back: a 5x5 disc, dark centre, eight rays (11 px across)
  (c) => {
    const cx = 53, cy = 46
    for (const [dx, dy] of [[0, -5], [0, 5], [-5, 0], [5, 0], [-4, -4], [4, -4], [-4, 4], [4, 4]]) {
      const n = Math.max(Math.abs(dx), Math.abs(dy))
      for (let j = 3; j <= n; j++) c.px(cx + Math.round((dx * j) / n), cy + Math.round((dy * j) / n), dx + dy > 2 ? "Y" : "z")
    }
    c.grid(cx - 2, cy - 2, ".zZz.\nzZZzY\nzZyzY\nzzzYY\n.YYY.")
  },
  // deep shadow under the hair on the collar line, and under the shoulders
  nudge("UTt", (x, y) => y <= 37, -1))

// The gorget: a gold band under the bob.
part("_collar", poly([47, 34, 56, 34, 57, 37, 46, 37], "z"), lineKeys([47, 34, 51, 34], "Z", "z"), nudge("z", (x, y) => x > 53, -1))

// Slim two-plate pauldrons, lit on the upper left, a deep line under each plate.
function pauldron(name, cx, cy, w) {
  part(name,
    fillR(blob(cx, cy, w, 2.8), "z"), tone("z", blobLit(cx, cy - 0.5, w, 3.5), [[0.25, -2], [0.55, -1]], 0.84),
    fillR(blob(cx - 0.5, cy + 3, w, 2.1), "z"), tone("z", blobLit(cx - 0.5, cy + 3, w, 2.4), [[0.25, -2], [0.55, -1]], 0.86),
    lineKeys([cx - w + 1, cy + 1.5, cx + w - 1, cy + 1.5], "y", "zYZ"))
}
pauldron("_paulN", 44.5, 39.5, 4.6)
pauldron("_paulF", 61, 39.5, 3.6)

// ---------------------------------------------------------------- head
// Three-quarters from behind: the bob in five clumps with two dark streaks and a crown highlight,
// the long near ear splaying up and out, the far ear's tip, and a lost-profile sliver of the face
// (lash and eye, nose notch, brow shadow).
part("_head", grid(38, 22, `
  .SS.......HHIIIHH......
  ..SSs...HHIIHHHhHHh...s
  ...SSs.HHIHHhIHhHIhh.s.
  ....SSsHIIHHhIIHhIhhs..
  .....SsHIHHHhHHHhHhhs..
  ......SsIHHhHHHHhhhh...
  .......ssHHhIIHHhhhh...
  ......KyHHHhHHHHhhhh...
  ......SSHHHhHHHhHhhh...
  ......sSHHHhHHHhHhhh...
  .......shHHhHHHhHhhh...
  ........sIIHIIIhHhhh...
  ........HHHhHHHhhhh....
  .........hhhhhhhhh.....`))

// ---------------------------------------------------------------- arms, fists, the mace
// A 4x4 fist with a finger split, gripping a haft that runs up through it.
const FIST = "SSSs\nSSss\nsKss\nSsss"
function arm(name, sh, el, wr, fist, { upper = true } = {}) {
  const up = upper && capLit(...sh, ...el, 2.6, 2.3), fore = capLit(...el, ...wr, 2.4, 2)
  part(name,
    ...(upper ? [fillR(cap(...sh, ...el, 2.6, 2.3), "C"), mail(up)] : []),
    fillR(cap(...el, ...wr, 2.4, 2), "z"),
    tone("z", fore, [[0.1, -2], [0.5, -1]], 0.86),
    grid(fist[0], fist[1], FIST),
    ...(upper ? [nudge("CcT", (x, y) => seg(x + 0.5, y + 0.5, ...sh, ...el).t < 0.3, -1)] : []))   // under the pauldron
}
// The sun mace: an 11 px medallion, gold core, darker rim, six even spikes, a dark centre.
const SUN = `
  .....Z.....
  .....z.....
  zz..zzY..Yz
  .zzzZZzYYY.
  ..zZZzzzY..
  ..zZzYzzY..
  ..zzzzzYY..
  .YzzzzYYYY.
  YY..YYy..YY
  .....Y.....
  .....y.....`
function mace(name, head, dir, len = 46) {
  const [hx, hy] = head, [dx, dy] = dir
  const top = [hx - dx * 6, hy - dy * 6], butt = [hx - dx * len, hy - dy * len]
  // the haft: a lit left edge and a darker right edge
  part(name + "_haft",
    line(...top, ...butt, "L", 1), line(top[0] + 1, top[1], butt[0] + 1, butt[1], "y", 1),
    line(top[0] - 0.01, top[1], butt[0] - 0.01, butt[1], "Y", 1),
    fillR(cap(hx - dx * 6, hy - dy * 6, hx - dx * 7.5, hy - dy * 7.5, 1.7), "Y"))   // flange collar
  part(name + "_sun", grid(Math.round(hx) - 5, Math.round(hy) - 5, SUN))
  return (t) => [hx - dx * t, hy - dy * t]
}

// A: idle. The mace upright in her near hand, the far hand at her side.
const gA = mace("_mA", [32, 26], [-0.083, -0.997])
const fA = gA(28)
arm("_armNA", J.shN, [40.5, 48], [37, 52.5], [Math.round(fA[0]) - 2, Math.round(fA[1]) - 2])
arm("_armFA", J.shF, [64, 48], [64, 53.5], [62, 54])

// B: attack key. The mace raised up and over her head in both hands, ready to come down.
const dB = [0.47, -0.88], hB = [49, 8]
const gB = mace("_mB", hB, dB)
const nB = gB(22), fB = gB(17.5)
arm("_armNB", J.shN, [38.5, 37], [nB[0] + 0.5, nB[1] + 2.5], [Math.round(nB[0]) - 2, Math.round(nB[1]) - 1])
arm("_armFB", null, [45, 28], [fB[0] + 1, fB[1] + 2], [Math.round(fB[0]) - 2, Math.round(fB[1]) - 2], { upper: false })

// ---------------------------------------------------------------- the battle sheet
// Sel-out on the lit side: a silhouette outline pixel whose open side faces the light (up or left)
// takes the darkest tone of the material it wraps.
const selout = (c) => {
  const todo = []
  for (let y = 1; y < 95; y++) for (let x = 1; x < 95; x++) {
    if (c.key(x, y) !== "K") continue
    const openUp = c.key(x, y - 1) === ".", openLeft = c.key(x - 1, y) === "."
    if (!openUp && !openLeft) continue
    if (c.key(x, y + 1) === "." && c.key(x + 1, y) === ".") continue
    const inner = c.key(x + 1, y + 1) !== "." && c.key(x + 1, y + 1) !== "K" ? c.key(x + 1, y + 1)
      : c.key(x, y + 1) !== "." && c.key(x, y + 1) !== "K" ? c.key(x, y + 1) : c.key(x + 1, y)
    if (SELOUT[inner] && (openUp && openLeft || x < 52 || y < 40)) todo.push([x, y, SELOUT[inner]])
  }
  for (const [x, y, k] of todo) c.px(x, y, k)
}

anim("lyra_battle", { w: 96, h: 96, fps: 2 },
  put("_legF"),
  layer("behindBody", frame(put("_mA_haft"), put("_mA_sun")), frame()),
  put("_torso"), put("_legN"), put("_collar"),
  layer("farArm", frame(put("_armFA")), frame()),
  put("_paulF"),
  layer("behindHead", frame(), frame(put("_mB_haft"), put("_mB_sun"), put("_armFB"))),
  put("_head"), put("_paulN"),
  layer("nearArm", frame(put("_armNA")), frame(put("_armNB"))),
  selout)

sprite("lyra_idle", { w: 96, h: 96 }, stamp("lyra_battle", 0, 0, { frame: 0 }))
sprite("lyra_attack", { w: 96, h: 96 }, stamp("lyra_battle", 0, 0, { frame: 1 }))
