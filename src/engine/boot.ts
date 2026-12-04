/**
 * ENGINE BOOT (docs/architecture.md §5.1): pick the campaign, load and compile it, set the
 * registry and the art catalog, make the session (new game or a save), start both Phaser games.
 */
import { installQaHooks } from '../platform/qa';
import Phaser from 'phaser';
import { HUD_HEIGHT, NATIVE_HEIGHT, NATIVE_WIDTH } from '../config';
import { campaign, setActiveCampaign } from '../campaign';
import { campaignIds, loadCampaign } from '../campaign/load';
import { audio } from '../audio';
import { setTypingSpeed } from '../ui';
import { HudBootScene } from '../hud/HudBootScene';
import { HudScene } from '../hud/HudScene';
import { attachKeyboard, attachTouchPad } from '../platform/input';
import { attachIntegerScaling, detectTouchLayout } from '../platform/scale';
import { captureInstallPrompt } from '../platform/install';
import { applyConsoleTheme } from '../platform/console';
import { consoleThemeFor } from '../campaign/consoles';
import { setArtCatalog } from './art';
import { loadArtPack } from './artPack';
import { checkpointSession, checkpointStart, devSelectEnabled, findCheckpoint, type CheckpointStart } from './devCheckpoints';
import { attachPartyProvider } from './party';
import { DEFAULT_CAMPAIGNS, readRoute } from './routes';
import { browserStorage, loadSave } from './save';
import { CHARS_PER_TICK, settings } from './settings';
import { newGameSession, replaceSession } from './session';
import { BattleScene } from './scenes/BattleScene';
import { BootScene } from './scenes/BootScene';
import { CutawayScene } from './scenes/CutawayScene';
import { ChapterCardScene } from './scenes/ChapterCardScene';
import { CutsceneScene } from './scenes/CutsceneScene';
import { CreditsScene } from './scenes/CreditsScene';
import { FieldScene } from './scenes/FieldScene';
import { SaveSelectScene } from './scenes/SaveSelectScene';
import { TitleScene } from './scenes/TitleScene';
import { soundFileUrl } from '../audio/soundFiles';
import { HeroChoiceScene } from './scenes/HeroChoiceScene';
import { DevSelectScene } from './scenes/DevSelectScene';

/** Show boot errors where the game would be: a broken campaign is loud, never a blank screen. */
function showErrors(title: string, lines: string[]): void {
  const el = document.getElementById('game');
  if (!el) return;
  el.style.cssText = 'color:#f8d0d0;background:#1a1020;font:12px/1.4 ui-monospace,monospace;padding:12px;max-width:640px;white-space:pre-wrap;overflow:auto;max-height:80vh';
  el.textContent = `${title}\n\n${lines.map((l) => `• ${l}`).join('\n')}`;
  console.error(`[ishetar] ${title}`, lines);
}

async function pickCampaign(requested: string | null): Promise<string | null> {
  const ids = campaignIds();
  if (requested) return ids.includes(requested) ? requested : null;
  for (const id of [...DEFAULT_CAMPAIGNS, ...ids]) {
    if (!ids.includes(id)) continue;
    const r = await loadCampaign(id);
    if (r.campaign) return id;
  }
  return null;
}

