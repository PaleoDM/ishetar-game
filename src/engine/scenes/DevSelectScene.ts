/**
 * DEV SCENE SELECT (playtest note 39; the original's Dev Mode): a list of Chapter 1 checkpoints from `dev-checkpoints.json`, shown only in a
 * dev build opened with `?debug=1` (the title sends you here; devCheckpoints.ts holds the rules). Pick one to start there with its flags,
 * place and party level. The first row is the normal game (the save screen). Nothing here ships to players: a production build never reaches it.
 */
import Phaser from 'phaser';
import { NATIVE_WIDTH } from '../../config';
import { campaign } from '../../campaign';
import { hudBus } from '../../hud/bus';
import { Menu, UiColor, addText, fadeTo, wrapText } from '../../ui';
import { checkpointSession, checkpointStart } from '../devCheckpoints';
import { replaceSession } from '../session';
import type { FieldData } from './FieldScene';
import { SceneKey } from './keys';

export class DevSelectScene extends Phaser.Scene {
  private going = false;

  constructor() {
    super(SceneKey.DevSelect);
  }

  create(): void {
    this.going = false;
    hudBus.set({ mode: 'other', title: 'DEV', subtitle: '' });
    this.cameras.main.setBackgroundColor(0x000000);
    const list = campaign().devCheckpoints ?? [];
    addText(this, 8, 6, 'DEV MODE: pick a state to start in', { color: UiColor.gold });
    const note = addText(this, 8, 200, '', { color: UiColor.gray });
    const items = [{ label: 'Normal game (the save screen)' }, ...list.map((d) => ({ label: d.name, detail: `Lv${d.level}` }))];
    const show = (i: number) => note.setText(i === 0 ? '' : wrapText(list[i - 1].note ?? '', NATIVE_WIDTH - 16));
    new Menu(this, 4, 20, items, {
      width: NATIVE_WIDTH - 8,
      maxVisible: 14,
      onHighlight: show,
      onSelect: (i) => this.pick(i === 0 ? null : list[i - 1].id),
    });
    show(0);
    this.cameras.main.fadeIn(200, 0, 0, 0);
  }

  private pick(id: string | null): void {
    if (this.going) return;
    this.going = true;
    const c = campaign();
    const cp = id ? c.devCheckpoints?.find((d) => d.id === id) : undefined;
    if (!cp) return void fadeTo(this, SceneKey.Saves, {}, 250);
    replaceSession(checkpointSession(c, cp));
    const start = checkpointStart(cp);
    if (start.scene === 'battle') fadeTo(this, SceneKey.Battle, { encounterId: start.encounter }, 250);
    else fadeTo(this, SceneKey.Field, { map: start.map, spot: start.spot, newGame: start.newGame } satisfies FieldData, 250);
  }
}
