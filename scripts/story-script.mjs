// npm-free story script tool: a readable, editable script of a chapter's dialogue, and the way back.
//
//   node scripts/story-script.mjs export <campaign> <chapter> [--out-dir D] [--content-root D]
//   node scripts/story-script.mjs import <campaign> <file>     [--content-root D] [--no-validate]
//
// export writes <out-dir>/chapter-<n>-script.md (default out-dir: ../planning/story): every line of the chapter in PLAY ORDER,
// grouped into scenes, each line as `**Speaker:** text <!-- id -->`. It also writes a hidden snapshot beside it
// (.chapter-<n>-script.base.json) of every line as exported, so import can tell an edit from a stale file.
//
// import reads the edited script and writes changed line TEXTS back into the dialogue, event and illustration JSON, matched by
// the id in each line's comment. Everything it does not apply (notes, cuts, speaker changes, new lines, new scenes, ids it cannot
// find, lines the JSON changed under it) goes to <file's folder>/chapter-<n>-script-changes.md for the PM. It never deletes
// or restructures. Afterwards it validates the campaign; if validation fails it puts every file back as it found it.
//
// Scenes come from scripts/story-scenes/<campaign>-chapter-<n>.json (play order, plain-English names, where and when).
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = resolve(HERE, '..');
const BEGIN = '<!-- script-begins -->';

const readJson = (p) => JSON.parse(readFileSync(p, 'utf8'));
const writeJson = (p, v) => writeFileSync(p, `${JSON.stringify(v, null, 2)}\n`);

// ---------------------------------------------------------------------------------------------- the catalog of lines

/**
 * Every line of text a chapter has, keyed by a stable id:
 *   d:<dialogue id>.<n>        a dialogue's nth line
 *   i:<illustration id>.<n>    an illustration's nth narration line
 *   e:<event id>.<k>           the kth piece of text in an event's own actions (inline lines, ask prompts, choice labels),
 *                              counted in the order they are written
 * Each entry holds a reference into the parsed JSON, so a changed text can be written straight back.
 */
function loadChapter(campaign, chapter, contentRoot) {
  const dir = join(contentRoot, campaign);
  const prefix = `c${chapter}-`;
  const names = new Map();
  for (const n of readJson(join(dir, 'npcs.json'))) names.set(n.id, n.name);
  if (existsSync(join(dir, 'heroes'))) for (const f of readdirSync(join(dir, 'heroes'))) if (f.endsWith('.json')) { const h = readJson(join(dir, 'heroes', f)); names.set(h.id, h.name); }

  const files = []; // { path, data }
  const items = new Map(); // id -> { id, kind, obj, key, text, label, file }
  const dialogues = new Map(); // id -> { id, ids: [lineId...] }
  const illustrations = new Map(); // id -> { id, art, motion, ids }
  const events = new Map(); // id -> { id, event, file, tagged: WeakMap(action|choice -> ids) }

  const speakerOf = (l) => (l.label ? l.label : l.speaker ? (names.get(l.speaker) ?? l.speaker) : 'Narration');
  const add = (id, kind, obj, key, label, file) => {
    if (typeof obj[key] === 'string' && obj[key].startsWith('@')) return; // a line that points at text.json (\`@<id>\`): the words are the t: item
    if (items.has(id)) throw new Error(`duplicate line id ${id}`);
    if (/\n/.test(obj[key])) throw new Error(`${id}: the text contains a line break; the script format is one line per line of text`);
    items.set(id, { id, kind, obj, key, text: obj[key], label, file });
  };

  const jsonIn = (sub) => {
    const d = join(dir, sub);
    return existsSync(d) ? readdirSync(d).filter((f) => f.startsWith(prefix) && f.endsWith('.json')).sort().map((f) => join(d, f)) : [];
  };
  for (const path of jsonIn('dialogue')) {
    const file = { path, data: readJson(path) };
    files.push(file);
    for (const dlg of file.data) {
      const ids = [];
      dlg.lines.forEach((l, i) => { const id = `d:${dlg.id}.${i + 1}`; add(id, 'line', l, 'text', speakerOf(l), file); ids.push(id); });
      dialogues.set(dlg.id, { id: dlg.id, ids });
    }
  }
  const illPath = join(dir, 'illustrations.json');
  if (existsSync(illPath)) {
    const file = { path: illPath, data: readJson(illPath) };
    files.push(file);
    for (const ill of file.data) {
      if (!ill.id.startsWith(prefix)) continue;
      const ids = [];
      ill.narration.forEach((l, i) => { const id = `i:${ill.id}.${i + 1}`; add(id, 'line', l, 'text', 'Narration', file); ids.push(id); });
      illustrations.set(ill.id, { id: ill.id, art: ill.art, ids });
    }
  }
  for (const path of jsonIn('events')) {
    const file = { path, data: readJson(path) };
    files.push(file);
    for (const ev of file.data) {
      const meta = { id: ev.id, event: ev, tagged: new WeakMap() };
      let k = 0;
      const next = () => `e:${ev.id}.${++k}`;
      const walk = (actions) => {
        for (const a of actions ?? []) {
          if (a.do === 'say' && a.lines) {
            const ids = a.lines.map((l) => { const id = next(); add(id, 'line', l, 'text', speakerOf(l), file); return id; });
            meta.tagged.set(a, ids);
          } else if (a.do === 'ask') {
            const q = next();
            add(q, 'prompt', a.line, 'text', speakerOf(a.line), file);
            const cs = a.choices.map((c, i) => {
              const cid = next();
              add(cid, 'choice', c, 'label', `Choice ${i + 1}`, file);
              walk(c.then);
              return cid;
            });
            meta.tagged.set(a, { q, choices: cs });
          } else if (a.do === 'if') { walk(a.then); walk(a.else); }
        }
      };
      walk(ev.actions);
      events.set(ev.id, meta);
    }
  }
  // text.json (the front door's strings, keyed by their story-script id): t:<id>. A list value (a menu's labels) reads and writes as "a / b / c".
  const textPath = join(dir, 'text.json');
  if (Number(chapter) === 1 && existsSync(textPath)) {
    const file = { path: textPath, data: readJson(textPath) };
    files.push(file);
    const labels = manifestLabels(campaign, chapter);
    for (const [k, v] of Object.entries(file.data)) {
      const label = Object.entries(labels).find(([pre]) => k.startsWith(pre))?.[1] ?? 'Text';
      const holder = Array.isArray(v)
        ? { get v() { return file.data[k].join(' / '); }, set v(x) { file.data[k] = x.split(' / ').map((s) => s.trim()); } }
        : file.data;
      add(`t:${k}`, 'line', holder, Array.isArray(v) ? 'v' : k, label, file);
    }
  }
  return { items, dialogues, illustrations, events, files, speakerOf };
}

