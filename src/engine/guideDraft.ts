/**
 * The Combat Guide as a review draft in Markdown (`npm run guide:draft`), for the user to read without playing: Hrothgar's pages
 * as their bullets and tables, Sombra's status pages, and the ability card every place in the game shows. Developer-facing (this
 * file's own words never reach a player), so it is exempt from `check:text`; the guide's player words come from the models.
 */
import type { Campaign } from '../campaign';
import { generalSections, type GuideBlock } from './guide';
import { abilityCard, type AbilityCardModel } from './ui/abilityText';
import { guideHeroIds, heroAbilityCard, heroStatus } from './ui/heroStatus';

const mdRow = (cells: string[]) => `| ${cells.join(' | ')} |`;

function block(b: GuideBlock): string[] {
  switch (b.kind) {
    case 'gap':
      return [''];
    case 'text':
      return [b.text, ''];
    case 'bullet':
      return [`- ${b.text}`];
    case 'heading':
      return ['', `**${b.text}**`, ''];
    case 'table': {
      const head = b.header ?? b.rows[0]?.map(() => '') ?? [];
      return ['', mdRow(head), mdRow(head.map(() => '---')), ...b.rows.map(mdRow), ''];
    }
  }
}

function card(m: AbilityCardModel): string[] {
  return [`**${m.name}**: ${m.prose}`, '', mdRow(['', '']), mdRow(['---', '---']), ...m.rows.map((r) => mdRow([r.label, r.value])), ''];
}

/** The whole guide as a review draft. */
export function guideDraft(c: Campaign): string {
  const out: string[] = ['# The Combat Guide: draft for your review', ''];
  out.push('Every number below is read from the game data when the page is shown, so it can never go stale. A page you have approved is stamped, and the build fails if the data under it changes.', '');
  out.push("## Hrothgar's pages", '');
  for (const s of generalSections(c)) {
    out.push(`### ${s.title}`, '');
    s.screens.forEach((sc, i) => {
      out.push(`*Screen ${i + 1}*`, '');
      for (const b of sc.blocks) out.push(...block(b));
      out.push('');
    });
  }
  out.push("## Sombra's pages: one status page per hero", '');
  for (const id of guideHeroIds(c)) {
    const h = heroStatus(c, id);
    out.push(`### ${h.name}, ${h.className}`, '', `*${h.role || '(no role line yet)'}*`, '');
    out.push(mdRow(['', '', '', '']), mdRow(['---', '---', '---', '---']));
    for (let i = 0; i < Math.max(h.left.length, h.right.length); i++) out.push(mdRow([h.left[i]?.label ?? '', h.left[i]?.value ?? '', h.right[i]?.label ?? '', h.right[i]?.value ?? '']));
    out.push('');
    for (const s of h.special) out.push(`- ${s}`);
    out.push('', mdRow(['Lv', 'Ability', 'Cost', 'Range', 'Effect']), mdRow(['---', '---', '---', '---', '---']));
    for (const a of h.abilities) out.push(mdRow([String(a.level), a.name, a.cost, a.range, a.effect]));
    out.push('');
    for (const a of h.abilities) out.push(...card(heroAbilityCard(c, id, a.id)));
  }
  out.push('## The ability card in battle and at Relearn', '', 'The same card, from the same data. For example:', '');
  const first = guideHeroIds(c)[0];
  const ab = first ? c.heroes[first].learnset[0]?.abilityId : undefined;
  if (ab && c.abilities[ab]) out.push(...card(abilityCard(c.abilities[ab], c, { pool: c.heroes[first].poolName })));
  return out.join('\n');
}
