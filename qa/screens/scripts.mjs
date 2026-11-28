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
};