// ---------------------------------------------------------------------------------------------------------- export

const humanFlag = (manifest, f) => manifest.flags?.[f] ?? f.replace(/_/g, ' ');
function describeCond(manifest, c) {
  if (c.flag) return `${humanFlag(manifest, c.flag)}`;
  if (c.notFlag) return `not: ${humanFlag(manifest, c.notFlag)}`;
  if (c.var) return `${c.var} ${c.gte != null ? `at least ${c.gte}` : c.lte != null ? `at most ${c.lte}` : `is ${c.eq}`}`;
  if (c.item) return `the party has ${c.item}`;
  if (c.inParty) return `${c.inParty} is in the party`;
  if (c.leader) return `${c.leader} is the hero you chose`;
  if (c.all) return c.all.map((x) => describeCond(manifest, x)).join(' and ');
  if (c.any) return c.any.map((x) => describeCond(manifest, x)).join(' or ');
  if (c.not) return `not (${describeCond(manifest, c.not)})`;
  return JSON.stringify(c);
}

/** Who says each kind of text.json entry (the scene list's `textLabels`: id prefix -> speaker or label). */
function manifestLabels(campaign, chapter) {
  const mp = join(HERE, 'story-scenes', `${campaign}-chapter-${chapter}.json`);
  return existsSync(mp) ? (readJson(mp).textLabels ?? {}) : {};
}

const lineMd = (label, text, id) => `**${label}:** ${text} <!-- ${id} -->`;

