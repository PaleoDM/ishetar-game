/**
 * THE BATTLE SCENE: the grid battle on the rules engine (D-043 to D-054), with Shining Force-style
 * cutaways (D-009) and every message through the one box (D-060, D-061). Promoted from the
 * prototype (D-063) and rebuilt to read everything from content: units from the session's party,
 * the map and waves from the encounter, art through the catalog, story beats from battle events.
 */
import Phaser from 'phaser';
import { onQaSettle, onQaSettleScene } from '../../platform/qa';
import { audio } from '../../audio';
import { NATIVE_HEIGHT, NATIVE_WIDTH, TILE } from '../../config';
import { HOTKEY_LETTER, input, type Action as InputAction, type Direction, type Hotkey } from '../../platform/input';
import { UiKey, mapFrameIndex, type MapFrame } from '../../art/keys';
import { FONT_LINE_H } from '../../art/font';
import { Menu, PixelText, UI_DEPTH, UiColor, UiWindow, addText, addWindow, askDialogue, fadeTo, showDialogue, type DialogueLine, type MenuItem, type MenuOptions, type ScreenRect } from '../../ui';
import { hudBus } from '../../hud/bus';
import { campaign, getAbility, getCondition, getItem, getZone, isUntilBroken, xpToNext, type AbilityDef, type StageMove } from '../../campaign';
import { abilityCard } from '../ui/abilityText';
import { AbilityCard } from '../ui/AbilityCard';
import {
  checkOutcome,
  chooseAction,
  concludeBattle,
  createBattle,
  createRng,
  defeatTag,
  findPath,
  gateError,
  isAhead,
  atLevelCap,
  landAt,
  moveUnit,
  previewAbility,
  canStillMove,
  reachableTiles,
  resolveAction,
  spawnWave,
  startNextTurn,
  takeWaveReports,
  validTargets,
  type ActionResult,
  type AiChoice,
  type BattleState,
  type Point,
  type Rng,
  type TargetResult,
  type TurnEvent,
  type Unit,
} from '../../rules';
import { conditionIconKey, faceKey, mapKey, overlayKey, unitArt } from '../art';
import { TerrainLayer } from '../terrainLayer';
import { battleParams, type BattleParams } from '../battle/params';
import { devWinEnabled, forceVictory } from '../battle/devWin';
import { cutawayFor, playCutaway } from '../battle/cutawayBridge';
import { BattleLog } from '../battle/log';
import { fit, levelUpLines as levelUpText, messagesFor, targetLines, wrapLines, xpLines } from '../battle/messages';
import { addPlayTime, applyHeroProgress, battleParty, partyMembers, session } from '../session';
import { CHARS_PER_TICK, settings } from '../settings';
import { textOf } from '../text';
import type { UiLine } from '../story/lines';
import { heroInfoLine } from '../battle/infoLine';
import { StoryRunner, type StoryHost, type TriggerEvent } from '../story/runner';
import { SETTINGS_MENU_WIDTH, openSettingsMenu } from './settingsMenu';
import { CUTSCENE_DONE, SceneKey } from './keys';
import type { FieldData } from './FieldScene';

/** Keyboard players see each battle hotkey beside its menu entry; phones (the touch layout) don't. */
const keyboardHints = (): boolean => typeof document !== 'undefined' && !document.body.classList.contains('touch');

const GRID_Y = 0; // the grid starts at the top of the screen
const INFO_Y = 192; // bottom area (32px): info line, then help line
const VIEW_H = INFO_Y; // the part of the screen the grid is seen through (256x192: 10 2/3 x 8 tiles)
const HALF = TILE / 2;
const FLYER_LIFT = 4;
/** The map height the text box leaves clear when it sits along the bottom (its top edge is at 168 of the 192 the grid shows): what a scene centres a speaker in. */
const CLEAR_H = 168;

interface BattleData {
  encounterId?: string;
}

interface UnitView {
  unit: Unit;
  sprite: Phaser.GameObjects.Sprite;
  facing: Direction;
  /** HP shown (lags the real value until a cutaway/float has played). */
  hp: number;
  maxHp: number;
  moving: boolean;
  icons: Phaser.GameObjects.GameObject[];
}

/** How far a finger or the mouse moves, in screen pixels, before a press becomes a drag that pans the map (notes 49, 51). */
const DRAG_PX = 4;

type Mode = 'busy' | 'menu' | 'move' | 'aim' | 'itemTarget' | 'look';


const tilePx = (x: number) => x * TILE;
const tilePy = (y: number) => GRID_Y + y * TILE;

/** How long the cursor and camera stay on an enemy that holds its ground and does nothing (D-257). */
const HOLD_VISIT_MS = 500;

/** The hero's battle menu. `settings` is D-255's; `leave` is the practice fight's only (D-240); `autowin` is dev mode's (Q-32). */
type CommandId = 'move' | 'ability' | 'item' | 'wait' | 'look' | 'settings' | 'leave' | 'autowin';

export class BattleScene extends Phaser.Scene implements StoryHost {
  private params!: BattleParams;
  private encounterId = '';
  private state!: BattleState;
  private rng!: Rng;
  private log = new BattleLog();
  private alive = false;
  private ended = false;
  /** The practice fight's Leave was taken (D-240): the battle ends where it stands, the XP earned kept. */
  private leaving = false;

  private views = new Map<string, UnitView>();
  private terrain!: TerrainLayer;
  private beat = 0;
  private zoneGfx: Phaser.GameObjects.Image[] = [];
  private runner!: StoryRunner;
  readonly battle = {
    spawnWave: (wave: string) => this.storySpawnWave(wave),
    defeatTag: (tag: string) => this.storyDefeatTag(tag),
    appear: (tag: string, ms?: number, frame?: boolean) => this.storyAppear(tag, ms, frame),
    stage: (moves: StageMove[]) => this.storyStage(moves),
  };
  /** Enemies not on the map yet (an encounter enemy's `offstage`): drawn only once a story `appear` brings their tag in. */
  private offstage = new Set<string>();
  /** The encounter's music is waiting for the first `appear` (`musicOnAppear`). */
  private musicWaiting = false;
  /** Scenery by name (a prop's id, else its art id), for `stage` actions. */
  private propSprites = new Map<string, Phaser.GameObjects.Sprite>();
  /** The camera's glide: where it is heading, and how to finish it at once. */
  private camGoal: Point | null = null;
  private camTween: Phaser.Tweens.Tween | null = null;
  private camDone: (() => void) | null = null;

  private overlay!: Phaser.GameObjects.Graphics;
  private hpGfx!: Phaser.GameObjects.Graphics;
  private cursor!: Phaser.GameObjects.Sprite;
  private cur: Point = { x: 0, y: 0 };
  private cursorFrame = 0;

  private infoLeft!: PixelText;
  private infoRight!: PixelText;
  private infoIcons: Phaser.GameObjects.GameObject[] = [];
  private helpShown = '';
  private debugBox: Phaser.GameObjects.Container | null = null;
  private helpTxt!: PixelText;
  /** Ignore all input (cutaways are showing, or just ended). */
  private inputLocked = false;
  private msgChain: Promise<void> = Promise.resolve();

  /** Looking around (notes 49, 51): where the camera was when the look began, so ending it returns there; null when the camera has not been panned. */
  private lookFrom: Point | null = null;
  /** The help line as it was when a look began, put back when it ends. */
  private lookHelp: string | null = null;
  /** The command menu (Move, Ability, ...) is the one open, rather than one of its sub-menus. */
  private commandOpen = false;
  /** A press on the map that may become a drag: where it began and where the camera was. */
  private drag: { x: number; y: number; scroll: Point; panning: boolean } | null = null;

  private mode: Mode = 'busy';
  private menu: Menu | null = null;
  /** The ability card under the ability menu (playtest note 4): the highlighted ability, read from its data. */
  private card: AbilityCard | null = null;
  private heroUnit: Unit | null = null;
  private endHeroTurn: (() => void) | null = null;
  private reach: Point[] = [];
  private aimTiles: Point[] = [];
  private previewTiles: Point[] = [];
  private itemTiles: Point[] = [];
  private pendingAbility: string | null = null;
  private pendingItem: string | null = null;
  private lastAbilityIndex = 0;
  private cmdIndex = 0;
  private unsubscribe: (() => void) | null = null;
  private unsubscribeCards: (() => void) | null = null;

  constructor() {
    super(SceneKey.Battle);
  }

  init(data?: BattleData): void {
    const encounters = campaign().encounters;
    this.encounterId = data?.encounterId && encounters[data.encounterId] ? data.encounterId : Object.keys(encounters)[0];
  }

  // ------------------------------------------------------------------ setup

