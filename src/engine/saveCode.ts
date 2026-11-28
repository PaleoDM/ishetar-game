/**
 * SAVE EXPORT / IMPORT (D-080, D-081, docs/architecture.md §9.2).
 *
 * A save leaves the game two ways: a `.json` file (the SaveFile exactly as stored), or a text code
 * that can be copied and pasted:
 *
 *     ISH1.z.<payload>.<checksum>
 *
 *   ISH1      the code envelope, version 1
 *   z | j     payload encoding: z = deflate-raw then base64url, j = plain JSON then base64url
 *             (j is what a browser without CompressionStream writes; both always read back)
 *   payload   the SaveFile JSON, base64url, no padding
 *   checksum  CRC-32 of the payload text, 8 hex digits: catches a lost or changed character
 *             before anything is decoded
 *
 * Nothing in a code is trusted: it decodes to a plain object that goes through parseSaveFile and
 * the content sanitizer, the same as a stored slot (acceptSaveFile).
 */
import type { Campaign } from '../campaign';
import { acceptSaveFile, type LoadFailure, type SaveFile } from './save';

export const CODE_PREFIX = 'ISH1';

export type ImportFailure = { ok: false; reason: LoadFailure['reason'] | 'checksum'; detail?: string };
export type ImportResult = { ok: true; file: SaveFile; repairs: string[] } | ImportFailure;

const enc = new TextEncoder();
const dec = new TextDecoder('utf-8', { fatal: true });

export function crc32(text: string): string {
  let c = ~0;
  const bytes = enc.encode(text);
  for (const b of bytes) {
    c ^= b;
    for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1));
  }
  return ((~c) >>> 0).toString(16).padStart(8, '0');
}

function toBase64Url(bytes: Uint8Array): string {
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function fromBase64Url(text: string): Uint8Array {
  if (!/^[A-Za-z0-9_-]*$/.test(text)) throw new Error('not base64url');
  const b64 = text.replace(/-/g, '+').replace(/_/g, '/');
  const bin = atob(b64 + '='.repeat((4 - (b64.length % 4)) % 4));
  return Uint8Array.from(bin, (ch) => ch.charCodeAt(0));
}

async function pipe(bytes: Uint8Array, stream: CompressionStream | DecompressionStream): Promise<Uint8Array> {
  const w = stream.writable.getWriter();
  const done = w.write(bytes as BufferSource).then(() => w.close());
  const [out] = await Promise.all([new Response(stream.readable).arrayBuffer(), done]);
  return new Uint8Array(out);
}

const canCompress = () => typeof CompressionStream === 'function' && typeof DecompressionStream === 'function';

/** The text code for a save. Compressed where the browser can, plain where it can't. */
export async function encodeSaveCode(file: SaveFile): Promise<string> {
  const json = enc.encode(JSON.stringify(file));
  const zipped = canCompress();
  const payload = toBase64Url(zipped ? await pipe(json, new CompressionStream('deflate-raw')) : json);
  return `${CODE_PREFIX}.${zipped ? 'z' : 'j'}.${payload}.${crc32(payload)}`;
}

/** What an import accepts as "the same text": whitespace and wrapping quotes or backticks are ignored. */
export const cleanPasted = (text: string): string => text.replace(/\s+/g, '').replace(/^["'`]+|["'`]+$/g, '');

/** Decode a code to the plain object inside (not yet validated as a save). */
export async function decodeSaveCode(text: string): Promise<{ ok: true; value: unknown } | ImportFailure> {
  const t = cleanPasted(text);
  if (!t) return { ok: false, reason: 'empty' };
  const parts = t.split('.');
  if (parts.length !== 4 || parts[0] !== CODE_PREFIX) return { ok: false, reason: 'corrupt', detail: 'not a save code' };
  const [, mode, payload, sum] = parts;
  if (crc32(payload) !== sum.toLowerCase()) return { ok: false, reason: 'checksum' };
  try {
    let bytes = fromBase64Url(payload);
    if (mode === 'z') {
      if (!canCompress()) return { ok: false, reason: 'corrupt', detail: 'this browser cannot read compressed codes' };
      bytes = await pipe(bytes, new DecompressionStream('deflate-raw'));
    } else if (mode !== 'j') return { ok: false, reason: 'corrupt', detail: 'unknown encoding' };
    return { ok: true, value: JSON.parse(dec.decode(bytes)) };
  } catch {
    return { ok: false, reason: 'corrupt', detail: 'could not be decoded' };
  }
}

/**
 * Read pasted text or a picked file's text: a save code, or the `.json` file's contents.
 * Returns a file ready to store (sanitized against the campaign) or why it was refused.
 */
export async function importSaveText(text: string, c: Campaign): Promise<ImportResult> {
  const t = text.trim().replace(/^﻿/, '');
  if (!t) return { ok: false, reason: 'empty' };
  let value: unknown;
  if (t.startsWith('{')) {
    try {
      value = JSON.parse(t);
    } catch {
      return { ok: false, reason: 'corrupt', detail: 'not JSON' };
    }
  } else {
    const d = await decodeSaveCode(t);
    if (!d.ok) return d;
    value = d.value;
  }
  return acceptSaveFile(value, c);
}

/** The line Miss Tibbets says when an import is refused (shown in the one text box, D-060). */
export function importRefusal(f: ImportFailure, campaignName?: string): string {
  switch (f.reason) {
    case 'empty':
      return 'There was nothing there to read. Paste a save code or choose a file.';
    case 'checksum':
      return "That code doesn't add up. A character was probably lost or changed when it was copied. Try copying it again.";
    case 'newer':
      return 'That save was written by a newer version of the game than this one. Update the game, then try again.';
    case 'other-campaign':
      return `That save belongs to ${f.detail ? `another campaign (${f.detail})` : 'another campaign'}${campaignName ? `, not ${campaignName}` : ''}. I can't open it here.`;
    default:
      return "That doesn't look like a save from this game. It may be cut off or damaged.";
  }
}

/** The file name for a downloaded save. */
export const saveFileName = (campaignId: string, slot: number): string => `ishetar-${campaignId}-slot${slot}.json`;
