/**
 * The front door's words, in one place: the game title and credit for the title screen, and the
 * lines of the save-select host. These are interface lines, not story (the opening narration is
 * campaign content, fired by the `newGame` trigger). A future campaign changes the host or the
 * credit here, or later by moving them into the manifest.
 */
export const GAME_TITLE = 'ISHETAR';
export const CREDIT = 'By Carlos Mauricio Peredo';

/** The save-select host: her name in the text box, her art id in the catalog. */
export const HOST = { name: 'Miss Tibbets', artId: 'miss-tibbets' } as const;

export const HOST_LINES = {
  greetNew: 'Welcome in. The book is blank. Pick a slot to begin.',
  greetBack: 'Welcome back. Your latest save is marked. Shall we go on?',
  beginNew: (slot: number) => `Begin a new adventure in slot ${slot}?`,
  tearOut: (slot: number) => `Delete slot ${slot}? It cannot be put back.`,
  torn: (slot: number) => `Slot ${slot} is empty again.`,
  importWhere: 'I can read it. Which slot should I copy it into?',
  importReplace: (slot: number) => `Slot ${slot} already holds a save. Replace it?`,
  imported: (slot: number, tidied: boolean) => `Done. Slot ${slot} holds your save.${tidied ? ' Some of it had changed in this version, so I tidied it.' : ''}`,
  exportFail: "I couldn't read that slot, so I can't copy it out.",
  loadFail: (why: string) => `I can't open that slot. ${why}`,
};