function exportScript(campaign, chapter, { outDir, contentRoot }) {
  const manifestPath = join(HERE, 'story-scenes', `${campaign}-chapter-${chapter}.json`);
  if (!existsSync(manifestPath)) throw new Error(`no scene list at ${manifestPath}`);
  const manifest = readJson(manifestPath);
  const ch = loadChapter(campaign, chapter, contentRoot);
  const placed = new Set();
  const placedAt = new Map(); // dialogue id -> scene number (for "plays again")
  let sceneNo = 0;
  let curScene = 0;

  const out = [];
  const emit = (s = '') => out.push(s);
  const place = (id) => { if (placed.has(id)) throw new Error(`line ${id} placed twice`); placed.add(id); };

  const renderLines = (ids) => { for (const id of ids) { const it = ch.items.get(id); if (!it) continue; place(id); emit(lineMd(it.label, it.text, id)); emit(); } };
  // every text.json entry whose id starts with the prefix and is not placed yet, in the file's order
  const renderText = (prefix) => { for (const id of ch.items.keys()) if (id.startsWith(`t:${prefix}`) && !placed.has(id)) renderLines([id]); };
  const renderDialogue = (did) => {
    const d = ch.dialogues.get(did);
    if (!d) throw new Error(`the scene list names dialogue "${did}", which does not exist`);
    if (placedAt.has(did)) { emit(`*(Plays the "${did}" lines again; they are in scene ${placedAt.get(did)}.)*`); emit(); return; }
    placedAt.set(did, curScene);
    renderLines(d.ids);
  };
  const renderIllustration = (iid) => {
    const ill = ch.illustrations.get(iid);
    if (!ill) throw new Error(`the scene list names illustration "${iid}", which does not exist`);
    if (placedAt.has(`illustration:${iid}`)) return;
    placedAt.set(`illustration:${iid}`, curScene);
    emit(`*A full-screen picture (${ill.art}) with narration:*`); emit();
    renderLines(ill.ids);
  };
  const renderActions = (meta, actions) => {
    for (const a of actions) {
      if (a.do === 'say' && a.dialogue) renderDialogue(a.dialogue);
      else if (a.do === 'say' && a.lines) renderLines(meta.tagged.get(a));
      else if (a.do === 'illustration') renderIllustration(a.id);
      else if (a.do === 'ask') {
        const { q, choices } = meta.tagged.get(a);
        const qi = ch.items.get(q);
        emit(`*The player is asked:*`); emit();
        if (qi) { place(q); emit(lineMd(qi.label, qi.text, q)); emit(); }
        a.choices.forEach((c, i) => {
          place(choices[i]); const ci = ch.items.get(choices[i]);
          emit(lineMd(ci.label, ci.text, choices[i])); emit();
          if (c.then?.some(hasText)) { emit(`*If the player picks choice ${i + 1}:*`); emit(); renderActions(meta, c.then); }
        });
      } else if (a.do === 'if') {
        if (a.then?.some(hasText)) { emit(`*Only if: ${describeCond(manifest, a.cond)}.*`); emit(); renderActions(meta, a.then); }
        if (a.else?.some(hasText)) { emit(`*Otherwise:*`); emit(); renderActions(meta, a.else); }
      }
    }
  };
  const hasText = (a) => (a.do === 'say') || a.do === 'ask' || a.do === 'illustration' || (a.do === 'if' && ([...(a.then ?? []), ...(a.else ?? [])].some(hasText)));

  emit(`<!-- story-script campaign=${campaign} chapter=${chapter} -->`);
  emit(`# ${manifest.title}: the script`);
  emit();
  emit('**How to edit this script.** Open it in any text editor and change it as you like.');
  emit();
  emit('- **Reword a line:** just change the text after the speaker\'s name. Reworded lines are put into the game automatically.');
  emit('- **Leave the little `<!-- ... -->` tag at the end of each line alone.** It is how an edit finds its line.');
  emit('- **Add a note:** put a line that starts with `> NOTE:` under any line or scene (for example `> NOTE: make this sadder`).');
  emit('- **Cut a line:** wrap the line in `~~strike~~`, for example `~~**Rooker:** Wonderful.~~`.');
  emit('- **Not automatic:** notes, cuts, a changed speaker, new lines, new scenes and reordering are read by the PM, who handles them for you. Nothing is ever deleted or moved on its own.');
  emit();
  emit('Lines are in play order. The italic line under each scene name says where and when it happens. Choices show each option, then what follows it.');
  emit();
  emit('---');
  emit(BEGIN);
  emit();

  for (const entry of manifest.scenes) {
    if (entry.part) { emit(`# ${entry.part}`); emit(); continue; }
    sceneNo++;
    curScene = sceneNo;
    emit(`## ${sceneNo}. ${entry.title} <!-- scene:${entry.key} -->`);
    emit();
    emit(`*${entry.when}*`);
    emit();
    for (const it of entry.items) {
      if (typeof it === 'string') {
        const [kind, id] = it.split(':');
        if (kind === 'text') renderText(it.slice(5));
        else if (kind === 'dialogue') renderDialogue(id);
        else if (kind === 'illustration') renderIllustration(id);
        else if (kind === 'event') {
          const meta = ch.events.get(id);
          if (!meta) throw new Error(`the scene list names event "${id}", which does not exist`);
          renderActions(meta, meta.event.actions);
        } else throw new Error(`unknown scene item "${it}"`);
      } else {
        const meta = ch.events.get(it.event);
        if (!meta) throw new Error(`the scene list names event "${it.event}", which does not exist`);
        renderActions(meta, meta.event.actions.slice(it.from, it.to + 1));
      }
    }
  }

  const unplaced = [...ch.items.keys()].filter((id) => !placed.has(id));
  if (unplaced.length) {
    emit('# Unplaced lines'); emit();
    emit('*These lines are in the game but have no scene yet (a gap in the scene list). Tell the PM.*'); emit();
    for (const id of unplaced) { const it = ch.items.get(id); emit(lineMd(it.label, it.text, id)); emit(); }
  }

  mkdirSync(outDir, { recursive: true });
  const file = join(outDir, `chapter-${chapter}-script.md`);
  writeFileSync(file, `${out.join('\n').replace(/\n{3,}/g, '\n\n').trimEnd()}\n`);
  const base = { campaign, chapter, items: Object.fromEntries([...ch.items].map(([id, it]) => [id, { text: it.text, label: it.label }])) };
  writeJson(join(outDir, `.chapter-${chapter}-script.base.json`), base);
  return { file, lines: ch.items.size, scenes: sceneNo, unplaced };
}

