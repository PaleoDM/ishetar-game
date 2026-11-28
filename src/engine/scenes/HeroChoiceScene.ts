/**
 * HERO CHOICE (D-136), the screen after New Game: Miss Tibbets stays on the left and asks which of the heroes you are; the
 * five approved portraits sit on the right (three on top, two below), each labelled with name and class, a yellow frame on the
 * cursor. The pick leads the party and is the one you walk as (`session.leader`); the other four stand in town as people to
 * talk to. After the pick she says "A new tale begins, and [hero] shall be our protagonist!" and the game starts.
 *
 * Fit on 256x224 (the smallest change): five 48x64 portraits with two label lines under each take 84 px a row, so the grid
 * fills the 168 px above the text box and the labels sit tight under their frames. Everything she says is in the one box.
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { campaign } from '../../campaign';
import { hudBus } from '../../hud/bus';
import { input, type Action } from '../../platform/input';
import { UI_DEPTH, UiColor, addText, addWindow, showDialogue } from '../../ui';
import { portraitKey } from '../art';
import { activeSlot, newGameSession, replaceSession } from '../session';
import { SceneKey } from './keys';
import { listOf, textOf } from '../text';
import { GAME_TITLE, HOST } from './menuText';

const LEFT_X = 4;
const LEFT_W = 76;
const CELL_X0 = 88;
const CELL_PITCH = 55;
const CELL_W = 50; // a 48 px portrait and a 1 px frame each side
const ROW_Y0 = 1;
const ROW_PITCH = 84;
const PER_ROW = 3;

interface Cell {
  id: string;
  name: string;
  label: string;
  x: number;
  y: number;
}

export class HeroChoiceScene extends Phaser.Scene {
  private cells: Cell[] = [];
  private cursor = 0;
  private busy = true;
  private frame: Phaser.GameObjects.Rectangle | null = null;
  private slot: number | null = null;

  constructor() {
    super(SceneKey.Heroes);
  }

  init(data?: { slot?: number }): void {
    this.slot = data?.slot ?? null;
  }

  create(): void {
    this.busy = true;
    this.cursor = 0;
    hudBus.set({ mode: 'other', title: GAME_TITLE, subtitle: 'A: choose   B: back' });
    this.cameras.main.setBackgroundColor(0x0c1038);
    for (let y = 0; y < NATIVE_HEIGHT; y += 4) {
      const t = y / NATIVE_HEIGHT;
      this.add.rectangle(0, y, NATIVE_WIDTH, 4, (Math.round(0x0c + 0x12 * t) << 16) | (Math.round(0x10 + 0x14 * t) << 8) | Math.round(0x38 + 0x2a * t)).setOrigin(0);
    }

    // Miss Tibbets stays on the left, as on the save screen.
    const hostKey = portraitKey(HOST.artId);
    if (hostKey && this.textures.exists(hostKey)) {
      const src = this.textures.get(hostKey).getSourceImage();
      const w = Math.max(LEFT_W, src.width + 12);
      addWindow(this, LEFT_X, ROW_Y0 + 5, w, src.height + 12);
      this.add.image(LEFT_X + Math.floor((w - src.width) / 2), ROW_Y0 + 11, hostKey).setOrigin(0).setDepth(UI_DEPTH + 1);
    }

    const c = campaign();
    // The portraits' order is the original's (Azrael, Lyra, Rooker on top; Thump and Vicas below); the labels are text.json's, in that order.
    const labels = listOf('herochoice.labels');
    this.cells = ['azrael', 'lyra', 'rooker', 'thump', 'vicas']
      .filter((id) => c.heroes[id])
      .map((id, i) => ({
        id,
        name: c.heroes[id].name,
        label: labels[i] ?? c.heroes[id].className,
        x: CELL_X0 + (i % PER_ROW) * CELL_PITCH,
        y: ROW_Y0 + Math.floor(i / PER_ROW) * ROW_PITCH,
      }));
    for (const cell of this.cells) {
      const key = portraitKey(c.heroes[cell.id].art);
      this.add.rectangle(cell.x, cell.y, CELL_W, 66, 0x181030).setOrigin(0).setStrokeStyle(1, 0x6a6a90);
      if (key && this.textures.exists(key)) this.add.image(cell.x + 1, cell.y + 1, key).setOrigin(0).setDepth(UI_DEPTH);
      addText(this, cell.x + CELL_W / 2, cell.y + 68, cell.name, { align: 'center' });
      addText(this, cell.x + CELL_W / 2, cell.y + 76, cell.label, { align: 'center', color: UiColor.gray });
    }
    this.drawFrame();

    this.cameras.main.fadeIn(300, 0, 0, 0);
    const off = input.onPress((a) => this.onPress(a));
    const onTap = (p: Phaser.Input.Pointer) => this.onTap(p);
    this.input.on('pointerdown', onTap);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      off();
      this.input.off('pointerdown', onTap);
    });
    this.time.delayedCall(350, () => void this.ask());
  }

  private drawFrame(): void {
    this.frame?.destroy();
    const cell = this.cells[this.cursor];
    if (!cell) return;
    this.frame = this.add.rectangle(cell.x - 1, cell.y - 1, CELL_W + 2, 68).setOrigin(0).setStrokeStyle(2, UiColor.gold).setDepth(UI_DEPTH + 5);
  }

  private async ask(): Promise<void> {
    await showDialogue(this, [{ speaker: HOST.name, text: textOf('tibbets.hero-ask') }]);
    this.busy = false;
  }

  private onPress(a: Action): void {
    if (this.busy) return;
    const n = this.cells.length;
    const col = this.cursor % PER_ROW;
    const row = Math.floor(this.cursor / PER_ROW);
    const rowLen = Math.min(PER_ROW, n - row * PER_ROW);
    if (a === 'left') this.move(row * PER_ROW + ((col + rowLen - 1) % rowLen));
    else if (a === 'right') this.move(row * PER_ROW + ((col + 1) % rowLen));
    else if (a === 'up' || a === 'down') {
      const rows = Math.ceil(n / PER_ROW);
      const r2 = (row + (a === 'down' ? 1 : rows - 1)) % rows;
      this.move(Math.min(n - 1, r2 * PER_ROW + col));
    } else if (a === 'confirm') void this.pick();
    else if (a === 'cancel') this.back();
  }

  private onTap(p: Phaser.Input.Pointer): void {
    if (this.busy) return;
    const i = this.cells.findIndex((c) => p.x >= c.x && p.x < c.x + CELL_W && p.y >= c.y && p.y < c.y + 84);
    if (i < 0) return;
    this.move(i);
    void this.pick();
  }

  private move(i: number): void {
    this.cursor = i;
    this.drawFrame();
  }

  private back(): void {
    this.busy = true;
    this.cameras.main.fadeOut(250, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Saves, { again: true }));
  }

  private async pick(): Promise<void> {
    const cell = this.cells[this.cursor];
    this.busy = true;
    await showDialogue(this, [{ speaker: HOST.name, text: textOf('tibbets.picked', { hero: cell.name }) }]);
    // The campaign's data decides what begins: its start in the manifest, with the chosen hero first, then the `newGame` trigger on the field.
    replaceSession(newGameSession(campaign(), cell.id));
    if (this.slot !== null) activeSlot.value = this.slot;
    this.cameras.main.fadeOut(300, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Field, { newGame: true }));
  }
}
