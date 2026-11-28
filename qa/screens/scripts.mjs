// Scripted flows for cases that need logic a plain list of steps cannot express. Each gets (session, case).
// They read game state to decide what to do and wait on state, never on a delay; every wait is game time on the
// fake clock, so a run is the same on a slow machine and a fast one.

const FIELD = `window.game.scene.getScene('Field')`;

/** Press Enter until the field's dialogue / menu lock (`ui`) is released. */
async function dismissUi(s, label, max = 40) {
  for (let i = 0; i < max; i++) {
    if (!(await s.eval(`${FIELD}.ui === true`))) return;
    await s.key('Enter', { after: 350 });
  }
  throw new Error(`${label}: the field stayed locked after ${max} presses`);
}

const battleInfo = (s) =>
  s.eval(() => {
    const b = window.__battle;
    if (!b?.state) return { mode: 'loading', outcome: 'ongoing', cut: false };
    return { mode: b.mode, turn: b.state.turn?.unitId ?? null, round: b.state.round, outcome: b.state.outcome, cut: window.game.scene.isActive('Cutaway') };
  });

/**
 * One scripted hero turn (Wren): attack an adjacent foe with the first ability, else walk toward the first foe, else wait.
 * Drives the scene's own command functions, exactly as the PM's parity check did (qa/pm-parity.mjs).
 */
async function heroTurn(s, turnNo) {
  const act = await s.eval((n) => {
    const b = window.__battle;
    const w = b.state.units.find((u) => u.id === 'wren');
    w.hp = w.maxHp; // a flow test, not a balance test: Wren never falls, so only a broken flow can fail this case
    const foes = b.state.units.filter((u) => u.side === 'enemy' && !u.knockedOut);
    const adj = (p, q) => Math.abs(p.x - q.x) + Math.abs(p.y - q.y) === 1;
    const target = foes.find((f) => adj(w, f));
    if (!target && !b.state.turn.moved) {
      b.onCommand('move', 0);
      const f = foes[0];
      const best = b.reach.slice().sort((p, q) => Math.abs(p.x - f.x) + Math.abs(p.y - f.y) - (Math.abs(q.x - f.x) + Math.abs(q.y - f.y)))[0];
      b.setCursor(best.x, best.y);
      b.confirmCursor();
      return 'moved';
    }
    if (target && !b.state.turn.acted) {
      if (n > 2) target.hp = Math.min(target.hp, 3); // keeps the smoke run short once the cutaways have been captured
      return `attack:${target.x},${target.y}`;
    }
    b.onCommand('wait', 0);
    return 'wait';
  }, turnNo);
  if (act.startsWith('attack')) {
    const [x, y] = act.split(':')[1].split(',').map(Number);
    await s.eval(() => window.__battle.onCommand('ability', 1));
    await s.advance(400);
    await s.key('Enter', { after: 400 }); // the first ability in the list
    await s.eval(([x, y]) => { const b = window.__battle; b.setCursor(x, y); b.confirmCursor(); }, [x, y]);
  }
  return act;
}

/** Is this scene running? */
const active = (s, key) => s.eval(`window.game.scene.isActive('${key}')`);

/**
 * One scripted hero turn for whoever's turn it is (any hero): walk toward the nearest foe, attack an adjacent one with the
 * first ability, else wait. Heroes are topped up and foes cut down to 2 HP so a flow test stays short (not a balance test).
 */
async function anyHeroTurn(s) {
  const act = await s.eval(() => {
    const b = window.__battle;
    const me = b.state.units.find((u) => u.id === b.state.turn.unitId);
    for (const u of b.state.units) if (u.side === 'hero') u.hp = u.maxHp;
    const foes = b.state.units.filter((u) => u.side === 'enemy' && !u.knockedOut);
    for (const f of foes) f.hp = Math.min(f.hp, 2);
    const dist = (p, q) => Math.abs(p.x - q.x) + Math.abs(p.y - q.y);
    const target = foes.find((f) => dist(me, f) === 1);
    if (!target && !b.state.turn.moved && foes.length) {
      b.onCommand('move', 0);
      const f = foes.slice().sort((p, q) => dist(me, p) - dist(me, q))[0];
      const best = b.reach.slice().sort((p, q) => dist(p, f) - dist(q, f))[0];
      if (best) { b.setCursor(best.x, best.y); b.confirmCursor(); return 'moved'; }
    }
    if (target && !b.state.turn.acted) return `attack:${target.x},${target.y}`;
    b.onCommand('wait', 0);
    return 'wait';
  });
  if (act.startsWith('attack')) {
    const [x, y] = act.split(':')[1].split(',').map(Number);
    await s.eval(() => window.__battle.onCommand('ability', 1));
    await s.advance(400);
    await s.key('Enter', { after: 400 });
    await s.eval(([x, y]) => { const b = window.__battle; b.setCursor(x, y); b.confirmCursor(); }, [x, y]);
  }
  return act;
}

