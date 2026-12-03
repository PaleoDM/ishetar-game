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
    if (!target && !b.state.turn.moved && foes.length && window.__skipMove !== me.id) {
      b.onCommand('move', 0);
      const f = foes.slice().sort((p, q) => dist(me, p) - dist(me, q))[0];
      const best = b.reach.slice().sort((p, q) => dist(p, f) - dist(q, f))[0];
      if (best && (best.x !== me.x || best.y !== me.y)) { b.setCursor(best.x, best.y); b.confirmCursor(); return 'moved'; }
      window.__skipMove = me.id; // boxed in: back out of the move menu and wait (a crowded corridor)
      return 'cancel';
    }
    window.__skipMove = null;
    if (target && !b.state.turn.acted) return `attack:${target.x},${target.y}`;
    b.onCommand('wait', 0);
    return 'wait';
  });
  if (act === 'cancel') await s.key('Escape', { after: 300 });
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


/** Everything a player could see of the field right now: where the party is, and whether it can be moved. */
const fieldInfo = (s) =>
  s.eval(() => {
    const f = window.game.scene.getScene('Field');
    const on = window.game.scene.isActive('Field');
    return { on, map: on ? f.map?.id : null, x: f.tx, y: f.ty, ui: f.ui === true, running: !!f.runner?.running, moving: !!f.moving, transitioning: !!f.transitioning, queued: (f.pathQueue?.length ?? 0) + (f.tapInteract ? 1 : 0), battle: window.game.scene.isActive('Battle') };
  });

/** True when a player could press a direction now: the field is up, nothing is talking, nothing is walking. */
const fieldFree = async (s) => {
  const i = await fieldInfo(s);
  return i.on && !i.ui && !i.running && !i.moving && !i.transitioning && !i.battle && i.queued === 0;
};

/**
 * Walk the way a phone player does: tap a tile on the screen and the party walks there (tap-to-walk). Long trips are made of several
 * taps, each on the farthest tile of the route that is on screen. `to` stands on the tile; `talk` taps an entity (walk up and speak).
 * Returns why it stopped: 'arrived', 'talked', 'busy' (a line, menu or battle took over, the way a trigger does), 'map:<id>' (a warp),
 * or throws when the party stops moving with nowhere to go (a blocked path, which is a finding).
 */
/** Every piece of text drawn on any scene right now (dialogue, menus, labels). */
const textsOnScreen = (s) =>
  s.eval(() => {
    const out = [];
    const visit = (o) => {
      if (!o || o.visible === false) return;
      if (typeof o.text === 'string' && o.text) out.push(o.text);
      if (Array.isArray(o.list)) o.list.forEach(visit);
    };
    for (const sc of window.game.scene.scenes) if (window.game.scene.isActive(sc.sys.settings.key)) sc.children.list.forEach(visit);
    return out;
  });
const textShown = async (s, needle) => (await textsOnScreen(s)).some((t) => t.includes(needle));

/** Press Enter until some drawn text contains `needle` (a menu or a question), then let it settle. */
async function pressUntilText(s, needle, what, max = 60) {
  for (let i = 0; i < max; i++) {
    if (await textShown(s, needle)) { await s.advance(700); return; }
    await s.key('Enter', { after: 350 });
  }
  throw new Error(`${what}: "${needle}" never appeared after ${max} presses; on screen: ${(await textsOnScreen(s)).slice(0, 12).join(' | ')}`);
}

