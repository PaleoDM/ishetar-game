/**
 * CUTAWAY CONTRACT between the Battle scene (caller) and the Cutaway scene (D-009, D-043, D-061).
 *
 * The battle resolves the action with the rules engine FIRST, then asks the cutaway to *show* that
 * already-decided result:
 *
 *   this.scene.pause();
 *   this.scene.launch(SceneKey.Cutaway, request);
 *   this.game.events.once(CUTAWAY_DONE, () => { this.scene.resume(); ... });
 *
 * The cutaway never changes game state and knows no content: every texture key, name and line is
 * in the request (the battle glue resolves them from content: src/engine/battle/cutawayBridge.ts).
 * It emits CUTAWAY_DONE on `game.events` and stops itself. B during it skips to the end.
 * With battle animations off (session.settings.skipCutaways) the battle doesn't launch it at all.
 */
export { CUTAWAY_DONE } from './keys';

export interface CutawayCombatant {
  name: string;
  /** Battle sprite texture key (96x96 sheet, BATTLE_FRAMES order). */
  battleKey: string;
  /** Body centre and head top inside the battle frame (FX anchors), from the art catalog. */
  body: { x: number; y: number; top: number };
  /** Which side of the fight the combatant is on. Heroes stand left, monsters right. */
  side: 'hero' | 'enemy';
  hpBefore: number;
  hpAfter: number;
  maxHp: number;
}

export interface CutawayRequest {
  left: CutawayCombatant;
  right: CutawayCombatant;
  attackerSide: 'left' | 'right';
  ability: {
    name: string;
    /** attack = the attacker rolls (can miss / crit); spell = the target rolls a save; support = heals, buffs, items. */
    kind: 'attack' | 'spell' | 'support';
    /** Impact effect texture (4-frame sheet) and its frame size, or null for none. */
    fx: { key: string; size: number } | null;
  };
  outcome: {
    /** Readout of the roll, e.g. "d20 17 +5 = 22 vs DEF 12" or "SAVE d20 6 +1 = 7 vs MAG 13". */
    rollText: string;
    /** Headline, e.g. "HIT!", "CRITICAL!", "MISS", "SAVED: half damage", "FAILED SAVE", "+10 HP". */
    resultText: string;
    damage: number;
    crit: boolean;
    missed: boolean;
    saved?: boolean;
    /** Pool restored by a support action (shown as "recovers N MP"). */
    manaRestored?: number;
    /** Condition applied on this action. */
    condition?: { name: string; turns: number; iconKey: string };
    /** Names of the conditions a cleanse removed (shown as "is no longer Poisoned"). */
    conditionsRemoved?: string[];
    /** The zone a buff placed, as one line ("Spirit Guardians covers the ground for 3 turns."), when that is all it did. */
    zoneText?: string;
    /**
     * Closing XP line, e.g. "Wren gains 10 XP." (Shining Force style, D-061). Only on the last
     * cutaway of an action (an area attack plays one cutaway per target).
     */
    xp?: string;
  };
  /** Cutaway backdrop (256x112) and the ground strip, texture keys. */
  backdrop: { key: string; ground: string };
}
