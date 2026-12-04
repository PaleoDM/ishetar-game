/** Scene keys and cross-scene event names. Every scene registers with one of these. */
export const SceneKey = {
  Boot: 'Boot',
  Title: 'Title',
  Saves: 'Saves',
  DevSelect: 'DevSelect',
  Heroes: 'Heroes',
  Field: 'Field',
  Battle: 'Battle',
  Cutaway: 'Cutaway',
  Cutscene: 'Cutscene',
  ChapterCard: 'ChapterCard',
  Credits: 'Credits',
} as const;
export type SceneKeyName = (typeof SceneKey)[keyof typeof SceneKey];

/** Emitted on game.events when a cutaway has finished (see cutawayContract.ts). */
export const CUTAWAY_DONE = 'cutaway-done';
/** Emitted on game.events when a chapter card has finished. */
export const CHAPTER_CARD_DONE = 'chapter-card-done';
/** Emitted on game.events when an illustrated cutscene has finished. */
export const CUTSCENE_DONE = 'cutscene-done';
