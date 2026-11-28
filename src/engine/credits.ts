/** The credit blocks of a campaign manifest as the lines the credits scene rolls (D-129): a heading in gold, then its lines, and two blank lines between blocks. */
export function creditLines(blocks: { heading?: string; lines: string[] }[] | undefined): { text: string; heading: boolean }[] {
  const out: { text: string; heading: boolean }[] = [];
  for (const b of blocks ?? []) {
    if (out.length) out.push({ text: '', heading: false }, { text: '', heading: false });
    if (b.heading) out.push({ text: b.heading, heading: true });
    for (const l of b.lines) out.push({ text: l, heading: false });
  }
  return out;
}
