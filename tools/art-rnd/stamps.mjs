// Art R&D, trial 1: the hand-authored layer. The render does form and light; these stamps do
// character. Each stamp is a grid in palette characters, pinned at its pivot to an anchor that the
// model projects (so it follows the pose and the camera). '.' leaves the render untouched.
// `only` limits a stamp to pixels of given colours (a freckle only lands on skin, the sun only on white).

const grid = (s) => s.trim().split('\n').map((r) => r.trim());

export const STAMPS = {
  // ---- face, three-quarter front (view C): two eyes 2x3, lash row in ink, catchlight on the lit (left) side
  eyeNear34: { g: grid(`
    KK
    UK
    hh`), pivot: [0, 1] },
  eyeFar34: { g: grid(`
    KK
    UK
    .h`), pivot: [0, 1] },
  brow34: { g: grid(`hh`), pivot: [0, 0], only: 'sSh' },
  mouth34: { g: grid(`ss`), pivot: [0, 0], only: 'sS' },
  nose34: { g: grid(`s`), pivot: [0, 0], only: 'S' },
  freckles34: { g: grid(`
    s.s
    .s.`), pivot: [1, 0], only: 'S' },
  // ---- face, profile facing left (views A and B): the near eye looks toward the enemy
  eyeProfile: { g: grid(`
    KKK
    UK.
    h..`), pivot: [0, 1] },
  browProfile: { g: grid(`hh`), pivot: [0, 0], only: 'sSh' },
  mouthProfile: { g: grid(`s`), pivot: [0, 0], only: 'sS' },
  frecklesProfile: { g: grid(`
    s.s`), pivot: [1, 0], only: 'S' },
  // ---- the gold sun on the surcoat: front-on and foreshortened
  sun: { g: grid(`
    ...z...
    .z.z.z.
    ..zZz..
    zzZZZzz
    ..zZz..
    .z.z.z.
    ...z...`), pivot: [3, 3], only: 'tTU' },
  sunOblique: { g: grid(`
    ..z..
    z.z.z
    .zZz.
    zZZZz
    .zZz.
    z.z.z
    ..z..`), pivot: [2, 3], only: 'tTU' },
  // ---- the morningstar's sun head: a lit ball with eight spikes, outlined
  mace: { g: grid(`
    ......K......
    .....KZK.....
    .KK..KzK..KK.
    .KZK.KzK.KyK.
    ..KzKKzzKyK..
    ...KZZZzzK...
    KKKKZZUZzzKKK
    KZzzZUZzzYyyK
    KKKKzZzzYYKKK
    ...KzzzYYK...
    ..KzKKYYKyK..
    .KyK.KYK.KyK.
    .KK..KyK..KK.
    .....KyK.....
    ......K......`), pivot: [6, 7] },
  // ---- hair: a few strands of shine on the lit crown
  shine: { g: grid(`
    .ZI
    ZI.`), pivot: [1, 0], only: 'HI' },
  shineSmall: { g: grid(`
    ZI`), pivot: [0, 0], only: 'HI' },
};

/** Place a stamp into a palette-character grid. Mirrored stamps flip left/right. */
export function place(px, W, H, name, at, { mirror = false, only } = {}) {
  const st = STAMPS[name];
  const lim = only ?? st.only;
  const [ax, ay] = [Math.round(at[0]), Math.round(at[1])];
  const rows = st.g;
  for (let j = 0; j < rows.length; j++) for (let i = 0; i < rows[j].length; i++) {
    const ch = rows[j][mirror ? rows[j].length - 1 - i : i];
    if (ch === '.') continue;
    const x = ax + i - (mirror ? rows[j].length - 1 - st.pivot[0] : st.pivot[0]), y = ay + j - st.pivot[1];
    if (x < 0 || y < 0 || x >= W || y >= H) continue;
    const k = y * W + x;
    if (lim && !lim.includes(px[k])) continue;
    // a stamp in shadow takes the next tone down for its gold (the sun on a shaded surcoat)
    px[k] = lim === 'tTU' && px[k] === 't' ? ({ z: 'Y', Z: 'z' }[ch] ?? ch) : ch;
  }
}

/** Erase a rendered part's pixels (and its outline ring) so a stamp can replace it cleanly. */
export function erase(px, W, H, keepMask) {
  for (let k = 0; k < W * H; k++) if (keepMask[k]) px[k] = '.';
}
