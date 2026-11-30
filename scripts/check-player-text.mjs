// npm run check:text
// Fails when a player-facing string literal sits in src/ (playtest note 34, Q-34a): every word the player reads comes from
// content/<campaign>/text.json (or the story, abilities, items and so on), through `textOf` in src/engine/text.ts, so the text can be
// edited, translated and reviewed in one place and can never bypass the content files again.
//
// What counts: a string (or the fixed parts of a template) that reads like prose, meaning two or more words or a capitalised sentence,
// anywhere in src/ outside the files that never reach a player. What doesn't: test files; a string in a throw, an Error, a console call,
// an import, a comparison, a `case`, a property key or a type; CSS; the folders that are developer-facing (campaign validation, audio, art
// generation, the platform shims). Strings listed in `scripts/player-text-debt.json` are known leftovers waiting to move: the list may only
// shrink. A new literal fails; a debt entry that no longer exists fails too, so it gets deleted.
import ts from 'typescript';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = join(ROOT, 'src');
const DEBT = join(ROOT, 'scripts', 'player-text-debt.json');

/** Folders and files that never reach a player (developer messages, generators, shims). Paths relative to src/. */
const EXEMPT = [/^campaign\//, /^audio\//, /^art\//, /^platform\//, /^engine\/boot\.ts$/, /^engine\/testing\.ts$/, /^engine\/scenes\/BootScene\.ts$/, /^engine\/guideDraft\.ts$/, /^engine\/devCheckpoints\.ts$/, /^engine\/scenes\/DevSelectScene\.ts$/];

const PROSE = /[A-Za-z]{2,},? [A-Za-z]/;
const SENTENCE = /^[A-Z][a-z]+[.!?]$/;
export const looksLikeProse = (t) => (PROSE.test(t) || SENTENCE.test(t)) && !/[{};]\s*$/.test(t.trim()) && !/^\s*[.#@:a-z-]+\s*[{,]/.test(t);

const isDeveloperContext = (node) => {
  for (let a = node.parent, i = 0; a && i < 4; a = a.parent, i++) {
    if (ts.isThrowStatement(a)) return true;
    if (ts.isNewExpression(a) && /Error$/.test(a.expression.getText())) return true;
    if (ts.isCallExpression(a) && /^(console\.|assert|expect|require|import$|describe$|it$)/.test(a.expression.getText())) return true;
  }
  return false;
};

/** Every player-facing literal in one source file: [{ line, text }]. */
export function scanSource(sourceText, fileName = 'x.ts') {
  const src = ts.createSourceFile(fileName, sourceText, ts.ScriptTarget.ES2022, true);
  const found = [];
  const visit = (node) => {
    if (ts.isTemplateExpression(node) && !ts.isTaggedTemplateExpression(node.parent) && !isDeveloperContext(node)) {
      // A template is read as one sentence with its holes marked {}: "${n} took ${d} damage." is the line "{} took {} damage."
      const whole = node.head.text + node.templateSpans.map((sp) => '{}' + sp.literal.text).join('');
      const words = whole.replace(/\{\}/g, ' ').match(/[A-Za-z]{2,}/g) ?? [];
      if (words.length >= 2 && /\s/.test(whole.trim()) && !/[{};]\s*$/.test(whole.trim())) found.push({ line: src.getLineAndCharacterOfPosition(node.getStart()).line + 1, text: whole });
      node.templateSpans.forEach((sp) => visit(sp.expression));
      return;
    }
    const isLit = ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node);
    if (isLit) {
      const p = node.parent;
      const skip =
        ts.isLiteralTypeNode(p) || ts.isImportDeclaration(p) || ts.isExportDeclaration(p) || ts.isCaseClause(p) || ts.isBinaryExpression(p) && /^(===|!==|==|!=)$/.test(p.operatorToken.getText()) ||
        (ts.isPropertyAssignment(p) && p.name === node) || ts.isElementAccessExpression(p) || ts.isTemplateSpan(p) && false || ts.isDecorator(p) || isDeveloperContext(node);
      if (!skip && looksLikeProse(node.text)) found.push({ line: src.getLineAndCharacterOfPosition(node.getStart()).line + 1, text: node.text });
    }
    ts.forEachChild(node, visit);
  };
  visit(src);
  return found;
}

function* sourceFiles(dir) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) yield* sourceFiles(p);
    else if (/\.ts$/.test(f) && !/\.test\.ts$|\.d\.ts$/.test(f)) yield p;
  }
}

/** Scan src/. Returns { hits: { file, line, text }[] } (not yet judged against the debt list). */
export function scanTree(srcDir = SRC) {
  const hits = [];
  for (const p of sourceFiles(srcDir)) {
    const rel = relative(srcDir, p).split('\\').join('/');
    if (EXEMPT.some((r) => r.test(rel))) continue;
    for (const h of scanSource(readFileSync(p, 'utf8'), p)) hits.push({ file: `src/${rel}`, ...h });
  }
  return hits;
}

/** Judge hits against the debt list (file -> literals, with repeats). Returns { fresh, stale }. */
export function judge(hits, debt) {
  const left = new Map();
  for (const [file, texts] of Object.entries(debt)) for (const t of texts) left.set(`${file}\u0000${t}`, (left.get(`${file}\u0000${t}`) ?? 0) + 1);
  const fresh = [];
  for (const h of hits) {
    const k = `${h.file}\u0000${h.text}`;
    if ((left.get(k) ?? 0) > 0) left.set(k, left.get(k) - 1);
    else fresh.push(h);
  }
  const stale = [...left].filter(([, n]) => n > 0).map(([k, n]) => ({ file: k.split('\u0000')[0], text: k.split('\u0000')[1], n }));
  return { fresh, stale };
}

export const loadDebt = () => JSON.parse(readFileSync(DEBT, 'utf8')).debt ?? {};

/** Group hits into the debt file's shape. */
export function toDebt(hits) {
  const out = {};
  for (const h of hits) (out[h.file] ??= []).push(h.text);
  return out;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const hits = scanTree();
  if (process.argv.includes('--list')) {
    for (const h of hits) console.log(`${h.file}:${h.line}  ${JSON.stringify(h.text).slice(0, 100)}`);
    console.log(`${hits.length} literals`);
    process.exit(0);
  }
  const { fresh, stale } = judge(hits, loadDebt());
  const debtCount = Object.values(loadDebt()).reduce((n, l) => n + l.length, 0);
  for (const h of fresh) console.error(`${h.file}:${h.line}  player-facing text in code: ${JSON.stringify(h.text).slice(0, 100)}\n    move it to content/<campaign>/text.json and read it with textOf() (src/engine/text.ts)`);
  for (const s of stale) console.error(`${s.file}  ${s.n} debt entr${s.n === 1 ? 'y' : 'ies'} no longer in the code, delete from scripts/player-text-debt.json: ${JSON.stringify(s.text).slice(0, 80)}`);
  if (fresh.length || stale.length) process.exit(1);
  console.log(`check:text ok (${debtCount} known leftover literals in scripts/player-text-debt.json, waiting to move)`);
}
