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
    const plan = await s.eval(([goal, talk]) => {
      const f = window.game.scene.getScene('Field');
      const cam = f.cameras.main, wv = cam.worldView, rect = window.game.canvas.getBoundingClientRect(), T = 24;
      const W = f.map.width, H = f.map.height;
      const open = (x, y) => !f.blockedTile(x, y);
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
    await s.key('Enter', { after: 500 });
    await s.shot('05-hero-page');
    await s.key('Enter', { after: 500 });
    await s.key('Enter', { after: 500 });
    await s.shot('06-hero-ability');
    for (let i = 0; i < 20 && (await textsOnScreen(s)).some((t) => /\d+\/\d+/.test(t)); i++) await s.key('Escape', { after: 300 });
    for (let i = 0; i < 3 && !(await fieldFree(s)); i++) await s.key('Escape', { after: 400 });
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
      const south = await walkOn(s, { to: [5, 23] }, { label: `the walk home to Ishetar (${what})`, maxTaps: 120 });
      await arrived(s, 'ishetar-town', south, `the road home (${what})`);
      await talkThrough(s, `the town (${what})`);
      await s.advance(600);
    };
    await toRoad('1A');
    await s.shot('14-world-map');

    // ---- the Hunting Paths: the ogres hold the neck of the trail, then the fight
    const bridge = await walk(s, { to: [6, 19] }, { label: 'the walk to the ogres', maxTaps: 80 });
    if (bridge !== 'busy') throw new Error(`the ogres did not stop the party (${bridge})`);
    await s.until(`${FIELD}.ui === true`, { what: "the ogres' scene" });
    await s.advance(3500);
    await s.shot('15-ogres');
    await pressThrough(s, 'the ogres', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'the ogres', { endShot: '16-ogres-battle-end' });
    await talkThrough(s, 'the ogre victory', { stopOnBattle: false });
    await s.advance(600);

    // ---- the den is sealed in 1A
    const den1 = await walk(s, { to: [15, 20] }, { label: 'the walk to the sealed den', maxTaps: 60 });
    if (den1 !== 'busy') throw new Error(`the sealed den said nothing (${den1})`);
    await s.until(`${FIELD}.ui === true`, { what: 'the sealed den line' });
    await s.advance(3500);
    await s.shot('17-den-sealed');
    await talkThrough(s, 'the sealed den');
    if (await active(s, 'Battle')) throw new Error('the sealed den started a battle in 1A');

    // ---- Quetzi's Shrine
    const steps = await walk(s, { to: [5, 14] }, { label: "the walk to Quetzi's Shrine", maxTaps: 60 });
    if (steps !== 'busy') throw new Error(`the shrine steps did not start the shrine scene (${steps})`);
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
    needTalk(await walkOn(s, { talk: [19, 4] }, { label: 'the walk to Sombra', maxTaps: 80 }), 'tapping Sombra did nothing');
    await s.until(`${FIELD}.ui === true`, { what: "Sombra's 1B line" });
    await s.advance(3500);
    await s.shot('22-sombra-hellhounds');
    await pressUntilText(s, 'Relearn', "Sombra's menu");
    for (let i = 0; i < 4; i++) await s.key('ArrowDown', { after: 200 });
    await s.key('Enter', { after: 500 }); // Close
    await talkThrough(s, 'Sombra');
    const sombraOpened = await s.eval(`import('/src/engine/session.ts').then((m) => !!m.session.flags.den_open)`);
    if (!sombraOpened) throw new Error("Sombra's line did not open the Hellhound Den");

    // ---- the Hellhound Den
    await toRoad('1B');
    await walk(s, { to: [9, 21] }, { label: 'the walk east along the trail', maxTaps: 40 });
    const den2 = await walk(s, { to: [15, 20] }, { label: 'the walk to the den', maxTaps: 80 });
    if (den2 !== 'busy') throw new Error(`the den mouth did not start the den scene (${den2})`);
    await s.until(`${FIELD}.ui === true || window.game.scene.isActive('Battle')`, { what: 'the den line' });
    await s.advance(3500);
    await s.shot('23-den-before');
    await pressThrough(s, 'the den approach', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'the den', { endShot: '24-den-battle-end' });
    await talkThrough(s, 'the den victory', { stopOnBattle: false });
    await s.advance(600);

    // ---- the Old Maple Tree: on the world map beside the den, the ritual and the fight
    needTalk(await walkOn(s, { talk: [12, 21] }, { label: 'the walk to the Old Maple Tree', maxTaps: 100 }), 'the maple did nothing');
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
   * Chapter 2 as a player walks it, from a seeded end-of-Chapter-1 state (the flags the chapter's start needs; a jump, not a replay of
   * Chapter 1): Pinto's cart in town ("Not yet", then "Set out"), the Red Vale (the banner's dead, the crater rune), the village and
   * Sprigg's oath, Pike Field, the obelisk and the skyrock, the pool and B4 with Sprigg as a guest, the night camp, the Braided Stream and
   * B5, Kareth's rest and the ending. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a silent person) throws.
   */
  async ishetarChapter2Playthrough(s) {
    // the route starts a new game, so the opening plays first (its picture, then one line in town); a player's Enter gets past it
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the town' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`import('/src/engine/session.ts').then((m) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true }); ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-town-after-chapter-1');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };

    // ---- the cart: "Not yet" first, then "Set out"
    need(await walk(s, { talk: [19, 16] }, { label: 'the walk to Pinto' }), ['talked', 'busy'], 'tapping Pinto at the cart did nothing');
    await sawText('the send-off');
    await s.shot('02-send-off');
    await pressUntilText(s, 'Set out', 'the cart question');
    await s.shot('03-cart-question');
    await s.key('ArrowDown', { after: 300 });
    await s.key('Enter', { after: 400 }); // Not yet
    await talkThrough(s, 'Not yet at the cart');
    need(await walk(s, { talk: [19, 16] }, { label: 'the walk back to Pinto' }), ['talked', 'busy'], 'tapping Pinto again did nothing');
    await pressUntilText(s, 'Set out', 'the cart question, again');
    await s.key('Enter', { after: 400 }); // Set out
    await talkThrough(s, 'setting out', { stopOnBattle: false });
    if ((await fieldInfo(s)).map !== 'red-vale') throw new Error(`setting out did not reach the Red Vale: ${JSON.stringify(await fieldInfo(s))}`);
    await s.advance(3500);
    await s.shot('04-red-vale-arrival');

    // ---- the south road: the marker, the banner's dead, the crater stone
    need(await walk(s, { talk: [10, 36] }, { label: 'the walk to the Vale marker', maxTaps: 40 }), ['talked', 'busy'], 'the Vale marker did nothing');
    await talkThrough(s, 'the Vale marker');
    const banner = await walk(s, { to: [12, 30] }, { label: 'the walk to the banner dead', maxTaps: 40 });
    need(banner, ['busy', 'arrived'], 'the banner walk');
    await sawText('the banner dead');
    await s.shot('05-banner-dead');
    await talkThrough(s, 'the banner dead');
    need(await walkOn(s, { talk: [7, 24] }, { label: 'the walk to the crater stone', maxTaps: 60 }), ['talked', 'busy'], 'the crater stone did nothing');
    await sawText("the crater stone", 4000);
    await s.shot('06-crater-stone');
    await talkThrough(s, 'the crater stone');

    // ---- the village: the arrival, Sprigg's deal
    const toVillage = await walkOn(s, { to: [25, 24] }, { label: 'the walk to the village road', maxTaps: 60 });
    if (toVillage !== 'map:vegepygmy-village') throw new Error(`the village road did not lead to the village (${toVillage})`);
    await talkThrough(s, 'the village arrival');
    await s.shot('07-village');
    need(await walkOn(s, { talk: [8, 8] }, { label: 'the walk to Sprigg', maxTaps: 40 }), ['talked', 'busy'], 'Sprigg did nothing');
    await sawText("Sprigg's deal");
    await s.shot('08-sprigg-deal');
    await talkThrough(s, "Sprigg's deal");
    need(await walkOn(s, { talk: [3, 6] }, { label: 'the walk to a young vegepygmy', maxTaps: 40 }), ['talked', 'busy'], 'the young vegepygmy said nothing');
    await talkThrough(s, 'the young vegepygmy');
    const leave = await walkOn(s, { to: [11, 12] }, { label: 'the walk out of the village', maxTaps: 40 });
    if (leave !== 'map:red-vale') throw new Error(`the village exit did not lead to the Vale (${leave})`);

    // ---- Pike Field: the devils, Kareth, the obelisk and the skyrock
    const pike = await walk(s, { to: [12, 19] }, { label: 'the walk to Pike Field', maxTaps: 80 });
    need(pike, ['busy', 'arrived'], 'the walk to Pike Field');
    await sawText('Pike Field');
    await s.shot('09-pike-field');
    await talkThrough(s, 'Pike Field');
    need(await walkOn(s, { talk: [15, 14] }, { label: 'the walk to the obelisk', maxTaps: 60 }), ['talked', 'busy'], 'the obelisk did nothing');
    await sawText('the obelisk');
    await s.shot('10-obelisk');
    await talkThrough(s, 'the obelisk and the skyrock');
    await s.shot('11-after-the-skyrock');

    // ---- the pool, Sprigg joins, B4
    const pool = await walk(s, { to: [12, 12] }, { label: 'the walk to the pool', maxTaps: 60 });
    need(pool, ['busy', 'arrived'], 'the walk to the pool');
    await sawText('the pool');
    await s.shot('12-pool');
    await pressThrough(s, 'the pool and Sprigg joining', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B4', { menuShot: '13-b4-hero-menu', endShot: '14-b4-end' });
    await talkThrough(s, 'the Hollow victory and the night camp', { stopOnBattle: false, max: 200 });
    await s.advance(800);
    await s.shot('15-night-camp');

    // ---- the Braided Stream, B5, Kareth's rest
    const stream = await walk(s, { to: [12, 5] }, { label: 'the walk to the Braided Stream', maxTaps: 60 });
    need(stream, ['busy', 'arrived'], 'the walk to the stream');
    await sawText('the stream');
    await s.shot('16-stream');
    await pressThrough(s, 'the stream approach', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B5', { menuShot: '17-b5-hero-menu', endShot: '18-b5-end' });
    await talkThrough(s, "Kareth's rest and the ending", { stopOnBattle: false, max: 300 });
    await s.advance(3500);
    await s.shot('19-chapter-2-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b4: !!m.session.flags.b4_done, b5: !!m.session.flags.b5_done, ch2: !!m.session.flags.ch2_done, guest: m.session.guest }))`);
    if (!done.b4 || !done.b5 || !done.ch2 || done.guest) throw new Error(`Chapter 2 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 3 as a player walks it, from a seeded end-of-Chapter-2 town (the flags the chapter's start needs; a jump, not a replay of
   * Chapters 1 and 2): Rowena and the bastions, Hrothgar's new armory and Jora, the library and the records (Sombra and Meris), the south
   * road to the Myreshade, Sombra at the bank and Water Walk, B6 on the river with Sombra as a guest, the satyrs on the switchbacks, the
   * Restful Lily's gate, five clues in a morning, and Sombra gone. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a
   * silent person) throws.
   */
  async ishetarChapter3Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the town' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`import('/src/engine/session.ts').then((m) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true }); ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-town-after-chapter-2');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };

    // ---- Rowena at the monument, and the bastions
    need(await walk(s, { talk: [22, 7] }, { label: 'the walk to Rowena' }), ['talked', 'busy'], 'tapping Rowena did nothing');
    await sawText("Rowena's welcome");
    await s.shot('02-rowena-bastions');
    await talkThrough(s, 'the bastions', { max: 160 });
    await s.advance(600);
    await s.shot('03-town-bastions-open');

    // ---- the barracks armory and the quartermaster
    need(await walkOn(s, { talk: [20, 18] }, { label: 'the walk to Hrothgar at the barracks', maxTaps: 60 }), ['talked', 'busy'], "Hrothgar's new post did nothing");
    await sawText("Hrothgar's welcome");
    await pressUntilText(s, 'needs fitting', 'the armory menu');
    await s.advance(2500);
    await s.key('Enter', { after: 1500 });
    await s.shot('04-barracks-armory');
    for (let k = 0; k < 8 && !(await fieldFree(s)); k++) await s.key('Escape', { after: 500 });
    await s.advance(700);
    if (!(await fieldFree(s))) throw new Error('the armory menu would not close with Escape (a softlock for a player)');
    need(await walkOn(s, { talk: [20, 16] }, { label: 'the walk to Jora', maxTaps: 60 }), ['talked', 'busy'], 'Jora said nothing');
    await sawText("Jora's counter", 4000);
    await s.shot('05-jora');
    await talkThrough(s, 'Jora');

    // ---- the library: Sombra and Meris, the records, and the question before the road
    need(await walkOn(s, { talk: [19, 4] }, { label: 'the walk to Sombra at the library', maxTaps: 80 }), ['talked', 'busy'], 'Sombra said nothing');
    await sawText("Sombra's records");
    await s.shot('06-the-records');
    await pressUntilText(s, 'On our way', 'the question before the road');
    await s.shot('07-road-question');
    await s.key('ArrowDown', { after: 300 });
    await s.key('Enter', { after: 400 }); // On our way
    await talkThrough(s, 'the records');

    // ---- the south road to the river
    const south = await walkOn(s, { to: [21, 23] }, { label: 'the walk to the south road', maxTaps: 80 });
    await arrived(s, 'myreshade', south, 'the south road');
    await talkThrough(s, 'the river arrival');
    await s.advance(600);
    await s.shot('08-myreshade');
    need(await walk(s, { talk: [9, 9] }, { label: 'the walk to Sombra at the bank', maxTaps: 40 }), ['talked', 'busy'], 'Sombra at the bank said nothing');
    await sawText('the bridge or the ford');
    await s.shot('09-bridge-or-ford');
    await talkThrough(s, 'the bridge or the ford');

    // ---- B6 with Sombra in the guest seat
    const croc = await walk(s, { to: [12, 10] }, { label: 'the walk to the crocodiles', maxTaps: 40 });
    need(croc, ['busy', 'arrived'], 'the walk to the crocodiles');
    await sawText('the crocodiles', 3000);
    await s.shot('10-crocodiles');
    await pressThrough(s, 'the crocodiles', async () => await active(s, 'Battle'), 60);
    await fightBattle(s, 'B6', { menuShot: '11-b6-hero-menu', endShot: '12-b6-end' });
    await talkThrough(s, 'the river victory and the buddy system', { stopOnBattle: false, max: 200 });
    await s.advance(800);
    await s.shot('13-south-bank');

    // ---- the satyrs on the switchbacks
    const satyrA = await walk(s, { to: [18, 23] }, { label: 'the walk to the first satyr camp', maxTaps: 80 });
    need(satyrA, ['busy', 'arrived'], 'the walk to the first satyrs');
    await sawText('the satyrs', 3000);
    await s.shot('14-satyrs');
    await talkThrough(s, 'the first satyr camp');
    const satyrB = await walk(s, { to: [6, 25] }, { label: 'the walk to the second satyr camp', maxTaps: 80 });
    need(satyrB, ['busy', 'arrived'], 'the walk to the second satyrs');
    await talkThrough(s, 'the second satyr camp');
    const lily = await walkOn(s, { to: [12, 35] }, { label: 'the walk to the Lily', maxTaps: 120 });
    await arrived(s, 'restful-lily', lily, 'the road south');
    await talkThrough(s, 'the Lily arrival');
    await s.advance(600);
    await s.shot('15-restful-lily');

    // ---- the gate, the night, and a morning of five clues
    need(await walkOn(s, { talk: [12, 19] }, { label: 'the walk to the porter', maxTaps: 40 }), ['talked', 'busy'], 'the porter said nothing');
    await sawText("Saeth's welcome");
    await s.shot('16-saeth');
    await talkThrough(s, 'the gate and the night', { max: 160 });
    await s.advance(800);
    await s.shot('17-morning');
    for (const [who, at, shotName] of [['Azirsa', [16, 15], '18-azirsa'], ['Ambrosia', [4, 10], '19-ambrosia'], ['Cyrena', [20, 14], '20-cyrena'], ['Th0l', [24, 6], '21-th0l']]) {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${who}`, maxTaps: 80 }), ['talked', 'busy'], `${who} said nothing`);
      await sawText(`${who}'s line`, 3500);
      await s.shot(shotName);
      await talkThrough(s, who);
    }
    need(await walkOn(s, { talk: [11, 10] }, { label: 'the walk to the portraits', maxTaps: 80 }), ['talked', 'busy'], 'the portraits said nothing');
    await sawText('the portraits', 3500);
    await s.shot('22-portraits');
    await talkThrough(s, 'the portraits and Sombra missing', { stopOnBattle: false, max: 200 });
    await s.advance(3500);
    await s.shot('23-chapter-3-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b6: !!m.session.flags.b6_done, ch3: !!m.session.flags.ch3_done, missing: !!m.session.flags.sombra_missing, clues: m.session.vars.clues, guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b6 || !done.ch3 || !done.missing || done.clues !== 5 || done.guest) throw new Error(`Chapter 3 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 4 as a player walks it, from a seeded end-of-Chapter-3 Lily (the flags the chapter's start needs; a jump, not a replay of
   * Chapters 1 to 3): the tracks and the shrine door, B7 in the cellar, the founders' story and the plan, Sombra on the lawn, Morgana's
   * easel and B8, the gifts, the root link home and Rowena's letter, and Sombra back at the library. Tap-to-walk and Enter only. Any stall
   * (a blocked path, a softlock, a silent person) throws.
   */
  async ishetarChapter4Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the Lily' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`import('/src/engine/session.ts').then((m) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, clue_azirsa: true, clue_ambrosia: true, clue_th0l: true, clue_cyrena: true, clue_portraits: true, sombra_missing: true, ch3_done: true }); m.session.vars.clues = 5; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-lily-after-chapter-3');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const free = async (what) => {
      for (let k = 0; k < 8 && !(await fieldFree(s)); k++) await s.key('Escape', { after: 500 });
      await s.advance(700);
      if (!(await fieldFree(s))) throw new Error(`${what} would not close with Escape (a softlock for a player)`);
    };

    // ---- the tracks and the shrine door, then B7 in the cellar
    need(await walkOn(s, { talk: [7, 10] }, { label: 'the walk to the tracks', maxTaps: 60 }), ['talked', 'busy'], 'the tracks said nothing');
    await pressUntilText(s, 'Follow the prints down?', 'the shrine door question');
    await s.shot('02-tracks-question');
    await s.key('Enter', { after: 400 }); // Yes
    await pressThrough(s, 'the descent', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B7', { menuShot: '03-b7-hero-menu', endShot: '04-b7-end' });
    await talkThrough(s, 'the founders are free', { stopOnBattle: false, max: 200 });
    await s.until(`${FIELD}.map?.id === 'lily-shrine'`, { timeout: 15000, what: 'the shrine after B7' });
    await s.advance(800);
    await s.shot('05-shrine-founders');

    // ---- the founders' story and the plan
    need(await walk(s, { talk: [5, 6] }, { label: 'the walk to Sylvari', maxTaps: 40 }), ['talked', 'busy'], 'Sylvari said nothing');
    await sawText("Sylvari's story");
    await s.shot('06-founders-story');
    await talkThrough(s, 'the founders and the plan', { max: 200 });
    const out = await walkOn(s, { to: [8, 10] }, { label: 'the walk out of the shrine', maxTaps: 40 });
    await arrived(s, 'restful-lily', out, 'the shrine door');
    await s.advance(800);
    await s.shot('07-lily-morgana-waits');

    // ---- Sombra on the lawn, Morgana's easel and B8
    need(await walkOn(s, { talk: [11, 13] }, { label: 'the walk to Sombra', maxTaps: 60 }), ['talked', 'busy'], 'Sombra said nothing');
    await sawText("Sombra's pieces", 4000);
    await s.shot('08-sombra-vain');
    await talkThrough(s, 'Sombra on the lawn');
    need(await walkOn(s, { talk: [11, 12] }, { label: 'the walk to Morgana', maxTaps: 40 }), ['talked', 'busy'], 'Morgana said nothing');
    await sawText("Morgana's easel", 3500);
    await s.shot('09-morgana-sitting');
    await pressThrough(s, 'the sitting', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B8', { menuShot: '10-b8-hero-menu', endShot: '11-b8-end' });
    await talkThrough(s, 'the coven broken and the mosaic', { stopOnBattle: false, max: 260 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'restful-lily'`, { timeout: 15000, what: 'the Lily after B8' });
    await s.advance(800);
    await s.shot('12-lily-after-b8');

    // ---- the three gifts; the third opens the roots
    for (const [who, at, shotName] of [['Ambrosia', [4, 10], '13-ambrosia'], ['Cyrena', [20, 14], '14-cyrena'], ['Th0l', [24, 6], '15-th0l']]) {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${who}`, maxTaps: 80 }), ['talked', 'busy'], `${who} said nothing`);
      await sawText(`${who}'s gift`, 3500);
      await s.shot(shotName);
      await talkThrough(s, who, { max: 160 });
    }
    await s.advance(800);
    await s.shot('16-roots-open');

    // ---- through the roots, and Rowena's letter
    need(await walk(s, { talk: [4, 12] }, { label: 'the walk to the root', maxTaps: 80 }), ['talked', 'busy'], 'the root said nothing');
    await s.advance(2500); // a question with no lines before it: let it type out before looking, or the first Enter answers it
    await pressUntilText(s, 'Step into the roots', 'the root question');
    await s.shot('17-root-question');
    await s.key('Enter', { after: 400 }); // Yes
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'ishetar-town'`, { timeout: 20000, what: 'the town through the roots' });
    await sawText('the town letter', 3500);
    await s.shot('18-town-letter');
    await talkThrough(s, 'the arrival in town');
    need(await walkOn(s, { talk: [22, 7] }, { label: 'the walk to Rowena', maxTaps: 80 }), ['talked', 'busy'], 'Rowena said nothing');
    await sawText("Rowena's letter", 3500);
    await s.shot('19-rowena-letter');
    await talkThrough(s, 'Rowena and the Duchess', { max: 160 });
    need(await walkOn(s, { talk: [19, 4] }, { label: 'the walk to Sombra at the library', maxTaps: 80 }), ['talked', 'busy'], 'Sombra at the library said nothing');
    await sawText("Sombra's return", 3500);
    await s.shot('20-sombra-back');
    await pressUntilText(s, 'Relearn', 'the relearner menu').catch(() => undefined);
    await free('the relearner menu');
    await s.advance(1500);
    await s.shot('21-chapter-4-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b7: !!m.session.flags.b7_done, b8: !!m.session.flags.b8_done, ch4: !!m.session.flags.ch4_done, hook: !!m.session.flags.ch5_hook, found: !!m.session.flags.sombra_found, gifts: m.session.vars.gifts, rune: m.session.runes.includes('rune-of-the-mosaic'), shards: m.session.bag['joys-shards'], guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b7 || !done.b8 || !done.ch4 || !done.hook || !done.found || done.gifts !== 3 || !done.rune || done.shards !== 1 || done.guest) throw new Error(`Chapter 4 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 5 as a player walks it, from a seeded end-of-Chapter-4 town (the flags the chapter's start needs, with the festival begun: the
   * shrine rest is covered by the headless flow test): Th0l and Joy at the maple, Rowena's seal, B9 in the palace garden (hidden units:
   * the flow heroes meet them by adjacency), the dukes, the three healers and the poison, the Duchess, the gate and the road, the camp,
   * the cave-in, the crossroads, the gas pocket, B10, and Azrael's death and return with wings. Tap-to-walk and Enter only. Any stall
   * (a blocked path, a softlock, a silent person) throws.
   */
  async ishetarChapter5Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the town' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`import('/src/engine/session.ts').then((m) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, clue_azirsa: true, clue_ambrosia: true, clue_th0l: true, clue_cyrena: true, clue_portraits: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true }); m.session.vars.clues = 5; m.session.vars.gifts = 3; m.session.bag['joys-shards'] = 1; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-town-after-chapter-4');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };

    // ---- the festival: Th0l and Joy at the maple, then Rowena's seal
    await talkTo('Th0l at the maple', [29, 10], '02-th0l-maple');
    await talkThrough(s, 'Joy restored', { max: 160 });
    await s.advance(800);
    need(await walkOn(s, { talk: [22, 7] }, { label: 'the walk to Rowena', maxTaps: 80 }), ['talked', 'busy'], 'Rowena said nothing');
    await pressUntilText(s, 'Step through the seal', 'the seal question');
    await s.shot('03-seal-question');
    await s.key('Enter', { after: 400 }); // Yes
    await pressThrough(s, 'the teleport', async () => await active(s, 'Battle'), 80);

    // ---- B9 in the palace garden (stalker and scorpions hidden), then the hall
    await fightBattle(s, 'B9', { menuShot: '04-b9-hero-menu', endShot: '05-b9-end' });
    await talkThrough(s, 'the garden is safe', { stopOnBattle: false, max: 120 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'emberspost-palace'`, { timeout: 15000, what: 'the palace hall after B9' });
    await s.advance(800);
    await s.shot('06-hall-after-b9');

    // ---- the dukes, three healers and the poison
    await talkTo('Simbon', [17, 5], '07-dukes');
    await talkThrough(s, 'the dukes', { max: 160 });
    await talkTo('Xona', [13, 4]);
    await talkThrough(s, 'Xona');
    await talkTo('Assam', [26, 7]);
    await talkThrough(s, 'Assam');
    need(await walkOn(s, { talk: [6, 5] }, { label: 'the walk to Hiccup', maxTaps: 80 }), ['talked', 'busy'], 'Hiccup said nothing');
    await pressUntilText(s, 'Nothing', 'Hiccup\'s menu');
    await s.key('ArrowDown', { after: 300 });
    await s.key('ArrowDown', { after: 300 });
    await s.key('Enter', { after: 500 }); // Nothing
    await sawText('the poison', 3500);
    await s.shot('08-poison');
    await talkThrough(s, 'the poison', { max: 160 });
    await talkTo('the Duchess', [20, 3], '09-duchess-tasks');
    await talkThrough(s, 'the Duchess', { max: 160 });

    // ---- the gate, the road and the Goldwarren
    const gate = await walkOn(s, { to: [14, 26] }, { label: 'the walk out of the gate', maxTaps: 60 });
    await arrived(s, 'emberspost-road', gate, 'the palace gate');
    await s.advance(800);
    await s.shot('10-goldwarren-road');
    const north = await walkOn(s, { to: [9, 0] }, { label: 'the walk up the road', maxTaps: 80 });
    await arrived(s, 'goldwarren', north, 'the road to the mine');
    await talkThrough(s, 'the camp', { max: 80 });
    await s.advance(800);
    await s.shot('11-goldwarren-camp');
    await talkTo('Uzoma', [7, 34], '12-uzoma');
    await talkThrough(s, 'Uzoma');
    await talkTo('the cave-in', [9, 28], '13-cave-in');
    await talkThrough(s, 'the cave-in');
    await talkTo('the crossroads', [9, 24], '14-crossroads', 60);
    await talkThrough(s, 'the crossroads');
    await talkTo('the canary', [9, 14], '15-gas', 60);
    await talkThrough(s, 'the gas pocket');

    // ---- B10, and Azrael
    need(await walkOn(s, { talk: [9, 6] }, { label: 'the walk to the elemental', maxTaps: 60 }), ['talked', 'busy'], 'the elemental said nothing');
    await pressThrough(s, 'the cavern', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B10', { menuShot: '16-b10-hero-menu', endShot: '17-b10-end' });
    await pressUntilText(s, 'You are early', 'the Raven Queen', 200);
    await s.shot('18-raven-queen');
    await pressUntilText(s, 'Welcome back', 'Azrael wakes', 60);
    await s.shot('19-azrael-wakes');
    await talkThrough(s, 'Azrael, the confession and the broadsheet', { stopOnBattle: false, max: 200 });
    await s.advance(1500);
    await s.shot('20-chapter-5-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b9: !!m.session.flags.b9_done, b10: !!m.session.flags.b10_done, ch5: !!m.session.flags.ch5_done, hook: !!m.session.flags.ch6_hook, poison: !!m.session.flags.poison_found, wings: m.session.heroArt?.azrael, azrael: m.session.party.find((h) => h.id === 'azrael')?.knockedOut, guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b9 || !done.b10 || !done.ch5 || !done.hook || !done.poison || done.wings !== 'azrael-winged' || done.azrael || done.guest) throw new Error(`Chapter 5 did not finish cleanly: ${JSON.stringify(done)}`);
  },


  /**
   * Chapter 6 as a player walks it, from a seeded end-of-Chapter-5 Goldwarren road (the flags the chapter's start needs, the party at level 6: a
   * jump, not a replay of Chapters 1 to 5): the walk to a palace in mourning, the flagstone and the spy passages (R5, the grinder, the scarab and
   * Vicas's confession), Augury, the Majilis lobby and B11 with Rowena, the Academy (Xona, the Magic Mouth, her papers), One-Eye and the canal,
   * Assam and B12, the Duchess alive, and Captain Alba's Shooting Star. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a
   * silent person) throws.
   */
  async ishetarChapter6Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the road' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`Promise.all([import('/src/engine/session.ts'), import('/src/rules/index.ts')]).then(([m, r]) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true }); m.session.party = m.session.party.map((h) => r.newHeroProgress(h.id, 6)); m.session.heroArt = { azrael: 'azrael-winged' }; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-road-to-emberspost');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };
    const ask = async (needle, shotName) => { await pressUntilText(s, needle, `the question "${needle}"`); if (shotName) await s.shot(shotName); await s.key('Enter', { after: 400 }); };

    // ---- down the road to a palace in mourning
    const gate = await walkOn(s, { to: [9, 33] }, { label: 'the walk down the road', maxTaps: 80 });
    await arrived(s, 'emberspost-palace', gate, 'the road to the palace');
    await talkThrough(s, 'the return', { max: 80 }); // walkOn already played the arrival scene (Hiccup's flash)
    await s.advance(800);
    await s.shot('02-palace-mourning');

    // ---- the flagstone, and the spy passages
    need(await walkOn(s, { talk: [4, 6] }, { label: 'the walk to the flagstone', maxTaps: 80 }), ['talked', 'busy'], 'the flagstone said nothing');
    await talkThrough(s, 'the fall', { max: 80 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'palace-passages'`, { timeout: 15000, what: 'the passages' });
    await s.advance(800);
    await s.shot('03-passages');
    await talkTo('the rune alcove', [21, 1], '04-alcove');
    await talkThrough(s, 'the alcove');
    await talkTo('the grinder', [11, 7]);
    await talkThrough(s, 'the grinder');
    await talkTo('the scarab', [17, 10], '05-scarab');
    await talkThrough(s, 'Vicas confesses', { max: 120 });
    const up = await walkOn(s, { to: [2, 1] }, { label: 'the walk to the ladder', maxTaps: 80 });
    await arrived(s, 'emberspost-palace', up, 'the ladder');
    await s.advance(800);

    // ---- Augury, and the Majilis
    need(await walkOn(s, { talk: [8, 3] }, { label: 'the walk to the bowl', maxTaps: 80 }), ['talked', 'busy'], 'the bowl said nothing');
    await ask('Ride for the Mushin Majilis', '06-augury-question');
    await talkThrough(s, 'the lobby', { max: 100 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'majilis-lobby'`, { timeout: 15000, what: 'the Majilis lobby' });
    await s.advance(800);
    await s.shot('07-majilis-lobby');
    need(await walkOn(s, { talk: [9, 5] }, { label: 'the walk to Rowena', maxTaps: 80 }), ['talked', 'busy'], 'Rowena said nothing');
    await ask('Open the chamber doors', '08-chamber-doors');
    await pressThrough(s, 'the chamber', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B11', { menuShot: '09-b11-hero-menu', endShot: '10-b11-end' });
    await talkThrough(s, 'the chamber settles', { stopOnBattle: false, max: 120 });
    await s.advance(800);
    await s.shot('11-lobby-after-b11');

    // ---- the Academy
    const door = await walkOn(s, { to: [9, 12] }, { label: 'the walk to the south door', maxTaps: 60 });
    await arrived(s, 'anis-academy', door, 'the south door (walkOn answers "Where to?" with the first choice, the Academy)');
    await s.advance(800);
    await talkThrough(s, 'the Academy arrival', { max: 40 });
    await s.advance(800);
    await s.shot('12-academy');
    await talkTo('Xona', [11, 8], '13-xona');
    await talkThrough(s, 'Xona and the Magic Mouth', { max: 120 });
    await talkTo('Xona\'s papers', [13, 3], '14-papers');
    await talkThrough(s, 'the papers', { max: 120 });
    need(await walkOn(s, { talk: [8, 10] }, { label: 'the walk to One-Eye', maxTaps: 80 }), ['talked', 'busy'], 'One-Eye said nothing');
    await ask('Follow the tressym', '15-one-eye');
    await talkThrough(s, 'the canal', { max: 80 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'emberspost-canal'`, { timeout: 15000, what: 'the canal' });
    await s.advance(800);
    await s.shot('16-canal');

    // ---- Assam, and B12
    need(await walkOn(s, { talk: [10, 6] }, { label: 'the walk to Assam', maxTaps: 80 }), ['talked', 'busy'], 'Assam said nothing');
    await ask('Stop him?', '17-assam');
    await pressThrough(s, 'the shrine', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B12', { menuShot: '18-b12-hero-menu', endShot: '19-b12-end' });
    await talkThrough(s, 'Assam falls and the Duchess wakes', { stopOnBattle: false, max: 160 });
    await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === 'emberspost-palace'`, { timeout: 15000, what: 'the palace hall' });
    await s.advance(800);
    await s.shot('20-duchess-awake');

    // ---- the Duchess, and the Shooting Star
    await talkTo('the Duchess', [20, 3], '21-duchess');
    await talkThrough(s, 'the Duchess', { max: 120 });
    need(await walkOn(s, { talk: [16, 20] }, { label: 'the walk to Captain Alba', maxTaps: 80 }), ['talked', 'busy'], 'Alba said nothing');
    await ask('Board the Shooting Star', '22-board');
    await talkThrough(s, 'the Shooting Star', { max: 120 });
    await s.advance(1500);
    await s.shot('23-chapter-6-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b11: !!m.session.flags.b11_done, b12: !!m.session.flags.b12_done, ch6: !!m.session.flags.ch6_done, hook: !!m.session.flags.ch7_hook, scarab: m.session.bag['golden-scarab'], papers: m.session.bag['xonas-papers'], rune: m.session.runes.includes('rune-of-the-passages'), guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b11 || !done.b12 || !done.ch6 || !done.hook || done.scarab !== 1 || done.papers !== 1 || !done.rune || done.guest) throw new Error(`Chapter 6 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 7 as a player walks it, from a seeded end-of-Chapter-6 palace (the Duchess alive, the party at level 7: a jump, not a replay of
   * Chapters 1 to 6): Captain Alba and the Shooting Star, the hold, the guards and the landing, the beach (the harpies, the dwarf's vision,
   * the peryton), the monastery and B13, the logs, charts and meat buoy, the cellar, the pyre, Dawn and Water Walk, B14, and the dawn on the
   * deck (the crystal, Deft's gift, Archais, Speak with Dead) and the hand-off to Chapter 8. Tap-to-walk and Enter only. Any stall (a blocked
   * path, a softlock, a silent person) throws.
   */
  async ishetarChapter7Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the palace' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`Promise.all([import('/src/engine/session.ts'), import('/src/rules/index.ts')]).then(([m, r]) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true, c6_arrived: true, passages_open: true, vicas_confessed: true, augury_done: true, b11_done: true, b12_done: true, duchess_back: true, duchess_spoke: true }); m.session.party = m.session.party.map((h) => r.newHeroProgress(h.id, 7)); m.session.heroArt = { azrael: 'azrael-winged' }; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-palace-gate');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };
    const ask = async (needle, shotName) => { await pressUntilText(s, needle, `the question "${needle}"`); if (shotName) await s.shot(shotName); await s.key('Enter', { after: 400 }); };
    const onMap = async (map, what) => { await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === '${map}'`, { timeout: 15000, what }); await s.advance(800); };

    // ---- Captain Alba, and the Shooting Star (Chapter 6's boarding, then the voyage)
    await talkTo('Captain Alba', [16, 20]);
    await ask('Board the Shooting Star');
    await talkThrough(s, 'the lift-off and the voyage', { max: 160 });
    await onMap('shooting-star', 'the deck');
    await s.shot('02-deck');

    // ---- the hold, the guards and the landing
    await talkTo('Assam in the hold', [16, 7], '03-assam-hold');
    await talkThrough(s, 'Assam', { max: 120 });
    await talkTo('Dagas', [4, 4]);
    await talkThrough(s, 'Dagas');
    await talkTo('Uthe', [15, 4]);
    await talkThrough(s, 'Uthe');
    need(await walkOn(s, { talk: [9, 2] }, { label: 'the walk to the helm', maxTaps: 80 }), ['talked', 'busy'], 'Alba said nothing');
    await ask('Land at Firewatch', '04-land-question');
    await talkThrough(s, 'the landing', { max: 80 });
    await onMap('firewatch-beach', 'the beach');
    await talkThrough(s, 'the bells', { max: 60 });
    await s.shot('05-beach-bells');

    // ---- the beach: the harpies, the dwarf and his vision, the peryton
    need(await walkOn(s, { to: [10, 12] }, { label: 'the walk up the pier', maxTaps: 80 }), ['arrived', 'busy'], 'the harpies never came');
    await talkThrough(s, 'the harpies', { max: 80 });
    await s.shot('06-harpies');
    await talkTo('the dead dwarf', [7, 9], '07-dwarf');
    await talkThrough(s, 'the vision', { max: 120 });
    need(await walkOn(s, { to: [10, 4] }, { label: 'the walk to the peryton', maxTaps: 80 }), ['arrived', 'busy'], 'the peryton never came');
    await talkThrough(s, 'the peryton', { max: 80 });
    await s.shot('08-peryton');
    const gate = await walkOn(s, { to: [10, 0] }, { label: 'the walk to the fort', maxTaps: 80 });
    await arrived(s, 'firewatch-fort', gate, 'the path north');
    await talkThrough(s, 'the monastery', { max: 60 });
    await s.advance(800);
    await s.shot('09-fort');

    // ---- B13: the vines, the flower and the tyrannosaur
    need(await walkOn(s, { talk: [12, 12] }, { label: 'the walk to the vines', maxTaps: 80 }), ['talked', 'busy'], 'the vines said nothing');
    await ask('Push through the courtyard', '10-courtyard-question');
    await pressThrough(s, 'the courtyard', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B13', { menuShot: '11-b13-hero-menu', endShot: '12-b13-end' });
    await talkThrough(s, 'the courtyard falls quiet', { stopOnBattle: false, max: 120 });
    await onMap('firewatch-fort', 'the fort after B13');
    await s.shot('13-fort-after-b13');

    // ---- the logs, the charts and the meat buoy
    await talkTo('the Admiral\'s logs', [12, 3], '14-logs');
    await talkThrough(s, 'the logs');
    await talkTo('the prior\'s charts', [4, 3]);
    await talkThrough(s, 'the charts');
    await talkTo('the meat buoy', [22, 13], '15-buoy');
    await talkThrough(s, 'the buoy');
    await talkTo('the cellar door', [3, 15]);
    await talkThrough(s, 'the cellar door', { max: 60 });
    await onMap('firewatch-cellar', 'the cellar');
    await s.shot('16-cellar');

    // ---- the cellar and the pyre
    await talkTo('Deft', [4, 4]);
    await talkThrough(s, 'Deft');
    await talkTo('Janore', [6, 3], '17-janore');
    await talkThrough(s, 'Janore', { max: 120 });
    need(await walkOn(s, { talk: [9, 4] }, { label: 'the walk to Tallos', maxTaps: 80 }), ['talked', 'busy'], 'Tallos said nothing');
    await ask('Carry the survivors to the ship', '18-ferry-question');
    await talkThrough(s, 'the ferry', { max: 100 });
    await onMap('firewatch-beach', 'the beach at dusk');
    await talkTo('the pyre', [5, 14], '19-pyre');
    await talkThrough(s, 'the pyre', { max: 100 });
    const pier = await walkOn(s, { to: [10, 22] }, { label: 'the walk to the pier', maxTaps: 80 });
    await arrived(s, 'shooting-star', pier, 'the pier');
    await talkThrough(s, 'Dawn and Water Walk', { max: 100 });
    await s.advance(800);
    await s.shot('20-dusk-deck');

    // ---- B14
    const door = await walkOn(s, { to: [10, 10] }, { label: 'the walk to the gangway', maxTaps: 80 });
    await arrived(s, 'firewatch-fort', door, 'the gangway');
    await talkThrough(s, 'the walk across the water', { max: 40 });
    await s.advance(800);
    await s.shot('21-fort-night');
    need(await walkOn(s, { talk: [12, 16] }, { label: 'the walk to the barricade', maxTaps: 80 }), ['talked', 'busy'], 'the barricade said nothing');
    await ask('Hold the fort', '22-barricade-question');
    await pressThrough(s, 'the siege', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B14', { menuShot: '23-b14-hero-menu', endShot: '24-b14-end' });
    await talkThrough(s, 'the hive falls and Janore\'s miracle', { stopOnBattle: false, max: 200 });
    await onMap('shooting-star', 'the deck at dawn');
    await talkThrough(s, 'the dawn', { max: 40 });
    await s.shot('25-dawn-deck');

    // ---- the dawn: the crystal and its letter, Deft, Archais, Speak with Dead, home
    await talkTo('Janore\'s crystal', [9, 5], '26-crystal');
    await talkThrough(s, 'the letter', { max: 100 });
    await talkTo('Deft', [5, 6]);
    await talkThrough(s, 'Deft\'s gift');
    await talkTo('Archais', [11, 7]);
    await talkThrough(s, 'Archais');
    await talkTo('the drowned master', [12, 4], '27-master');
    await talkThrough(s, 'Speak with Dead', { max: 100 });
    need(await walkOn(s, { talk: [9, 2] }, { label: 'the walk to Captain Alba', maxTaps: 80 }), ['talked', 'busy'], 'Alba said nothing');
    await ask('Sail for Ishetar', '28-sail-question');
    await talkThrough(s, 'the voyage home', { max: 100 });
    await s.advance(1500);
    await s.shot('29-chapter-7-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b13: !!m.session.flags.b13_done, b14: !!m.session.flags.b14_done, ch7: !!m.session.flags.ch7_done, hook: !!m.session.flags.ch8_hook, letter: m.session.bag['janores-letter'], scrimshaw: m.session.bag['deft-scrimshaw'], logs: m.session.bag['syrgauls-logs'], gear: m.session.gear.includes('masters-trident'), dawn: m.session.party.find((h) => h.id === 'lyra')?.equipped?.includes('dawn'), guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b13 || !done.b14 || !done.ch7 || !done.hook || done.letter !== 1 || done.scrimshaw !== 1 || done.logs !== 1 || !done.gear || !done.dawn || done.guest) throw new Error(`Chapter 7 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 8 as a player walks it, from a seeded end-of-Chapter-7 deck (Janore's crystal and letter done, the party at level 8: a jump, not a
   * replay of Chapters 1 to 7): the ship turns back, Janore's lantern, Archais's news, the banshee, Rooker's ritual and B15 with Deft, the circle
   * home, winter in Ishetar (Rowena's offer, Vicas's story at the hearth, the gifts, the tea, the Dullahans, Vero's pit), the Training Pit with
   * Hrothgar, and the war council and the hand-off to Chapter 9. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a silent
   * person) throws.
   */
  async ishetarChapter8Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the deck' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`Promise.all([import('/src/engine/session.ts'), import('/src/rules/index.ts')]).then(([m, r]) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true, c6_arrived: true, passages_open: true, vicas_confessed: true, augury_done: true, b11_done: true, b12_done: true, duchess_back: true, duchess_spoke: true, ch6_done: true, ch7_hook: true, c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, bells_heard: true, harpies_done: true, dwarf_found: true, peryton_seen: true, fort_open: true, fort_seen: true, b13_done: true, logs_read: true, charts_read: true, buoy_seen: true, cellar_seen: true, cellar_done: true, survivors_ferried: true, pyre_lit: true, survivors_aboard: true, dusk_done: true, siege_begun: true, b14_done: true, dawn_seen: true, letter_read: true, syrgaul_named: true, archais_spoken: true }); m.session.party = m.session.party.map((h) => r.newHeroProgress(h.id, 8)); m.session.heroArt = { azrael: 'azrael-winged' }; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-deck');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };
    const ask = async (needle, shotName) => { await pressUntilText(s, needle, `the question "${needle}"`); if (shotName) await s.shot(shotName); await s.key('Enter', { after: 400 }); };
    const onMap = async (map, what) => { await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === '${map}'`, { timeout: 15000, what }); await s.advance(800); };

    // ---- the ship turns back, and the hill
    need(await walkOn(s, { talk: [9, 2] }, { label: 'the walk to the helm', maxTaps: 80 }), ['talked', 'busy'], 'Alba said nothing');
    await ask('Sail for Ishetar');
    await talkThrough(s, 'the voyage and the turn-back', { max: 120 });
    await onMap('firewatch-fort', 'the hill');
    await s.shot('02-hill');
    await talkTo("Janore's lantern", [21, 5]);
    await talkThrough(s, 'the lantern', { max: 100 });
    await s.shot('03-lantern');
    await talkTo('Archais', [23, 4]);
    await talkThrough(s, 'Archais');
    await talkTo('the banshee', [19, 4], '04-banshee');
    await talkThrough(s, 'the banshee and the vision', { max: 120 });

    // ---- Rooker's ritual and B15, with Deft
    need(await walkOn(s, { talk: [12, 12] }, { label: 'the walk to the circle', maxTaps: 80 }), ['talked', 'busy'], 'the circle said nothing');
    await ask('Begin the ritual', '05-ritual-question');
    await pressThrough(s, 'the ritual', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B15', { menuShot: '06-b15-hero-menu', endShot: '07-b15-end' });
    await talkThrough(s, 'the arm and the circle home', { stopOnBattle: false, max: 200 });
    await onMap('ishetar-town', 'Ishetar in winter');
    await talkThrough(s, 'the town in winter', { max: 40 });
    await s.shot('08-winter-town');

    // ---- Rowena, the hearth, and Vicas's story
    await talkTo('Amaq', [17, 11]);
    await talkThrough(s, 'Amaq');
    await talkTo('Babs', [19, 6]);
    await talkThrough(s, 'Babs');
    await talkTo('Rowena', [22, 7], '09-rowena');
    await talkThrough(s, 'the barons', { max: 100 });
    await talkTo('the hearth', [28, 11]);
    await talkThrough(s, "Vicas's story", { max: 200 });
    await s.shot('10-hearth');

    // ---- the gifts, the tea and the Dullahans
    await talkTo('Jora', [20, 16], '11-jora');
    await talkThrough(s, 'Jora and the mantle', { max: 100 });
    await talkTo('Swift Quick', [31, 8]);
    await talkThrough(s, 'Swift Quick and the blink dogs', { max: 100 });
    await s.shot('12-blink-dogs');
    await talkTo('Th0l', [10, 16], '13-tea');
    await talkThrough(s, 'the tea', { max: 100 });
    await talkTo('the banshee', [27, 9]);
    await talkThrough(s, 'the dirge', { max: 100 });
    await s.shot('14-dullahans');
    await talkTo('Vero', [19, 18], '15-vero');
    await talkThrough(s, 'the morningstar and the arm', { max: 120 });

    // ---- the Training Pit, with Hrothgar
    need(await walkOn(s, { talk: [16, 20] }, { label: 'the walk to the pit gate', maxTaps: 80 }), ['talked', 'busy'], 'the pit gate said nothing');
    await ask('Spar in the pit', '16-pit-question');
    await pressThrough(s, 'the pit', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'the Training Pit', { menuShot: '17-pit-hero-menu', endShot: '18-pit-end' });
    await talkThrough(s, 'the pit after', { stopOnBattle: false, max: 100 });
    await onMap('ishetar-town', 'the barracks yard');
    await s.shot('19-pit-door');

    // ---- the war council, and the hand-off to Chapter 9
    await talkTo('Rowena', [22, 7]);
    await talkThrough(s, 'the war council', { max: 200 });
    await s.advance(1500);
    await s.shot('20-chapter-8-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b15: !!m.session.flags.b15_done, ch8: !!m.session.flags.ch8_done, hook: !!m.session.flags.ch9_hook, rune: m.session.runes.includes('rune-of-the-lantern'), gear: ['natures-mantle', 'sun-morningstar', 'mimic-arm'].every((g) => m.session.gear.includes(g)), art: m.session.heroArt.rooker, guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b15 || !done.ch8 || !done.hook || !done.rune || !done.gear || done.art !== 'rooker-arm' || done.guest) throw new Error(`Chapter 8 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 9 as a player walks it, from a seeded end-of-Chapter-8 deck (the war council done, the party at level 8: a jump, not a replay of
   * Chapters 1 to 8): the roots to the Lily and the logging road, the optional beasts (O7), Oakum and the gate, the camp, Verlaine, Lyra's eye and
   * B16, Malaki and Tolvane's desk (R7), the night, the Geas and the machine, Drev's orders, Manor Harsk (the fields, the town, B17 with Drev),
   * Udo, and Rooker's circle home. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a silent person) throws.
   */
  async ishetarChapter9Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the town' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`Promise.all([import('/src/engine/session.ts'), import('/src/rules/index.ts')]).then(([m, r]) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true, c6_arrived: true, passages_open: true, vicas_confessed: true, augury_done: true, b11_done: true, b12_done: true, duchess_back: true, duchess_spoke: true, ch6_done: true, ch7_hook: true, c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, bells_heard: true, harpies_done: true, dwarf_found: true, peryton_seen: true, fort_open: true, fort_seen: true, b13_done: true, logs_read: true, charts_read: true, buoy_seen: true, cellar_seen: true, cellar_done: true, survivors_ferried: true, pyre_lit: true, survivors_aboard: true, dusk_done: true, siege_begun: true, b14_done: true, dawn_seen: true, letter_read: true, syrgaul_named: true, archais_spoken: true, ch7_done: true, ch8_hook: true, c8_turned: true, c8_lit: true, c8_news: true, c8_banshee: true, b15_done: true, c8_home: true, c8_town_seen: true, c8_barons: true, c8_vicas_told: true, c8_mantle: true, c8_dogs: true, c8_morningstar: true, c8_tea: true, c8_dullahans: true, c8_pit_open: true, ch8_done: true, ch9_hook: true }); m.session.party = m.session.party.map((h) => r.newHeroProgress(h.id, 8)); m.session.heroArt = { azrael: 'azrael-winged', rooker: 'rooker-arm' }; m.session.vars['stage:ishetar-town'] = 4; ${FIELD}.refresh(); })`);
    await s.advance(800);
    await s.shot('01-town');
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };
    const ask = async (needle, shotName) => { await pressUntilText(s, needle, `the question "${needle}"`); if (shotName) await s.shot(shotName); await s.key('Enter', { after: 400 }); };
    const onMap = async (map, what) => { await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === '${map}'`, { timeout: 15000, what }); await s.advance(800); };

    // ---- the roots, the Lily and the way east
    need(await walkOn(s, { talk: [27, 11] }, { label: 'the walk to the roots', maxTaps: 80 }), ['talked', 'busy'], 'the roots said nothing');
    await ask('Lily?', '02-roots');
    await onMap('restful-lily', 'the Lily');
    await talkThrough(s, 'the Lily and the dullahans', { max: 60 });
    await s.shot('03-lily');
    await talkTo('the logging sign', [26, 9]);
    await talkThrough(s, 'the logging sign');
    await arrived(s, 'logging-road', await walkOn(s, { to: [27, 10] }, { label: 'the way east', maxTaps: 40 }), 'the Lily east gate');
    await s.advance(800);
    await s.shot('04-road');

    // ---- the road: the beasts (optional), Oakum, the gate
    await talkTo('the road sign', [9, 2]);
    await talkThrough(s, 'the road sign');
    need(await walkOn(s, { talk: [6, 16] }, { label: 'the walk to the beasts', maxTaps: 80 }), ['talked', 'busy'], 'the beasts said nothing');
    await ask('off?', '05-beasts-question');
    await pressThrough(s, 'the beasts', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'the logging road', { menuShot: '06-beasts-hero-menu', endShot: '07-beasts-end' });
    await talkThrough(s, 'the beasts after', { stopOnBattle: false, max: 100 });
    await onMap('logging-road', 'the road again');
    await talkTo('Oakum', [12, 9], '08-oakum');
    await talkThrough(s, 'Oakum and the plan', { max: 100 });
    await talkTo('the gate guard', [10, 24], '09-gate');
    await talkThrough(s, 'the tea minister at the gate', { stopOnBattle: false, max: 120 });
    await onMap('ttt-compound', 'the compound');

    // ---- the camp, by tenure
    await talkTo('the midwife', [6, 13], '10-midwife');
    await talkThrough(s, 'the midwife');
    await talkTo('the Ekkorai logger', [11, 10]);
    await talkThrough(s, 'the Ekkorai logger');
    await talkTo('the Empire loyalist', [18, 10]);
    await talkThrough(s, 'the Empire loyalist');
    await talkTo('Tolvane', [23, 8], '11-tolvane');
    await talkThrough(s, 'Tolvane');

    // ---- Verlaine, the chase, and Lyra's eye
    await talkTo('Verlaine', [7, 9], '12-verlaine');
    await talkThrough(s, 'Verlaine and the chase', { max: 160 });
    await s.shot('13-chase');
    await talkTo("Lyra's table", [12, 14], '14-eye');
    await talkThrough(s, 'the arcane eye', { max: 100 });

    // ---- B16, the cellar before the camp
    need(await walkOn(s, { talk: [14, 5] }, { label: 'the walk to the cellar door', maxTaps: 80 }), ['talked', 'busy'], 'the cellar door said nothing');
    await ask('everyone?', '15-cellar-question');
    await pressThrough(s, 'the cellar', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B16', { menuShot: '16-b16-hero-menu', endShot: '17-b16-end' });
    await talkThrough(s, "Kess's shot and the flight south", { stopOnBattle: false, max: 200 });
    await onMap('ttt-compound', 'the compound after the cellar');
    await s.shot('18-kess');

    // ---- after the cellar: Malaki, the desk (R7), the night, the machine, Drev
    await talkTo('Malaki', [8, 14], '19-malaki');
    await talkThrough(s, 'Malaki');
    await talkTo("Tolvane's desk", [24, 3], '20-desk');
    await talkThrough(s, "Tolvane's desk");
    await talkTo('the fire', [6, 14], '21-fire');
    await talkThrough(s, "Azrael's night", { max: 120 });
    await talkTo('the logging machine', [24, 15], '22-machine');
    await talkThrough(s, 'the Geas and the machine', { max: 160 });
    await s.shot('23-machine-after');
    await talkTo('Drev', [16, 10], '24-drev');
    await talkThrough(s, "Drev's orders", { max: 160 });
    need(await walkOn(s, { talk: [16, 10] }, { label: 'the walk back to Drev', maxTaps: 40 }), ['talked', 'busy'], 'Drev said nothing');
    await ask('ready?', '25-teleport-question');
    await talkThrough(s, 'the teleport', { max: 60 });
    await onMap('manor-harsk', 'Manor Harsk');
    await talkThrough(s, 'Udo and Operation Hippogriff', { max: 120 });
    await s.shot('26-harsk');

    // ---- Harsk: the fields, the town, the manor
    await talkTo('the farmhand', [23, 12], '27-fields');
    await talkThrough(s, 'the fields');
    await talkTo('Rekka', [4, 12], '28-town');
    await talkThrough(s, 'the town', { max: 100 });
    need(await walkOn(s, { talk: [13, 5] }, { label: 'the walk to the manor door', maxTaps: 80 }), ['talked', 'busy'], 'the manor door said nothing');
    await pressThrough(s, 'the parlor', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B17', { menuShot: '29-b17-hero-menu', endShot: '30-b17-end' });
    await talkThrough(s, 'Isla and the fire', { stopOnBattle: false, max: 120 });
    await onMap('manor-harsk', 'the lawn');
    await s.shot('31-manor-burned');

    // ---- Udo, and Rooker's circle home
    await talkTo('Udo', [12, 10]);
    await talkThrough(s, 'Udo and the memory', { max: 100 });
    await talkTo('Drev', [13, 14], '32-circle-question');
    await ask('circle?');
    await talkThrough(s, "Rooker's circle", { stopOnBattle: false, max: 100 });
    await onMap('ishetar-town', 'the library');
    await s.advance(1500);
    await s.shot('33-chapter-9-end');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b16: !!m.session.flags.b16_done, b17: !!m.session.flags.b17_done, ch9: !!m.session.flags.ch9_done, hook: !!m.session.flags.ch10_hook, rune: m.session.runes.includes('rune-of-the-ledger'), guest: m.session.guest, map: m.session.position?.map }))`);
    if (!done.b16 || !done.b17 || !done.ch9 || !done.hook || !done.rune || done.guest) throw new Error(`Chapter 9 did not finish cleanly: ${JSON.stringify(done)}`);
  },

  /**
   * Chapter 10 as a player walks it, from a seeded end-of-Chapter-9 library (the circle home, the party at level 9: a jump, not a replay of
   * Chapters 1 to 9): the siege and its five walk-ups, the South Gate and B18 with Hrothgar, the dash, the pit and B19, Thump and the
   * juggernaut's voice, the hull (two traps and the spore bloom), B20 Sallow, the epilogues, and spring under the maple through the
   * credits to the title. Tap-to-walk and Enter only. Any stall (a blocked path, a softlock, a silent person) throws.
   */
  async ishetarChapter10Playthrough(s) {
    await s.until(`window.game.scene.isActive('Cutscene') || window.game.scene.isActive('Field')`, { timeout: 60000, what: 'the opening or the town' });
    await pressThrough(s, 'the opening', async () => (await active(s, 'Field')) && !(await active(s, 'Cutscene')) && !(await s.eval(`${FIELD}.ui === true`)), 60);
    await s.advance(600);
    await s.eval(`Promise.all([import('/src/engine/session.ts'), import('/src/rules/index.ts')]).then(([m, r]) => { Object.assign(m.session.flags, { gate_cleared: true, plea_heard: true, oracle_cleared: true, surgery_begun: true, surgery_done: true, ch1_done: true, alarm_sounded: true, send_off_seen: true, ch2_started: true, oath_sworn: true, pinto_stays: true, pike_done: true, skyrock: true, b4_done: true, b5_done: true, ch2_done: true, bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true, sombra_missing: true, ch3_done: true, b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true, festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true, c6_arrived: true, passages_open: true, vicas_confessed: true, augury_done: true, b11_done: true, b12_done: true, duchess_back: true, duchess_spoke: true, ch6_done: true, ch7_hook: true, c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, bells_heard: true, harpies_done: true, dwarf_found: true, peryton_seen: true, fort_open: true, fort_seen: true, b13_done: true, logs_read: true, charts_read: true, buoy_seen: true, cellar_seen: true, cellar_done: true, survivors_ferried: true, pyre_lit: true, survivors_aboard: true, dusk_done: true, siege_begun: true, b14_done: true, dawn_seen: true, letter_read: true, syrgaul_named: true, archais_spoken: true, ch7_done: true, ch8_hook: true, c8_turned: true, c8_lit: true, c8_news: true, c8_banshee: true, b15_done: true, c8_home: true, c8_town_seen: true, c8_barons: true, c8_vicas_told: true, c8_mantle: true, c8_dogs: true, c8_morningstar: true, c8_tea: true, c8_dullahans: true, c8_pit_open: true, ch8_done: true, ch9_hook: true, b16_done: true, b17_done: true, c9_mindflayer: true, ch9_done: true, ch10_hook: true }); m.session.party = m.session.party.map((h) => r.newHeroProgress(h.id, 9)); m.session.heroArt = { azrael: 'azrael-winged', rooker: 'rooker-arm' }; m.session.vars['stage:ishetar-town'] = 4; ${FIELD}.refresh(); })`);
    await s.advance(800);
    const need = (r, ok, what) => { if (!ok.includes(r)) throw new Error(`${what} (${r})`); };
    const sawText = async (needle, ms = 6000) => { await s.until(`${FIELD}.ui === true`, { what: needle }); await s.advance(ms); };
    const talkTo = async (label, at, shotName, maxTaps = 80) => {
      need(await walkOn(s, { talk: at }, { label: `the walk to ${label}`, maxTaps }), ['talked', 'busy'], `${label} said nothing`);
      await sawText(label, 3500);
      if (shotName) await s.shot(shotName);
    };
    const ask = async (needle, shotName) => { await pressUntilText(s, needle, `the question "${needle}"`); if (shotName) await s.shot(shotName); await s.key('Enter', { after: 400 }); };
    const onMap = async (map, what) => { await s.until(`window.game.scene.isActive('Field') && ${FIELD}.map?.id === '${map}'`, { timeout: 15000, what }); await s.advance(800); };

    // ---- the circle in the library: the siege is told on arrival
    await s.eval(`void ${FIELD}.fire({ on: 'enterMap', map: 'ishetar-town' })`); // not awaited: the arrival waits for Enter
    await talkThrough(s, 'the siege arrival', { max: 60 });
    await s.shot('01-arrive');

    // ---- the walk-ups: Meris, Rowena, Drev, the creeper, the gate (not yet), the North Gate and the East wall
    await talkTo('Meris', [18, 7], '02-meris');
    await talkThrough(s, 'Meris');
    await talkTo('Rowena', [22, 7], '03-rowena');
    await talkThrough(s, 'Rowena and the plan', { max: 80 });
    await talkTo('Drev', [19, 14]);
    await talkThrough(s, 'Drev');
    await talkTo('the creeper', [21, 14], '04-creeper');
    await talkThrough(s, "Thump's mind-link", { max: 100 });
    await talkTo('Hrothgar at the gate', [22, 19], '05-gate-wait');
    await talkThrough(s, 'the gate waits', { max: 60 });
    await talkTo('Vero', [16, 5], '06-vero');
    await talkThrough(s, 'Vero');
    await talkTo('Sombra', [15, 5]);
    await talkThrough(s, 'Sombra');
    await talkTo('the militia', [24, 13], '07-east');
    await talkThrough(s, 'the East wall');

    // ---- the South Gate: Hrothgar opens it, and B18 begins
    need(await walkOn(s, { talk: [22, 19] }, { label: 'the walk back to the gate', maxTaps: 80 }), ['talked', 'busy'], 'Hrothgar said nothing');
    await ask('open the gate?', '08-gate-question');
    await pressThrough(s, 'the gate', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B18', { menuShot: '09-b18-hero-menu', endShot: '10-b18-end' });
    await talkThrough(s, 'the juggernaut rises and the dash', { stopOnBattle: false, max: 200 });
    await onMap('siege-field', 'the battlefield');
    await s.shot('11-battlefield');

    // ---- the pit, the roots, and B19
    await talkTo('Hrothgar in the pit', [12, 10], '12-pit');
    await talkThrough(s, 'Hrothgar in the pit');
    need(await walkOn(s, { talk: [13, 8] }, { label: 'the walk to the awakened trees', maxTaps: 80 }), ['talked', 'busy'], 'the trees said nothing');
    await ask('into the roots?', '13-roots-question');
    await pressThrough(s, 'the roots', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B19', { menuShot: '14-b19-hero-menu', endShot: '15-b19-end' });
    await talkThrough(s, 'Lay on Hands', { stopOnBattle: false, max: 120 });
    await onMap('siege-field', 'the battlefield after the roots');
    await s.shot('16-lay-on-hands');

    // ---- the juggernaut's voice, and the way in
    await talkTo('the hull', [11, 14], '17-voice');
    await talkThrough(s, "Thump and the juggernaut's voice", { max: 120 });
    need(await walkOn(s, { talk: [11, 14] }, { label: 'the walk back to the hull', maxTaps: 40 }), ['talked', 'busy'], 'the hull said nothing');
    await ask('into the juggernaut?', '18-hull-question');
    await talkThrough(s, 'the way in', { max: 60 });
    await onMap('juggernaut-hull', 'the hull');
    await s.shot('19-hull');

    // ---- the hall: the barred door, two traps, the bloom, a rest, and the command door
    await talkTo('the door before the traps', [10, 1]);
    await talkThrough(s, 'the barred door');
    await talkTo('the west trap', [3, 9], '20-trap-west');
    await talkThrough(s, 'the west trap');
    await talkTo('the east trap', [18, 9]);
    await talkThrough(s, 'the east trap');
    await talkTo('the spore bloom', [3, 3], '21-spore');
    await talkThrough(s, 'the spore bloom');
    await talkTo('the offering', [11, 3]);
    await talkThrough(s, 'the rest');
    need(await walkOn(s, { talk: [10, 1] }, { label: 'the walk to the command door', maxTaps: 80 }), ['talked', 'busy'], 'the command door said nothing');
    await ask('command door?', '22-door-question');
    await pressThrough(s, 'the command deck', async () => await active(s, 'Battle'), 80);
    await fightBattle(s, 'B20', { menuShot: '23-b20-hero-menu', endShot: '24-b20-end' });

    // ---- the ending: the epilogues, spring, and under the maple, through the credits to the title
    await talkThrough(s, 'Sallow, Ellie and the epilogues', { stopOnBattle: false, max: 400 });
    await onMap('ishetar-town', 'the town in spring');
    await s.shot('25-spring');
    await talkTo('the maple', [27, 8], '26-maple');
    await ask('under the maple?', '27-maple-question');
    await pressThrough(s, 'the closing picture', async () => await active(s, 'Credits'), 80);
    await s.advance(3000);
    await s.shot('28-credits');
    await s.key('Enter');
    await s.until(`window.game.scene.isActive('Title')`, { timeout: 90000, what: 'the title after the credits' });
    await s.advance(2000);
    await s.shot('29-title');
    const done = await s.eval(`import('/src/engine/session.ts').then((m) => ({ b18: !!m.session.flags.b18_done, b19: !!m.session.flags.b19_done, b20: !!m.session.flags.b20_done, peace: !!m.session.flags.c10_peace, ch10: !!m.session.flags.ch10_done, seed: m.session.bag['myreshade-seed'], guest: m.session.guest }))`);
    if (!done.b18 || !done.b19 || !done.b20 || !done.peace || !done.ch10 || done.seed !== 1 || done.guest) throw new Error(`Chapter 10 did not finish cleanly: ${JSON.stringify(done)}`);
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