async function walk(s, target, { label = 'the walk', maxTaps = 40 } = {}) {
  const goal = target.to ?? target.talk;
  const startMap = (await fieldInfo(s)).map;
  let lastPos = null, still = 0;
  for (let tap = 0; tap < maxTaps; tap++) {
    const i = await fieldInfo(s);
    if (i.battle || i.ui || i.running || i.transitioning) return 'busy';
    if (i.map !== startMap) return `map:${i.map}`;
    if (target.to && i.x === goal[0] && i.y === goal[1]) return 'arrived';
    const plan = await s.eval(async ([goal, talk]) => {
      const f = window.game.scene.getScene('Field');
      const cam = f.cameras.main, wv = cam.worldView, rect = window.game.canvas.getBoundingClientRect(), T = 24;
      const W = f.map.width, H = f.map.height;
      // Like the engine's tap-to-walk (D-221): a place that would start something is crossed only when it holds the goal or the party stands on it.
      const { findEvent } = await import('/src/engine/story/runner.ts');
      const inLoc = (l, x, y) => x >= l.at.x && x < l.at.x + l.w && y >= l.at.y && y < l.at.y + l.h;
      const shut = f.map.locations.filter((l) => !inLoc(l, goal[0], goal[1]) && !inLoc(l, f.tx, f.ty) && findEvent({ on: 'enter', map: f.map.id, location: l.id }));
      const open = (x, y) => !f.blockedTile(x, y) && !shut.some((l) => inLoc(l, x, y));
      const key = (x, y) => y * W + x;
      const prev = new Map([[key(f.tx, f.ty), null]]);
      const q = [[f.tx, f.ty]];
      let end = null;
      for (let k = 0; k < q.length && !end; k++) {
        const [cx, cy] = q[k];
        for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) {
          const nx = cx + dx, ny = cy + dy;
          if (nx < 0 || ny < 0 || nx >= W || ny >= H || prev.has(key(nx, ny))) continue;
          const isGoal = nx === goal[0] && ny === goal[1];
          if (!open(nx, ny) && !(talk && isGoal)) continue;
          prev.set(key(nx, ny), [cx, cy]);
          if (isGoal) { end = [nx, ny]; break; }
          q.push([nx, ny]);
        }
      }
      if (!end) return { noPath: true };
      const path = [];
      for (let c = end; c; c = prev.get(key(c[0], c[1]))) path.unshift(c);
      // the farthest tile of the route that is fully on screen (the goal itself is always tapped when it is)
      const onScreen = ([x, y]) => x * T >= wv.x - 0.5 && (x + 1) * T <= wv.x + wv.width + 0.5 && y * T >= wv.y - 0.5 && (y + 1) * T <= wv.y + wv.height + 0.5;
      let pick = null;
      for (const c of path.slice(1)) if (onScreen(c)) pick = c;
      if (!pick) return { offscreen: true };
      const gx = cam.x + ((pick[0] * T + T / 2) - wv.x) * cam.zoom, gy = cam.y + ((pick[1] * T + T / 2) - wv.y) * cam.zoom;
      const k = rect.width / window.game.scale.width;
      return { cx: rect.left + gx * k, cy: rect.top + gy * (rect.height / window.game.scale.height), pick, steps: path.length - 1 };
    }, [goal, !!target.talk]);
    if (plan.noPath) throw new Error(`${label}: no walkable route from ${i.map} ${i.x},${i.y} to ${goal} (a blocked path)`);
    if (plan.offscreen) throw new Error(`${label}: the next tile of the route is not on screen from ${i.x},${i.y}`);
    await s.page.mouse.click(plan.cx, plan.cy);
    // let the walk run: until the party is free again, or something takes over
    for (let t = 0; t < 400; t++) {
      await s.advance(100);
      const j = await fieldInfo(s);
      if (j.battle || j.ui || j.running || j.transitioning || j.map !== startMap) break;
      if (!j.moving && j.queued === 0) break;
    }
    const j = await fieldInfo(s);
    if (j.map !== startMap && j.map) return `map:${j.map}`;
    if (j.battle || j.ui || j.running || j.transitioning) return 'busy';
    if (target.talk && plan.steps === 1 && !j.moving) { await s.advance(400); const k2 = await fieldInfo(s); return k2.ui || k2.running ? 'talked' : 'talked-nothing'; }
    const pos = `${j.x},${j.y}`;
    still = pos === lastPos ? still + 1 : 0;
    lastPos = pos;
    if (still >= 2) throw new Error(`${label}: stuck at ${j.map} ${pos} trying to reach ${goal} (a blocked path)`);
  }
  throw new Error(`${label}: not there after ${maxTaps} taps`);
}

/**
 * `walk`, but a scene that starts on the way (a morning vignette on a step tile, a sign line) is played through and the walk goes on,
 * the way a player would. Returns what `walk` returns once the walk itself ends. `seen` collects the scene lines met on the way.
 */
async function walkOn(s, target, opts = {}) {
  const startMap = (await fieldInfo(s)).map;
  for (let i = 0; i < 12; i++) {
    const r = await walk(s, target, opts);
    if (r !== 'busy' || (await active(s, 'Battle'))) return r;
    const at = await fieldInfo(s);
    if (target.talk && Math.abs(at.x - target.talk[0]) + Math.abs(at.y - target.talk[1]) === 1) return 'busy'; // the talk we walked up for
    const texts = (await textsOnScreen(s)).slice(0, 3).join(' | ');
    (opts.seen ??= []).push(`${opts.label ?? 'walk'}: a scene started on the way at ${JSON.stringify(await fieldInfo(s))}: ${texts}`);
    if (opts.shotOnScene && i === 0) { await s.advance(3500); await s.shot(opts.shotOnScene); }
    await talkThrough(s, `${opts.label ?? 'walk'} (a scene on the way)`);
    const now = (await fieldInfo(s)).map;
    if (now !== startMap) return `map:${now}`;
  }
  throw new Error(`${opts.label ?? 'walk'}: scenes kept interrupting the walk`);
}

