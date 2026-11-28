// Art R&D: crop a region of a PNG and enlarge it (inspection only). node zoom.mjs in.png x y w h scale out.png
import { readPNG, writePNG, canvas, blit } from './png.mjs';
const [, , inp, x, y, w, h, s, out] = process.argv;
const src = readPNG(inp);
const crop = canvas(+w, +h);
for (let j = 0; j < +h; j++) for (let i = 0; i < +w; i++) { const si = ((+y + j) * src.W + +x + i) * 4, di = (j * +w + i) * 4; for (let c = 0; c < 4; c++) crop.data[di + c] = src.data[si + c]; }
const o = canvas(+w * +s, +h * +s, 0x666666); blit(o, crop, 0, 0, +s); writePNG(out, o);
