/**
 * THE FIELD SCENE: hubs and overland maps (D-055), built from content. Walking (D-pad and keys,
 * tap-to-walk), entities (NPCs, objects, markers) shown by their `when` conditions, and every
 * story beat through the story-event runner: this scene contains no story. It is the runner's
 * StoryHost for field actions. Promoted from the prototype's OverworldScene (D-063).
 *
 * Maps switch in place (warp), so a story event keeps running across a map change.
 */
import Phaser from 'phaser';
import { audio } from '../../audio';
import { onQaSettleScene } from '../../platform/qa';
import { NATIVE_HEIGHT, NATIVE_WIDTH, TILE } from '../../config';
import { campaign, getMap, type Facing, type MapDef, type MapEntity, type Point, type ServiceKind } from '../../campaign';
import { input, type Action, type Direction } from '../../platform/input';
import { mapFrameIndex, type MapFrame } from '../../art/keys';
import { askDialogue, fadeTo, showDialogue, type DialogueLine, type ScreenRect } from '../../ui';
import { textOf } from '../text';
import { hudBus } from '../../hud/bus';
import { mapKey, objectArt } from '../art';
import { TerrainLayer } from '../terrainLayer';
import { drawsUnderHero, enteredLocation, findTapPath, locationAt } from '../field/locations';
import { DIR_VEC, dirToward, opposite, type Step } from '../field/path';
import { browserStorage, writeSave } from '../save';
import { heroArtId, partyMembers, placedEntity, restParty, session, type EntityPlace } from '../session';
import { evalCondition } from '../story/conditions';
import type { UiLine } from '../story/lines';
import { StoryRunner, findEvent, type FieldHost, type StoryHost, type TriggerEvent } from '../story/runner';
import { openBlacksmith } from './blacksmithMenu';
import { openItems, openParty, openPauseMenu, openSave } from './fieldMenu';
import { openGuide } from './guideMenu';
import { openRelearner } from './relearnerMenu';
import { CHAPTER_CARD_DONE, CUTSCENE_DONE, SceneKey } from './keys';

const STEP_MS = 170;
/** Art that draws under the hero (notes 16, 17): above the terrain layer (depth 0), below every y-sorted sprite (depth >= TILE). */
const UNDER_HERO_DEPTH = 1;
const TURN_MS = 90; // pause when turning in place from rest; a quick tap only turns

export interface FieldData {
  /** Back from a battle: runs that encounter's victory or defeat event on arrival. */
  battle?: { encounterId: string; outcome: 'victory' | 'defeat' | 'left' };
  /** Start on this map and spot (URL shortcut), instead of the session position. */
  map?: string;
  spot?: string;
  /** A new game: runs newGame and the start map's enterMap events. */
  newGame?: boolean;
}

interface EntityView {
  def: MapEntity;
  obj: Phaser.GameObjects.Sprite | Phaser.GameObjects.Image | null;
  x: number;
  y: number;
  facing: Facing;
  alt: boolean;
}

export class FieldScene extends Phaser.Scene implements StoryHost {
  private initData: FieldData = {};
  private map!: MapDef;
  private grid: string[][] = [];
  private terrain: TerrainLayer | null = null;
  private entities = new Map<string, EntityView>();

  private hero: Phaser.GameObjects.Sprite | null = null;
  private heroKey = '';
  /** Logical tile the hero occupies (or is walking onto). */
  private tx = 0;
  private ty = 0;
  private facing: Facing = 'down';
  private moving = false;
  private turnTimer = 0;
  private pendingTurn: Direction | null = null;
  private lastStepEnd = -1000;
  /** The tile the hero stepped from, so a step onto a location can tell an entry from a walk across it (notes 17, 28). */
  private fromTile: Point = { x: 0, y: 0 };

  private ui = false; // a dialogue, menu or story event has the controls
  private transitioning = false;
  /** A step's triggers are being looked up and run (onArrive): the hero holds still until they are done. */
  private arriving = false;
  /** True while a battle's victory or defeat event runs on arrival back from the battle. */
  private backFromBattle = false;
  private modal: ((a: Action) => void) | null = null;
  /** The NPC id whose interaction is running (null for anything else); a service they open speaks as them. */
  private talkingTo: string | null = null;
  /** The entity the player is talking to (its id), the scene's focus for lines nobody in particular speaks (D-194). */
  private talkingEntity: string | null = null;
  private pathQueue: Step[] = [];
  private tapInteract: Point | null = null;
  private runner!: StoryRunner;
  private ready: Promise<void> = Promise.resolve();
  private pendingEnter: string | null = null;
  private beat = 0;
  private playClock = 0;

  readonly field: FieldHost = {
    moveEntity: (id, path) => this.moveEntity(id, path),
    faceEntity: (id, f) => this.faceEntity(id, f),
    warp: (map, x, y, f) => this.warp(map, x, y, f),
    startBattle: (enc) => this.startBattle(enc),
    save: (slot) => this.saveTo(slot),
    openService: (k) => this.openService(k),
    playObjectAnim: (id, strips, ms) => this.playObjectAnim(id, strips, ms),
  };