// ---------------------------------------------------------------------------------------------------------- import

const LINE_RE = /^\*\*(.+?):\*\*\s?(.*)$/;
const ID_RE = /\s*<!--\s*((?:d|i|e|t):\S+?)\s*-->\s*$/;

/** Parse one script line (after the id comment is removed): { label, text, cut } or null if it is not a `**Name:** text` line. */
function parseLine(body) {
  let b = body.trim();
  let cut = null; // 'whole' | 'partial'
  if (b.startsWith('~~') && b.endsWith('~~') && b.length >= 4 && !b.slice(2, -2).includes('~~')) { cut = 'whole'; b = b.slice(2, -2).trim(); }
  const m = LINE_RE.exec(b);
  if (!m) return null;
  let text = m[2].trim();
  let fragment = null;
  if (!cut && text.startsWith('~~') && text.endsWith('~~') && text.length >= 4 && !text.slice(2, -2).includes('~~')) { cut = 'whole'; text = text.slice(2, -2).trim(); }
  else if (!cut && text.includes('~~')) { cut = 'partial'; fragment = [...text.matchAll(/~~(.+?)~~/g)].map((x) => x[1]).join(' / '); text = text.replace(/~~(.+?)~~/g, '').replace(/\s{2,}/g, ' ').trim(); }
  return { label: m[1].trim(), text, cut, fragment };
}

