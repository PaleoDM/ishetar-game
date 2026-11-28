// Art R&D: render one view quickly for iteration. `node tools/art-rnd/preview.mjs idle 125 [raw]`
import { buildLyra, POSE_IDLE, POSE_ATTACK } from './lyra-model.mjs';
import { camera, render, downsample, cleanLine, cleanSilhouette, cleanBands, colourAndOutline, cleanOrphans } from './render.mjs';
import { fromChars, writePNG, scaled, canvas, blit, fillRect } from './png.mjs';

const [, , which = 'idle', az = '125', ssArg = '4'] = process.argv;
const pose = which === 'attack' ? POSE_ATTACK : POSE_IDLE;
const { parts, anchors } = buildLyra(pose);
const cam = camera({ azim: +az, elev: 12, center: [0, 46, 0], scale: 0.97, W: 96, H: 96 });
const buf = render(parts, cam, { ss: +ssArg });
const g = downsample(buf, parts);
cleanSilhouette(g, parts);
cleanLine(g, parts, cam, 'haft', anchors.haftA, anchors.haftB);
cleanBands(g);
let px = colourAndOutline(g, parts);
px = cleanOrphans(px, 96, 96);
const img = fromChars(px, 96, 96);
writePNG(`.snaps/art/rnd/preview-${which}-${az}-1x.png`, img);
const sheet = canvas(96 * 4, 96 * 4, 0x666666);
blit(sheet, img, 0, 0, 4);
const out = `.snaps/art/rnd/preview-${which}-${az}.png`;
writePNG(out, sheet);
let y0 = 96, y1 = 0; for (let k = 0; k < px.length; k++) if (px[k] !== '.') { const y = (k / 96) | 0; y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
console.log(out, 'render ms', buf.ms, 'steps', buf.steps, 'height', y1 - y0 + 1, 'rows', y0, y1);
