/** The party as the companion panel sees it (D-063: the panel reads only the bus). */
import { campaign, isUntilBroken, xpToNext } from '../campaign';
import { hudBus, type HudPartyMember } from '../hud/bus';
import { AHEAD_MARK, levelsAhead, progressOf, type HeroProgress } from '../rules';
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
    xpMax: xpToNext(h.level), // level 2 costs 50, every later level 100 (the card used to say /100 at level 1)
    // At the game's top level the XP row reads MAX (D-237); ahead of the party's lowest hero it reads XP- (D-238)
    ...(def && h.level >= def.growth.length ? { atCap: true } : {}),
    ...(isAheadInParty(h) ? { ahead: true } : {}),
  };
}

/** The party proper (no guest), measured as a battle measures it (D-238). */
function isAheadInParty(h: HeroProgress): boolean {
  if (session.guest?.id === h.id) return false;
  return levelsAhead(progressOf(h), session.party.map(progressOf)) >= AHEAD_MARK;
}

/** Outside battle the panel polls this (hudBus.setPartyProvider), so no scene has to publish. */
export function attachPartyProvider(): void {
  hudBus.setPartyProvider(() => partyMembers(session).map(hudMember));
}
