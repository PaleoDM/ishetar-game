import { describe, expect, it } from 'vitest';
import { offerWanted, wayFor, type InstallEnv } from './install';

const phone: InstallEnv = { touch: true, standalone: false, offered: false, installed: false, automated: false, forced: false };

describe('the install offer (D-270)', () => {
  it('asks on a touchscreen in the browser', () => {
    expect(offerWanted(phone)).toBe(true);
  });
  it('never asks on a computer, inside the installed game, after an install, or twice in a visit', () => {
    expect(offerWanted({ ...phone, touch: false })).toBe(false);
    expect(offerWanted({ ...phone, standalone: true })).toBe(false);
    expect(offerWanted({ ...phone, installed: true })).toBe(false);
    expect(offerWanted({ ...phone, offered: true })).toBe(false);
  });
  it('stays out of automated browsers unless the page asks', () => {
    expect(offerWanted({ ...phone, automated: true })).toBe(false);
    expect(offerWanted({ ...phone, automated: true, forced: true })).toBe(true);
  });
  it("opens Chrome's install box where there is one, else the iPhone's or the general steps", () => {
    expect(wayFor({ hasPrompt: true, ios: false })).toBe('prompt');
    expect(wayFor({ hasPrompt: false, ios: true })).toBe('ios');
    expect(wayFor({ hasPrompt: false, ios: false })).toBe('other');
  });
});