function importScript(campaign, file, { contentRoot, validate }) {
  const src = readFileSync(file, 'utf8');
  const head = /<!--\s*story-script\s+campaign=(\S+)\s+chapter=(\d+)\s*-->/.exec(src);
  if (!head) throw new Error(`${file} has no story-script header; it was not made by "export"`);
  if (head[1] !== campaign) throw new Error(`${file} is for campaign "${head[1]}", not "${campaign}"`);
  const chapter = head[2];
  const folder = dirname(resolve(file));
  const basePath = join(folder, `.chapter-${chapter}-script.base.json`);
  const ch = loadChapter(campaign, chapter, contentRoot);
  const base = existsSync(basePath) ? readJson(basePath).items : null;
  const baseText = (id) => (base ? base[id]?.text : ch.items.get(id)?.text);

  const changes = [], notes = [], cuts = [], unmatched = [], speakerChanges = [], conflicts = [], renamed = [];
  const seen = new Set();
  let scene = { key: '(before the first scene)', name: '' };
  let lastId = null;
  let inScript = false;
  let noteOpen = null;

  const lines = src.split('\n');
  for (let n = 0; n < lines.length; n++) {
    const raw = lines[n];
    const t = raw.trim();
    if (!inScript) { if (t === BEGIN) inScript = true; continue; }
    if (!t || t === '---') { noteOpen = null; continue; }
    const where = `line ${n + 1}`;
    // notes
    const nm = /^>\s*NOTE:\s*(.*)$/i.exec(t);
    if (nm) { noteOpen = { scene: scene.name || scene.key, after: lastId, text: nm[1].trim() }; notes.push(noteOpen); continue; }
    if (t.startsWith('>')) { if (noteOpen) noteOpen.text += ` ${t.replace(/^>\s?/, '').trim()}`; else notes.push({ scene: scene.name || scene.key, after: lastId, text: t.replace(/^>\s?/, '').trim(), plain: true }); continue; }
    noteOpen = null;
    // part and scene headings
    if (/^#\s/.test(t)) continue;
    const hm = /^##\s+(.*?)\s*(?:<!--\s*scene:(\S+)\s*-->)?\s*$/.exec(t);
    if (hm) {
      const title = hm[1].replace(/^\d+\.\s*/, '');
      if (!hm[2]) { unmatched.push({ where, what: 'a new scene heading with no scene tag', text: title, scene: scene.name || scene.key }); scene = { key: `new:${title}`, name: `${title} (new scene)` }; }
      else { scene = { key: hm[2], name: title }; }
      lastId = null;
      continue;
    }
    if (/^\*[^*].*\*$/.test(t) || t.startsWith('*(')) continue; // the italic where-and-when and stage lines belong to the PM
    // lines
    const im = ID_RE.exec(t);
    if (im) {
      const id = im[1];
      const body = t.slice(0, im.index);
      const p = parseLine(body);
      lastId = id;
      const it = ch.items.get(id);
      if (!p) { unmatched.push({ where, id, what: 'a tagged line that no longer reads as "**Speaker:** text"', text: body, scene: scene.name }); continue; }
      if (!it) { unmatched.push({ where, id, what: 'no such line id in the game content', text: `${p.label}: ${p.text}`, scene: scene.name }); continue; }
      if (seen.has(id)) { unmatched.push({ where, id, what: 'the same line id appears twice; only the first is read', text: `${p.label}: ${p.text}`, scene: scene.name }); continue; }
      seen.add(id);
      if (p.cut) { cuts.push({ id, scene: scene.name, kind: p.cut, label: p.label, text: p.cut === 'whole' ? p.text : p.text, fragment: p.fragment }); continue; }
      if (p.label !== (base?.[id]?.label ?? it.label)) speakerChanges.push({ id, scene: scene.name, was: base?.[id]?.label ?? it.label, now: p.label, text: p.text });
      if (!p.text) { unmatched.push({ where, id, what: 'the text is empty; not applied (strike the line to cut it)', text: p.label, scene: scene.name }); continue; }
      const was = baseText(id);
      if (p.text === was) continue;
      if (it.text !== was) { conflicts.push({ id, scene: scene.name, exported: was, game: it.text, edited: p.text }); continue; }
      changes.push({ id, scene: scene.name, label: it.label, old: it.text, text: p.text });
      continue;
    }
    // anything else
    const p = parseLine(t);
    if (p) { unmatched.push({ where, what: 'a new line (no tag); needs the PM', text: `${p.label}: ${p.text}`, scene: scene.name, after: lastId }); continue; }
    unmatched.push({ where, what: 'free text that is not a line, note or heading; needs the PM', text: t, scene: scene.name, after: lastId });
  }
  const missing = base ? Object.keys(base).filter((id) => !seen.has(id) && ch.items.has(id)) : [];
  for (const id of missing) { /* reported below; nothing is removed */ }

  // apply
  const touched = new Set();
  for (const c of changes) { const it = ch.items.get(c.id); it.obj[it.key] = c.text; it.file && touched.add(it.file); }
  const originals = new Map();
  for (const f of touched) originals.set(f.path, readFileSync(f.path, 'utf8'));
  for (const f of touched) writeJson(f.path, f.data);

  let validation = 'skipped';
  if (changes.length && validate) {
    try {
      execFileSync('node', ['scripts/validate-content.mjs', campaign], { cwd: REPO, stdio: ['ignore', 'pipe', 'pipe'] });
      validation = 'passed';
    } catch (e) {
      validation = `FAILED, every edit was put back: ${String(e.stdout ?? '').split('\n').filter(Boolean).slice(0, 6).join(' | ')}`;
      for (const [p, text] of originals) writeFileSync(p, text);
      changes.length = 0;
    }
  } else if (!changes.length) validation = 'nothing to validate (no changes)';

  // refresh the snapshot so a second import of the same file changes nothing
  if (changes.length && base) {
    for (const c of changes) base[c.id] = { text: c.text, label: base[c.id]?.label ?? c.label };
    writeJson(basePath, { campaign, chapter: Number(chapter), items: base });
  }

  // the report
  const r = [];
  const q = (s) => `"${String(s).replace(/\s+/g, ' ')}"`;
  r.push(`# Chapter ${chapter} script: what the import found`, '');
  r.push(`*Read from \`${basename(file)}\`. For the PM. Only line wording is applied automatically; everything below the first section needs a decision or a hand edit. Nothing was deleted or restructured.*`, '');
  r.push(`- Lines reworded and applied: **${changes.length}**`);
  r.push(`- Notes: **${notes.length}**`);
  r.push(`- Lines marked to cut: **${cuts.length}**`);
  r.push(`- Speaker or label changes (not applied): **${speakerChanges.length}**`);
  r.push(`- Lines that need the PM (new lines, new scenes, unreadable): **${unmatched.length}**`);
  r.push(`- Lines the game changed since the export (not applied): **${conflicts.length}**`);
  r.push(`- Tagged lines missing from the script (nothing removed): **${missing.length}**`);
  r.push(`- Content validation: ${validation}`, '');
  const sec = (title, arr, f) => { if (!arr.length) return; r.push(`## ${title}`, ''); for (const x of arr) r.push(f(x)); r.push(''); };
  sec('Applied: reworded lines', changes, (c) => `- \`${c.id}\` (${c.scene}), ${c.label}: ${q(c.old)} became ${q(c.text)}`);
  sec('Notes', notes, (x) => `- ${x.scene}${x.after ? `, under \`${x.after}\`` : ''}: ${x.text}`);
  sec('Cuts requested', cuts, (c) => `- \`${c.id}\` (${c.scene}), ${c.label}: ${c.kind === 'whole' ? `cut the whole line ${q(c.text)}` : `partial strike ${q(c.fragment)} in ${q(c.text)}`}`);
  sec('Speaker or label changes, not applied', speakerChanges, (c) => `- \`${c.id}\` (${c.scene}): ${c.was} became ${c.now}; text ${q(c.text)}`);
  sec('Needs the PM', unmatched, (u) => `- ${u.where}${u.id ? `, \`${u.id}\`` : ''}${u.scene ? ` (${u.scene})` : ''}: ${u.what}: ${q(u.text)}${u.after ? ` (after \`${u.after}\`)` : ''}`);
  sec('Changed in the game since the export, not applied', conflicts, (c) => `- \`${c.id}\` (${c.scene}): exported ${q(c.exported)}, the game now says ${q(c.game)}, the script says ${q(c.edited)}`);
  sec('Tagged lines missing from the script', missing, (id) => `- \`${id}\`: ${q(ch.items.get(id).text)}`);
  mkdirSync(folder, { recursive: true });
  const reportPath = join(folder, `chapter-${chapter}-script-changes.md`);
  writeFileSync(reportPath, `${r.join('\n').trimEnd()}\n`);
  return { reportPath, changes, notes, cuts, speakerChanges, unmatched, conflicts, missing, validation, renamed };
}

