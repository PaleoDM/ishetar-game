/** The save-select screen's data: what each slot holds, which is newest, and how to print it. Pure. */
import { SAVE_SLOTS, slotInfo, type SaveStorage, type SaveSummary } from './save';

export type SlotView =
  | { slot: number; kind: 'empty' }
  | { slot: number; kind: 'filled'; savedAt: string; summary: SaveSummary }
  /** A slot that holds something this build can't read (corrupt, a newer format, another campaign's). */
  | { slot: number; kind: 'broken'; reason: string };

export function listSlots(storage: SaveStorage, campaignId: string, count: number = SAVE_SLOTS): SlotView[] {
  return Array.from({ length: count }, (_, i): SlotView => {
    const slot = i + 1;
    const info = slotInfo(storage, campaignId, slot);
    if (!info) return { slot, kind: 'empty' };
    if ('error' in info) return { slot, kind: 'broken', reason: info.error };
    return { slot, kind: 'filled', savedAt: info.savedAt, summary: info.summary };
  });
}

/** The most recently saved readable slot (the one "Continue" means), or null when none is. Ties go to the lower slot. */
export function latestSlot(views: SlotView[]): number | null {
  let best: { slot: number; t: number } | null = null;
  for (const v of views) {
    if (v.kind !== 'filled') continue;
    const t = Date.parse(v.savedAt);
    if (best === null || t > best.t) best = { slot: v.slot, t: Number.isNaN(t) ? -Infinity : t };
  }
  return best?.slot ?? null;
}

/** 1:05:09. Hours are not capped to two digits; negative or non-finite time prints as zero. */
export function formatPlayTime(ms: number): string {
  const total = Number.isFinite(ms) && ms > 0 ? Math.floor(ms / 1000) : 0;
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

/** "11/27 14:05" in local time; with the two-digit year ("11/27/25") when it isn't this year. */
export function formatSavedAt(iso: string, now: Date = new Date()): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '--';
  const date = `${d.getMonth() + 1}/${d.getDate()}`;
  if (d.getFullYear() !== now.getFullYear()) return `${date}/${String(d.getFullYear()).slice(-2)}`;
  return `${date} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

/** What a broken slot's card says. */
export function brokenLabel(reason: string): string {
  switch (reason) {
    case 'newer':
      return 'From a newer game';
    case 'other-campaign':
      return 'From another campaign';
    default:
      return 'Damaged save';
  }
}
