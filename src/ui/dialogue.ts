import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../config';
import { audio } from '../audio';
import { input } from '../platform/input';
import { onQaSettle } from '../platform/qa';
import { FONT_CELL_W, PORTRAIT_H, PORTRAIT_W } from '../art/keys';
import { C } from '../art/palette';
import { Menu } from './menu';
import { PixelText, UI_DEPTH, UiColor } from './text';
import { UiWindow } from './window';
import { wrapText } from './wrap';

/** A rectangle in native screen pixels (the camera's scroll already taken off). */
export interface ScreenRect {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface DialogueLine {
  /** Who is talking, by id, so the scene can find them on screen (see `DialogueOptions.focus`). Not shown. */
  who?: string;
  speaker?: string;
  /** A portrait texture key from art/keys.ts PortraitKey (32x32 *Large keys). */
  portrait?: string;
  /** Who the scene should frame for this line when it is not `who` (a narrator line that names a hero). Not shown. */
  focus?: string;
  text: string;
}

/**
 * Options the scene gives the box (D-194, SF2's rule): `focus` says where the line's speaker, or the scene's focus when nobody
 * in particular is speaking, is on screen. The box (and its portrait frame) then sits where it hides nobody: it flips to the top
 * when the focus is in the lower part of the view, and its portrait goes to the other side if the first side would cover the focus.
 * No focus (a title or menu screen): the box sits at the bottom as always.
 */
export interface DialogueOptions {
  focus?: (line: DialogueLine) => ScreenRect | null;
  /**
   * Everyone else on screen the box and portrait should also keep off when they can (the party standing beside the speaker). The speaker comes first:
   * an arrangement is judged by how much of the speaker it hides, then by how much of these.
   */
  avoid?: () => ScreenRect[];
}

/** What the box is covering right now, for the QA gate's "the speaker is never under the box" check (src/platform/qa.ts reads it in the page). */
export interface DialogueDebug {
  pos: 'top' | 'bottom';
  /** The box and the portrait frame, if any. */
  covers: ScreenRect[];
  focus: ScreenRect | null;
  speaker: string | null;
}

const overlap = (a: ScreenRect, b: ScreenRect): number => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
/** How much of the focus the covers hide, in pixels squared. */
export const hiddenArea = (focus: ScreenRect, covers: ScreenRect[]): number => covers.reduce((n, c) => n + overlap(focus, c), 0);

/**
 * Bottom-of-screen dialogue box with typewriter text. A/confirm finishes the line,
 * then advances. Resolves when the last line is dismissed, then destroys itself.
 * Long lines are word-wrapped to the box and split into extra pages automatically.
 */
export function showDialogue(scene: Phaser.Scene, lines: DialogueLine[], dopts: DialogueOptions = {}): Promise<void> {
  return runDialogue(scene, lines, undefined, {}, dopts).then(() => undefined);
}

/**
 * Ask a question in the dialogue box (D-060: questions go through the one text box too).
 * The question types out in the box; on its last page a small choice menu opens just above the
 * box's right corner. Resolves with the chosen index. B / cancel picks the last choice ("No"),
 * or `opts.cancel` when given (a destructive question lists the safe answer first and cancels to it).
 * `opts.start` is the index the cursor starts on.
 */
export function askDialogue(scene: Phaser.Scene, line: DialogueLine | string, choices: string[] = ['Yes', 'No'], opts: { cancel?: number; start?: number } = {}, dopts: DialogueOptions = {}): Promise<number> {
  const l = typeof line === 'string' ? { text: line } : line;
  return runDialogue(scene, [l], choices.length ? choices : ['OK'], opts, dopts);
}

/**
 * How many characters the box types per 22 ms tick (1 = the classic pace; Infinity = a whole page
 * at once). The engine registers the player's text-speed setting here, read every tick so a change
 * applies at once. The UI kit knows nothing about settings.
 */
let charsPerTick: () => number = () => 1;
export function setTypingSpeed(provider: () => number): void {
  charsPerTick = provider;
}

const DLG_W = NATIVE_WIDTH - 8;
const DLG_H = 52;

function runDialogue(scene: Phaser.Scene, lines: DialogueLine[], choices?: string[], opts: { cancel?: number; start?: number } = {}, dopts: DialogueOptions = {}): Promise<number> {
  return new Promise((resolve) => {
    const W = DLG_W;
    const H = DLG_H;
    const BOTTOM_Y = NATIVE_HEIGHT - H - 4;
    const TOP_Y = 4;
    let boxY = BOTTOM_Y;
    const box = new UiWindow(scene, 4, boxY, W, H);
    box.setDepth(UI_DEPTH + 20);

    // Portrait frame (D-098: 48x64, Shining Force II's): it stands on the box's top-left corner, above the text,
    // so the box keeps its height. Dark outer line, light bevel, then the portrait.
    // At the top of the screen the frame hangs below the box, and on the right corner it can sit on either side (see placeBox).
    let PX = 6;
    let PY = -(PORTRAIT_H + 6);
    const pFrame = scene.add.graphics();
    pFrame.fillStyle(C.winInk).fillRect(0, 0, PORTRAIT_W + 4, PORTRAIT_H + 4);
    pFrame.fillStyle(C.winLt).fillRect(1, 1, PORTRAIT_W + 2, PORTRAIT_H + 2);
    pFrame.fillStyle(C.winMid).fillRect(2, 2, PORTRAIT_W + 1, PORTRAIT_H + 1);
    pFrame.fillStyle(C.winDeep).fillRect(2, 2, PORTRAIT_W, PORTRAIT_H);
    box.add(pFrame);

    const name = new PixelText(scene, 0, 7, '', { color: UiColor.gold });
    const body = new PixelText(scene, 0, 19, '');
    box.add([name, body]);

    // Blinking "more" arrow.
    const more = scene.add.graphics();
    more.fillStyle(C.winInk).fillRect(-1, -1, 7, 2).fillRect(0, 1, 5, 1).fillRect(1, 2, 3, 1).fillRect(2, 3, 1, 1);
    more.fillStyle(UiColor.gold).fillRect(0, 0, 5, 1).fillRect(1, 1, 3, 1).fillRect(2, 2, 1, 1);
    more.setPosition(W - 13, H - 11);
    box.add(more);

    let portrait: Phaser.GameObjects.Image | undefined;
    let portraitKey: string | undefined;
    let animTick = 0;
    type Page = { who?: string; speaker?: string; portrait?: string; text: string; line?: DialogueLine };
    const pages: Page[] = [];
    for (const line of lines) {
      const hasPortrait = !!(line.portrait && scene.textures.exists(line.portrait));
      const tx = 8;
      const maxLines = line.speaker ? 3 : 4;
      const wrapped = wrapText(line.text, W - tx - 8).split('\n');
      for (let i = 0; i < wrapped.length; i += maxLines) {
        pages.push({ who: line.who, speaker: line.speaker, portrait: hasPortrait ? line.portrait : undefined, text: wrapped.slice(i, i + maxLines).join('\n'), line });
      }
    }
    if (pages.length === 0) pages.push({ text: '' });

    let i = 0;
    let shown = 0;
    let lastShown = 0;
    let full = '';
    let blink = 0;
    let budget = 0;
    let menu: Menu | undefined;
    let finished = false;
    const onLastPage = () => i === pages.length - 1;

    const finish = (result: number) => {
      if (finished) return;
      finished = true;
      off();
      offQa();
      timer.remove();
      menu?.destroy();
      box.destroy();
      if (typeof window !== 'undefined') (window as unknown as { __dialogue?: DialogueDebug | null }).__dialogue = null;
      resolve(result);
    };
    // Question mode: once the last page is fully shown, the choices open above the box corner.
    const openChoices = () => {
      if (!choices || menu || finished) return;
      const width = Math.max(...choices.map((c) => c.length)) * FONT_CELL_W + 26;
      const height = choices.length * Menu.ROW_H + UiWindow.PAD * 2;
      menu = new Menu(scene, 4 + W - width, boxY === TOP_Y ? boxY + H : boxY - height, choices.map((label) => ({ label })), {
        width,
        startIndex: opts.start,
        onSelect: (k) => finish(k),
        onCancel: () => finish(opts.cancel ?? choices.length - 1),
      });
      menu.setDepth(UI_DEPTH + 25);
    };

    // A portrait with `-talk` and `-blink` frames beside it (the approved 48x64 portraits, Q-21) moves its mouth while a line types and
    // blinks now and then once the line is whole. Driven by the box's own tick, so a paused clock holds it still.
    const animatePortrait = () => {
      if (!portrait || !portraitKey) return;
      animTick++;
      const talk = `${portraitKey}-talk`;
      const blinkKey = `${portraitKey}-blink`;
      let want = portraitKey;
      if (shown < full.length && scene.textures.exists(talk) && Math.floor(animTick / 3) % 2 === 1) want = talk;
      else if (shown >= full.length && scene.textures.exists(blinkKey) && animTick % 150 < 5) want = blinkKey;
      if (portrait.texture.key !== want) portrait.setTexture(want);
    };

    const timer = scene.time.addEvent({
      delay: 22,
      loop: true,
      callback: () => {
        if (shown < full.length) {
          budget += charsPerTick();
          while (budget >= 1 && shown < full.length) {
            budget -= 1;
            shown++;
            // newlines and spaces are free so the rhythm follows the letters
            while (shown < full.length && (full[shown - 1] === '\n' || full[shown - 1] === ' ')) shown++;
          }
          if (shown >= full.length) budget = 0;
          if (shown > lastShown && Number.isFinite(charsPerTick()) && shown % 2 === 0) audio.playSfx('blip');
          lastShown = shown;
          body.setText(full.slice(0, shown));
          if (shown >= full.length && choices && onLastPage()) openChoices();
        }
        animatePortrait();
        blink = (blink + 1) % 24;
        more.setVisible(shown >= full.length && blink < 14 && !(choices && onLastPage()));
      },
    });
    // QA only (src/platform/qa.ts): for a screenshot, the page is whole, the portrait's mouth shut (its first frame), the "more" arrow
    // lit and the choices open; thawing puts the half-typed page back, so the script goes on as if no shot had been taken.
    const offQa = onQaSettle(() => {
      if (finished) return;
      const was = { shown, blink, animTick, hadMenu: !!menu };
      shown = full.length;
      body.setText(full);
      blink = 0;
      animTick = 50;
      animatePortrait();
      more.setVisible(!(choices && onLastPage()));
      if (choices && onLastPage()) openChoices();
      return () => {
        if (finished) return;
        if (!was.hadMenu && menu) {
          menu.destroy();
          menu = undefined;
        }
        shown = was.shown;
        blink = was.blink;
        animTick = was.animTick;
        body.setText(full.slice(0, shown));
        more.setVisible(shown >= full.length && blink < 14 && !(choices && onLastPage()));
        animatePortrait();
      };
    });
    // Where the box goes for this page (D-194): the bottom unless that hides the speaker (or the scene's focus), then the top; the portrait frame
    // tries the left corner first and the right one next. The first arrangement that hides nothing wins, else the one that hides least.
    const placeBox = (page: Page) => {
      const focus = page.line && dopts.focus ? dopts.focus(page.line) : null;
      const hasPortrait = !!page.portrait;
      const arrangements: { top: boolean; right: boolean }[] = [
        { top: false, right: false },
        { top: true, right: false },
        { top: false, right: true },
        { top: true, right: true },
      ];
      const coversOf = (a: { top: boolean; right: boolean }): ScreenRect[] => {
        const y = a.top ? TOP_Y : BOTTOM_Y;
        const out: ScreenRect[] = [{ x: 4, y, w: W, h: H }];
        if (hasPortrait) {
          const fx = a.right ? 4 + W - 6 - (PORTRAIT_W + 4) : 4 + 6;
          const fy = a.top ? y + H + 2 : y - (PORTRAIT_H + 6);
          out.push({ x: fx, y: fy, w: PORTRAIT_W + 4, h: PORTRAIT_H + 4 });
        }
        return out;
      };
      let best = arrangements[0];
      if (focus) {
        let bestHidden = Infinity;
        const others = dopts.avoid ? dopts.avoid() : [];
        for (const a of arrangements) {
          if (!hasPortrait && a.right) continue;
          const covers = coversOf(a);
          const hidden = hiddenArea(focus, covers) * 1000 + others.reduce((n, r) => n + hiddenArea(r, covers), 0);
          if (hidden < bestHidden) {
            bestHidden = hidden;
            best = a;
          }
          if (hidden === 0) break;
        }
      }
      boxY = best.top ? TOP_Y : BOTTOM_Y;
      box.setY(boxY);
      PX = best.right ? W - 6 - (PORTRAIT_W + 4) : 6;
      PY = best.top ? H + 2 : -(PORTRAIT_H + 6);
      pFrame.setPosition(PX, PY);
      const covers = coversOf(best);
      if (typeof window !== 'undefined') (window as unknown as { __dialogue?: DialogueDebug | null }).__dialogue = { pos: best.top ? 'top' : 'bottom', covers, focus, speaker: page.speaker ?? page.who ?? null };
    };
    const render = () => {
      const page = pages[i];
      placeBox(page);
      portrait?.destroy();
      portrait = undefined;
      portraitKey = undefined;
      animTick = 0;
      let tx = 8;
      if (page.portrait) {
        portrait = scene.add.image(PX + 2, PY + 2, page.portrait).setOrigin(0);
        portraitKey = page.portrait;
        box.add(portrait);
      }
      pFrame.setVisible(!!page.portrait);
      name.setX(tx).setText(page.speaker ?? '');
      body.setX(tx).setY(page.speaker ? 19 : 8);
      full = page.text;
      shown = 0;
      body.setText('');
      more.setVisible(false);
      budget = 0;
      if (!Number.isFinite(charsPerTick())) {
        // "Instant": the whole page at once, no waiting for the next tick.
        shown = full.length;
        body.setText(full);
      }
      if (shown >= full.length && choices && onLastPage()) openChoices();
    };
    const off = input.onPress((a) => {
      if (menu || finished) return; // the choice menu owns input once it is open
      if (a !== 'confirm' && a !== 'cancel') return;
      if (shown < full.length) {
        shown = full.length;
        body.setText(full);
        if (choices && onLastPage()) openChoices();
        return;
      }
      if (choices && onLastPage()) {
        openChoices();
        return;
      }
      i++;
      if (i >= pages.length) finish(-1);
      else render();
    });
    render();
  });
}