// -------------------------------------------------------------------------------------------------------------- CLI

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const argv = process.argv.slice(2);
  const flag = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
  const pos = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && ['--out-dir', '--content-root'].includes(argv[i - 1])));
  const contentRoot = resolve(flag('--content-root') ?? join(REPO, 'content'));
  try {
    if (pos[0] === 'export') {
      const [, campaign, chapter] = pos;
      if (!campaign || !chapter) throw new Error('usage: export <campaign> <chapter>');
      const res = exportScript(campaign, chapter, { outDir: resolve(flag('--out-dir') ?? join(REPO, '..', 'planning', 'story')), contentRoot });
      console.log(`wrote ${res.file}: ${res.lines} lines in ${res.scenes} scenes${res.unplaced.length ? `; ${res.unplaced.length} UNPLACED (see the end of the file)` : ''}`);
      if (res.unplaced.length) process.exitCode = 2;
    } else if (pos[0] === 'import') {
      const [, campaign, file] = pos;
      if (!campaign || !file) throw new Error('usage: import <campaign> <file>');
      const res = importScript(campaign, resolve(file), { contentRoot, validate: !argv.includes('--no-validate') });
      console.log(`applied ${res.changes.length} reworded line(s); ${res.notes.length} note(s), ${res.cuts.length} cut(s), ${res.unmatched.length} unmatched, ${res.conflicts.length} stale; validation ${res.validation}\nreport: ${res.reportPath}`);
      if (res.validation.startsWith('FAILED')) process.exitCode = 1;
    } else throw new Error('usage: story-script.mjs export <campaign> <chapter> | import <campaign> <file>');
  } catch (e) {
    console.error(`story-script: ${e.message}`);
    process.exit(1);
  }
}

export { exportScript, importScript };
