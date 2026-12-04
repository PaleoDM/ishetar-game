/**
 * SAVE SELECT (D-081), hosted by Miss Tibbets: her large portrait on the left, three slot cards
 * beside her, Settings and Import under her. The newest save is pre-selected (that is Continue).
 *
 *   empty slot  -> New Game (she asks first)
 *   filled slot -> a small menu: Continue, Export, Delete (she confirms)
 *   Import      -> paste a code or pick a file, then choose a slot
 *
 * Everything she says goes through the one text box (D-060). Keys and the touch pad drive it all;
 * a tap on a card selects and opens it. The companion panel idles (no party yet).
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { campaign } from '../../campaign';
import { hudBus } from '../../hud/bus';
import { input, type Action } from '../../platform/input';
import { Menu, UI_DEPTH, UiColor, UiWindow, addText, addWindow, askDialogue, openExportOverlay, openImportOverlay, showDialogue, type MenuItem } from '../../ui';
import { portraitKey } from '../art';
import { SAVE_SLOTS, browserStorage, deleteSave, loadSave, readSlotFile, storeSaveFile } from '../save';
import { encodeSaveCode, importRefusal, importSaveText, saveFileName } from '../saveCode';
import { activeSlot, replaceSession } from '../session';
import { brokenLabel, formatPlayTime, formatSavedAt, latestSlot, listSlots, type SlotView } from '../slots';
import { SceneKey } from './keys';
import { listOf, textOf } from '../text';
import { GAME_TITLE, HOST } from './menuText';
import { openSettingsMenu } from './settingsMenu';

const LEFT_X = 4;
const LEFT_W = 76;
const CARD_X = 86;
const CARD_W = NATIVE_WIDTH - CARD_X - 4;
const CARD_H = 44;
const CARD_GAP = 2;
const CARD_Y0 = 6;
const INNER_CHARS = Math.floor((CARD_W - 16) / 6);

type Focus = 'slots' | 'misc';

const cardY = (i: number) => CARD_Y0 + i * (CARD_H + CARD_GAP);
const clip = (text: string, n: number) => (text.length <= n ? text : `${text.slice(0, n - 1)}.`);

export class SaveSelectScene extends Phaser.Scene {
  private views: SlotView[] = [];
  private cursor = 0;
  private focus: Focus = 'slots';
  private busy = false;
  private leaving = false;
  private cards: Phaser.GameObjects.GameObject[] = [];
  private frame: Phaser.GameObjects.Rectangle | null = null;
  private misc: Menu | null = null;
  /** Back from the hero choice: she only repeats her question. */
  private again = false;

  constructor() {
    super(SceneKey.Saves);
  }

  init(data?: { again?: boolean }): void {
    this.again = !!data?.again;
  }

  create(): void {
    this.busy = true; // until the greeting has been said
    this.leaving = false;
    this.focus = 'slots';
    this.cards = [];
    hudBus.set({ mode: 'other', title: GAME_TITLE, subtitle: 'A: choose   B: back' });
    this.cameras.main.setBackgroundColor(0x0c1038);
    for (let y = 0; y < NATIVE_HEIGHT; y += 4) {
      const t = y / NATIVE_HEIGHT;
      this.add.rectangle(0, y, NATIVE_WIDTH, 4, (Math.round(0x0c + 0x12 * t) << 16) | (Math.round(0x10 + 0x14 * t) << 8) | Math.round(0x38 + 0x2a * t)).setOrigin(0);
    }

    // Miss Tibbets, large, on the left (nothing there if the art pack has no portrait for her yet).
    let belowHost = CARD_Y0;
    const key = portraitKey(HOST.artId);
    if (key && this.textures.exists(key)) {
      const src = this.textures.get(key).getSourceImage();
      const k = Math.max(1, Math.min(Math.floor((LEFT_W - 12) / src.width), Math.floor(104 / src.height)));
      const w = src.width * k + 12;
      const h = src.height * k + 12;
      addWindow(this, LEFT_X, CARD_Y0, Math.max(LEFT_W, w), h);
      this.add.image(LEFT_X + Math.floor((Math.max(LEFT_W, w) - src.width * k) / 2), CARD_Y0 + 6, key).setOrigin(0).setScale(k).setDepth(UI_DEPTH + 1);
      belowHost = CARD_Y0 + h + 4;
    }
    this.misc = new Menu(this, LEFT_X, belowHost, [{ label: 'Settings' }, { label: 'Import' }], {
      width: LEFT_W,
      onCancel: () => this.setFocus('slots'),
      onSide: (_i, d) => d === 1 && this.setFocus('slots'),
      onSelect: (i) => void this.run(() => (i === 0 ? this.settingsScreen() : this.importFlow())),
    });
    this.misc.setEnabled(false);

    this.refresh();
    this.cursor = Math.max(0, (latestSlot(this.views) ?? 1) - 1);
    this.drawFrame();

    this.cameras.main.fadeIn(300, 0, 0, 0);
    const off = input.onPress((a) => this.onPress(a));
    const onTap = (p: Phaser.Input.Pointer) => this.onTap(p);
    this.input.on('pointerdown', onTap);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      off();
      this.input.off('pointerdown', onTap);
    });

    // Her words are the original game's (D-135): three lines, then the question, and the slots appear with that last line.
    this.showCards(false);
    this.time.delayedCall(400, () =>
      void this.run(async () => {
        if (!this.again) {
          const intro: string[] = [];
          for (let k = 1; campaign().text?.[`tibbets.intro.${k}`] !== undefined || (k === 1 && textOf('tibbets.intro.1') !== 'tibbets.intro.1'); k++) intro.push(textOf(`tibbets.intro.${k}`));
          await showDialogue(this, intro.map((text) => ({ speaker: HOST.name, text })));
        }
        this.showCards(true);
        await this.say(textOf('tibbets.ask'));
      }),
    );
  }

  // ------------------------------------------------------------------ drawing

  private refresh(): void {
    this.views = listSlots(browserStorage(), campaign().id, SAVE_SLOTS);
    this.cards.forEach((o) => o.destroy());
    this.cards = [];
    this.views.forEach((v, i) => this.drawCard(v, CARD_X, cardY(i)));
  }

  private drawCard(v: SlotView, x: number, y: number): void {
    const put = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.cards.push(o);
      return o;
    };
    put(addWindow(this, x, y, CARD_W, CARD_H));
    const left = x + 8;
    const right = x + CARD_W - 8;
    put(addText(this, left, y + 7, `SLOT ${v.slot}`, { color: UiColor.gold }));
    if (v.kind === 'empty') {
      put(addText(this, left, y + 19, '- Empty -', { color: UiColor.dim }));
      put(addText(this, left, y + 30, 'New Game', { color: UiColor.gray }));
    } else if (v.kind === 'broken') {
      put(addText(this, left, y + 19, brokenLabel(v.reason), { color: UiColor.red }));
      put(addText(this, left, y + 30, 'Delete to reuse it', { color: UiColor.gray }));
    } else {
      // The chapter seam: shown only when the campaign's saves carry one (save.ts chapterLabel).
      // A save made before chapters existed has no label: it is in the first chapter.
      const chapter = v.summary.chapter ?? campaign().manifest.chapters?.[0]?.label;
      if (chapter) put(addText(this, right, y + 7, clip(chapter, 16), { align: 'right', color: UiColor.blue }));
      put(addText(this, left, y + 19, clip(v.summary.mapName, INNER_CHARS)));
      put(addText(this, left, y + 30, `Lv${v.summary.level} ${formatPlayTime(v.summary.playMs)}`, { color: UiColor.gray }));
      put(addText(this, right, y + 30, formatSavedAt(v.savedAt), { align: 'right', color: UiColor.gray }));
    }
  }

  private drawFrame(): void {
    this.frame?.destroy();
    this.frame = null;
    if (this.focus !== 'slots') return;
    const f = this.add.rectangle(CARD_X - 1, cardY(this.cursor) - 1, CARD_W + 2, CARD_H + 2).setOrigin(0).setStrokeStyle(1, UiColor.gold).setDepth(UI_DEPTH + 5);
    this.tweens.add({ targets: f, alpha: 0.45, duration: 420, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    this.frame = f;
  }

  /** Hide or show the slot cards (a picker takes their place for a moment). */
  private showCards(visible: boolean): void {
    this.cards.forEach((o) => (o as Phaser.GameObjects.Container).setVisible(visible));
    this.frame?.setVisible(visible);
  }

  private setFocus(f: Focus): void {
    this.focus = f;
    this.misc?.setEnabled(f === 'misc' && !this.busy);
    this.drawFrame();
  }

  // ------------------------------------------------------------------ input

  private onPress(a: Action): void {
    if (this.busy || this.leaving || this.focus !== 'slots') return;
    if (a === 'up') this.moveCursor(-1);
    else if (a === 'down') this.moveCursor(1);
    else if (a === 'left') this.setFocus('misc');
    else if (a === 'confirm') this.activate();
    else if (a === 'cancel') this.goBack();
  }

  private onTap(p: Phaser.Input.Pointer): void {
    if (this.busy || this.leaving) return;
    const i = this.views.findIndex((_, n) => p.x >= CARD_X && p.x < CARD_X + CARD_W && p.y >= cardY(n) && p.y < cardY(n) + CARD_H);
    if (i < 0) return;
    this.cursor = i;
    this.setFocus('slots');
    this.activate();
  }

  private moveCursor(d: number): void {
    this.cursor = (this.cursor + d + this.views.length) % this.views.length;
    this.drawFrame();
  }

  private goBack(): void {
    this.leaving = true;
    this.cameras.main.fadeOut(250, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Title));
  }

  /** Run one flow with input locked; everything it opens (text box, menus, overlays) owns the keys until it returns. */
  private async run(flow: () => Promise<void>): Promise<void> {
    if (this.leaving) return;
    this.busy = true;
    this.misc?.setEnabled(false);
    try {
      await flow();
    } finally {
      if (!this.leaving) {
        this.busy = false;
        this.misc?.setEnabled(this.focus === 'misc');
      }
    }
  }

  private activate(): void {
    const v = this.views[this.cursor];
    if (v.kind === 'empty') void this.run(() => this.newGame(v.slot));
    else void this.run(() => this.slotMenu(v));
  }

  // ------------------------------------------------------------------ Miss Tibbets

  private say(text: string): Promise<void> {
    return showDialogue(this, [{ speaker: HOST.name, text }]);
  }

  private ask(text: string, choices: string[], opts?: { cancel?: number; start?: number }): Promise<number> {
    return askDialogue(this, { speaker: HOST.name, text }, choices, opts);
  }

  /** A small menu beside the card; resolves with the chosen label, or null on B. */
  private pick(items: string[], x: number, y: number, width: number, details?: string[]): Promise<number | null> {
    return new Promise((resolve) => {
      const entries: MenuItem[] = items.map((label, i) => ({ label, detail: details?.[i] }));
      const menu: Menu = new Menu(this, x, y, entries, {
        width,
        onCancel: () => {
          menu.destroy();
          resolve(null);
        },
        onSelect: (i) => {
          menu.destroy();
          resolve(i);
        },
      });
      menu.setDepth(UI_DEPTH + 15);
    });
  }

  private async slotMenu(v: Exclude<SlotView, { kind: 'empty' }>): Promise<void> {
    if (v.kind === 'filled') await this.say(textOf('tibbets.continue'));
    const labels = listOf('tibbets.slot-menu');
    const items = v.kind === 'filled' ? labels : [labels[2] ?? 'Delete', 'Back'];
    const h = items.length * Menu.ROW_H + UiWindow.PAD * 2;
    const y = Math.min(cardY(this.cursor) + 6, 158 - h);
    const choice = await this.pick(items, NATIVE_WIDTH - 4 - 84, y, 84);
    if (choice === null) return;
    const what = v.kind === 'filled' ? ['continue', 'export', 'delete'][choice] : choice === 0 ? 'delete' : 'back';
    if (what === 'continue') await this.continueGame(v.slot);
    else if (what === 'export') await this.exportSlot(v.slot);
    else if (what === 'delete') await this.deleteSlot(v.slot);
  }

  private launch(newGame: boolean): void {
    this.leaving = true;
    this.cameras.main.fadeOut(300, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Field, { newGame }));
  }

  private async newGame(slot: number): Promise<void> {
    const [begin, notYet] = listOf('tibbets.new-ask.choices');
    if ((await this.ask(textOf('tibbets.new-ask', { n: slot }), [begin ?? 'Begin', notYet ?? 'Not yet'], { cancel: 1 })) !== 0) return;
    // An empty slot is New Game: on to the hero choice (D-136), which starts the game with the hero picked.
    this.leaving = true;
    this.cameras.main.fadeOut(250, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Heroes, { slot }));
  }

  private async continueGame(slot: number): Promise<void> {
    const r = loadSave(browserStorage(), campaign(), slot);
    if (!r.ok) {
      this.refresh();
      return this.say(r.reason === 'newer' ? 'I can\'t open that slot. It was saved by a newer version of the game.' : textOf('tibbets.load-fail'));
    }
    for (const m of r.repairs) console.warn(`[ishetar] save: ${m}`);
    replaceSession(r.session);
    activeSlot.value = slot;
    this.launch(false);
  }

  private async deleteSlot(slot: number): Promise<void> {
    if ((await this.ask(textOf('tibbets.delete-ask', { n: slot }), ['No', 'Yes, delete it'], { cancel: 0, start: 0 })) !== 1) return;
    deleteSave(browserStorage(), campaign().id, slot);
    this.refresh();
    await this.say(textOf('tibbets.deleted', { n: slot }));
  }

  private async exportSlot(slot: number): Promise<void> {
    const c = campaign();
    const r = readSlotFile(browserStorage(), c.id, slot);
    if (!r.ok) return this.say(textOf('tibbets.export-fail'));
    const code = await encodeSaveCode(r.file);
    await openExportOverlay({
      title: `Export slot ${slot}`,
      hint: 'Copy this code, or save it as a file. Import it on any device to carry on.',
      code,
      fileText: JSON.stringify(r.file, null, 2),
      filename: saveFileName(c.id, slot),
    });
  }

  private async importFlow(): Promise<void> {
    const c = campaign();
    const text = await openImportOverlay({ title: 'Import a save', hint: 'Paste a save code, or choose a save file (.json).' });
    if (text === null) return;
    const r = await importSaveText(text, c);
    if (!r.ok) return this.say(importRefusal(r));
    await this.say(textOf('tibbets.import-where'));
    const storage = browserStorage();
    const details = this.views.map((v) => (v.kind === 'empty' ? 'Empty' : v.kind === 'broken' ? '(damaged)' : `Lv${v.summary.level} ${formatSavedAt(v.savedAt)}`));
    this.showCards(false);
    const choice = await this.pick([...this.views.map((v) => `Slot ${v.slot}`), 'Never mind'], CARD_X, CARD_Y0, CARD_W, [...details, '']);
    this.showCards(true);
    if (choice === null || choice >= this.views.length) return;
    const target = this.views[choice];
    if (target.kind !== 'empty' && (await this.ask(textOf('tibbets.import-replace', { n: target.slot }), ['No', 'Yes, replace it'], { cancel: 0 })) !== 1) return;
    storeSaveFile(storage, c, target.slot, r.file);
    this.refresh();
    this.cursor = choice;
    this.drawFrame();
    await this.say(textOf('tibbets.imported', { n: target.slot }) + (r.repairs.length > 0 ? ' Some of it had changed in this version, so I tidied it.' : ''));
  }

  private settingsScreen(): Promise<void> {
    this.showCards(false);
    return new Promise((resolve) => {
      openSettingsMenu(this, 40, 56, () => {
        this.showCards(true);
        resolve();
      });
    });
  }
}
