/**
 * DEV-MODE AUTO WIN (Q-32, D-190): ends a battle as a victory at once, for testing and for agents checking their own work.
 *
 * It is only ever on when the game runs under the dev server (`import.meta.env.DEV`, false in a production build) AND the
 * battle's dev flag is set (`?debug=1`; the AI trace overlay has its own flag, `?ai=1`, note 35). Nothing in the player's game
 * (the built game, or the dev server without the flag) shows the control or answers the key.
 *
 * It does not fake the result: it knocks every enemy out (waves that arrive on their own included) and lets the scene's
 * normal path run, so the unitDown triggers, the victory lines and the victory event fire exactly as on a real win. No XP
 * is granted (a win with no fighting earns none); drops and the rest of the result come from concludeBattle as usual.
 */
import { checkOutcome, type BattleState } from '../../rules';

/** The control exists only in dev mode: a dev build with the battle's debug flag on. */
export const devWinEnabled = (debugFlag: boolean, devBuild: boolean = import.meta.env.DEV): boolean => devBuild && debugFlag;

/** Knock every enemy out until the battle reads as won. Returns the ids knocked out, in order. A battle already decided is left alone. */
export function forceVictory(s: BattleState): string[] {
  const downed: string[] = [];
  for (let guard = 0; guard < 20 && checkOutcome(s) === 'ongoing'; guard++) {
    for (const u of s.units) {
      if (u.side !== 'enemy' || u.knockedOut) continue;
      u.hp = 0;
      u.knockedOut = true;
      downed.push(u.id);
    }
  }
  return downed;
}