  constructor() {
    super(SceneKey.Field);
  }

  init(data?: FieldData): void {
    this.initData = data ?? {};
  }

  create(): void {
    const data = this.initData;
    this.initData = {};
    this.sys.settings.data = {}; // Phaser keeps start() data; don't replay a result on a plain restart
    this.entities = new Map();
    this.resetFocus();
    this.pathQueue = [];
    this.tapInteract = null;
    this.ui = false;
    this.transitioning = false;
    this.arriving = false;
    this.backFromBattle = false;
    this.moving = false;
    this.modal = null;
    this.turnTimer = 0;
    this.pendingTurn = null;
    this.lastStepEnd = -1000;
    this.pendingEnter = null;
    this.terrain = null;
    this.hero = null; // the display list was cleared on the last shutdown
    input.releaseAll();
    this.runner = new StoryRunner(this);

    if (data.map && campaign().maps[data.map]) {
      const m = getMap(data.map);
      const spot = (data.spot && m.spots[data.spot]) || Object.values(m.spots)[0] || { x: 1, y: 1, facing: 'down' as Facing };
      session.position = { map: m.id, x: spot.x, y: spot.y, facing: spot.facing };
    }
    // A new game keeps the title music through the opening picture; the town's own music starts when the opening is over (D-152).
    this.loadMap(session.position.map, session.position.x, session.position.y, session.position.facing, !!data.newGame);

    const offPress = input.onPress((a) => this.onPress(a));
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => this.onTap(p));
    const offCard = hudBus.onCardTap((id) => {
      if (this.canAct && !this.moving) void this.lockUi(() => openPauseMenu(this.menuHost(), id));
    });
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      offCard();
      offPress();
      this.input.off('pointerdown');
    });

    // Idle animation: markers step in place, NPCs sway now and then; terrain animates.
    this.time.addEvent({ delay: 420, loop: true, callback: () => this.idle() });
    this.time.addEvent({ delay: 550, loop: true, callback: () => this.animateTiles() });
    onQaSettleScene(this, () => this.qaRest());

    this.cameras.main.fadeIn(250, 0, 0, 0);
    // Story lines wait for the fade-in; state changes (rest, flags, a warp) happen at once, so the
    // player never sees the party at the old spot after a defeat.
    this.ready = new Promise((res) => this.time.delayedCall(350, res));

    const arrival = data.battle;
    void (async () => {
      if (arrival) {
        // A practice fight left early (D-240) has no event: the party is back where it was.
        const outcome = arrival.outcome;
        if (outcome !== 'left') {
          this.backFromBattle = true;
          try {
            const ran = await this.fire({ on: outcome, encounter: arrival.encounterId });
            if (!ran && outcome === 'defeat') await this.defaultDefeat();
          } finally {
            this.backFromBattle = false;
          }
        }
      } else if (data.newGame) {
        await this.fire({ on: 'newGame' });
        if (this.map.music) audio.playMusic(this.map.music);
        await this.fire({ on: 'enterMap', map: this.map.id });
      } else {
        // A saved game being loaded (or a debug jump): its `load` events run first (D-381's Chapter 2 card), then the map's `enterMap`.
        await this.fire({ on: 'load' });
        await this.fire({ on: 'enterMap', map: this.map.id });
      }
    })();
  }

  update(time: number, delta: number): void {
    this.playClock += delta;
    if (this.playClock >= 1000) {
      session.playMs += this.playClock;
      this.playClock = 0;
    }
    this.updateCamera();
    if (!this.canAct || this.moving) return;

    const dir = input.heldDirection();
    if (dir) {
      this.pendingTurn = null;
      this.pathQueue = [];
      this.tapInteract = null;
      if (dir !== this.facing) {
        const continuous = time - this.lastStepEnd < 60;
        this.setFacing(dir);
        this.turnTimer = continuous ? 0 : TURN_MS;
        if (!continuous) return;
      }
      if (this.turnTimer > 0) {
        this.turnTimer -= delta;
        return;
      }
      this.tryStep(dir);
      return;
    }
    this.turnTimer = 0;
    if (this.pendingTurn) {
      const t = this.pendingTurn;
      this.pendingTurn = null;
      this.pathQueue = [];
      if (t !== this.facing) this.setFacing(t);
      return;
    }
    if (this.pathQueue.length) {
      const next = this.pathQueue.shift()!;
      if (!this.tryStep(next.dir)) this.pathQueue = [];
      return;
    }
    if (this.tapInteract) {
      const t = this.tapInteract;
      this.tapInteract = null;
      const d = dirToward({ x: this.tx, y: this.ty }, t);
      if (d) {
        this.setFacing(d);
        void this.interact(t.x, t.y);
      }
    }
  }

  // ---------------------------------------------------------------- map and entities

  /** Build (or rebuild, for a warp) the map, its entities and the hero. */
  private loadMap(mapId: string, x: number, y: number, facing: Facing, keepMusic = false): void {
    this.map = getMap(mapId);
    if (this.map.music && !keepMusic) audio.playMusic(this.map.music);
    session.position = { map: mapId, x, y, facing };
    this.grid = this.effectiveTiles();
    this.buildTerrain();

    for (const v of this.entities.values()) v.obj?.destroy();
    this.entities = new Map();
    for (const def of this.map.entities) {
      const left = placedEntity(session, this.map.id, def.id); // where a story event left it on an earlier visit (Q-4)
      this.entities.set(def.id, { def, obj: null, x: left?.x ?? def.at.x, y: left?.y ?? def.at.y, facing: left?.facing ?? def.facing, alt: false });
    }
    this.refreshEntities(false);

    this.tx = x;
    this.ty = y;
    this.fromTile = { x, y };
    this.facing = facing;
    const leader = partyMembers()[0];
    this.heroKey = mapKey(heroArtId(leader.id));
    if (!this.hero) this.hero = this.add.sprite(0, 0, this.heroKey, mapFrameIndex(this.frameName(facing, 0))).setOrigin(0.5, 1);
    else this.hero.setTexture(this.heroKey, mapFrameIndex(this.frameName(facing, 0)));
    this.heroSprite.setPosition(x * TILE + TILE / 2, y * TILE + TILE);
    this.cameras.main.setBounds(0, 0, this.map.width * TILE, this.map.height * TILE);
    this.updateCamera();
    hudBus.set({ mode: 'overworld', title: this.map.name || campaign().manifest.panelTitle });
  }

  /** Base tiles with every patch whose condition holds applied in order (hub stages, D-055). */
  private effectiveTiles(): string[][] {
    const g = this.map.tiles.map((row) => [...row]);
    for (const p of this.map.patches) {
      if (!evalCondition(p.when, session)) continue;
      p.tiles.forEach((row, dy) => row.forEach((t, dx) => (g[p.at.y + dy][p.at.x + dx] = t)));
    }
    return g;
  }

  /** (Re)build the terrain layer from the current grid: variants, edges against the neighbours, water frames. */
  private buildTerrain(): void {
    this.terrain?.destroy();
    this.terrain = new TerrainLayer(this, this.grid, TILE, 0, 'terrain-field');
  }

  private animateTiles(): void {
    this.terrain?.step();
  }

  /** Show, hide or create entities by their `when` conditions; patch tiles that changed. */
  private refreshEntities(animate: boolean): void {
    for (const v of this.entities.values()) {
      const show = !v.def.when || evalCondition(v.def.when, session);
      if (show && !v.obj) {
        v.obj = this.makeEntityObject(v);
        if (animate) {
          v.obj.setAlpha(0);
          this.tweens.add({ targets: v.obj, alpha: 1, duration: 500 });
        }
      } else if (!show && v.obj) {
        v.obj.destroy();
        v.obj = null;
      }
    }
  }

  private makeEntityObject(v: EntityView): Phaser.GameObjects.Sprite | Phaser.GameObjects.Image {
    const px = v.x * TILE + TILE / 2;
    const py = v.y * TILE + TILE;
    if (v.def.kind === 'spot') return this.add.image(px, py, '__WHITE').setVisible(false); // an invisible examine spot
    if (v.def.kind === 'object') {
      const key = objectArt(v.def.art).key;
      // an object sheet with several frames (Kareth's pike with its crows) is a sprite the idle beat steps through
      if (this.textures.get(key).frameTotal > 2) return this.add.sprite(px, py, key, 0).setOrigin(0.5, 1).setDepth(this.entityDepth(v, py));
      const img = this.add.image(px, py, objectArt(v.def.art).key).setOrigin(0.5, 1);
      return img.setDepth(this.entityDepth(v, img.y));
    }
    if (v.def.pose === 'lying') {
      // On its side, centred in its square (note 54), like the original's knocked-out sprites (setAngle(90)).
      const lying = this.add.sprite(px, py - TILE / 2, mapKey(v.def.art), mapFrameIndex(this.frameName(v.facing, 0))).setOrigin(0.5, 0.5).setAngle(90);
      return lying.setDepth(this.entityDepth(v, py));
    }
    const spr = this.add.sprite(px, py, mapKey(v.def.art), mapFrameIndex(this.frameName(v.facing, 0))).setOrigin(0.5, 1);
    return spr.setDepth(this.entityDepth(v, spr.y));
  }

  /** Depth of an entity's art at screen row `y`: y-sorted with the hero, unless it draws under the hero (a location's art, or art you can walk over). */
  private entityDepth(v: EntityView, y: number): number {
    return drawsUnderHero(this.map, { solid: v.def.solid, at: { x: v.x, y: v.y } }) ? UNDER_HERO_DEPTH : y;
  }

  private idle(): void {
    this.beat++;
    let i = 0;
    for (const v of this.entities.values()) {
      i++;
      if (!(v.obj instanceof Phaser.GameObjects.Sprite)) continue;
      if (v.def.kind === 'object') {
        const n = this.textures.get(v.obj.texture.key).frameTotal - 1; // the base frame is not one of the sheet's
        v.obj.setFrame((this.beat + i) % n);
        continue;
      }
      if (v.def.idle === 'step') v.obj.setFrame(mapFrameIndex(((this.beat + i) & 1 ? 'down1' : 'down0') as MapFrame));
      else if (v.def.idle === 'sway' && this.beat % 4 === 0 && !this.ui) {
        v.alt = !v.alt;
        v.obj.setFrame(mapFrameIndex(this.frameName(v.facing, v.alt ? 1 : 0)));
      }
    }
  }

  /** QA only (src/platform/qa.ts): every idle sprite on its first idle frame and the tile shimmer on its first frame. */
  private qaRest(): void {
    this.beat = 0;
    let i = 0;
    for (const v of this.entities.values()) {
      i++;
      if (!(v.obj instanceof Phaser.GameObjects.Sprite)) continue;
      if (v.def.kind === 'object') {
        v.obj.setFrame(0);
        continue;
      }
      v.alt = false;
      if (v.def.idle === 'step') v.obj.setFrame(mapFrameIndex((i & 1 ? 'down1' : 'down0') as MapFrame));
      else if (v.def.idle === 'sway') v.obj.setFrame(mapFrameIndex(this.frameName(v.facing, 0)));
    }
    this.terrain?.rest();
  }

  private entityAt(x: number, y: number): EntityView | null {
    for (const v of this.entities.values()) if (v.obj && v.x === x && v.y === y) return v;
    return null;
  }

  private blockedTile(x: number, y: number): boolean {
    if (x < 0 || y < 0 || x >= this.map.width || y >= this.map.height) return true;
    if (locationAt(this.map, x, y)) return false; // a location's squares can all be stood on, whatever is under them
    const c = campaign();
    const kind = c.terrain[this.grid[y][x]]?.kind;
    const cost = kind === undefined ? Infinity : (c.movement.cost[c.movement.fieldMoveType]?.[kind] ?? Infinity);
    if (!Number.isFinite(cost)) return true;
    const e = this.entityAt(x, y);
    if (e && e.def.solid) return true;
    for (const v of this.entities.values()) if (v.obj && v.def.solid && v.def.footprint?.some((f) => v.x + f.dx === x && v.y + f.dy === y)) return true; // a wide or tall solid object's other squares
    return false;
  }

  // ---------------------------------------------------------------- hero movement

  private frameName(dir: Facing, n: 0 | 1): MapFrame {
    return `${dir}${n}` as MapFrame;
  }

  private get heroSprite(): Phaser.GameObjects.Sprite {
    if (!this.hero) throw new Error('field: no hero sprite');
    return this.hero;
  }

  private setFacing(dir: Facing): void {
    this.facing = dir;
    this.heroSprite.setFrame(mapFrameIndex(this.frameName(dir, 0)));
  }

  private get canAct(): boolean {
    return !this.ui && !this.transitioning && !this.runner.running && !this.arriving;
  }

  /** Face `dir` and walk one tile if it is free. */
  private tryStep(dir: Facing): boolean {
    this.setFacing(dir);
    const nx = this.tx + DIR_VEC[dir].x;
    const ny = this.ty + DIR_VEC[dir].y;
    if (this.blockedTile(nx, ny)) return false;
    this.fromTile = { x: this.tx, y: this.ty };
    this.tx = nx;
    this.ty = ny;
    this.moving = true;
    this.heroSprite.setFrame(mapFrameIndex(this.frameName(dir, 1)));
    this.time.delayedCall(STEP_MS * 0.55, () => {
      if (this.moving) this.heroSprite.setFrame(mapFrameIndex(this.frameName(dir, 0)));
    });
    this.tweens.add({
      targets: this.heroSprite,
      x: nx * TILE + TILE / 2,
      y: ny * TILE + TILE,
      duration: STEP_MS,
      ease: 'Linear',
      onComplete: () => {
        this.moving = false;
        this.lastStepEnd = this.time.now;
        this.heroSprite.setFrame(mapFrameIndex(this.frameName(dir, 0)));
        this.syncPosition();
        void this.onArrive();
      },
    });
    return true;
  }

  /**
   * After a step: step triggers on the tile, then the location it entered (once, however many of its squares are walked), then approach triggers for
   * adjacent entities. The hero holds still until all of it has run (`arriving`): a key held down must not carry them on a square while a trigger is
   * still being looked up, or the trigger would read the next square.
   */
  private async onArrive(): Promise<void> {
    this.arriving = true;
    try {
      const mapId = this.map.id;
      const here = { x: this.tx, y: this.ty };
      const entered = enteredLocation(this.map, this.fromTile, here);
      if (await this.fire({ on: 'step', map: mapId, x: here.x, y: here.y })) return;
      // Walking onto a location (any square of it) starts it, once per entry; there is no button to press (notes 17, 28).
      if (entered) {
        this.pathQueue = [];
        this.tapInteract = null;
        if (await this.fire({ on: 'enter', map: mapId, location: entered.id })) return;
      }
      for (const v of this.entities.values()) {
        if (!v.obj || Math.abs(v.x - here.x) + Math.abs(v.y - here.y) !== 1) continue;
        const e: TriggerEvent = { on: 'approach', map: mapId, entity: v.def.id };
        if (!findEvent(e)) continue;
        const d = dirToward(here, v);
        if (d) this.setFacing(d);
        this.pathQueue = [];
        this.tapInteract = null;
        await this.fire(e);
        return;
      }
    } finally {
      this.arriving = false;
    }
  }

  private updateCamera(): void {
    if (!this.hero) return;
    const hero = this.hero;
    const cam = this.cameras.main;
    const maxX = Math.max(0, this.map.width * TILE - NATIVE_WIDTH);
    const maxY = Math.max(0, this.map.height * TILE - NATIVE_HEIGHT);
    const hx = hero.x - NATIVE_WIDTH / 2;
    const hy = hero.y - TILE / 2 - NATIVE_HEIGHT / 2;
    // A scene's speaker pulls the camera off the hero (`camFocus`: where it looks and how far it has moved from the hero, 0 to 1).
    const f = this.camFocus;
    const sx = Phaser.Math.Clamp(Math.round(hx + (f.x - NATIVE_WIDTH / 2 - hx) * f.w), 0, maxX);
    const sy = Phaser.Math.Clamp(Math.round(hy + (f.y - NATIVE_HEIGHT / 2 - hy) * f.w), 0, maxY);
    cam.setScroll(sx, sy);
    hero.setDepth(hero.y + 0.5); // wins a tie with art on its own row, so no art ever draws over the hero beside it
  }

  syncPosition(): void {
    session.position = { map: this.map.id, x: this.tx, y: this.ty, facing: this.facing };
  }

  // ---------------------------------------------------------------- input

  private onPress(a: Action): void {
    if (this.modal) {
      this.modal(a);
      return;
    }
    if ((a === 'up' || a === 'down' || a === 'left' || a === 'right') && this.canAct) {
      if (!this.moving) this.pendingTurn = a;
      return;
    }
    if (!this.canAct) return;
    // The menu key opens the field menu; so does Escape (cancel) with nothing open, as in the original (note 44).
    if (a === 'menu' || a === 'cancel') void this.lockUi(() => openPauseMenu(this.menuHost()));
    else if (a === 'confirm' && !this.moving) {
      const d = DIR_VEC[this.facing];
      void this.interact(this.tx + d.x, this.ty + d.y);
    }
  }

  private onTap(p: Phaser.Input.Pointer): void {
    if (!this.canAct) return;
    const w = this.cameras.main.getWorldPoint(p.x, p.y);
    const x = Math.floor(w.x / TILE);
    const y = Math.floor(w.y / TILE);
    if (x < 0 || y < 0 || x >= this.map.width || y >= this.map.height) return;
    if (x === this.tx && y === this.ty) return;

    const marker = this.add.rectangle(x * TILE + TILE / 2, y * TILE + TILE / 2, TILE - 2, TILE - 2).setStrokeStyle(1, 0xffffff).setDepth(900);
    this.tweens.add({ targets: marker, alpha: 0, scale: 0.6, duration: 350, onComplete: () => marker.destroy() });

    const passable = (px: number, py: number) => !this.blockedTile(px, py);
    const live = (l: { id: string }) => !!findEvent({ on: 'enter', map: this.map.id, location: l.id });
    const from = { x: this.tx, y: this.ty };
    if (this.entityAt(x, y) && !locationAt(this.map, x, y)) {
      if (Math.abs(x - this.tx) + Math.abs(y - this.ty) === 1) {
        this.pathQueue = [];
        this.tapInteract = { x, y };
        return;
      }
      const path = findTapPath(this.map, from, { x, y }, (px, py) => Math.abs(px - x) + Math.abs(py - y) === 1, passable, live);
      if (path) {
        this.pathQueue = path;
        this.tapInteract = { x, y };
      }
      return;
    }
    if (this.blockedTile(x, y)) return;
    const path = findTapPath(this.map, from, { x, y }, (px, py) => px === x && py === y, passable, live);
    if (path) {
      this.pathQueue = path;
      this.tapInteract = null;
    }
  }

  private async interact(x: number, y: number): Promise<void> {
    const v = this.entityAt(x, y);
    if (!v) return;
    this.pathQueue = [];
    // The NPC who is talking: a service they open (the blacksmith, the relearner) speaks in their voice.
    this.talkingTo = v.def.kind === 'npc' ? (v.def.npc ?? null) : null;
    this.talkingEntity = v.def.id;
    // Every NPC turns to face the hero when talked to (note 45), unless it says not to or is lying down.
    if (v.def.kind === 'npc' && v.def.faceOnTalk !== false && v.def.pose !== 'lying') this.faceEntity(v.def.id, 'player');
    try {
      await this.fire({ on: 'interact', map: this.map.id, entity: v.def.id });
    } finally {
      this.talkingTo = null;
      this.talkingEntity = null;
    }
  }

  // ---------------------------------------------------------------- story host

  /** Fire a trigger through the runner, with the controls locked while it runs. */
  private async fire(e: TriggerEvent): Promise<boolean> {
    if (this.transitioning) return false;
    const ran = await this.runner.fire(e);
    if (ran && this.scene.isActive()) await this.releaseFocus(); // the scene is over: the camera goes back to the hero
    // A warp to another map during an event queues that map's enterMap for afterwards.
    if (this.pendingEnter && !this.transitioning) {
      const m = this.pendingEnter;
      this.pendingEnter = null;
      await this.runner.fire({ on: 'enterMap', map: m });
    }
    return ran;
  }

  /** Runs a UI flow with the field locked. */
  private async lockUi<T>(fn: () => Promise<T>): Promise<T> {
    this.ui = true;
    try {
      return await fn();
    } finally {
      this.ui = false;
    }
  }

  /**
   * Where the speaker is on screen, so the box never covers them (D-194). A named speaker is found among the map's entities (by npc or entity id);
   * a hero is the party's sprite; anyone else (a narrator, a sign) falls back to the entity being talked to, then to the party.
   */
  private dialogueFocus = (line: DialogueLine): ScreenRect | null => {
    const who = line.who;
    const named = who ? this.speakerEntity(who) : undefined;
    const talked = this.talkingEntity ? this.entities.get(this.talkingEntity) : undefined;
    const isHero = !!who && !!campaign().heroes[who] && !named;
    const sprite = isHero ? this.hero : (named?.obj ?? talked?.obj ?? this.hero);
    if (!sprite) return null;
    const b = sprite.getBounds();
    const cam = this.cameras.main;
    return { x: b.x - cam.scrollX, y: b.y - cam.scrollY, w: b.width, h: b.height };
  };

  /** Where the camera looks during a scene (world pixels), and how far it has moved off the hero (0 = on the hero, 1 = on this point). */
  private camFocus = { x: 0, y: 0, w: 0 };
  private camTween: Phaser.Tweens.Tween | null = null;

  /**
   * The map character a speaker names (by npc or entity id). Several can share a name (the North and East guards both speak as
   * `guard`, playtest B1): the one being talked to wins, then the one nearest the hero.
   */
  private speakerEntity(who: string): EntityView | undefined {
    const matches = [...this.entities.values()].filter((e) => e.obj?.visible && (e.def.npc === who || e.def.id === who));
    if (matches.length <= 1) return matches[0];
    const talked = this.talkingEntity ? this.entities.get(this.talkingEntity) : undefined;
    if (talked && matches.includes(talked)) return talked;
    const h = this.hero ?? this.heroSprite;
    const dist = (e: EntityView) => (e.obj ? Math.hypot(e.obj.x - h.x, e.obj.y - h.y) : Infinity);
    return matches.reduce((a, b) => (dist(b) < dist(a) ? b : a));
  }

  /** The world point (the middle of the sprite) of a line's speaker: an NPC on the map, or the hero for a hero, a narrator and anyone not on the map. */
  private speakerPoint(who: string | undefined): Point {
    const named = who ? this.speakerEntity(who) : undefined;
    // an NPC standing on the map wins over a hero of the same id (Sombra is both: her library entity, and the guest hero)
    const sprite = !who ? this.hero : (named?.obj ?? this.hero);
    const s = sprite ?? this.heroSprite;
    return { x: s.x, y: s.y - TILE / 2 };
  }

  /** Glide the camera to centre on a speaker (every scene line does, notes 46, 55). Back and forth between speakers; never a jump. Resolves when it is there. */
  private focusOn(who: string | undefined): Promise<void> {
    const p = this.speakerPoint(who);
    const f = this.camFocus;
    if (f.w === 0) {
      const hp = this.speakerPoint(undefined);
      f.x = hp.x;
      f.y = hp.y;
    }
    if (f.w === 1 && Math.round(f.x) === Math.round(p.x) && Math.round(f.y) === Math.round(p.y)) return Promise.resolve();
    return this.glideFocus({ x: p.x, y: p.y, w: 1 });
  }

  /** Give the camera back to the hero (a scene is over), gliding. */
  private releaseFocus(): Promise<void> {
    if (this.camFocus.w === 0) return Promise.resolve();
    return this.glideFocus({ w: 0 });
  }

  private glideFocus(to: { x?: number; y?: number; w: number }): Promise<void> {
    this.camTween?.stop();
    const f = this.camFocus;
    return new Promise<void>((res) => {
      this.camTween = this.tweens.add({
        targets: f,
        ...to,
        duration: 260,
        ease: 'Sine.easeInOut',
        onComplete: () => {
          this.camTween = null;
          res();
        },
        onStop: () => res(),
      });
    });
  }

  /** The camera is on the hero again at once (a warp or a new map). */
  private resetFocus(): void {
    this.camTween?.stop();
    this.camTween = null;
    this.camFocus = { x: 0, y: 0, w: 0 };
  }

  async say(lines: UiLine[]): Promise<void> {
    await this.ready;
    if (!this.scene.isActive()) return;
    // A run of lines by one speaker is one box; each new speaker gets the camera first.
    const runs: UiLine[][] = [];
    for (const l of lines) {
      const last = runs[runs.length - 1];
      if (last && (last[0].focus ?? last[0].who) === (l.focus ?? l.who) && last[0].who === l.who) last.push(l);
      else runs.push([l]);
    }
    await this.lockUi(async () => {
      for (const run of runs) {
        await this.focusOn(run[0].focus ?? run[0].who);
        if (this.scene.isActive()) await showDialogue(this, run, { focus: this.dialogueFocus });
      }
    });
  }

  async ask(line: UiLine, choices: string[]): Promise<number> {
    await this.ready;
    // D-060: the question is asked in the dialogue box, with a choice menu above its corner.
    return this.lockUi(async () => {
      await this.focusOn(line.focus ?? line.who);
      return askDialogue(this, line, choices, {}, { focus: this.dialogueFocus });
    });
  }

  wait(ms: number): Promise<void> {
    return new Promise((res) => this.time.delayedCall(ms, res));
  }

  refresh(): void {
    const tiles = this.effectiveTiles();
    let changed = false;
    tiles.forEach((row, y) =>
      row.forEach((t, x) => {
        if (this.grid[y][x] !== t) {
          this.grid[y][x] = t;
          changed = true;
        }
      }),
    );
    if (changed) this.buildTerrain(); // a patch changes its neighbours' edges too, so the whole layer is composed again
    const leaderKey = mapKey(heroArtId(partyMembers()[0].id)); // a story `setHeroArt` may have changed the leader's art
    if (leaderKey !== this.heroKey) {
      this.heroKey = leaderKey;
      this.hero?.setTexture(leaderKey, mapFrameIndex(this.frameName(this.facing, 0)));
    }
    this.refreshEntities(true);
  }

  illustration(id: string): Promise<void> {
    return new Promise((resolve) => {
      this.game.events.once(CUTSCENE_DONE, () => {
        this.scene.resume();
        resolve();
      });
      this.scene.pause();
      this.scene.launch(SceneKey.Cutscene, { id });
    });
  }

  /** The chapter card (D-303): over the field, white on black, then back to it. */
  chapterCard(card: { title: string; levelCap: number }): Promise<void> {
    return new Promise((resolve) => {
      this.game.events.once(CHAPTER_CARD_DONE, () => {
        this.scene.resume();
        resolve();
      });
      this.scene.pause();
      this.scene.launch(SceneKey.ChapterCard, card);
    });
  }

  /** The end of the game (D-132): fade out, then the credits scene takes over and returns to the title. */
  ending(): Promise<void> {
    return new Promise((resolve) => {
      this.cameras.main.fadeOut(900, 0, 0, 0);
      this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => {
        this.scene.start(SceneKey.Credits);
        resolve();
      });
    });
  }

  private moveEntity(id: string, path: Point[]): Promise<EntityPlace | void> {
    const v = this.entities.get(id);
    if (!v) return Promise.resolve();
    return new Promise((resolve) => {
      const stepTo = (i: number) => {
        if (i >= path.length || !this.scene.isActive()) {
          if (v.obj instanceof Phaser.GameObjects.Sprite) v.obj.setFrame(mapFrameIndex(this.frameName(v.facing, 0)));
          return resolve({ x: v.x, y: v.y, facing: v.facing });
        }
        const p = path[i];
        v.facing = dirToward(v, p) ?? v.facing;
        v.x = p.x;
        v.y = p.y;
        if (!v.obj) return stepTo(i + 1);
        if (v.obj instanceof Phaser.GameObjects.Sprite) v.obj.setFrame(mapFrameIndex(this.frameName(v.facing, (i & 1) as 0 | 1)));
        this.tweens.add({
          targets: v.obj,
          x: p.x * TILE + TILE / 2,
          y: p.y * TILE + TILE,
          duration: STEP_MS,
          onUpdate: () => v.obj?.setDepth(this.entityDepth(v, v.obj.y)),
          onComplete: () => stepTo(i + 1),
        });
      };
      stepTo(0);
    });
  }

  /**
   * The `objectAnim` action: the strips (multi-frame object sheets) play together over the entity's square, anchored like the object itself, one frame
   * every `ms`. The entity's own art is hidden while they play and stays hidden after: the story takes it off the map with a flag.
   */
  private playObjectAnim(id: string, strips: string[], ms = 150): Promise<void> {
    const v = this.entities.get(id);
    if (!v || !v.obj) return Promise.resolve();
    v.obj.setVisible(false);
    const px = v.x * TILE + TILE / 2;
    const py = v.y * TILE + TILE;
    const sprites = strips.map((s, i) => this.add.sprite(px, py, objectArt(s).key, 0).setOrigin(0.5, 1).setDepth(this.entityDepth(v, py) + i * 0.01));
    const frames = Math.max(...sprites.map((sp) => this.textures.get(sp.texture.key).frameTotal - 1));
    return new Promise((resolve) => {
      let f = 0;
      const next = () => {
        f++;
        if (f >= frames || !this.scene.isActive()) {
          sprites.forEach((sp) => sp.destroy());
          return resolve();
        }
        sprites.forEach((sp) => sp.setFrame(Math.min(f, this.textures.get(sp.texture.key).frameTotal - 2)));
        this.time.delayedCall(ms, next);
      };
      this.time.delayedCall(ms, next);
    });
  }

  private faceEntity(id: string, f: Facing | 'player'): void {
    const v = this.entities.get(id);
    if (!v) return;
    v.facing = f === 'player' ? (dirToward(v, { x: this.tx, y: this.ty }) ?? opposite[this.facing]) : f;
    if (v.obj instanceof Phaser.GameObjects.Sprite) v.obj.setFrame(mapFrameIndex(this.frameName(v.facing, 0)));
  }

  private async warp(mapId: string, x: number, y: number, facing?: Facing): Promise<void> {
    const f = facing ?? this.facing;
    const cam = this.cameras.main;
    const sameMap = mapId === this.map.id;
    // During the arrival fade a same-map warp is instant; straight back from a battle, so is a warp to another map, so the screen goes
    // from the battle to where the story takes the party, never showing the map the battle started from in between (playtest B3).
    const instant = cam.fadeEffect.isRunning && (sameMap || this.backFromBattle);
    if (instant) {
      this.resetFocus();
      if (sameMap) this.placeHero(x, y, f);
      else {
        this.loadMap(mapId, x, y, f);
        this.pendingEnter = mapId;
        cam.fadeIn(250, 0, 0, 0);
      }
      return;
    }
    await new Promise<void>((res) => {
      cam.fadeOut(sameMap ? 150 : 250, 0, 0, 0);
      cam.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => res());
    });
    this.resetFocus();
    if (sameMap) this.placeHero(x, y, f);
    else {
      audio.playSfx('door');
      this.loadMap(mapId, x, y, f);
      this.pendingEnter = mapId;
    }
    cam.fadeIn(sameMap ? 150 : 250, 0, 0, 0);
  }

  private placeHero(x: number, y: number, f: Facing): void {
    this.tx = x;
    this.ty = y;
    this.fromTile = { x, y };
    this.pathQueue = [];
    this.tapInteract = null;
    this.heroSprite.setPosition(x * TILE + TILE / 2, y * TILE + TILE);
    this.setFacing(f);
    this.syncPosition();
    this.updateCamera();
  }

  private startBattle(encounterId: string): void {
    if (this.transitioning) return;
    this.transitioning = true;
    this.pathQueue = [];
    this.tapInteract = null;
    this.syncPosition();
    const cam = this.cameras.main;
    cam.flash(90, 255, 255, 255);
    this.time.delayedCall(180, () => cam.flash(90, 255, 255, 255));
    this.time.delayedCall(380, () => fadeTo(this, SceneKey.Battle, { encounterId }, 300));
  }

  private async saveTo(slot?: number): Promise<void> {
    this.syncPosition();
    if (slot !== undefined) {
      writeSave(browserStorage(), session, campaign(), slot);
      return;
    }
    await this.lockUi(() => new Promise<void>((res) => openSave(this.menuHost(), res)));
  }

  private async openService(kind: ServiceKind): Promise<void> {
    if (kind === 'save') return this.saveTo();
    if (kind === 'rest') {
      restParty();
      return this.say([{ text: textOf('field.rest') }]);
    }
    await this.ready;
    if (!this.scene.isActive()) return;
    // The NPC menus' own screens (Hrothgar's and Sombra's): the same Party and Inventory as the field menu, and the Combat Guide.
    if (kind === 'party' || kind === 'inventory' || kind === 'guide' || kind === 'guide-general' || kind === 'guide-heroes') {
      const mh = this.menuHost();
      return this.lockUi(
        () =>
          new Promise<void>((res) => {
            const back = () => {
              mh.setModal(null);
              res();
            };
            if (kind === 'party') openParty(mh, back);
            else if (kind === 'inventory') openItems(mh, back);
            else openGuide(mh, kind === 'guide-general' ? 'general' : kind === 'guide-heroes' ? 'heroes' : 'both', back);
          }),
      );
    }
    const host = { scene: this as Phaser.Scene, npc: this.talkingTo };
    await this.lockUi(() => (kind === 'blacksmith' ? openBlacksmith(host) : openRelearner(host)));
  }

  /** No defeat event for this encounter: rest and wake at the manifest's defeat spot (D-050). */
  private async defaultDefeat(): Promise<void> {
    const c = campaign();
    const spot = c.maps[c.manifest.defeatSpot.map].spots[c.manifest.defeatSpot.spot];
    restParty();
    await this.warp(c.manifest.defeatSpot.map, spot.x, spot.y, spot.facing);
  }

  private menuHost() {
    return {
      scene: this as Phaser.Scene,
      setModal: (fn: ((a: string) => void) | null) => {
        this.modal = fn as ((a: Action) => void) | null;
      },
      syncPosition: () => this.syncPosition(),
      openRelearner: () => openRelearner({ scene: this as Phaser.Scene, npc: null }),
    };
  }
}