export async function boot(): Promise<void> {
  const route = readRoute();
  // Player settings are device-wide (settings.ts): load them once, and let the text box read the typing speed.
  settings.attach(browserStorage());
  // Ask the browser to keep this site's data (the saves, the settings) rather than clear it when space runs low (D-269).
  // It may say no; the game works the same either way.
  void navigator.storage?.persist?.().catch(() => undefined);
  // Chrome's install box can arrive at any time; hold it for the title's install offer (D-270).
  captureInstallPrompt();
  setTypingSpeed(() => CHARS_PER_TICK[settings.get().textSpeed]);
  const id = await pickCampaign(route.campaign);
  if (!id) return showErrors('No playable campaign', [route.campaign ? `content/${route.campaign}/ is missing or a stub` : 'every campaign folder is a stub, still being built or fails to compile']);
  const loaded = await loadCampaign(id);
  if (loaded.status === 'stub' || loaded.status === 'building') return showErrors('Campaign not playable yet', [`content/${id}/ is ${loaded.status === 'stub' ? 'a stub' : 'still being built (status "building")'}; set its status to "playable" to boot it`]);
  if (!loaded.campaign || !loaded.catalog) return showErrors(`Campaign "${id}" does not compile`, loaded.errors);
  for (const w of loaded.warnings) console.warn(`[ishetar] content: ${w}`);
  setActiveCampaign(loaded.campaign);
  setArtCatalog(loaded.catalog);
  // The phone console's theme (D-272): the campaign's themes, the player's pick, repainted whenever Settings changes it.
  const consoles = loaded.campaign.consoles;
  applyConsoleTheme(consoleThemeFor(consoles, settings.get().consoleTheme));
  settings.subscribe((s) => applyConsoleTheme(consoleThemeFor(consoles, s.consoleTheme)));
  // Audio (D-114): the campaign's tracks and effects, the device's volumes, and the first-gesture unlock (browsers keep sound off until a touch).
  audio.load(loaded.campaign.audio);
  audio.setFiles({ url: (file) => soundFileUrl(id, file) }); // sound-file music tracks (D-152)
  audio.setLevels(settings.get().musicVolume, settings.get().sfxVolume);
  settings.subscribe((s) => audio.setLevels(s.musicVolume, s.sfxVolume));
  audio.installAutoUnlock();
  audio.installVisibilityPause(); // silent while the page is out of sight (note 58)

  let fromSave = false;
  if (route.slot) {
    const r = loadSave(browserStorage(), loaded.campaign, route.slot);
    if (r.ok) {
      replaceSession(r.session);
      fromSave = true;
      for (const m of r.repairs) console.warn(`[ishetar] save: ${m}`);
    } else console.warn(`[ishetar] save slot ${route.slot}: ${r.reason}`);
  }
  // Dev only: `?debug=1&at=<id>` opens at a dev checkpoint (content dev-checkpoints.json); it replaces the new game.
  let checkpoint: CheckpointStart | null = null;
  const cp = route.at && devSelectEnabled(loaded.campaign, route.debug) ? findCheckpoint(loaded.campaign, route.at) : undefined;
  if (route.at && !cp) console.warn(`[ishetar] dev checkpoint "${route.at}": not available (a dev build with ?debug=1 and a dev-checkpoints.json that lists it)`);
  if (cp && !fromSave) {
    replaceSession(checkpointSession(loaded.campaign, cp));
    checkpoint = checkpointStart(cp);
  } else if (!fromSave) replaceSession(newGameSession(campaign()));

  const generatePack = await loadArtPack(loaded.campaign.manifest.artPack);
  BootScene.configure({ route, generatePack, loaded: fromSave, checkpoint });
  HudBootScene.setPackGenerator(generatePack);
  attachPartyProvider();

  if (detectTouchLayout()) document.body.classList.add('touch');
  attachKeyboard();
  attachTouchPad();

  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: 'game',
    width: NATIVE_WIDTH,
    height: NATIVE_HEIGHT,
    backgroundColor: '#000000',
    pixelArt: true,
    roundPixels: true,
    scale: { mode: Phaser.Scale.NONE },
    input: { activePointers: 2 },
    scene: [BootScene, TitleScene, DevSelectScene, SaveSelectScene, HeroChoiceScene, FieldScene, BattleScene, CutawayScene, CutsceneScene, ChapterCardScene, CreditsScene],
  });

  // The companion panel (party cards + turn order, src/hud/bus.ts) is a second small game at the
  // same pixel scale, so no scene has to make room for it (D-063).
  const hud = new Phaser.Game({
    type: Phaser.AUTO,
    parent: 'hud',
    width: NATIVE_WIDTH,
    height: HUD_HEIGHT,
    backgroundColor: '#14121f',
    pixelArt: true,
    roundPixels: true,
    scale: { mode: Phaser.Scale.NONE },
    scene: [HudBootScene, HudScene],
  });

  let ready = 0;
  const onReady = () => {
    if (++ready === 2) attachIntegerScaling(game, hud);
  };
  game.events.once(Phaser.Core.Events.READY, onReady);
  hud.events.once(Phaser.Core.Events.READY, onReady);

  // Handy for debugging in the console and for QA in hidden frames.
  Object.assign(window as unknown as Record<string, unknown>, { game, hud });
  installQaHooks(game);
}