/** Advance dialogue (press Enter) until the party is free to walk again. Returns how many presses it took. */
async function talkThrough(s, label, { max = 120, stopOnBattle = true } = {}) {
  let n = 0;
  for (let i = 0; i < max; i++) {
    if ((await fieldFree(s)) && (await s.advance(700), await fieldFree(s))) return n;
    if (stopOnBattle && (await active(s, 'Battle'))) return n;
    await s.key('Enter', { after: 350 });
    n++;
  }
  throw new Error(`${label}: the party was still locked after ${max} presses (a softlock)`);
}

/** Fight the battle on screen with the flow-test heroes and press through the victory screens, back to the field (or a cutscene). */
async function fightBattle(s, label, { menuShot, cutShot, endShot } = {}) {
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 15000, what: `${label} to load` });
  let turns = 0, cutShots = 0, shotMenu = false, modeStuck = 0;
  for (let i = 0; i < 4000; i++) {
    const b = await battleInfo(s);
    if (b.outcome !== 'ongoing') break;
    if (b.cut) {
      await s.advance(1900);
      if (cutShot && cutShots < 1) await s.shot(cutShot);
      cutShots++;
      await s.key('Enter', { after: 500 });
      continue;
    }
    const hero = b.turn && (await s.eval((id) => window.__battle.state.units.find((u) => u.id === id)?.side === 'hero', b.turn));
    if (b.mode === 'menu' && hero) {
      if (menuShot && !shotMenu) { await s.advance(300); await s.shot(menuShot); shotMenu = true; }
      turns++;
      await anyHeroTurn(s);
      await s.advance(1500);
      continue;
    }
    if (b.mode === 'busy' || b.mode === 'loading') { await s.key('Enter', { after: 250 }); continue; }
    // a move or aim prompt that never resolves (a crowded corridor: no tile gets the hero closer): back out and let the hero wait
    if (b.mode === 'move' || b.mode === 'aim') {
      if (++modeStuck > 3) { modeStuck = 0; await s.eval((id) => { window.__skipMove = id; }, b.turn); await s.key('Escape', { after: 300 }); }
    } else modeStuck = 0;
    await s.advance(400);
  }
  const end = await battleInfo(s);
  if (end.outcome !== 'victory') throw new Error(`${label} ended as "${end.outcome}", not victory (round ${end.round}, ${turns} hero turns)`);
  await s.advance(800);
  if (endShot) await s.shot(endShot);
}

