// Entry point. The engine boot (src/engine/boot.ts) replaces this placeholder once the scene
// framework lands; see docs/architecture.md.
import { NATIVE_HEIGHT, NATIVE_WIDTH } from './config';

const el = document.getElementById('game');
if (el) el.textContent = `Ishetar engine skeleton (${NATIVE_WIDTH}x${NATIVE_HEIGHT}).`;
