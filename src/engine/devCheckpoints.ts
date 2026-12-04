/**
 * THE DEV SCENE SELECT's rules (playtest note 39; the original's Dev Mode, NarratorScene's `devSceneOptions` and `generateMockData`).
 *
 * In a dev build opened with `?debug=1`, the title goes to a list of Chapter 1 checkpoints (content/<campaign>/dev-checkpoints.json) instead of
 * the save screen, and `?debug=1&at=<id>` jumps straight to one. A checkpoint is data: the story flags, the map and spot (or a battle), and the
 * party's level, so content keeps it current with no engine change. A production build never shows any of it.
 */
import type { Campaign, DevCheckpoint } from '../campaign';
import { newHeroProgress } from '../rules';
import { guestFlag, newGameSession, type Session } from './session';

/** Dev-only: a dev build (`import.meta.env.DEV`) opened with `?debug=1`, and the campaign has checkpoints. */
export function devSelectEnabled(c: Campaign, debugFlag: boolean, devBuild: boolean = import.meta.env.DEV): boolean {
  return devBuild && debugFlag && !!c.devCheckpoints?.length;
}

export const findCheckpoint = (c: Campaign, id: string): DevCheckpoint | undefined => c.devCheckpoints?.find((d) => d.id === id);

/** The session a checkpoint starts in: a new game's party, every hero at the checkpoint's level, its flags set, standing where it says. */
export function checkpointSession(c: Campaign, cp: DevCheckpoint, leader?: string): Session {
  const s = newGameSession(c, leader);
  s.party = s.party.map((h) => newHeroProgress(h.id, cp.level));
  for (const f of cp.flags) s.flags[f] = true;
  if (cp.chapter) s.chapter = cp.chapter;
  if (cp.guest) {
    if (!cp.guestLeft) s.guest = newHeroProgress(cp.guest, Math.min(cp.level, c.heroes[cp.guest].growth.length)); // a guest never passes his own table (Sprigg stops at 4)
    s.flags[guestFlag(cp.guest, 'joined')] = true;
    if (cp.guestLeft) s.flags[guestFlag(cp.guest, 'left')] = true;
  }
  if (cp.map && cp.spot) {
    const spot = c.maps[cp.map].spots[cp.spot];
    s.position = { map: cp.map, x: spot.x, y: spot.y, facing: spot.facing };
  }
  return s;
}

/** Which scene a checkpoint opens, and with what. */
export type CheckpointStart = { scene: 'field'; map: string; spot: string; newGame: boolean } | { scene: 'battle'; encounter: string };

export function checkpointStart(cp: DevCheckpoint): CheckpointStart {
  if (cp.encounter) return { scene: 'battle', encounter: cp.encounter };
  return { scene: 'field', map: cp.map!, spot: cp.spot!, newGame: cp.newGame };
}