/** A walk across a map edge ends mid-transition: wait for the field on the expected map, and fail if it was something else. */
async function arrived(s, map, result, what) {
  if (result !== `map:${map}` && result !== 'map:null') throw new Error(`${what} did not lead to ${map} (${result})`);
  await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === '${map}'`, { timeout: 15000, what: `${what}: the field on ${map}` });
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
   * THE START (Q-22, D-134 to D-142): power-on, the title, Miss Tibbets's save screen, New Game, the hero choice with the hero named by the
   * case (`c.hero`), the maple opening, then the town where you start. Checks that the picked hero leads and walks from the player's house
   * (11,5) and that the other four stand at the well in the original's order. Keys only, as a phone's pad sends them.
   */
  async ishetarStartFlow(s, c) {
    const hero = c.hero;
    const order = ['azrael', 'lyra', 'rooker', 'thump', 'vicas'];
    const at = order.indexOf(hero);
    const SESSION = `import('/src/engine/session.ts')`;
    await s.until(`window.game.scene.isActive('Title')`, { what: 'the title' });
    await s.advance(2000);
    await s.shot('01-title');
    await s.key('Enter');
    await s.until(`window.game.scene.isActive('Saves')`, { what: 'save select' });
    // Miss Tibbets: three lines, then the question with the slots
    await s.advance(1200);
    await s.shot('02a-tibbets-intro');
    for (let i = 0; i < 3; i++) { await s.advance(3500); await s.key('Enter', { after: 500 }); }
    await s.advance(3500);
    await s.shot('02-saves');
    await s.key('Enter', { after: 500 }); // the question is read
    await s.key('Enter', { after: 700 }); // slot 1 is empty: New Game
    await s.advance(3000);
    await s.shot('02b-new-game-ask');
    await s.key('Enter', { after: 500 }); // Begin
    await s.until(`window.game.scene.isActive('Heroes')`, { what: 'the hero choice' });
    await s.advance(3500);
    await s.shot('03a-hero-question');
    await s.key('Enter', { after: 500 });
    if (at >= 3) await s.key('ArrowDown', { after: 300 });
    for (let i = 0; i < at % 3; i++) await s.key('ArrowRight', { after: 300 });
    await s.advance(500);
    await s.shot('03-hero-choice');
    await s.key('Enter', { after: 500 }); // the pick
    await s.advance(3500);
    await s.shot('03b-picked');
    await s.key('Enter', { after: 500 });
    // the opening: the maple, Miss Tibbets's four lines
    await s.until(`window.game.scene.isActive('Cutscene')`, { what: 'the opening' });
    await s.advance(3500);
    await s.shot('04-opening');
    await pressThrough(s, 'the opening', async () => !(await active(s, 'Cutscene')), 12);
    await s.until(`window.game.scene.isActive('Field')`, { what: 'the town' });
    await pressThrough(s, 'the first moments in town', async () => !(await s.eval(`${FIELD}.ui === true`)), 6);
    await s.advance(800);
    await s.shot('05-town');
    // the hero you picked leads and starts at the player's house; the other four are at the well
    const st = await s.eval(`${SESSION}.then((m) => ({ leader: m.session.leader, first: m.session.party[0].id, x: m.session.position.x, y: m.session.position.y }))`);
    if (st.leader !== hero || st.first !== hero) throw new Error(`picked ${hero} but the leader is ${st.leader} (party[0] ${st.first})`);
    if (st.x !== 12 || st.y !== 6) throw new Error(`the walk should start below the player's house door (12,6), not ${st.x},${st.y}`);
    const key = await s.eval(`${FIELD}.heroKey`);
    if (key !== `map-${hero}`) throw new Error(`the walker is ${key}, not map-${hero}`);
    const well = await s.eval(`[...${FIELD}.entities.values()].filter((v) => v.obj && v.def.id.startsWith('hero-')).map((v) => ({ npc: v.def.npc, x: v.x, y: v.y })).sort((a, b) => a.y - b.y || a.x - b.x)`);
    const want = ['vicas', 'azrael', 'lyra', 'thump', 'rooker'].filter((h) => h !== hero);
    const spots = [[17, 11], [19, 11], [17, 13], [19, 13]];
    want.forEach((h, i) => {
      const f = well.find((w) => w.npc === `hero-${h}`);
      if (!f || f.x !== spots[i][0] || f.y !== spots[i][1]) throw new Error(`${h} should stand at ${spots[i]} but is at ${JSON.stringify(f)}`);
    });
    if (well.some((w) => w.npc === `hero-${hero}`)) throw new Error(`${hero} is the player and also stands at the well`);
    // and the walk works: two steps down from the house
    for (let i = 0; i < 3; i++) await s.key('ArrowDown', { after: 400 }); // the first press only turns him round
    await s.advance(600);
    const moved = await s.eval(`${SESSION}.then((m) => m.session.position.y)`);
    if (moved !== 8) throw new Error(`two steps down from (12,6) should reach y 8, not ${moved}`);
  },

  /**
   * HROTHGAR'S AND SOMBRA'S MENUS from the very start (D-144 to D-147): talk to Hrothgar at his smithy (his two lines, then Party, Inventory,
   * Guide, Manage Equipment, Close), read the general Combat Guide, leave to his farewell; then Sombra (her two lines, then Party, Inventory,
   * Guide, Relearn, Close) and the hero pages. Every guide page is paged through, so a page that cannot render fails the case.
   */
  async ishetarPartyPage(s) {
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 30);
    await s.advance(600);
    await s.key('Tab', { after: 500 }); // the pause menu
    await s.key('Enter', { after: 500 }); // Party
    await s.advance(300);
    await s.shot('01-party-list');
    await s.key('Enter', { after: 500 }); // Vicas
    await s.advance(300);
    await s.shot('02-vicas-page');
    await s.key('ArrowRight', { after: 300 });
    await s.key('ArrowRight', { after: 300 }); // Lyra
    await s.key('ArrowDown', { after: 300 }); // Cure Light Wounds
    await s.advance(300);
    await s.shot('03-lyra-page');
    await s.key('Enter', { after: 500 }); // its card
    await s.advance(300);
    await s.shot('04-lyra-cure-card');
    await s.key('Escape', { after: 300 }); // the card closes
    await s.key('Escape', { after: 500 }); // back to the list, on Lyra
    await s.advance(300);
    await s.shot('05-back-on-lyra');
  },

  /** Settings' Console line on a phone (D-272): the default, then one and three steps right (Game Boy, then Lyra). */
  async consoleTheme(s) {
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 30);
    await s.advance(600);
    await s.key('Tab', { after: 500 }); // the pause menu: Party, Inventory, Guide, Settings, Close
    for (let i = 0; i < 3; i++) await s.key('ArrowDown', { after: 250 });
    await s.key('Enter', { after: 500 }); // Settings
    for (let i = 0; i < 5; i++) await s.key('ArrowDown', { after: 250 }); // the Console line, last before Back
    await s.advance(300);
    await s.shot('ishetar');
    await s.key('ArrowRight', { after: 500 });
    await s.advance(300);
    await s.shot('game-boy');
    await s.key('ArrowRight', { after: 300 });
    await s.key('ArrowRight', { after: 500 });
    await s.advance(300);
    await s.shot('lyra');
  },

  async ishetarNpcMenus(s) {
    const fire = (entity) => s.eval(`void ${FIELD}.fire({ on: 'interact', map: 'ishetar-town', entity: ${JSON.stringify(entity)} })`);
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 30);
    await s.advance(600);
    // ---- Hrothgar
    await fire('hrothgar');
    await pressUntilText(s, 'Manage Equipment', "Hrothgar's menu");
    await s.shot('01-hrothgar-menu');
    await s.key('ArrowDown', { after: 200 });
    await s.key('ArrowDown', { after: 200 });
    await s.key('Enter', { after: 500 }); // Guide
    await s.advance(600);
    await s.shot('02-guide-list');
    const pagesRead = [];
    for (let section = 0; section < 7; section++) {
      await s.key('Enter', { after: 400 }); // open the section under the cursor
      let n = 0;
      for (; n < 12; n++) {
        if (section === 1 && n === 0) await s.shot('03-general-page');
        const text = await textsOnScreen(s);
        if (!text.some((t) => /\d+\/\d+/.test(t))) break; // out of the section (back on the list)
        await s.key('Enter', { after: 300 });
      }
      pagesRead.push(n);
      await s.advance(300);
      if (section < 6) await s.key('ArrowDown', { after: 200 });
    }
    if (pagesRead.some((n) => n < 1)) throw new Error(`a general guide section had no screens: ${pagesRead}`);
    await s.key('Escape', { after: 500 }); // out of the guide list: his question comes back with its menu
    await pressUntilText(s, 'Manage Equipment', "Hrothgar's menu again");
    await s.key('Escape', { after: 500 }); // B picks Close
    await pressUntilText(s, 'get out there', "Hrothgar's farewell");
    await pressThrough(s, 'the farewell', async () => !(await s.eval(`${FIELD}.ui === true`)), 8);
    // ---- Sombra
    await fire('sombra-library');
    await pressUntilText(s, 'Relearn', "Sombra's menu");
    await s.shot('04-sombra-menu');
    await s.key('ArrowDown', { after: 200 });
    await s.key('ArrowDown', { after: 200 });
    await s.key('Enter', { after: 500 }); // Guide: the hero pages
    await s.advance(500);
    await s.key('ArrowDown', { after: 200 }); // Azrael
    await s.key('Enter', { after: 500 }); // his status page (playtest note 3)
    await s.shot('05-hero-page');
    await s.key('ArrowDown', { after: 300 }); // the cursor on his second ability
    await s.key('Enter', { after: 500 }); // its ability card (note 4)
    await s.shot('06-hero-ability');
    if (!(await textShown(s, 'Type'))) throw new Error('the ability card did not open on the status page');
    await s.key('Escape', { after: 300 }); // close the card
    await s.key('ArrowRight', { after: 400 }); // the next hero
    if (!(await textShown(s, 'Lyra'))) throw new Error('right did not turn to the next hero (Lyra, after Azrael)');
    await s.key('Escape', { after: 400 }); // back to the list
    for (let i = 0; i < 4 && !(await fieldFree(s)); i++) await s.key('Escape', { after: 400 });
  },

  /**
   * The default campaign (Ishetar) from the bare URL, played the way a phone player plays it: the title, New Game, the opening, then
   * ALL of Chapter 1 by tap-to-walk and Enter, with no teleports: the South Gate alarm and B1, Meris's plea, the north gate and the world
   * map (the ogres in the neck of the Hunting Paths, the sealed den and maple), Quetzi's Shrine (Vessan), home to Sombra, the Hellhound Den, the Old Maple
   * Tree and the end of the chapter in town. Battles are driven through window.__battle (a flow test, not a balance test:
   * heroes never fall, foes are cut down). Every place the walk can stall (an invisible trigger, a blocked path, a softlock) throws.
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
    // Miss Tibbets's lines, New Game on slot 1 (the first empty slot), Begin, the hero choice (the first hero, Azrael), until the opening starts
    await pressThrough(s, 'New Game', async () => (await active(s, 'Cutscene')) || (await active(s, 'Field')), 40);

    // ---- the opening: the maple picture and Miss Tibbets's four lines, then the town
    if (await active(s, 'Cutscene')) {
      await s.advance(1500);
      await s.shot('03-opening');
      await pressThrough(s, 'the opening monologue', async () => !(await active(s, 'Cutscene')));
    }
    await s.until(`${FIELD}.ready !== undefined && window.game.scene.isActive('Field')`, { what: 'the town' });
    await pressThrough(s, 'the opening dialogue', async () => !(await s.eval(`${FIELD}.ui === true`)));
    await s.advance(800);
    await s.shot('04-town');

    // ---- the alarm: the party starts just inside the South Gate; tap the road beyond it
    await s.until(`${FIELD}.ui === false`, { what: 'the field to be free before the walk to the gate' });
    const first = await walk(s, { to: [21, 19] }, { label: 'the walk to the South Gate' });
    if (first !== 'busy') throw new Error(`walking toward the South Gate did not start the alarm (${first})`);
    await s.until(`${FIELD}.ui === true`, { what: 'the line before the alarm' });
    await s.advance(2500);
    await s.shot('05-gate-alarm-line');
    await pressThrough(s, 'the alarm', async () => await active(s, 'Battle'), 120);

    // ---- B1
    await fightBattle(s, 'B1', { menuShot: '06-battle-hero-menu', cutShot: '07-cutaway', endShot: '08-battle-end' });

    // ---- victory: Meris thanks the party, then it is back in Ishetar at the South Gate (no exploring, no Dirty Gerty's)
    await pressThrough(s, 'the victory and Meris', async () => (await active(s, 'Field')) && !(await active(s, 'Battle')) && !(await s.eval(`${FIELD}.ui === true`)), 200);
    await s.advance(1000);
    await s.shot('09-after-the-gate');

    // ---- Ishetar after the gate: Rowena and Meris at the mansion, Hrothgar's forge, the north gate
    const needTalk = (r, what) => { if (r !== 'talked' && r !== 'busy') throw new Error(`${what} (${r})`); };
    needTalk(await walkOn(s, { talk: [22, 7] }, { label: 'the walk to Lady Rowena', maxTaps: 80 }), 'tapping Lady Rowena did nothing');
    await s.until(`${FIELD}.ui === true`, { what: "Rowena's first line" });
    await s.advance(3500);
    await s.shot('10-rowena');
    await talkThrough(s, 'Lady Rowena');
    needTalk(await walk(s, { talk: [21, 7] }, { label: 'the walk to Meris', maxTaps: 20 }), 'tapping Meris did nothing');
    await s.until(`${FIELD}.ui === true`, { what: "Meris's first line" });
    await s.advance(3500);
    await s.shot('11-meris');
    await talkThrough(s, 'Meris');

    const toHrothgar = await walk(s, { talk: [14, 18] }, { label: 'the walk to Hrothgar' });
    if (toHrothgar !== 'busy' && toHrothgar !== 'talked') throw new Error(`tapping Hrothgar did nothing (${toHrothgar})`);
    await s.until(`${FIELD}.ui === true`, { what: "Hrothgar's first line" });
    await s.advance(3500);
    await s.shot('12-hrothgar');
    await pressUntilText(s, 'Manage Equipment', "Hrothgar's menu");
    for (let i = 0; i < 3; i++) await s.key('ArrowDown', { after: 200 });
    await s.key('Enter', { after: 500 }); // Manage Equipment: the blacksmith
    await pressUntilText(s, 'needs fitting', 'the forge menu');
    await s.advance(2500);
    await s.key('Enter', { after: 1500 }); // the line is read; the hero list opens under it
    await s.shot('13-forge-menu');
    for (let k = 0; k < 8 && !(await fieldFree(s)); k++) await s.key('Escape', { after: 500 });
    await s.advance(700);
    if (!(await fieldFree(s))) throw new Error('the forge menu would not close with Escape (a softlock for a player)');

    const toRoad = async (what) => {
      const north = await walkOn(s, { to: [14, 1] }, { label: `the walk to the north gate (${what})`, maxTaps: 80 });
      if (north !== 'map:world-map') throw new Error(`the north gate did not lead to the world map (${north}); on screen: ${(await textsOnScreen(s)).join(' ; ')}; at ${JSON.stringify(await fieldInfo(s))}`);
      await talkThrough(s, `the world map (${what})`);
      await s.advance(600);
    };
    const toTown = async (what) => {
      const south = await walkOn(s, { to: [4, 22] }, { label: `the walk onto Ishetar's houses (${what})`, maxTaps: 120 });
      await arrived(s, 'ishetar-town', south, `the road home (${what})`);
      await talkThrough(s, `the town (${what})`);
      await s.advance(600);
    };
    // Pelor's shrine: the party rests, as a player does before the harder fights (a hero still down after a battle stays down until a
    // shrine, D-047); the save it offers is declined
    const restAtShrine = async (what) => {
      needTalk(await walkOn(s, { talk: [8, 6] }, { label: `the walk to Pelor's shrine (${what})`, maxTaps: 100 }), `the shrine did nothing (${what})`);
      await pressUntilText(s, 'record your progress', `the shrine's question (${what})`);
      await s.key('ArrowDown', { after: 250 });
      await s.key('Enter', { after: 400 }); // No
      await talkThrough(s, `the shrine (${what})`);
      const down = await s.eval(`import('/src/engine/session.ts').then((m) => m.session.party.filter((h) => h.knockedOut || h.hp < h.maxHp).map((h) => h.id))`);
      if (down.length) throw new Error(`the shrine left ${down.join(', ')} hurt or down (${what})`);
    };
    await toRoad('1A');
    await s.shot('14-world-map');

    // ---- the Hunting Paths: the ogres stand in the one-square neck of the trail; walking onto them starts the scene, then the fight
    const bridge = await walk(s, { to: [6, 18] }, { label: 'the walk onto the ogres', maxTaps: 80 });
    if (bridge !== 'busy') throw new Error(`the ogres did not stop the party (${bridge})`);
    await s.until(`${FIELD}.ui === true`, { what: "the ogres' scene" });
    await s.advance(3500);
    await s.shot('15-ogres');
    await pressThrough(s, 'the ogres', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'the ogres', { endShot: '16-ogres-battle-end' });
    await talkThrough(s, 'the ogre victory', { stopOnBattle: false });
    await s.advance(600);

    // ---- the den is sealed in 1A
    const den1 = await walk(s, { to: [15, 21] }, { label: 'the walk to the sealed den', maxTaps: 60 });
    if (den1 !== 'busy') throw new Error(`the sealed den said nothing (${den1})`);
    await s.until(`${FIELD}.ui === true`, { what: 'the sealed den line' });
    await s.advance(3500);
    await s.shot('17-den-sealed');
    await talkThrough(s, 'the sealed den');
    if (await active(s, 'Battle')) throw new Error('the sealed den started a battle in 1A');

    // ---- Quetzi's Shrine
    const steps = await walk(s, { to: [5, 6] }, { label: "the walk onto Quetzi's ruins", maxTaps: 120 });
    if (steps !== 'busy') throw new Error(`the shrine ruins did not start the shrine scene (${steps})`);
    await s.until(`${FIELD}.ui === true || window.game.scene.isActive('Battle')`, { what: 'the shrine arrival' });
    await s.advance(3500);
    await s.shot('18-shrine-arrival');
    await pressThrough(s, 'the shrine arrival', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'the shrine (Vessan)', { endShot: '19-shrine-battle-end' });
    await talkThrough(s, 'the shrine victory', { stopOnBattle: false, max: 80 });
    await s.advance(800);
    await s.shot('20-1a-end');

    // ---- 1B: home to Ishetar with Quetzi, Rowena and Sombra (who names the hounds' cave)
    await toTown('1B');
    needTalk(await walkOn(s, { talk: [22, 7] }, { label: 'the walk to Lady Rowena (1B)', maxTaps: 80 }), 'tapping Lady Rowena did nothing (1B)');
    await s.until(`${FIELD}.ui === true`, { what: "Rowena's 1B line" });
    await s.advance(3500);
    await s.shot('21-rowena-quetzi');
    await talkThrough(s, 'Lady Rowena (1B)');
    needTalk(await walkOn(s, { talk: [17, 6] }, { label: 'the walk to Sombra', maxTaps: 80 }), 'tapping Sombra did nothing');
    await s.until(`${FIELD}.ui === true`, { what: "Sombra's 1B line" });
    await s.advance(3500);
    await s.shot('22-sombra-hellhounds');
    await pressUntilText(s, 'Relearn', "Sombra's menu");
    for (let i = 0; i < 4; i++) await s.key('ArrowDown', { after: 200 });
    await s.key('Enter', { after: 500 }); // Close
    await talkThrough(s, 'Sombra');
    const sombraOpened = await s.eval(`import('/src/engine/session.ts').then((m) => !!m.session.flags.den_open)`);
    if (!sombraOpened) throw new Error("Sombra's line did not open the Hellhound Den");
    await restAtShrine('before the den');

    // ---- the Hellhound Den
    await toRoad('1B');
    const den2 = await walk(s, { to: [15, 21] }, { label: 'the walk to the den', maxTaps: 80 });
    if (den2 !== 'busy') throw new Error(`the den mouth did not start the den scene (${den2})`);
    await s.until(`${FIELD}.ui === true || window.game.scene.isActive('Battle')`, { what: 'the den line' });
    await s.advance(3500);
    await s.shot('23-den-before');
    await pressThrough(s, 'the den approach', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'the den', { endShot: '24-den-battle-end' });
    await talkThrough(s, 'the den victory', { stopOnBattle: false });
    await s.advance(600);
    // home to rest between the den and the maple, as a player whose heroes went down would
    await toTown('after the den');
    await restAtShrine('before the maple');
    await toRoad('after the den');

    // ---- the Old Maple Tree: on the world map beside the den, the ritual and the fight
    const maple = await walkOn(s, { to: [11, 21] }, { label: 'the walk onto the Old Maple Tree', maxTaps: 100 });
    if (maple !== 'busy' && maple !== 'map:null') throw new Error(`walking onto the maple did not start the ritual (${maple})`);
    // the ritual plays on the battle map now (note 19): the maple starts the battle, and its first line is the narrator's, over the placed units
    await s.until(`window.game.scene.isActive('Battle') && window.__dialogue`, { timeout: 20000, what: "the maple's first line, on the battle map" });
    await s.advance(3500);
    await s.shot('25-maple-ritual');
    await fightBattle(s, 'the maple', { endShot: '26-maple-battle-end' });
    await talkThrough(s, 'the maple victory', { stopOnBattle: false, max: 80 });
    await s.advance(1000);
    await s.shot('27-chapter-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ ch1: !!m.session.flags.ch1_done, oracle: !!m.session.flags.oracle_cleared, den: !!m.session.flags.den_cleared, o1: !!m.session.flags.o1_cleared, map: m.session.position?.map }))`);
    if (!done.ch1 || !done.oracle || !done.den || !done.o1) throw new Error(`Chapter 1 did not finish: ${JSON.stringify(done)}`);

    // ---- Ishetar at the end of the chapter: the people who are standing there answer
    for (const [who, at, shotName] of [['Lady Rowena', [22, 7], '28-rowena-end'], ['Azzana', [10, 9], '29-azzana-end']]) {
      const r = await walkOn(s, { talk: at }, { label: `the walk to ${who}`, maxTaps: 100 });
      needTalk(r, `${who} stands in town but says nothing when spoken to`);
      await s.until(`${FIELD}.ui === true`, { what: `${who}'s line` });
      await s.advance(3500);
      await s.shot(shotName);
      await talkThrough(s, who);
    }
  },
  /**
   * Scenes on the battle map (Q-34a): the test-scene encounter. Before initiative a line plays and the Sage, lying on her side, stands up (the
   * `stage` action); after the win the victory scene plays on the same map: she walks along her row, waits, and leaves by the left edge.
   */
  async battleSceneStage(s) {
    const prop = (expr) => s.eval(`(() => { const sp = window.__battle?.propSprites?.get('sage-lying'); return sp ? (${expr}) : null; })()`);
    await s.until(`window.game.scene.isActive('Battle') && window.__battle?.propSprites?.size`);
    if ((await prop('sp.angle')) !== 90) throw new Error('the Sage should start lying on her side');
    await s.until(`document.querySelector('canvas') && window.__battle?.mode === 'busy'`, { timeout: 4000, what: 'the intro line' });
    await s.advance(1500);
    await s.shot('1-intro-line');
    await s.key('Enter', { after: 100 });
    await s.until(`window.__battle.propSprites.get('sage-lying').angle === 0`, { timeout: 4000, what: 'the Sage standing up' });
    await s.shot('2-upright');
    await pressThrough(s, 'the first command menu (initiative begins after the scene)', () => s.eval(`window.__battle?.mode === 'menu'`), 30);
    // the win: run the victory scene as the end of a battle does
    await s.eval(`(() => { const b = window.__battle; b.closeMenu(); b.clearOverlays(); b.setHelp(null); b.mode = 'busy'; void window.__battle.story({ on: 'victoryScene', encounter: 'test-scene' }).then(() => { window.__vsDone = true; }); })()`);
    await s.advance(1200);
    await s.key('Enter', { after: 100 });
    await s.advance(400);
    await s.shot('3-walking');
    await s.until(`window.__battle.propSprites.get('sage-lying').x < 0`, { timeout: 6000, what: 'the Sage leaving by the left edge' });
    await s.until(`window.__vsDone === true`, { timeout: 3000, what: 'the victory scene ending' });
    if (await prop('sp.visible')) throw new Error('the Sage should be hidden after she leaves');
    await s.shot('4-gone');
  },

};
