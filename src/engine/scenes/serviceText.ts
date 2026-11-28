/**
 * The blacksmith's and relearner's words, in one place. These are interface lines, not story: the NPC who
 * opened the service says them in the one text box (D-060) under their own name and portrait, so any NPC can
 * offer a service without the campaign writing a line for it. A campaign that wants its own voice for
 * Hrothgar or Sombra can wrap the service in an event that speaks first (`say`, then `service`).
 */
export const SMITH = {
  greet: 'Show me what needs fitting.',
  nobody: 'You have no one to fit.',
  take: (item: string, from: string) => `${from} has the ${item}. Take it from them?`,
  fitted: (hero: string, item: string, o: { from?: string; returned?: string }) =>
    `${hero} has the ${item} now.${o.from ? ` ${o.from} is without one.` : ''}${o.returned ? ` ${o.returned} is back in the pack.` : ''}`,
  removed: (item: string) => `${item} is back in the pack.`,
};

export const RELEARNER = {
  greet: 'What has been learned can be recalled. Whose training shall we look at?',
  nobody: 'You have no one to teach.',
  nothingYet: (hero: string) => `${hero} knows only the free attack so far. Come back after some growth.`,
  filled: (ability: string, slot: number) => `${ability} is in slot ${slot} now.`,
  replaced: (ability: string, old: string, slot: number) => `${ability} takes slot ${slot}. ${old} is set aside.`,
  traded: (a: string, b: string) => `${a} and ${b} trade places.`,
};
