/**
 * The campaigns' sound files (content/<id>/audio/files/) as the build's URLs: a loader, like the art pack's (engine/artPack.ts), so
 * nothing else in src/ reaches into content/. The files are only fetched when a track that names one plays (D-152).
 */
const FILES = import.meta.glob<string>('/content/*/audio/files/*', { query: '?url', import: 'default', eager: true });

/** The URL of `file` in a campaign's audio/files/, or null if the campaign has no such file. */
export const soundFileUrl = (campaignId: string, file: string): string | null => FILES[`/content/${campaignId}/audio/files/${file}`] ?? null;