/** Press Enter through dialogue and cutscenes until `done()` holds (or `max` presses). */
async function pressThrough(s, label, done, max = 80) {
  for (let i = 0; i < max; i++) {
    // done twice, 900 ms apart: a story event can drop the lock for a moment between two of its dialogue lines
    if ((await done()) && (await s.advance(900), await done())) return;
    await s.key('Enter', { after: 350 });
  }
  throw new Error(`${label}: not done after ${max} presses`);
}

export const scripts = {
  /** Field, the Sage, the pause menu, a walk into the ridge marker, the battle to victory, and back on the field. */
  async slicePlaythrough(s) {
    // ---- field: spawn, the Sage, the pause menu
    await s.until(`${FIELD}.ready !== undefined && window.game.scene.isActive('Field')`, { what: 'the field scene' });
    await s.advance(1200);
    await s.shot('01-field');
    await s.key('ArrowRight');
    await s.advance(300);
    await s.key('Enter');
    await s.until(`${FIELD}.ui === true`, { what: 'the Sage dialogue to open' });
    await s.advance(2500);
    await s.shot('02-sage-dialogue');
    await dismissUi(s, 'the Sage dialogue');
    await s.key('Tab');
    await s.until(`${FIELD}.ui === true`, { what: 'the pause menu to open' });
    await s.advance(600);
    await s.shot('03-pause-menu');
    await s.key('Escape');
    await s.until(`${FIELD}.ui === false`, { what: 'the pause menu to close' });

    // ---- the ridge: put Wren two tiles from the markers (a test teleport: the map is 28 tiles wide), then walk into them
    await s.eval(`${FIELD}.placeHero(22, 5, 'right')`);
    await s.advance(300);
    await s.page.keyboard.down('ArrowRight');
    await s.until(`window.game.scene.isActive('Battle')`, { timeout: 8000, what: 'the ridge battle to start' });
    await s.page.keyboard.up('ArrowRight');

    // ---- battle: drive Wren to victory
    let heroTurns = 0, cutShots = 0, shotMenu = false;
    for (let i = 0; i < 3000; i++) {
      const b = await battleInfo(s);
      if (b.outcome !== 'ongoing') break;
      if (b.cut) {
        await s.advance(1900);
        if (cutShots < 2) await s.shot(`1${cutShots + 1}-cutaway`);
        cutShots++;
        await s.key('Enter', { after: 500 });
        continue;
      }
      if (b.mode === 'menu' && b.turn === 'wren') {
        if (!shotMenu) { await s.advance(300); await s.shot('10-battle-hero-menu'); shotMenu = true; }
        heroTurns++;
        await heroTurn(s, heroTurns);
        await s.advance(1500);
        continue;
      }
      if (b.mode === 'busy' || b.mode === 'loading') { await s.key('Enter', { after: 250 }); continue; }
      await s.advance(400);
    }
    const end = await battleInfo(s);
    if (end.outcome !== 'victory') throw new Error(`the scripted battle ended as "${end.outcome}", not victory (round ${end.round}, ${heroTurns} hero turns)`);
    await s.advance(800);
    await s.shot('20-battle-end');

    // ---- victory screens, then back on the field
    for (let i = 0; i < 60; i++) {
      if (await s.eval(`window.game.scene.isActive('Field')`)) break;
      await s.key('Enter', { after: 500 });
    }
    await s.until(`window.game.scene.isActive('Field') && !window.game.scene.isActive('Battle')`, { timeout: 10000, what: 'the field again after the battle' });
    await s.advance(1500);
    await s.shot('30-back-on-field');
    const gone = await s.eval(`${FIELD}.entities.get('ridge-gloomling')?.obj == null`);
    if (!gone) throw new Error('back on the field, but the ridge marker is still there (ridge_cleared flag not set)');
  },
  /**
   * The default campaign (Ishetar) from the bare URL: title, save select, New Game, the opening cutscene, the town, the four
   * vignettes (stepping on their tiles, the way the party walks into them), then the alarm and the South Gate battle (B1) driven
   * through window.__battle like the parity check, to victory, and Meris's plea at Dirty Gerty's.
   */
  async ishetarPlaythrough(s) {
    // ---- the front door
    await s.until(`window.game.scene.isActive('Title')`, { what: 'the title' });
    await s.advance(2000);
    await s.shot('01-title');
    await s.key('Enter');
    await s.until(`window.game.scene.isActive('Saves')`, { what: 'save select' });
    await s.advance(2500);
    await s.shot('02-saves');
    // New Game on slot 1 (the first empty slot), then whatever it asks, until the opening starts
    await s.key('Enter', { after: 500 });
    await pressThrough(s, 'New Game', async () => (await active(s, 'Cutscene')) || (await active(s, 'Field')), 12);

    // ---- the opening: the sea-star monument, its monologue, then the town
    if (await active(s, 'Cutscene')) {
      await s.advance(1500);
      await s.shot('03-opening');
      await pressThrough(s, 'the opening monologue', async () => !(await active(s, 'Cutscene')));
    }
    await s.until(`${FIELD}.ready !== undefined && window.game.scene.isActive('Field')`, { what: 'the town' });
    await pressThrough(s, 'the opening dialogue', async () => !(await s.eval(`${FIELD}.ui === true`)));
    await s.advance(800);
    await s.shot('04-town');

    // ---- the vignettes: step onto each tile (a test teleport to its neighbour, then a real step)
    const steps = [
      { from: [7, 21, 'left'], key: 'ArrowLeft' }, // Vicas's clinic yard
      { from: [8, 18, 'right'], key: 'ArrowRight' }, // Thump under the maple's cousins
      { from: [9, 16, 'right'], key: 'ArrowRight' }, // Lyra's tea cart
      { from: [22, 9, 'up'], key: 'ArrowUp' }, // Rooker and Sombra at the library
    ];
    const landed = [];
    for (const [n, st] of steps.entries()) {
      await s.until(`${FIELD}.ui === false`, { what: `the field to be free before vignette ${n + 1}` });
      await s.eval(`${FIELD}.placeHero(${st.from[0]}, ${st.from[1]}, '${st.from[2]}')`);
      await s.advance(400);
      const [tx, ty] = [st.from[0] + (st.key === 'ArrowRight') - (st.key === 'ArrowLeft'), st.from[1] + (st.key === 'ArrowDown') - (st.key === 'ArrowUp')];
      for (let t = 0; t < 4 && !(await s.eval(`${FIELD}.ui === true`)); t++) await s.key(st.key, { after: 500 });
      landed.push(await s.eval(`${FIELD}.tx + ',' + ${FIELD}.ty + ' ui=' + ${FIELD}.ui + ' (wanted ${tx},${ty})'`));
      if (n === 0) {
        await s.until(`${FIELD}.ui === true`, { what: 'the first vignette' });
        await s.advance(2500);
        await s.shot('05-vignette-dialogue');
      }
      // the last vignette sets off the alarm and the South Gate battle: press through until the battle (or the field is free)
      await pressThrough(s, `vignette ${n + 1}`, async () => (await active(s, 'Battle')) || !(await s.eval(`${FIELD}.ui === true`)), 120);
      if (await active(s, 'Battle')) break;
    }
    await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 15000, what: `the South Gate battle (B1); the vignette steps landed on ${landed.join(' | ')}; vars ${JSON.stringify(await s.eval(`import('/src/engine/session.ts').then((m) => ({ v: m.session.vars, f: Object.keys(m.session.flags ?? {}) }))`))}` });

    // ---- B1: drive the five heroes to victory
    let turns = 0, cutShots = 0, shotMenu = false;
    for (let i = 0; i < 4000; i++) {
      const b = await battleInfo(s);
      if (b.outcome !== 'ongoing') break;
      if (b.cut) {
        await s.advance(1900);
        if (cutShots < 1) await s.shot('07-cutaway');
        cutShots++;
        await s.key('Enter', { after: 500 });
        continue;
      }
      const hero = b.turn && (await s.eval((id) => window.__battle.state.units.find((u) => u.id === id)?.side === 'hero', b.turn));
      if (b.mode === 'menu' && hero) {
        if (!shotMenu) { await s.advance(300); await s.shot('06-battle-hero-menu'); shotMenu = true; }
        turns++;
        await anyHeroTurn(s);
        await s.advance(1500);
        continue;
      }
      if (b.mode === 'busy' || b.mode === 'loading') {
        await s.key('Enter', { after: 250 });
        continue;
      }
      await s.advance(400);
    }
    const end = await battleInfo(s);
    if (end.outcome !== 'victory') throw new Error(`B1 ended as "${end.outcome}", not victory (round ${end.round}, ${turns} hero turns)`);
    await s.advance(800);
    // the closing cutaway's last frame still has a fade running when the outcome flips: a wide tolerance, not a mask
    await s.shot('08-battle-end', { tolerance: { pixelThreshold: 0.1, maxDiffRatio: 0.006 } });

    // ---- victory: the aftermath at the gate, then Dirty Gerty's and Meris's plea, back on the free field
    await pressThrough(s, 'the victory and the plea', async () => (await active(s, 'Field')) && !(await active(s, 'Battle')) && !(await s.eval(`${FIELD}.ui === true`)), 200);
    await s.advance(1000);
    await s.shot('09-after-the-plea');
  },

};
