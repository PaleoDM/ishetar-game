/**
 * THE AUDIO REVIEW PAGE (audio.html, dev only; not part of the game build): every track and sound effect of a campaign
 * with a play button, so the music can be listened to without playing the game. `?campaign=<id>` picks the campaign.
 */
import { loadCampaign } from '../campaign/load';
import { AudioEngine } from './engine';
import { isFileMusic, type Music } from './schema';
import { VOLUME_LEVELS, type VolumeLevel } from './levels';
import { renderSfx, renderTrack } from './offline';
import { compileTrack, loopSeconds, trackSeconds } from './sequencer';

const q = new URLSearchParams(location.search);
const id = q.get('campaign') ?? 'ishetar';
const app = document.getElementById('app') as HTMLElement;
const el = (tag: string, props: Record<string, unknown> = {}, ...kids: (Node | string)[]): HTMLElement => {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids);
  return e;
};
const fmt = (s: number) => `${s.toFixed(1)} s`;

async function main(): Promise<void> {
  const r = await loadCampaign(id);
  const c = r.campaign;
  if (!c) {
    app.append(el('pre', { textContent: `Campaign "${id}" is not playable:\n${r.errors.join('\n')}` }));
    return;
  }
  const engine = new AudioEngine(window.AudioContext ? AudioContext : null); // a review page always plays, even under automation
  engine.load(c.audio);
  engine.installAutoUnlock();
  const level = (k: 'music' | 'sfx') => {
    const sel = el('select') as HTMLSelectElement;
    for (const l of VOLUME_LEVELS) sel.append(el('option', { value: l, textContent: l, selected: l === 'medium' }));
    sel.onchange = () => engine.setLevels(music.value as VolumeLevel, sfx.value as VolumeLevel);
    sel.title = k;
    return sel;
  };
  const music = level('music');
  const sfx = level('sfx');
  engine.setLevels('medium', 'medium');
  let now = '';
  const status = el('div', { className: 'now', textContent: 'Nothing playing.' });
  const play = (m: string, fn: () => void) => {
    engine.unlock();
    fn();
    now = m;
    status.textContent = `Playing: ${m}`;
  };

  app.append(
    el('h1', { textContent: `${c.manifest.name}: audio review` }),
    el('p', { className: 'sub', textContent: 'A first draft, never heard by the author. Press play (the browser needs a click before it makes sound). Edit the JSON under content/' + id + '/audio/ and reload.' }),
    el('div', { className: 'bar' }, 'Music ', music, ' Sound ', sfx, el('button', { textContent: 'Stop music', onclick: () => (engine.stopMusic(), (status.textContent = 'Stopped.')) })),
    status,
  );

  const roles = new Map<string, string>();
  for (const [role, tid] of Object.entries(c.manifest.music ?? {})) roles.set(tid, role);
  const where = (tid: string) => [...Object.values(c.maps).filter((m) => m.music === tid).map((m) => `map ${m.name}`), ...Object.values(c.encounters).filter((e) => e.music === tid).map((e) => `battle ${e.name}`)];

  const table = el('table');
  table.append(el('tr', {}, el('th', { textContent: 'Track' }), el('th', { textContent: 'Used by' }), el('th', { textContent: 'Tempo' }), el('th', { textContent: 'Length' }), el('th', { textContent: 'Levels' }), el('th')));
  for (const m of Object.values(c.audio.music).filter((x): x is Music => !isFileMusic(x))) { // sound-file tracks have no notes to show
    const t = compileTrack(m);
    const used = [...(roles.has(m.id) ? [`the ${roles.get(m.id)}`] : []), ...where(m.id)].join(', ');
    const meter = el('td', { textContent: '' });
    const len = m.loop ? `${fmt(trackSeconds(t))} loop${loopSeconds(t) !== trackSeconds(t) ? ` (from ${fmt(trackSeconds(t) - loopSeconds(t))})` : ''}` : `${fmt(trackSeconds(t))}, once`;
    const btn = el('button', { textContent: 'Play', onclick: () => play(m.name, () => (m.loop ? engine.playMusic(m.id) : engine.playJingle(m.id))) });
    const chk = el('button', {
      textContent: 'Check',
      title: 'Render offline and measure peak and loudness',
      onclick: async () => {
        meter.textContent = '…';
        const { stats } = await renderTrack(m);
        meter.textContent = `peak ${stats.peak.toFixed(2)} · rms ${stats.rms.toFixed(3)} · quiet ${(stats.silentShare * 100).toFixed(0)}%`;
      },
    });
    table.append(el('tr', {}, el('td', { textContent: m.name }), el('td', { textContent: used || 'unused' }), el('td', { textContent: `${m.tempo} bpm` }), el('td', { textContent: len }), meter, el('td', {}, btn, chk)));
  }
  app.append(el('h2', { textContent: 'Music' }), table);

  const st = el('table');
  for (const [name, def] of Object.entries(c.audio.sfx)) {
    const meter = el('td');
    st.append(
      el(
        'tr',
        {},
        el('td', { textContent: name }),
        el('td', { textContent: def.note }),
        meter,
        el('td', {}, el('button', { textContent: 'Play', onclick: () => play(`sfx ${name}`, () => engine.playSfx(name)) }), el('button', { textContent: 'Check', onclick: async () => { const s = await renderSfx(def); meter.textContent = `peak ${s.peak.toFixed(2)}`; } })),
      ),
    );
  }
  app.append(el('h2', { textContent: 'Sound effects' }), st);
  void now;
}

void main();
