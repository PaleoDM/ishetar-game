/**
 * The front door's words, in one place: the game title and credit for the title screen, and the
 * name of the save-select host. Every word the player reads at the front door (the credit, Miss Tibbets's lines, the hero
 * choice, the menus) is in the campaign's `text.json` (engine/text.ts), keyed by its id in the story script.
 */
export const GAME_TITLE = 'ISHETAR';

/** The save-select host: her name in the text box, her art id in the catalog. */
export const HOST = { name: 'Miss Tibbets', artId: 'miss-tibbets' } as const;
