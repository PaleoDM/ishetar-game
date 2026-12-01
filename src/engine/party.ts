/** The party as the companion panel sees it (D-063: the panel reads only the bus). */
import { campaign, isUntilBroken } from '../campaign';
import { hudBus, type HudPartyMember } from '../hud/bus';
import type { HeroProgress } from '../rules';
import { conditionIconKey, faceKey } from './art';
import { heroArtId, partyMembers, session } from './session';

export function hudMember(h: HeroProgress): HudPartyMember {
  const def = campaign().heroes[h.id];
  return {
    id: h.id,
    name: def?.name ?? h.id,
    portraitKey: def ? faceKey(heroArtId(h.id)) : '',
    level: h.level,
    hp: h.knockedOut ? 0 : h.hp,
    maxHp: h.maxHp,
    mana: h.mana,
    maxMana: h.maxMana,
    conditions: h.conditions.map((c) => ({ id: c.id, iconKey: conditionIconKey(c.id), turns: c.turns, ...(isUntilBroken(c.turns) ? { untilBroken: true } : {}) })),
    knockedOut: h.knockedOut,
    xp: h.xp,
    // At the game's top level the XP row reads MAX (D-237)
    ...(def && h.level >= def.growth.length ? { atCap: true } : {}),
  };
}

/** Outside battle the panel polls this (hudBus.setPartyProvider), so no scene has to publish. */
export function attachPartyProvider(): void {
  hudBus.setPartyProvider(() => partyMembers(session).map(hudMember));
}