  create(): void {
    this.params = battleParams();
    this.rng = createRng(this.params.seed ?? Date.now());
    this.log = new BattleLog();
    this.views = new Map();
    this.propSprites = new Map();
    this.offstage = new Set();
    this.woreOffLater = new Map();
    this.sceneFocus = null;
    this.camGoal = null;
    this.camTween = null;
    this.camDone = null;
    this.zoneGfx = [];
    this.runner = new StoryRunner(this);
    this.infoIcons = [];
    this.helpShown = '';
    this.debugBox = null;
    this.inputLocked = false;
    this.msgChain = Promise.resolve();
    this.menu = null;
    this.lookFrom = null;
    this.lookHelp = null;
    this.commandOpen = false;
    this.drag = null;
    this.mode = 'busy';
    this.reach = [];
    this.aimTiles = [];
    this.previewTiles = [];
    this.itemTiles = [];
    this.lastAbilityIndex = 0;
    this.ended = false;
    this.leaving = false;
    this.alive = true;
    input.releaseAll();

    const enc = campaign().encounters[this.encounterId];
    this.musicWaiting = !!enc.musicOnAppear && !!enc.music;
    if (enc.music && !this.musicWaiting) audio.playMusic(enc.music);
    this.state = createBattle(this.encounterId, battleParty(), session.bag);
    const offstageTags = new Set(enc.enemies.filter((e) => e.offstage && e.tag).map((e) => e.tag));
    for (const u of this.state.units) if (u.side !== 'hero' && u.tag && offstageTags.has(u.tag)) this.offstage.add(u.id);
    this.buildMap();
    this.overlay = this.add.graphics().setDepth(5);
    this.hpGfx = this.add.graphics().setDepth(900);
    for (const u of this.state.units) this.buildView(u);
    this.drawProps();
    this.buildHud();

    const first = this.state.units.find((u) => u.side === 'hero') as Unit;
    this.cursor = this.add.sprite(0, 0, UiKey.tileCursor, 0).setOrigin(0).setDepth(500);
    this.setCursor(first.x, first.y);
    this.finishGlide(); // the first view is set, not glided to
    this.frameParty(); // and it opens on the party's starting group (notes 46, 48)
    this.time.addEvent({ delay: 280, loop: true, callback: () => this.cursor.setFrame((this.cursorFrame ^= 1)) });
    this.time.addEvent({ delay: 420, loop: true, callback: () => this.idleStep() });
    this.time.addEvent({
      delay: 550,
      loop: true,
      callback: () => {
        this.terrain.step();
      },
    });

    onQaSettleScene(this, () => this.qaRest());
    this.unsubscribe = input.onPress((a) => this.onPress(a));
    this.unsubscribeHotkeys = input.onHotkey((h) => this.onHotkey(h));
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => this.onPointerDown(p));
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => this.onPointerMove(p));
    this.input.on('pointerup', (p: Phaser.Input.Pointer) => this.onPointerUp(p));
    this.unsubscribeCards = hudBus.onCardTap((id) => this.onCardTap(id));
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.alive = false;
      this.unsubscribeCards?.();
      this.unsubscribeCards = null;
      hudBus.reset();
      this.unsubscribe?.();
      this.unsubscribeHotkeys?.();
      this.unsubscribe = null;
      this.input.off('pointerdown');
      this.input.off('pointermove');
      this.input.off('pointerup');
      this.menu?.destroy();
      this.menu = null;
    });
    // Dev aid for QA in hidden frames (the snapshot harness): the live battle scene.
    (window as unknown as { __battle: BattleScene }).__battle = this;

    this.cameras.main.fadeIn(250, 0, 0, 0);
    this.syncAll();
    void this.runBattle();
  }

  update(_time: number, delta: number): void {
    addPlayTime(delta);
    this.drawHpBars();
  }

  private buildMap(): void {
    this.terrain = new TerrainLayer(this, this.state.tiles, TILE, GRID_Y, 'terrain-battle');
  }

  /** Zone overlays (Terrain abilities) drawn over their tiles, under the units. */
  private drawZones(): void {
    for (const g of this.zoneGfx) g.destroy();
    this.zoneGfx = [];
    for (const z of this.state.zones) {
      const key = overlayKey(getZone(z.zoneId).overlay);
      if (!key) continue;
      for (const t of z.tiles) this.zoneGfx.push(this.add.image(tilePx(t.x), tilePy(t.y), key).setOrigin(0).setDepth(3));
    }
  }

  /** Scenery (Q-26b): a character's map sprite lying on its side (not greyed: it is not a fallen fighter), under the standing units. Never acted on. */
  private drawProps(): void {
    for (const p of this.state.props) {
      const sprite = this.add
        .sprite(tilePx(p.x) + HALF, tilePy(p.y) + HALF + 1, mapKey(p.art), mapFrameIndex('down0'))
        .setOrigin(0.5, 0.5)
        .setAngle(90)
        .setDepth(tilePy(p.y) + 1);
      this.propSprites.set(p.id ?? p.art, sprite);
    }
  }

  /**
   * A unit starts a battle facing the other side (note 57): toward its nearest foe on the map, along the longer of the two axes.
   * With no foe on the map yet (the maple's shadows are offstage), heroes face right and enemies left. Scenes still turn anyone.
   */
  private startFacing(u: Unit): Direction {
    const foes = this.state.units.filter((o) => o.side !== u.side && !o.knockedOut && !this.offstage.has(o.id));
    if (!foes.length) return u.side === 'hero' ? 'right' : 'left';
    const d = (o: Unit) => Math.abs(o.x - u.x) + Math.abs(o.y - u.y);
    const near = foes.reduce((a, b) => (d(b) < d(a) ? b : a));
    const dx = near.x - u.x;
    const dy = near.y - u.y;
    if (Math.abs(dy) > Math.abs(dx)) return dy > 0 ? 'down' : 'up';
    return dx > 0 ? 'right' : dx < 0 ? 'left' : u.side === 'hero' ? 'right' : 'left';
  }

  private buildView(u: Unit): void {
    const facing: Direction = this.startFacing(u);
    const sprite = this.add.sprite(0, 0, mapKey(unitArt(u.kind, u.defId)), mapFrameIndex(`${facing}0` as MapFrame)).setOrigin(0.5, 1);
    const view: UnitView = { unit: u, sprite, facing, hp: u.hp, maxHp: u.maxHp, moving: false, icons: [] };
    this.views.set(u.id, view);
    this.place(view, u.x, u.y);
  }

  private buildHud(): void {
    // Bottom area, 32px: line 1 = info (unit / terrain), line 2 = help line. Never drawn over the map.
    addWindow(this, 0, INFO_Y, NATIVE_WIDTH, 32);
    this.infoLeft = addText(this, 6, INFO_Y + 5, '');
    this.infoRight = addText(this, NATIVE_WIDTH - 6, INFO_Y + 5, '', { align: 'right', color: UiColor.gray });
    this.helpTxt = addText(this, 6, INFO_Y + 17, '', { color: UiColor.gray });
    for (const o of [this.infoLeft, this.infoRight, this.helpTxt]) o.setDepth(UI_DEPTH + 1);
  }

  /** The always-present help line (menu descriptions, prompts, reasons). One line, 40 characters, cut with ".". */
  private setHelp(text: string | null, color: number = UiColor.gray): void {
    this.helpShown = text ? fit(text, 40) : '';
    this.helpTxt.setText(this.helpShown).setColor(color);
  }

  // ------------------------------------------------------------------ views

  private isFlyer(u: Unit): boolean {
    return u.moveType === 'flying';
  }

  /** Put a unit's sprite on a tile (lying down and grey when knocked out). */
  private place(v: UnitView, x: number, y: number): void {
    const u = v.unit;
    v.sprite.setVisible(!u.fled && !this.offstage.has(u.id));
    if (u.knockedOut) {
      v.sprite.setOrigin(0.5, 0.5).setPosition(tilePx(x) + HALF, tilePy(y) + HALF + 1).setAngle(90).setTint(0x707078).setAlpha(0.85).setDepth(tilePy(y) + 1);
      v.sprite.setFrame(mapFrameIndex('down0'));
    } else {
      const lift = this.isFlyer(u) ? FLYER_LIFT : 0;
      v.sprite.setOrigin(0.5, 1).setAngle(0).clearTint().setAlpha(1).setPosition(tilePx(x) + HALF, tilePy(y) + TILE - lift).setDepth(tilePy(y) + 10);
    }
  }

  /** QA only (src/platform/qa.ts): the tile cursor, every standing unit and the tile shimmer on their first frames. */
  private qaRest(): void {
    this.finishGlide();
    this.cursorFrame = 0;
    this.cursor.setFrame(0);
    this.beat = 0;
    let i = 0;
    for (const v of this.views.values()) {
      i++;
      if (v.moving || v.unit.knockedOut) continue;
      v.sprite.setFrame(mapFrameIndex(`${v.facing}${i & 1}` as MapFrame));
    }
    this.terrain.rest();
  }

  private idleStep(): void {
    this.beat++;
    let i = 0;
    for (const v of this.views.values()) {
      i++;
      if (v.moving || v.unit.knockedOut) continue;
      v.sprite.setFrame(mapFrameIndex(`${v.facing}${(this.beat + i) & 1}` as MapFrame));
    }
  }

  private dirTo(from: Point, to: Point): Direction {
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    if (Math.abs(dx) >= Math.abs(dy)) return dx > 0 ? 'right' : 'left';
    return dy > 0 ? 'down' : 'up';
  }

  private face(v: UnitView, to: Point): void {
    if (v.unit.x === to.x && v.unit.y === to.y) return;
    v.facing = this.dirTo(v.unit, to);
    v.sprite.setFrame(mapFrameIndex(`${v.facing}0` as MapFrame));
  }

  /** Bring a unit's sprite, HP bar and condition icons in line with its real state. */
  private sync(v: UnitView): void {
    const u = v.unit;
    v.hp = u.hp;
    v.maxHp = u.maxHp;
    if (!v.moving) this.place(v, u.x, u.y);
    for (const g of v.icons) g.destroy();
    v.icons = [];
    if (u.knockedOut) return;
    const n = u.conditions.length;
    u.conditions.forEach((c, i) => {
      const x = tilePx(u.x) + HALF - (n * 14) / 2 + i * 14;
      const y = Math.max(GRID_Y + 1, tilePy(u.y) - 10);
      const ikey = conditionIconKey(c.id);
      if (ikey && this.textures.exists(ikey)) v.icons.push(this.add.image(Math.round(x), y, ikey).setOrigin(0).setDepth(950));
      const t = new PixelText(this, Math.round(x) + 8, y, isUntilBroken(c.turns) ? '' : String(c.turns), { color: UiColor.gold }); // until broken: no counter
      t.setScrollFactor(1).setDepth(951);
      v.icons.push(t);
    });
  }

  private syncAll(): void {
    for (const u of this.state.units) if (!this.views.has(u.id)) this.buildView(u);
    for (const v of this.views.values()) this.sync(v);
    this.drawZones();
    this.refreshStrip();
    this.updateInfo();
  }

  private drawHpBars(): void {
    const g = this.hpGfx;
    g.clear();
    for (const v of this.views.values()) {
      if (v.unit.knockedOut || v.unit.fled || this.offstage.has(v.unit.id) || v.sprite.alpha < 0.99) continue;
      const barW = TILE - 2;
      const left = Math.round(v.sprite.x) - barW / 2;
      const top = Math.round(v.sprite.y) + (this.isFlyer(v.unit) ? FLYER_LIFT : 0) - 2;
      g.fillStyle(0x101020, 1).fillRect(left - 1, top - 1, barW + 2, 4);
      const w = Math.max(v.hp > 0 ? 1 : 0, Math.round((barW * v.hp) / Math.max(1, v.maxHp)));
      const frac = v.hp / Math.max(1, v.maxHp);
      g.fillStyle(frac <= 0.25 ? 0xf86060 : v.unit.side === 'hero' ? 0x78e070 : 0xf8a040, 1).fillRect(left, top, w, 2);
    }
  }

  // ------------------------------------------------------------------ strip & info

  /** The turn order lives in the companion panel now; this just republishes. */
  private refreshStrip(): void {
    this.publishHud();
  }

  /** Push the live battle to the companion panel (party cards + turn order). */
  private publishHud(): void {
    const st = this.state;
    const turnOrder = st.order.map((id, i) => {
      const u = st.units.find((v) => v.id === id) as Unit;
      return {
        id,
        name: u.name,
        portraitKey: faceKey(unitArt(u.kind, u.defId)),
        spriteKey: mapKey(unitArt(u.kind, u.defId)), // the strip cuts the unit's own face from its map sprite (note 13)
        side: u.side === 'hero' ? ('hero' as const) : ('monster' as const),
        knockedOut: u.knockedOut,
        // By position, not by id: a unit with the extra-turn trait is in the order more than once.
        active: !!st.turn && i === st.turnIndex,
        done: i < st.turnIndex || (i === st.turnIndex && !st.turn),
        ...(st.order.indexOf(id) < i ? { extra: true } : {}),
      };
    });
    const party = st.units
      .filter((u) => u.side === 'hero')
      .map((u) => ({
        id: u.id,
        name: u.name,
        portraitKey: faceKey(unitArt(u.kind, u.defId)),
        level: u.level,
        hp: u.hp,
        maxHp: u.maxHp,
        mana: u.mana,
        maxMana: u.maxMana,
        conditions: u.conditions.map((c) => ({ id: c.id, iconKey: conditionIconKey(c.id), turns: c.turns, ...(isUntilBroken(c.turns) ? { untilBroken: true } : {}) })),
        knockedOut: u.knockedOut,
        active: !!st.turn && st.turn.unitId === u.id,
        xp: u.xp,
        xpMax: xpToNext(u.level),
        ahead: isAhead(st, u),
        atCap: atLevelCap(u),
        ...(session.guest?.id === u.id ? { guest: true } : {}),
      }));
    const labels = { round: textOf('turns.round'), now: textOf('turns.now'), next: textOf('turns.next'), nextRound: textOf('turns.next-round') };
    hudBus.set({ mode: 'battle', title: campaign().encounters[this.encounterId].name, round: st.round, turnOrder, party, labels });
  }

  /** A party card was tapped: during a hero's command phase, look at that unit. */
  private onCardTap(id: string): void {
    if (this.inputLocked || this.mode !== 'menu') return;
    const u = this.state.units.find((v) => v.id === id);
    if (!u) return;
    this.setCursor(u.x, u.y);
  }

  private subjectAt(p: Point): Unit | undefined {
    const seen = this.state.units;
    return seen.find((u) => u.x === p.x && u.y === p.y && !u.knockedOut) ?? seen.find((u) => u.x === p.x && u.y === p.y);
  }

  /** Info bar zones: unit/message text and condition icons on the left, terrain + land effect on the right. Nothing overlaps. */
  private updateInfo(): void {
    const s = this.state;
    const CH = 6;
    const subject = this.subjectAt(this.cur) ?? (s.turn ? s.units.find((u) => u.id === s.turn?.unitId) : undefined);
    for (const g of this.infoIcons) g.destroy();
    this.infoIcons = [];

    // Terrain has no names (D-241): the bar shows what the square gives, "+1 DEF" or "+1 RES", and a zone's name when one covers it.
    const zone = s.zones.find((z) => z.tiles.some((t) => t.x === this.cur.x && t.y === this.cur.y));
    let name = zone ? getZone(zone.zoneId).name.toUpperCase() : '';
    if (name.length > 8) name = name.split(' ')[0];
    const le = landAt(s, this.cur.x, this.cur.y);
    const land = le.defense ? `+${le.defense} DEF` : le.resilience ? `+${le.resilience} RES` : '';
    const right = [name, land].filter(Boolean).join(' ');
    this.infoRight.setText(right);
    const leftMax = Math.floor((NATIVE_WIDTH - 6 - right.length * CH - 8 - 6 + 1) / CH);

    if (subject) {
      const hp = `${subject.hp}/${subject.maxHp}`;
      const text =
        subject.side === 'hero'
          ? heroInfoLine(subject, hp)
          : textOf('battle.info-foe', { name: subject.name, profile: (subject.profile ?? '').replace(/^./, (c) => c.toUpperCase()), hp });
      const shown = fit(subject.knockedOut ? textOf('battle.down', { name: subject.name }) : text, leftMax);
      this.infoLeft.setText(shown).setColor(subject.side === 'hero' ? UiColor.white : UiColor.orange);
      if (!subject.knockedOut) {
        const baseX = 6 + shown.length * CH + 6;
        const limit = NATIVE_WIDTH - 5 - right.length * CH - 4;
        subject.conditions.forEach((c, i) => {
          const x = baseX + i * 16;
          if (x + 14 > limit) return;
          const ikey = conditionIconKey(c.id);
          if (ikey && this.textures.exists(ikey)) this.infoIcons.push(this.add.image(x, INFO_Y + 5, ikey).setOrigin(0).setScrollFactor(0).setDepth(UI_DEPTH + 2));
          const t = new PixelText(this, x + 8, INFO_Y + 5, isUntilBroken(c.turns) ? '' : String(c.turns), { color: UiColor.gold });
          t.setDepth(UI_DEPTH + 2);
          this.infoIcons.push(t);
        });
      }
    } else this.infoLeft.setText('');
  }

  /** What the help line says for the current cursor mode. */
  private modeHint(): string | null {
    if (this.mode === 'look') return textOf('battle.hint.look');
    if (this.mode === 'menu' && this.commandOpen) return textOf('battle.hint.command');
    if (this.mode === 'move') return textOf('battle.hint.move');
    if (this.mode === 'aim' && this.pendingAbility) {
      const left = this.state.turn?.flurry?.left;
      const name = getAbility(this.pendingAbility).name;
      return left ? textOf('battle.hint.flurry', { ability: name, n: left }) : textOf('battle.hint.aim', { ability: name });
    }
    if (this.mode === 'itemTarget') return textOf('battle.hint.item');
    return null;
  }

  /** Input hints ("Out of reach") go on the help line and fall back to the mode hint. Events never go here. */
  private flashMsg(text: string, ms = 1400): void {
    this.setHelp(text, UiColor.orange);
    const shown = this.helpShown;
    this.time.delayedCall(ms, () => {
      if (this.helpShown === shown) this.setHelp(this.modeHint());
    });
  }

  // ------------------------------------------------------------------ cursor & overlays

  private setCursor(x: number, y: number): Promise<void> {
    this.cur = { x: Phaser.Math.Clamp(x, 0, this.state.width - 1), y: Phaser.Math.Clamp(y, 0, this.state.height - 1) };
    this.cursor.setPosition(tilePx(this.cur.x), tilePy(this.cur.y));
    const moved = this.followSquares([this.cur]);
    this.updateInfo();
    return moved;
  }

  /**
   * The battle camera follows the active square, as Shining Force II does (playtest note 60, replacing note 10's
   * stay-still rule): it glides to centre the cursor in the part of the map above the message box, every time the cursor
   * moves, whoever's turn it is. Several points (an attacker and its target) are centred together when they fit, else the
   * first one is. It never goes past the map's edges, and it glides (never snaps), which was note 10's real complaint.
   */
  private followSquares(points: Point[]): Promise<void> {
    const cam = this.cameras.main;
    const from = this.camGoal ?? { x: cam.scrollX, y: cam.scrollY };
    const viewH = CLEAR_H; // the map seen above the message box
    const xs = points.map((p) => tilePx(p.x) + HALF);
    const ys = points.map((p) => tilePy(p.y) + HALF);
    const fits = Math.max(...xs) - Math.min(...xs) <= NATIVE_WIDTH - 2 * TILE && Math.max(...ys) - Math.min(...ys) <= viewH - 2 * TILE;
    const cx = fits ? (Math.min(...xs) + Math.max(...xs)) / 2 : xs[0];
    const cy = fits ? (Math.min(...ys) + Math.max(...ys)) / 2 : ys[0];
    const maxX = Math.max(0, this.state.width * TILE - NATIVE_WIDTH);
    const maxY = Math.max(0, this.state.height * TILE + GRID_Y - VIEW_H);
    const goal = { x: Phaser.Math.Clamp(Math.round(cx - NATIVE_WIDTH / 2), 0, maxX), y: Phaser.Math.Clamp(Math.round(cy - viewH / 2), 0, maxY) };
    if (goal.x === Math.round(from.x) && goal.y === Math.round(from.y)) return Promise.resolve();
    return this.glide(goal);
  }

  /**
   * The battle camera (Q-34a, playtest note 10; the original's rule). It never teleports and never moves without a reason:
   * it stays still while every point is comfortably in view, and only when one would be off-screen or under the panels
   * (the message box and the info bar along the bottom) does it glide, the shortest way, in 200 to 300 ms. When the points
   * can't all fit, the first one wins. The grid is bigger than the screen at 24 px tiles, and the camera never goes past the map.
   * Resolves when the glide is over (at once if there is none).
   */
  private scrollTo(points: Point[]): Promise<void> {
    const cam = this.cameras.main;
    const from = this.camGoal ?? { x: cam.scrollX, y: cam.scrollY };
    const m = TILE; // padding to the left, right and top
    const mb = TILE * 1.5; // the bottom has the message box over it
    const fit = (s: number, vals: number[], size: number, lo: number, hi: number): number => {
      const min = Math.min(...vals);
      const max = Math.max(...vals);
      if (max - min > size - lo - hi) vals = [vals[0]]; // they can't all fit: the first one wins
      const a = Math.min(...vals);
      const b = Math.max(...vals);
      if (a - s < lo) return a - lo;
      if (b - s > size - hi) return b - (size - hi);
      return s;
    };
    const maxX = Math.max(0, this.state.width * TILE - NATIVE_WIDTH);
    const maxY = Math.max(0, this.state.height * TILE + GRID_Y - VIEW_H);
    const goal = {
      x: Phaser.Math.Clamp(Math.round(fit(from.x, points.map((p) => tilePx(p.x) + HALF), NATIVE_WIDTH, m, m)), 0, maxX),
      y: Phaser.Math.Clamp(Math.round(fit(from.y, points.map((p) => tilePy(p.y) + HALF), VIEW_H, m, mb)), 0, maxY),
    };
    if (goal.x === Math.round(from.x) && goal.y === Math.round(from.y)) return Promise.resolve();
    return this.glide(goal);
  }

  private glide(goal: Point): Promise<void> {
    const cam = this.cameras.main;
    this.finishGlide(false);
    this.camGoal = goal;
    const dist = Math.hypot(goal.x - cam.scrollX, goal.y - cam.scrollY);
    const duration = Phaser.Math.Clamp(Math.round(160 + dist * 0.6), 200, 300);
    const pos = { x: cam.scrollX, y: cam.scrollY };
    return new Promise<void>((res) => {
      this.camDone = res;
      this.camTween = this.tweens.add({
        targets: pos,
        x: goal.x,
        y: goal.y,
        duration,
        ease: 'Sine.easeInOut',
        onUpdate: () => cam.setScroll(Math.round(pos.x), Math.round(pos.y)),
        onComplete: () => this.finishGlide(),
      });
    });
  }

  /** End the camera's glide where it was going (QA settles it the same way). `snap` false: only drop the tween, as a new glide takes over. */
  private finishGlide(snap = true): void {
    const goal = this.camGoal;
    this.camTween?.stop();
    this.camTween = null;
    if (snap && goal) this.cameras.main.setScroll(goal.x, goal.y);
    if (snap) this.camGoal = null;
    const done = this.camDone;
    this.camDone = null;
    done?.();
  }

  private drawOverlays(): void {
    const g = this.overlay;
    g.clear();
    const fill = (tiles: Point[], color: number, alpha: number) => {
      g.fillStyle(color, alpha);
      for (const t of tiles) g.fillRect(tilePx(t.x) + 1, tilePy(t.y) + 1, TILE - 2, TILE - 2);
    };
    fill(this.reach, 0x3060f0, 0.45);
    fill(this.aimTiles, 0xf03030, 0.4);
    fill(this.itemTiles, 0x30c860, 0.45);
    fill(this.previewTiles, 0xf8a040, 0.7);
  }

  private clearOverlays(): void {
    this.reach = [];
    this.aimTiles = [];
    this.previewTiles = [];
    this.itemTiles = [];
    this.drawOverlays();
  }

  // ------------------------------------------------------------------ small async helpers

  private delay(ms: number): Promise<void> {
    return new Promise((res) => this.time.delayedCall(ms, res));
  }

  private tween(config: Phaser.Types.Tweens.TweenBuilderConfig): Promise<void> {
    return new Promise((res) => this.tweens.add({ ...config, onComplete: () => res() }));
  }

  private get autoMessages(): boolean {
    return settings.get().autoMessages;
  }

  private blinkArrow(x: number, y: number, depth: number): { arrow: Phaser.GameObjects.Graphics; timer: Phaser.Time.TimerEvent } {
    const arrow = this.add.graphics().setScrollFactor(0).setDepth(depth).setVisible(false);
    arrow.fillStyle(0x080818, 1).fillRect(-1, -1, 9, 2).fillRect(0, 1, 7, 1).fillRect(1, 2, 5, 1).fillRect(2, 3, 3, 1).fillRect(3, 4, 1, 1);
    arrow.fillStyle(0xf8d860, 1).fillRect(0, 0, 7, 1).fillRect(1, 1, 5, 1).fillRect(2, 2, 3, 1).fillRect(3, 3, 1, 1);
    arrow.setPosition(x, y);
    let n = 0;
    const timer = this.time.addEvent({ delay: 260, loop: true, callback: () => arrow.setVisible(++n % 2 === 0) });
    return { arrow, timer };
  }

  /** Queue a message. Messages play strictly in order; await the returned promise to wait until it has been dismissed. */
  private sayText(text: string): Promise<void> {
    this.msgChain = this.msgChain.then(() => (this.alive ? this.showMessage(text) : undefined));
    return this.msgChain;
  }

  /** StoryHost: story dialogue (speakers, portraits) through the dialogue box, after queued messages. */
  async say(lines: UiLine[]): Promise<void> {
    await this.msgChain;
    if (!this.alive) return;
    // Every line centres the camera on whoever it is about (notes 46, 48, 55): its speaker, or the unit it names in `focus`, or the party. A run of
    // lines about one subject is one box; a new subject gets the camera first (it glides, never jumps), so the box never speaks for someone off-screen (D-194).
    const subject = (l: UiLine) => l.focus ?? l.who ?? '';
    const runs: UiLine[][] = [];
    for (const l of lines) {
      const last = runs[runs.length - 1];
      if (last && subject(last[0]) === subject(l) && last[0].who === l.who) last.push(l);
      else runs.push([l]);
    }
    for (const run of runs) {
      await this.centreOn(run[0].focus ?? run[0].who);
      if (this.alive) await showDialogue(this, run, { focus: this.dialogueFocus, avoid: this.dialogueAvoid });
    }
  }

  /** The party's starting group (the heroes still standing on the map): who the camera frames when nobody in particular is the subject. */
  private partyTiles(): Point[] {
    const heroes = this.state.units.filter((u) => u.side === 'hero' && !u.fled);
    const standing = heroes.filter((u) => !u.knockedOut);
    return (standing.length ? standing : heroes).map((u) => ({ x: u.x, y: u.y }));
  }

  /** Where the camera would sit to centre these tiles in the part of the map the text box leaves clear (above the box's top edge). */
  private centredGoal(tiles: Point[], behindBox = true): Point {
    const xs = tiles.map((p) => tilePx(p.x) + HALF);
    const ys = tiles.map((p) => tilePy(p.y) + HALF);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
    const cy = (Math.min(...ys) + Math.max(...ys)) / 2;
    const maxX = Math.max(0, this.state.width * TILE - NATIVE_WIDTH);
    // While a scene's text box is up, the camera may scroll up to the box's height past the map's bottom edge, so a party standing on the
    // last rows is framed above the box and not under it (note 48). The box hides what lies past the edge. Without it (`behindBox` false:
    // the battle's first frame, before any box) the camera stays inside the map, and after a scene it glides back inside (`backInside`).
    const maxY = this.insideMaxY() + (behindBox ? VIEW_H - CLEAR_H : 0);
    return {
      x: Phaser.Math.Clamp(Math.round(cx - NATIVE_WIDTH / 2), 0, maxX),
      y: Phaser.Math.Clamp(Math.round(cy - CLEAR_H / 2), 0, maxY),
    };
  }

  /** Centre the camera on a scene subject (a hero, unit, enemy tag or prop), or on the party when there is none or it is not on the map. Glides. */
  private centreOn(name: string | undefined): Promise<void> {
    const found = name ? this.sceneSprite(name) : null;
    const tiles = found && found.sprite.visible ? [found.tile] : this.partyTiles();
    if (!tiles.length) return Promise.resolve();
    const goal = this.centredGoal(tiles);
    const from = this.camGoal ?? { x: this.cameras.main.scrollX, y: this.cameras.main.scrollY };
    if (goal.x === Math.round(from.x) && goal.y === Math.round(from.y)) return Promise.resolve();
    return this.glide(goal);
  }

  /** The lowest the camera may scroll with no scene text box over the bottom of the view: the map's bottom edge at the view's. */
  private insideMaxY(): number {
    return Math.max(0, this.state.height * TILE + GRID_Y - VIEW_H);
  }

  /**
   * After a scene: the scene's text box hid any of the view past the map's bottom edge, but the battle's own message box is shorter
   * and would show it as a black band, so the camera glides back inside the map.
   */
  private async backInside(): Promise<void> {
    const cam = this.cameras.main;
    const at = this.camGoal ?? { x: cam.scrollX, y: cam.scrollY };
    const maxY = this.insideMaxY();
    if (Math.round(at.y) <= maxY) return;
    await this.glide({ x: Math.round(at.x), y: maxY });
  }

  /** The battle opens framed on the party, with no glide, inside the map: no text box is up yet. */
  private frameParty(): void {
    const tiles = this.partyTiles();
    if (!tiles.length) return;
    const goal = this.centredGoal(tiles, false);
    this.cameras.main.setScroll(goal.x, goal.y);
    this.camGoal = null;
  }

  /** The sprite of a speaker or actor on the battle map, by hero or unit id, enemy tag or prop name. */
  private sceneSprite(name: string | undefined): { sprite: Phaser.GameObjects.Sprite; tile: Point } | null {
    if (!name) return null;
    const a = this.stageActor(name);
    return a ? { sprite: a.sprite, tile: a.tile } : null;
  }

  /** Where the speaker is on screen, so the box never covers them (D-194). Narration with nobody named uses the last scene focus (the last actors staged). */
  private dialogueFocus = (line: DialogueLine): ScreenRect | null => {
    const found = this.sceneSprite(line.focus ?? line.who);
    const sprite = found?.sprite ?? this.sceneFocus;
    if (!sprite?.visible) return null;
    const b = sprite.getBounds();
    const cam = this.cameras.main;
    return { x: b.x - cam.scrollX, y: b.y - cam.scrollY, w: b.width, h: b.height };
  };
  /** Every unit on the map that is on screen: the box and portrait keep off them too when they can (D-194, the party beside the speaker). */
  private dialogueAvoid = (): ScreenRect[] => {
    const cam = this.cameras.main;
    const out: ScreenRect[] = [];
    for (const v of this.views.values()) {
      if (!v.sprite.visible) continue;
      const b = v.sprite.getBounds();
      out.push({ x: b.x - cam.scrollX, y: b.y - cam.scrollY, w: b.width, h: b.height });
    }
    return out;
  };
  /** The sprite a battle scene last staged: the focus for lines nobody in particular speaks. */
  private sceneFocus: Phaser.GameObjects.Sprite | null = null;

  private sayAll(lines: string[]): Promise<void> {
    for (const l of lines) this.sayText(l);
    return this.msgChain;
  }

  /** One message box: types out fast, A finishes the line, A again advances. A blinking arrow shows when it is complete. */
  private showMessage(text: string): Promise<void> {
    return new Promise((res) => {
      this.setHelp(null);
      const lines = wrapLines(text, 39);
      const full = lines.join('\n');
      // Covers the bottom area (32px), growing upward for a third line. Never covers the map otherwise.
      const h = Math.max(32, UiWindow.PAD * 2 + (lines.length - 1) * FONT_LINE_H + 8);
      const y = NATIVE_HEIGHT - h;
      const win = addWindow(this, 0, y, NATIVE_WIDTH, h).setDepth(UI_DEPTH + 40);
      const t = new PixelText(this, UiWindow.PAD + 2, y + Math.floor((h - ((lines.length - 1) * FONT_LINE_H + 8)) / 2), '');
      t.setDepth(UI_DEPTH + 41);
      const { arrow, timer: blink } = this.blinkArrow(NATIVE_WIDTH - 20, y + h - 12, UI_DEPTH + 42);
      arrow.setVisible(false);
      blink.paused = true;
      let shown = 0;
      let typeBudget = 0;
      let lastShown = 0;
      let typed = false;
      let done = false;
      const complete = () => {
        if (typed) return;
        typed = true;
        shown = full.length;
        t.setText(full);
        typer.remove();
        blink.paused = false;
        arrow.setVisible(true);
        if (this.autoMessages) this.time.delayedCall(1200, finish);
      };
      const typer = this.time.addEvent({
        delay: 16,
        loop: true,
        callback: () => {
          // 2 characters per tick at the normal text speed (the setting scales it; instant shows it all).
          const rate = CHARS_PER_TICK[settings.get().textSpeed];
          if (!Number.isFinite(rate)) shown = full.length;
          else {
            typeBudget += 2 * rate;
            const n = Math.floor(typeBudget);
            typeBudget -= n;
            shown = Math.min(full.length, shown + n);
          }
          if (shown > lastShown && Number.isFinite(rate)) audio.playSfx('blip');
          lastShown = shown;
          t.setText(full.slice(0, shown));
          if (shown >= full.length) complete();
        },
      });
      const finish = () => {
        if (done) return;
        done = true;
        off();
        this.input.off('pointerdown', onPtr);
        offQa();
        typer.remove();
        blink.remove();
        arrow.destroy();
        win.destroy();
        t.destroy();
        res();
      };
      const advance = () => {
        if (this.inputLocked) return;
        if (!typed) complete();
        else finish();
      };
      // QA only: show the whole line and the arrow for a screenshot, then put the half-typed line back.
      const offQa = onQaSettle(() => {
        if (typed) return;
        t.setText(full);
        arrow.setVisible(true);
        return () => {
          if (done || typed) return;
          t.setText(full.slice(0, shown));
          arrow.setVisible(false);
        };
      });
      const off = input.onPress((a) => a === 'confirm' && advance());
      const onPtr = () => advance();
      this.input.on('pointerdown', onPtr);
    });
  }

  private async walk(v: UnitView, path: Point[], msPerTile: number): Promise<void> {
    v.moving = true;
    let step = 0;
    for (const p of path) {
      v.facing = this.dirTo({ x: Math.round((v.sprite.x - HALF) / TILE), y: Math.round((v.sprite.y - TILE - GRID_Y + (this.isFlyer(v.unit) ? FLYER_LIFT : 0)) / TILE) }, p);
      v.sprite.setFrame(mapFrameIndex(`${v.facing}${step++ & 1}` as MapFrame));
      const lift = this.isFlyer(v.unit) ? FLYER_LIFT : 0;
      v.sprite.setDepth(tilePy(p.y) + 10);
      void this.setCursor(p.x, p.y); // the camera and the cursor go with the walker (note 60)
      await this.tween({ targets: v.sprite, x: tilePx(p.x) + HALF, y: tilePy(p.y) + TILE - lift, duration: msPerTile, ease: 'Linear' });
      if (!this.alive) return;
    }
    v.moving = false;
    this.place(v, v.unit.x, v.unit.y);
    v.sprite.setFrame(mapFrameIndex(`${v.facing}0` as MapFrame));
  }

  // ------------------------------------------------------------------ battle loop

  private nameOf = (id: string): string => this.state.units.find((u) => u.id === id)?.name ?? id;

  private async runBattle(): Promise<void> {
    const s = this.state;
    await this.delay(300);
    await this.story({ on: 'battleStart', encounter: this.encounterId });
    await this.endOpening();
    while (this.alive && s.outcome === 'ongoing' && !this.leaving) {
      const t = startNextTurn(s, this.rng);
      this.refreshStrip();
      await this.playEvents(t.events);
      if (!this.alive) return;
      if (t.unitId === null) break;
      this.syncAll();
      const u = s.units.find((v) => v.id === t.unitId) as Unit;
      const later = this.woreOffLater.get(u.id);
      if (later) {
        this.woreOffLater.delete(u.id);
        await this.setCursor(u.x, u.y);
        for (const c of later) await this.sayText(textOf('battle.wore-off', { name: u.name, condition: getCondition(c).name }));
      }
      if (u.side === 'hero') await this.heroTurn(u);
      else await this.enemyTurn(u);
      if (!this.alive) return;
      this.syncAll();
    }
    if (this.alive) await this.finish();
  }

  /** Conditions that ran out at the end of a turn they cost: told when the unit next gets a turn (note 62). */
  private woreOffLater = new Map<string, string[]>();
  private unsubscribeHotkeys: (() => void) | null = null;
  /** The command menu's entries in order, for the hotkeys. */
  private cmdIds: string[] = [];

  private async playEvents(events: TurnEvent[]): Promise<void> {
    const skipping = new Map<string, string>();
    for (const e of events) {
      if (!this.alive) return;
      const view = 'unitId' in e ? this.views.get(e.unitId) : undefined;
      switch (e.type) {
        case 'round':
          this.refreshStrip();
          await this.sayText(textOf('battle.round', { round: e.round }));
          await this.story({ on: 'round', encounter: this.encounterId, round: e.round });
          break;
        case 'dot':
          if (view) {
            this.setCursor(view.unit.x, view.unit.y);
            view.hp = e.hpAfter;
            if (e.knockedOut) this.sync(view);
            await this.sayText(textOf('battle.dot', { name: view.unit.name, damage: e.damage, condition: getCondition(e.conditionId).name }));
            for (const id of e.conditionsEnded) await this.sayText(textOf('battle.cond-ended', { name: view.unit.name, condition: getCondition(id).name }));
            if (e.knockedOut) await this.sayText(textOf('battle.knocked-out', { name: view.unit.name }));
            this.tallyXp(e.xp);
            this.log.levelUps.push(...e.levelUps);
            for (const l of xpLines(e.xp, this.nameOf)) await this.sayText(l);
            for (const l of this.levelUpLines(e)) await this.sayText(l);
            if (e.knockedOut) await this.unitsDown([view.unit.id]);
          }
          break;
        case 'hot':
          if (view) {
            this.setCursor(view.unit.x, view.unit.y);
            view.hp = e.hpAfter;
            this.sync(view);
            await this.sayText(textOf('battle.hot', { name: view.unit.name, healed: e.healed, condition: getCondition(e.conditionId).name }));
          }
          break;
        case 'zone':
          if (view) {
            this.setCursor(view.unit.x, view.unit.y);
            view.hp = e.result.hpAfter;
            this.sync(view);
            await this.sayText(`${getZone(e.zoneId).name}!`);
            for (const l of targetLines(getZone(e.zoneId).name, e.result)) await this.sayText(l);
            this.tallyXp(e.xp);
            this.log.levelUps.push(...e.levelUps);
            for (const l of xpLines(e.xp, this.nameOf)) await this.sayText(l);
            for (const l of this.levelUpLines(e)) await this.sayText(l);
            if (e.result.knockedOut) await this.unitsDown([view.unit.id]);
          }
          break;
        case 'zone-expired':
          this.drawZones();
          await this.sayText(textOf('battle.zone-fades', { zone: getZone(e.zoneId).name }));
          break;
        case 'held':
          if (view) {
            await this.setCursor(view.unit.x, view.unit.y);
            await this.sayText(textOf('battle.held', { name: view.unit.name, condition: getCondition(e.conditionId).name }));
            skipping.set(e.unitId, e.conditionId);
          }
          break;
        case 'expired':
          // The condition that just cost a turn ran out at the end of that lost turn: say so when the unit next acts, so a
          // lost turn never reads as "held, then free at once" (note 62).
          if (skipping.get(e.unitId) === e.conditionId) this.woreOffLater.set(e.unitId, [...(this.woreOffLater.get(e.unitId) ?? []), e.conditionId]);
          else await this.sayText(textOf('battle.wore-off', { name: this.nameOf(e.unitId), condition: getCondition(e.conditionId).name }));
          break;
        case 'wave':
          this.syncAll();
          await this.sayText(this.arrivalText(e.unitIds));
          break;
        case 'skipped':
          break;
        default:
          break;
      }
    }
    this.syncAll();
  }

  /** The line for units arriving mid-fight: one name, or "Reinforcements arrive!" for several. */
  private arrivalText(ids: string[]): string {
    return ids.length > 1 ? textOf('battle.reinforcements') : textOf('battle.joins', { name: this.nameOf(ids[0]) });
  }

  private tallyXp(xp: { unitId: string; amount: number }[]): void {
    for (const a of xp) if (a.amount > 0) this.log.addXp(a.unitId, this.nameOf(a.unitId), a.amount);
    this.publishHud(); // live XP (D-079): the panel's XP bars fill now, as the line is said; the box says nothing extra
  }

  // ------------------------------------------------------------------ resolving actions

  private get cutawaysOn(): boolean {
    return this.params.cutaways && !settings.get().skipCutaways;
  }

  /** Resolve with the rules engine, then show it. Returns the result (ok:false means nothing happened). */
  private async perform(actorId: string, action: Parameters<typeof resolveAction>[2]): Promise<ActionResult> {
    const r = resolveAction(this.state, actorId, action, this.rng);
    if (!r.ok) return r;
    this.log.add(r, this.nameOf);
    await this.present(r);
    if (r.waveSpawned) {
      this.syncAll();
      await this.sayText(textOf('battle.reinforcements'));
    }
    await this.unitsDown(r.knockedOut);
    return r;
  }

  private async present(r: ActionResult): Promise<void> {
    this.mode = 'busy';
    this.setHelp(null);
    this.clearOverlays();
    const actorView = this.views.get(r.actorId) as UnitView;
    const first = r.targets[0];
    if (first) this.face(actorView, { x: first.x, y: first.y });
    else if (r.action.type === 'ability' && r.action.target) this.face(actorView, r.action.target);
    if (r.tiles.length) {
      this.previewTiles = r.tiles;
      this.drawOverlays();
    }
    await this.delay(160);
    // The cutaway owns the result of every target it plays, and carries the action's XP on the last one.
    const reqs = r.targets.map((t) => (this.cutawaysOn ? cutawayFor(this.state, r, t) : null));
    let last = -1;
    reqs.forEach((q, i) => q && (last = i));
    const xpText = xpLines(r.xp, this.nameOf).join(' ');
    if (last >= 0 && xpText) (reqs[last] as NonNullable<(typeof reqs)[number]>).outcome.xp = xpText;
    const shown = new Set<string>();
    for (let i = 0; i < r.targets.length; i++) {
      if (!this.alive) return;
      const t = r.targets[i];
      const req = reqs[i];
      if (req) {
        shown.add(t.unitId);
        this.inputLocked = true;
        await playCutaway(this, req);
        await new Promise<void>((res) => window.setTimeout(res, 150)); // swallow the press that ended it
        this.inputLocked = false;
      }
      this.applyTarget(t);
      await this.delay(req ? 150 : 260);
    }
    this.previewTiles = [];
    this.drawOverlays();
    this.syncAll();
    await this.sayAll(messagesFor(r, this.nameOf, shown, last >= 0));
  }

  /** The level-up messages for a result; a level gained plays the campaign's level-up jingle (or the chime). */
  private levelUpLines(r: Parameters<typeof levelUpText>[0]): string[] {
    if (r.levelUps.length) {
      const jingle = campaign().manifest.music?.levelUp;
      if (jingle) audio.playJingle(jingle);
      else audio.playSfx('levelUp');
    }
    return levelUpText(r);
  }

  /** Sound for one target's result (the hit, miss and heal effects of D-114). */
  private targetSound(t: TargetResult): void {
    if (t.outcome === 'crit') audio.playSfx('crit');
    else if (t.outcome === 'miss' || t.outcome === 'saved' || t.outcome === 'fail') audio.playSfx('miss');
    else if (t.healed > 0 || t.outcome === 'heal') audio.playSfx('heal');
    else if (t.damage > 0) audio.playSfx('hit');
  }

  /** Non-text feedback only: hit flash and the HP bar. Numbers and words come through the message box. */
  private applyTarget(t: TargetResult): void {
    const v = this.views.get(t.unitId);
    if (!v) return;
    this.targetSound(t);
    if (t.damage > 0) this.tweens.add({ targets: v.sprite, alpha: 0.3, yoyo: true, repeat: 2, duration: 60, onComplete: () => v.sprite.setAlpha(v.unit.knockedOut ? 0.85 : 1) });
    v.hp = t.hpAfter;
    this.sync(v);
  }

  // ------------------------------------------------------------------ enemy turn

  private async enemyTurn(u: Unit): Promise<void> {
    // Up to two decisions: a unit with Steady Hands that stood still may act again (D-045, D-070).
    for (let step = 0; step < 2 && this.alive && this.state.outcome === 'ongoing'; step++) {
      const turn = this.state.turn;
      if (!turn || turn.unitId !== u.id || u.knockedOut || (step > 0 && turn.acted)) break;
      const choice = chooseAction(this.state, u.id, this.rng);
      if (this.params.ai) this.showDebug(u, choice);
      if (choice.idle || (!choice.moveTo && choice.action.type !== 'ability')) {
        this.hideDebug();
        // A holding enemy's turn is shown (D-257): the cursor and camera visit it for about half a second, with no message and
        // no press, so the turn order reads true (the original spent about a second a turn).
        if (step === 0 && !u.knockedOut) {
          await this.setCursor(u.x, u.y);
          await this.delay(HOLD_VISIT_MS);
        }
        break;
      }
      const v = this.views.get(u.id) as UnitView;
      await this.setCursor(u.x, u.y);
      await this.delay(140);
      if (choice.moveTo) {
        const path = findPath(this.state, u, choice.moveTo);
        const moved = path ? moveUnit(this.state, u.id, choice.moveTo, this.rng) : null;
        if (path && moved?.ok) {
          await this.walk(v, path, 60);
          await this.showMoveResult(moved);
        }
        this.setCursor(u.x, u.y);
      }
      if (choice.action.type === 'ability' && !u.knockedOut) {
        await this.announceEnemyAction(u, choice);
        await this.perform(u.id, choice.action);
      }
      await this.delay(120);
      this.hideDebug();
      if (choice.moveTo) break;
    }
  }

  /**
   * Before an enemy's ability is rolled, the player sees it coming and presses on (playtest note 61, as Shining Force II
   * shows the target first): the cursor goes to the target, the squares it will hit are lit, and the box names who is
   * targeted. Nothing is rolled until the press.
   */
  private async announceEnemyAction(u: Unit, choice: AiChoice): Promise<void> {
    if (choice.action.type !== 'ability' || !choice.ability) return;
    const aim = choice.target ?? { x: u.x, y: u.y };
    const p = previewAbility(this.state, u.id, choice.ability, aim);
    const struck = p.valid ? p.unitIds.filter((id) => id !== u.id) : [];
    this.previewTiles = p.valid ? p.tiles : [];
    this.drawOverlays();
    await this.followSquares([aim, { x: u.x, y: u.y }]);
    this.cursor.setPosition(tilePx(aim.x), tilePy(aim.y));
    const ability = getAbility(choice.ability).name;
    const line =
      struck.length === 1 && struck[0] !== u.id
        ? textOf('battle.enemy-targets', { name: u.name, ability, target: this.nameOf(struck[0]) })
        : textOf('battle.enemy-readies', { name: u.name, ability });
    await this.sayText(line);
    this.previewTiles = [];
    this.drawOverlays();
  }

  /** What a move did on the way (terrain zones): no cutaway, so the box carries it (D-061). */
  private async showMoveResult(m: ReturnType<typeof moveUnit>): Promise<void> {
    if (!m.zoneHits.length) return;
    for (const t of m.zoneHits) {
      const v = this.views.get(t.unitId);
      if (v) {
        v.hp = t.hpAfter;
        this.sync(v);
      }
      for (const l of targetLines('', t)) await this.sayText(l);
    }
    this.tallyXp(m.xp);
    this.log.levelUps.push(...m.levelUps);
    for (const l of xpLines(m.xp, this.nameOf)) await this.sayText(l);
    for (const l of this.levelUpLines(m)) await this.sayText(l);
    if (m.waves.length) {
      this.syncAll();
      await this.sayText(textOf('battle.reinforcements'));
    }
    await this.unitsDown(m.zoneHits.filter((t) => t.knockedOut).map((t) => t.unitId));
    this.syncAll();
  }

  private showDebug(u: Unit, c: AiChoice): void {
    this.hideDebug();
    const lines = [`${u.name}: ${c.reason}`, ...c.considered.slice(0, 3).map((o) => `${o.score.toFixed(1)} ${o.abilityId ?? 'move'} @${o.moveTo.x},${o.moveTo.y}`)];
    const bg = this.add.rectangle(2, GRID_Y + 2, NATIVE_WIDTH - 4, 50, 0x000000, 0.75).setOrigin(0);
    const t = new PixelText(this, 5, GRID_Y + 4, lines.join('\n'), { maxWidth: NATIVE_WIDTH - 10, color: UiColor.green });
    this.debugBox = this.add.container(0, 0, [bg, t]).setScrollFactor(0).setDepth(UI_DEPTH + 30);
  }

  private hideDebug(): void {
    this.debugBox?.destroy();
    this.debugBox = null;
  }

  // ------------------------------------------------------------------ hero turn

  private heroTurn(u: Unit): Promise<void> {
    return new Promise((resolve) => {
      this.heroUnit = u;
      this.endHeroTurn = () => {
        this.endHeroTurn = null;
        this.lookFrom = null;
        this.closeMenu();
        this.clearOverlays();
        this.mode = 'busy';
        resolve();
      };
      this.setCursor(u.x, u.y);
      this.openCommand();
    });
  }

  private closeMenu(): void {
    this.commandOpen = false;
    this.menu?.destroy();
    this.menu = null;
    this.card?.destroy();
    this.card = null;
    this.setHelp(null);
  }

  /** A menu sized to its content and kept fully on screen, above the help line and info bar. */
  private makeMenu(items: MenuItem[], opts: Omit<MenuOptions, 'width'>): Menu {
    const label = Math.max(...items.map((i) => i.label.length));
    const detail = Math.max(0, ...items.map((i) => (i.detail ?? '').length));
    const w = Math.max(64, UiWindow.PAD + 8 + label * 6 + (detail ? 10 + detail * 6 : 0) + UiWindow.PAD + 2);
    const h = items.length * Menu.ROW_H + UiWindow.PAD * 2;
    const rightSide = (this.heroUnit?.x ?? 0) * TILE + HALF - this.cameras.main.scrollX < NATIVE_WIDTH / 2;
    const x = Phaser.Math.Clamp(rightSide ? NATIVE_WIDTH - 4 - w : 4, 2, NATIVE_WIDTH - 2 - w);
    const y = Math.max(GRID_Y + 2, Math.min(GRID_Y + 4, INFO_Y - 4 - h));
    return new Menu(this, x, y, items, { ...opts, width: w });
  }

  private openCommand(startIndex = 0): void {
    const u = this.heroUnit as Unit;
    const turn = this.state.turn;
    if (!turn || this.state.outcome !== 'ongoing') return this.endHeroTurn?.();
    // Nothing left to do (moved and acted, or two actions used so it can't move either: note 64): the turn ends.
    const canMove = canStillMove(this.state, u.id);
    if (!canMove && turn.acted) return this.endHeroTurn?.();
    this.closeMenu();
    this.clearOverlays();
    void this.snapBack();
    this.setCursor(u.x, u.y);
    const entries: { id: CommandId; item: MenuItem }[] = [];
    // On a keyboard, each entry shows its hotkey (D-232); on a phone, nothing extra.
    const key = (h: Hotkey) => (keyboardHints() ? { detail: HOTKEY_LETTER[h] } : {});
    if (canMove) entries.push({ id: 'move', item: { label: textOf('battle.cmd.move'), ...key('move') } });
    if (!turn.acted) entries.push({ id: 'ability', item: { label: textOf('battle.cmd.ability') } });
    // Wait before Item: waiting is one of the commonest commands, early in a fight especially (D-273).
    entries.push({ id: 'wait', item: { label: textOf('battle.cmd.wait'), ...key('wait') } });
    if (!turn.acted) {
      const stock = Object.values(this.state.bag).some((n) => n > 0);
      entries.push({ id: 'item', item: { label: textOf('battle.cmd.item'), disabled: !stock, ...key('item') } });
    }
    entries.push({ id: 'look', item: { label: textOf('battle.cmd.look'), ...key('menuToggle') } }); // free the cursor to look around the map (note 49)
    entries.push({ id: 'settings', item: { label: textOf('battle.cmd.settings') } }); // the field menu's settings, mid-fight (D-255)
    if (campaign().encounters[this.encounterId].practice) entries.push({ id: 'leave', item: { label: textOf('battle.cmd.leave') } }); // the training arena (D-240)
    if (devWinEnabled(this.params.debug)) entries.push({ id: 'autowin', item: { label: textOf('battle.cmd.autowin') } }); // dev mode only (Q-32)
    this.cmdIds = entries.map((e) => e.id);
    this.mode = 'menu';
    this.menu = this.makeMenu(entries.map((e) => e.item), {
      startIndex: Math.min(startIndex, entries.length - 1),
      onSelect: (i) => this.onCommand(entries[i].id, i),
    });
    this.commandOpen = true;
    this.setHelp(textOf('battle.hint.command')); // how to look around (note 49)
  }

  private onCommand(id: CommandId, index: number): void {
    const u = this.heroUnit as Unit;
    this.cmdIndex = index;
    if (id === 'look') return this.beginLook();
    if (id === 'settings') return this.openBattleSettings(index);
    void this.snapBack(); // a command is chosen: the camera goes back to the acting unit
    if (id === 'autowin') {
      if (!devWinEnabled(this.params.debug)) return;
      this.closeMenu();
      this.mode = 'busy';
      void this.devAutoWin();
      return;
    }
    if (id === 'leave') {
      this.closeMenu();
      this.mode = 'busy';
      void this.askLeave();
      return;
    }
    if (id === 'wait') {
      this.closeMenu();
      this.mode = 'busy';
      void this.perform(u.id, { type: 'wait' }).then(() => this.endHeroTurn?.());
      return;
    }
    if (id === 'move') {
      this.closeMenu();
      this.reach = reachableTiles(this.state, u).filter((t) => !(t.x === u.x && t.y === u.y));
      this.drawOverlays();
      this.mode = 'move';
      this.setHelp(textOf('battle.hint.move'));
      this.setCursor(u.x, u.y);
      return;
    }
    if (id === 'ability') return this.openAbilities();
    this.openItems(index);
  }

  /**
   * The practice fight's Leave (D-240): asked first, with No as the default so a stray tap never ends the fight. Yes ends the
   * hero's turn and the battle loop stops; the end of battle runs as usual (the XP earned is kept, levels are paid out), with no drops.
   */
  private async askLeave(): Promise<void> {
    await this.msgChain;
    const pick = await askDialogue(this, { text: textOf('battle.leave-ask') }, ['Yes', 'No'], { cancel: 1, start: 1 }, { focus: this.dialogueFocus, avoid: this.dialogueAvoid });
    if (!this.alive) return;
    if (pick !== 0) return this.openCommand(this.cmdIndex);
    this.leaving = true;
    this.endHeroTurn?.();
  }

  /** Dev-mode Auto win (Q-32): knock every foe out, play their unitDown triggers, then let the normal end of battle run (victory lines and event included). */
  private async devAutoWin(): Promise<void> {
    const ids = forceVictory(this.state);
    this.syncAll();
    await this.unitsDown(ids);
    this.syncAll();
    this.endHeroTurn?.();
  }

  private abilityEntries(u: Unit): { def: AbilityDef; item: MenuItem; reason: string | null }[] {
    return u.abilities.map((aid) => {
      const def = getAbility(aid);
      const gate = gateError(u, def, !!this.state.turn?.moved);
      const reason = gate ?? (u.mana < def.cost ? textOf('battle.no-mp') : validTargets(this.state, u.id, aid).length === 0 ? textOf('battle.no-target') : null);
      return { def, reason, item: { label: def.name, detail: def.cost ? `${def.cost}MP` : textOf('battle.free'), disabled: reason !== null } };
    }).map((e, i) => (keyboardHints() && i < 3 ? { ...e, item: { ...e.item, label: `${'ASD'[i]} ${e.item.label}` } } : e));
  }

  /**
   * The original game's battle hotkeys (D-232), on the hero's turn: W waits, M moves, I opens the items, A, S and D aim the first,
   * second and third ability straight away, and Q hides or shows the menu (the look-around view). They act only where the menu
   * itself could, and never while a scene, an attack or the enemies' turns are playing.
   */
  private onHotkey(h: Hotkey): void {
    const u = this.heroUnit;
    const turn = this.state.turn;
    if (this.inputLocked || !u || !turn || turn.unitId !== u.id) return;
    if (h === 'menuToggle') {
      if (this.mode === 'look') return this.endLook();
      if (this.mode === 'menu' && this.commandOpen) return this.beginLook();
      return;
    }
    if (this.mode !== 'menu') return;
    const at = (id: string) => this.cmdIds.indexOf(id);
    if (h === 'wait') return this.onCommand('wait', Math.max(0, at('wait')));
    if (h === 'move') {
      if (canStillMove(this.state, u.id)) this.onCommand('move', Math.max(0, at('move')));
      return;
    }
    if (h === 'item') {
      if (!turn.acted && Object.values(this.state.bag).some((n) => n > 0)) this.onCommand('item', Math.max(0, at('item')));
      return;
    }
    if (turn.acted) return;
    const n = h === 'ability1' ? 0 : h === 'ability2' ? 1 : 2;
    const e = this.abilityEntries(u)[n];
    if (!e) return;
    if (e.reason) return this.flashMsg(e.reason);
    this.lastAbilityIndex = n;
    this.cmdIndex = Math.max(0, at('ability'));
    this.startAim(e.def);
  }

  private openAbilities(): void {
    const u = this.heroUnit as Unit;
    this.closeMenu();
    const entries = this.abilityEntries(u);
    this.mode = 'menu';
    this.menu = this.makeMenu(entries.map((e) => e.item), {
      startIndex: this.lastAbilityIndex,
      onSelect: (i) => {
        this.lastAbilityIndex = i;
        this.startAim(entries[i].def);
      },
      onCancel: () => this.openCommand(this.cmdIndex),
      onHighlight: (i) => this.showAbilityCard(u, entries[i].def, entries[i].reason),
    });
    this.showAbilityCard(u, entries[Math.min(this.lastAbilityIndex, entries.length - 1)].def, entries[Math.min(this.lastAbilityIndex, entries.length - 1)].reason);
  }

  /**
   * The shared ability card (playtest note 4) for the highlighted ability. It is the screen's width, so it reads at a glance, just
   * under the ability menu or at the bottom of the map view, whichever leaves the acting hero in sight; when both would cover the
   * hero it narrows to the menu's side of the screen (the menu always sits on the side away from the hero). A reason the ability
   * can't be used now goes on the help line.
   */
  private showAbilityCard(u: Unit, def: AbilityDef, reason: string | null): void {
    const menu = this.menu;
    if (!menu) return;
    const cam = this.cameras.main;
    const model = abilityCard(def, campaign(), { pool: campaign().heroes[u.defId]?.poolName, level: u.level, stats: u });
    const heroL = tilePx(u.x) - cam.scrollX - 2;
    const heroT = tilePy(u.y) - cam.scrollY - 4;
    const covers = (x: number, y: number, w: number, h: number) => x < heroL + TILE + 4 && x + w > heroL && y < heroT + TILE + 8 && y + h > heroT;
    const under = menu.y + menu.win.h + 2;
    const place = (x: number, w: number): { y: number; ok: boolean } => {
      const card = this.cardOfWidth(w, x);
      const h = card.show(model, { title: false });
      const bottom = INFO_Y - 2 - h;
      for (const y of [Math.min(under, bottom), bottom]) if (!covers(x, y, w, h)) return { y, ok: true };
      return { y: Math.min(under, bottom), ok: false };
    };
    const full = place(4, NATIVE_WIDTH - 8);
    let at = full;
    if (!full.ok) {
      const left = menu.x + menu.win.w / 2 < NATIVE_WIDTH / 2;
      const w = Phaser.Math.Clamp(left ? heroL - 8 : NATIVE_WIDTH - 4 - (heroL + TILE + 8), 160, NATIVE_WIDTH - 8);
      at = place(left ? 4 : NATIVE_WIDTH - 4 - w, w);
    }
    this.card?.setY(at.y);
    this.setHelp(reason, UiColor.orange);
  }

  /** The battle's ability card at this width and x (made again when the width changes). */
  private cardOfWidth(w: number, x: number): AbilityCard {
    if (!this.card || this.card.w !== w) {
      this.card?.destroy();
      this.card = new AbilityCard(this, x, 0, w, UI_DEPTH + 9);
    }
    return this.card.setX(x);
  }

  private startAim(def: AbilityDef): void {
    const u = this.heroUnit as Unit;
    this.closeMenu();
    this.pendingAbility = def.id;
    this.aimTiles = validTargets(this.state, u.id, def.id);
    this.drawOverlays();
    this.mode = 'aim';
    const left = this.state.turn?.flurry?.left;
    this.setHelp(left ? textOf('battle.hint.flurry', { ability: def.name, n: left }) : textOf('battle.hint.aim', { ability: def.name }));
    // start on the legal tile that would hit the most enemies, nearest first
    let best = this.aimTiles[0];
    let bestScore = -1;
    for (const a of this.aimTiles) {
      const p = previewAbility(this.state, u.id, def.id, a);
      const score = p.enemyIds.length * 10 - Math.abs(a.x - u.x) - Math.abs(a.y - u.y) * 0.5;
      if (score > bestScore) {
        bestScore = score;
        best = a;
      }
    }
    this.setCursor(best.x, best.y);
    this.updateAimPreview();
  }

  private updateAimPreview(): void {
    const u = this.heroUnit as Unit;
    this.previewTiles = [];
    if (this.pendingAbility && this.aimTiles.some((t) => t.x === this.cur.x && t.y === this.cur.y)) {
      const p = previewAbility(this.state, u.id, this.pendingAbility, this.cur);
      if (p.valid) {
        this.previewTiles = p.tiles;
        const verb = getAbility(this.pendingAbility).verb;
        const friends = verb === 'damage' || verb === 'debuff' ? p.allyIds.map(this.nameOf) : [];
        if (friends.length) {
          this.setHelp(textOf('battle.warning-friendly', { names: friends.join(', ') }), p.allyIds.includes(u.id) ? UiColor.red : UiColor.orange);
          this.drawOverlays();
          return;
        }
      }
    }
    this.setHelp(this.modeHint());
    this.drawOverlays();
  }

  /** The same settings list as the field menu (D-255). Changes apply at once; B goes back to the command menu. */
  private openBattleSettings(index: number): void {
    this.closeMenu();
    this.mode = 'busy';
    openSettingsMenu(this, Math.floor((NATIVE_WIDTH - SETTINGS_MENU_WIDTH) / 2), GRID_Y + 4, () => this.openCommand(index));
  }

  private openItems(index: number): void {
    this.closeMenu();
    const ids = Object.keys(this.state.bag).filter((k) => this.state.bag[k] > 0);
    this.mode = 'menu';
    this.menu = this.makeMenu(ids.map((id) => ({ label: getItem(id).name, detail: `x${this.state.bag[id]}` })), {
      onSelect: (i) => this.startItemTarget(ids[i]),
      onCancel: () => this.openCommand(index),
      onHighlight: (i) => this.setHelp(getItem(ids[i]).description),
    });
  }

  private startItemTarget(itemId: string): void {
    const u = this.heroUnit as Unit;
    this.closeMenu();
    this.pendingItem = itemId;
    this.itemTiles = this.state.units
      .filter((v) => v.side === 'hero' && (v.id === u.id || Math.abs(v.x - u.x) + Math.abs(v.y - u.y) === 1))
      .map((v) => ({ x: v.x, y: v.y }));
    this.drawOverlays();
    this.mode = 'itemTarget';
    this.setHelp(textOf('battle.hint.item'));
    this.setCursor(u.x, u.y);
  }

  // ------------------------------------------------------------------ input

  private onPress(a: InputAction): void {
    if (this.inputLocked) return;
    if (this.mode === 'menu') {
      if (a === 'menu' && this.menu) this.beginLook(); // the menu key looks around too (note 49)
      return;
    }
    if (this.mode === 'busy') return;
    if (this.mode === 'look' && a === 'confirm') return this.endLook();
    if (a === 'up') this.moveCursor(0, -1);
    else if (a === 'down') this.moveCursor(0, 1);
    else if (a === 'left') this.moveCursor(-1, 0);
    else if (a === 'right') this.moveCursor(1, 0);
    else if (a === 'confirm') this.confirmCursor();
    else if (a === 'cancel' || a === 'menu') this.cancelCursor();
  }

  private moveCursor(dx: number, dy: number): void {
    this.setCursor(this.cur.x + dx, this.cur.y + dy);
    if (this.mode === 'aim') this.updateAimPreview();
  }

  // ---- looking around (notes 49, 51)

  /** Look around: the menu hides completely, the cursor is free, and the camera can be moved by the arrows or by dragging. Ending it returns to the acting unit. */
  private beginLook(): void {
    if (this.mode !== 'menu' || !this.menu) return;
    this.lookHelp = this.helpShown;
    this.lookFrom ??= this.camGoal ?? { x: this.cameras.main.scrollX, y: this.cameras.main.scrollY };
    this.menu.setEnabled(false).setVisible(false);
    this.card?.setVisible(false);
    this.mode = 'look';
    this.setHelp(textOf('battle.hint.look'));
  }

  private endLook(): void {
    if (this.mode !== 'look') return;
    const u = this.heroUnit as Unit;
    const menu = this.menu;
    menu?.setVisible(true);
    this.card?.setVisible(true);
    // The menu listens for the same key press as this scene (A, B, the menu key): it takes input again only once this press is over, or it would act on the press that ended the look.
    queueMicrotask(() => menu?.setEnabled(true));
    this.mode = 'menu';
    void this.snapBack();
    this.setCursor(u.x, u.y);
    this.setHelp(this.lookHelp || null);
    this.lookHelp = null;
  }

  /** The camera goes back to where it was before the player looked around, so the acting unit is as framed as it was. */
  private snapBack(): Promise<void> {
    const from = this.lookFrom;
    this.lookFrom = null;
    if (!from) return Promise.resolve();
    const cam = this.cameras.main;
    const now = this.camGoal ?? { x: cam.scrollX, y: cam.scrollY };
    if (Math.round(now.x) === from.x && Math.round(now.y) === from.y) return Promise.resolve();
    return this.glide(from);
  }

  /** Dragging pans the map whenever the player is choosing: at a menu or aiming (not while a scene or a turn is playing). */
  private canPan(): boolean {
    return !this.inputLocked && !this.runner.running && ['menu', 'look', 'move', 'aim', 'itemTarget'].includes(this.mode);
  }

  private onPointerDown(p: Phaser.Input.Pointer): void {
    this.drag = null;
    if (this.inputLocked || p.y >= VIEW_H) return; // the info bar is not the map
    const cam = this.cameras.main;
    this.drag = { x: p.x, y: p.y, scroll: { x: cam.scrollX, y: cam.scrollY }, panning: false };
  }

  private onPointerMove(p: Phaser.Input.Pointer): void {
    const d = this.drag;
    if (!d || !p.isDown) return;
    if (!d.panning) {
      if (Math.hypot(p.x - d.x, p.y - d.y) < DRAG_PX) return;
      if (!this.canPan()) return;
      d.panning = true;
      this.finishGlide(); // the player has the camera now
      d.scroll = { x: this.cameras.main.scrollX, y: this.cameras.main.scrollY };
      if (this.mode === 'menu') this.beginLook(); // the menu hides while the map is being looked at
    }
    const maxX = Math.max(0, this.state.width * TILE - NATIVE_WIDTH);
    const maxY = Math.max(0, this.state.height * TILE + GRID_Y - VIEW_H);
    this.cameras.main.setScroll(Phaser.Math.Clamp(Math.round(d.scroll.x - (p.x - d.x)), 0, maxX), Phaser.Math.Clamp(Math.round(d.scroll.y - (p.y - d.y)), 0, maxY));
    this.camGoal = null;
  }

  private onPointerUp(p: Phaser.Input.Pointer): void {
    const d = this.drag;
    this.drag = null;
    if (d && !d.panning) this.onTap(p); // a press that never moved is a tap
  }

  private onTap(p: Phaser.Input.Pointer): void {
    if (this.inputLocked) return;
    if (p.y >= VIEW_H) return; // the info bar is not the map
    const w = this.cameras.main.getWorldPoint(p.x, p.y);
    const x = Math.floor(w.x / TILE);
    const y = Math.floor((w.y - GRID_Y) / TILE);
    if (x < 0 || y < 0 || x >= this.state.width || y >= this.state.height) return;
    if (this.mode === 'busy') return;
    if (this.mode === 'look' && x === this.heroUnit?.x && y === this.heroUnit?.y) return this.endLook(); // tap the acting unit to go back
    if (this.mode === 'menu' || this.mode === 'look') {
      this.setCursor(x, y);
      return;
    }
    if (x === this.cur.x && y === this.cur.y) this.confirmCursor();
    else {
      this.setCursor(x, y);
      if (this.mode === 'aim') this.updateAimPreview();
    }
  }

  private cancelCursor(): void {
    if (this.mode === 'look') this.endLook();
    else if (this.mode === 'move') this.openCommand(this.cmdIndex);
    else if (this.mode === 'aim' && this.state.turn?.flurry) {
      // Mid-Flurry there is no going back to the menu: B gives up the blows that are left.
      const u = this.heroUnit as Unit;
      this.clearOverlays();
      this.runHeroAction(() => this.perform(u.id, { type: 'wait' }), () => undefined);
    } else if (this.mode === 'aim') {
      this.clearOverlays();
      this.openAbilities();
    } else if (this.mode === 'itemTarget') {
      this.clearOverlays();
      this.openItems(this.cmdIndex);
    }
  }

  private confirmCursor(): void {
    const u = this.heroUnit as Unit;
    const at = (list: Point[]) => list.some((t) => t.x === this.cur.x && t.y === this.cur.y);
    if (this.mode === 'move') {
      if (this.cur.x === u.x && this.cur.y === u.y) return this.openCommand(this.cmdIndex);
      if (!at(this.reach)) return this.flashMsg(textOf('battle.out-of-reach'));
      const dest = { ...this.cur };
      const path = findPath(this.state, u, dest);
      const moved = path ? moveUnit(this.state, u.id, dest, this.rng) : null;
      if (!path || !moved?.ok) return this.flashMsg(textOf('battle.cannot-go'));
      this.mode = 'busy';
      this.clearOverlays();
      void this.walk(this.views.get(u.id) as UnitView, path, 90)
        .then(() => this.showMoveResult(moved))
        .then(() => {
          this.syncAll();
          if (checkOutcome(this.state) !== 'ongoing' || u.knockedOut) this.endHeroTurn?.();
          else this.openCommand(0);
        });
    } else if (this.mode === 'aim') {
      if (!at(this.aimTiles) || !this.pendingAbility) return this.flashMsg(textOf('battle.bad-target'));
      const aim = { ...this.cur };
      const aid = this.pendingAbility;
      this.runHeroAction(() => this.perform(u.id, { type: 'ability', abilityId: aid, target: aim }), () => this.updateAimPreview());
    } else if (this.mode === 'itemTarget') {
      const target = this.subjectAt(this.cur);
      if (!at(this.itemTiles) || !target || !this.pendingItem) return this.flashMsg(textOf('battle.hint.item'));
      const item = this.pendingItem;
      this.runHeroAction(() => this.perform(u.id, { type: 'item', itemId: item, targetId: target.id }), () => undefined);
    }
  }

  private runHeroAction(act: () => Promise<ActionResult>, onFail: () => void): void {
    const prev = this.mode;
    this.mode = 'busy';
    void act().then((r) => {
      if (!this.alive) return;
      if (!r.ok) {
        this.mode = prev;
        this.flashMsg(r.error ?? textOf('battle.cannot'));
        onFail();
        return;
      }
      this.clearOverlays();
      this.syncAll();
      const outcome = checkOutcome(this.state);
      void this.showWaveReports().then(() => {
        const hero = this.heroUnit;
        if (outcome !== 'ongoing' || this.state.outcome !== 'ongoing') this.endHeroTurn?.();
        else if (r.flurryLeft && hero && !hero.knockedOut && r.abilityId) this.startAim(getAbility(r.abilityId)); // Flurry of Blows (D-300): pick the next blow's target
        else this.openCommand(0);
      });
    });
  }

  // ------------------------------------------------------------------ end of battle

  private async finish(): Promise<void> {
    if (this.ended) return;
    this.ended = true;
    this.mode = 'busy';
    this.clearOverlays();
    this.hideDebug();
    const s = this.state;
    const outcome = this.leaving ? 'left' : s.outcome === 'victory' ? 'victory' : 'defeat';
    // The levels the XP bought are paid out now, with the full refill (D-208); a piece of gear the party owns is off the drop table (D-211).
    const c = concludeBattle(s, this.rng, session.dropPity, [...session.gear, ...partyMembers().flatMap((h) => (h.gear ? [h.gear] : []))]);
    session.dropPity = c.nextBattleBonus;
    session.gear.push(...c.gear);
    this.log.levelUps.push(...c.levelUps);
    applyHeroProgress(c.heroes);
    for (const k of Object.keys(session.bag)) delete session.bag[k];
    Object.assign(session.bag, c.bag);
    this.syncAll();
    await this.delay(700);

    const heroes = s.units.filter((u) => u.side === 'hero').map((u) => u.name);
    const partyName = heroes.length <= 2 ? heroes.join(' and ') : textOf('battle.party');
    if (outcome === 'victory') {
      audio.stopMusic();
      const fanfare = campaign().manifest.music?.victory;
      if (fanfare) audio.playJingle(fanfare);
    }
    const lines = this.log.resultLines(outcome, partyName, c.drops);
    await this.sayAll(lines);
    // The victory scene plays here, on the battle map, before the screen leaves it (note 19). The field's `victory` event follows on arrival.
    if (outcome === 'victory') {
      await this.clearFallenEnemies();
      await this.story({ on: 'victoryScene', encounter: this.encounterId });
    }
    if (!this.alive) return;
    const back: FieldData = { battle: { encounterId: this.encounterId, outcome } };
    fadeTo(this, SceneKey.Field, back, 300);
  }

  /** After a win the beaten enemies clear from the map before the victory scene (the original's scenes play on an empty field). */
  private async clearFallenEnemies(): Promise<void> {
    const gone = [...this.views.values()].filter((v) => v.unit.side === 'enemy' && !v.unit.fled);
    if (!gone.length) return;
    await Promise.all(gone.map((v) => this.tween({ targets: v.sprite, alpha: 0, duration: 400 })));
    for (const v of gone) {
      v.unit.fled = true;
      v.sprite.setVisible(false);
    }
    this.syncAll();
  }

  // ------------------------------------------------------------------ story events (battle host)

  /** Fire a battle trigger (battleStart, round, unitDown) through the runner. */
  private async story(e: TriggerEvent): Promise<void> {
    if (!this.alive) return;
    const prev = this.mode;
    this.mode = 'busy';
    await this.msgChain;
    const ran = await this.runner.fire(e);
    this.syncAll();
    if (ran && this.alive) await this.backInside();
    this.mode = prev;
  }

  /** unitDown triggers for every newly downed unit (with its tag and monster id). */
  private async unitsDown(ids: string[]): Promise<void> {
    for (const id of ids) {
      const u = this.state.units.find((v) => v.id === id);
      if (!u) continue;
      await this.story({ on: 'unitDown', encounter: this.encounterId, tag: u.tag, monster: u.kind === 'monster' ? u.defId : undefined });
    }
  }

  async ask(line: UiLine, choices: string[]): Promise<number> {
    await this.msgChain;
    await this.centreOn(line.focus ?? line.who);
    return askDialogue(this, line, choices, {}, { focus: this.dialogueFocus, avoid: this.dialogueAvoid });
  }

  wait(ms: number): Promise<void> {
    return this.delay(ms);
  }

  refresh(): void {
    if (this.alive) this.syncAll();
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

  private async storySpawnWave(waveId: string): Promise<void> {
    const units = spawnWave(this.state, waveId);
    takeWaveReports(this.state);
    if (!units.length) return;
    this.syncAll();
    await this.sayText(this.arrivalText(units.map((u) => u.id)));
  }

  /** The `appear` action: the offstage enemies with a tag fade onto the map (and the battle music, if it was waiting, starts with them). */
  private async storyAppear(tag: string, ms = 900, frame = false): Promise<void> {
    const views = [...this.views.values()].filter((v) => v.unit.tag === tag && this.offstage.has(v.unit.id));
    if (!views.length) return;
    if (frame) {
      // `frame`: the camera glides to where they come in first (the middle of their tiles; the first of them is the scene's focus), so the player sees them arrive
      const xs = views.map((v) => v.unit.x);
      const ys = views.map((v) => v.unit.y);
      this.sceneFocus = views[0].sprite;
      await this.scrollTo([{ x: Math.round(xs.reduce((a, b) => a + b, 0) / xs.length), y: Math.round(ys.reduce((a, b) => a + b, 0) / ys.length) }]);
    }
    this.startWaitingMusic();
    for (const v of views) {
      this.offstage.delete(v.unit.id);
      this.place(v, v.unit.x, v.unit.y);
      v.sprite.setAlpha(0);
    }
    this.syncAll();
    for (const v of views) v.sprite.setAlpha(0); // sync placed them whole: they start from nothing
    await Promise.all(views.map((v) => this.tween({ targets: v.sprite, alpha: 1, duration: ms, ease: 'Sine.easeIn' })));
  }

  private startWaitingMusic(): void {
    if (!this.musicWaiting) return;
    this.musicWaiting = false;
    const song = campaign().encounters[this.encounterId].music;
    if (song) audio.playMusic(song);
  }

  /** The opening scene is over: whatever it left offstage or silent comes in now, so a scene that never named them can't leave a fight with invisible enemies. */
  private async endOpening(): Promise<void> {
    this.startWaitingMusic();
    if (!this.offstage.size) return;
    this.offstage.clear();
    this.syncAll();
  }

  /** The `stage` action: every move starts together; resolves when the slowest ends. The camera first frames where the actors are and where they go. */
  private async storyStage(moves: StageMove[]): Promise<void> {
    const actors = moves.map((m) => ({ m, a: this.stageActor(m.actor) }));
    const marks: Point[] = [];
    for (const { m, a } of actors) {
      if (!a) continue;
      marks.push(a.tile);
      if (m.to && m.to.x >= 0 && m.to.y >= 0 && m.to.x < this.state.width && m.to.y < this.state.height) marks.push(m.to);
    }
    this.sceneFocus = actors.find((x) => x.a)?.a?.sprite ?? this.sceneFocus;
    if (marks.length) await this.scrollTo(marks);
    await Promise.all(actors.map(({ m, a }) => (a ? this.stageOne(m, a) : Promise.resolve())));
    this.syncAll();
  }

  private stageActor(name: string): { sprite: Phaser.GameObjects.Sprite; tile: Point; view?: UnitView } | null {
    const prop = this.propSprites.get(name);
    if (prop) return { sprite: prop, tile: { x: Math.floor(prop.x / TILE), y: Math.floor((prop.y - GRID_Y) / TILE) } };
    const unit = this.state.units.find((u) => u.tag === name) ?? this.state.units.find((u) => u.id === name);
    const view = unit && this.views.get(unit.id);
    return view ? { sprite: view.sprite, tile: { x: view.unit.x, y: view.unit.y }, view } : null;
  }

  private async stageOne(m: StageMove, a: NonNullable<ReturnType<BattleScene['stageActor']>>): Promise<void> {
    const ms = m.ms ?? 500;
    const s = a.sprite;
    if (m.pose && !a.view) await this.tween({ targets: s, angle: m.pose === 'upright' ? 0 : 90, duration: ms, ease: 'Power2' });
    if (!this.alive) return;
    const v = a.view;
    if (!m.to && !m.exit) {
      if (m.face) this.faceActor(a, m.face);
      return;
    }
    const unitLift = v && this.isFlyer(v.unit) ? FLYER_LIFT : 0;
    // A prop is centred on its tile (it lay on its side); a unit stands with its feet on the tile's lower edge.
    const cx = (tx: number) => tilePx(tx) + HALF;
    const cy = (ty: number) => (v ? tilePy(ty) + TILE - unitLift : tilePy(ty) + HALF + 1);
    let x = s.x;
    let y = s.y;
    if (m.to) {
      x = cx(m.to.x);
      y = cy(m.to.y);
    } else if (m.exit === 'left') x = -TILE;
    else if (m.exit === 'right') x = (this.state.width + 1) * TILE;
    else if (m.exit === 'up') y = GRID_Y - TILE;
    else if (m.exit === 'down') y = GRID_Y + (this.state.height + 1) * TILE;
    const walkDir = this.dirTo({ x: s.x, y: s.y }, { x, y });
    if (v) {
      v.moving = true;
      v.facing = walkDir;
      v.sprite.setFrame(mapFrameIndex(`${v.facing}0` as MapFrame));
    } else s.setFrame(mapFrameIndex(`${walkDir}0` as MapFrame));
    await this.tween({ targets: s, x, y, duration: ms, ease: 'Power1' });
    if (!this.alive) return;
    if (m.exit) {
      s.setVisible(false);
      if (v) v.unit.fled = true;
    } else if (v && m.to) {
      v.unit.x = m.to.x;
      v.unit.y = m.to.y;
    }
    if (v) {
      v.moving = false;
      if (!m.exit) this.place(v, v.unit.x, v.unit.y);
    }
    if (m.face && !m.exit) this.faceActor(a, m.face);
  }

  private faceActor(a: NonNullable<ReturnType<BattleScene['stageActor']>>, dir: Direction): void {
    if (a.view) a.view.facing = dir;
    a.sprite.setFrame(mapFrameIndex(`${dir}0` as MapFrame));
  }

  private async storyDefeatTag(tag: string): Promise<void> {
    const ids = defeatTag(this.state, tag);
    if (!ids.length) return;
    this.syncAll();
    for (const id of ids) await this.sayText(textOf('battle.collapses', { name: this.nameOf(id) }));
    checkOutcome(this.state);
    await this.showWaveReports();
  }

  /** Waves that came outside an action, a move or a turn start (checkOutcome after a story action). */
  private async showWaveReports(): Promise<void> {
    const reports = takeWaveReports(this.state);
    if (!reports.length) return;
    this.syncAll();
    for (const w of reports) await this.sayText(this.arrivalText(w.unitIds));
  }
}
