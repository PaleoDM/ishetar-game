/**
 * MASTER PALETTE. Every sprite palette is built from these ramps so the whole game shares one
 * colour family. Values are SNES-friendly (15-bit: every channel a multiple of 8).
 * Ramps run dark -> light. Shadows lean cool/purple, highlights lean warm/yellow.
 */
export const C = {
  // Outlines (coloured, never pure black)
  inkWarm: 0x301820,
  inkCool: 0x102030,
  inkPurple: 0x200828,
  inkDeep: 0x080818,

  // Skin
  skin0: 0x903830,
  skin1: 0xc87058,
  skin2: 0xf0a880,
  skin3: 0xf8d0a8,

  // Auburn hair
  hair0: 0x701c18,
  hair1: 0xa83c20,
  hair2: 0xd86830,

  // Teal cloak
  teal0: 0x184858,
  teal1: 0x207870,
  teal2: 0x38a890,
  teal3: 0x78d8b8,

  // Leather
  leather0: 0x482418,
  leather1: 0x784828,
  leather2: 0xa86c40,

  // Steel / silver
  steel0: 0x505878,
  steel1: 0x8898b8,
  steel2: 0xc8d8e8,
  steel3: 0xf8f8f8,

  // Gold
  gold0: 0x784010,
  gold1: 0xb87818,
  gold2: 0xe8b830,
  gold3: 0xf8e878,

  // Fiend purple (Gloomling)
  fiend0: 0x381850,
  fiend1: 0x603080,
  fiend2: 0x8850b0,
  fiend3: 0xb880d8,
  fiendWing: 0x482060,

  // Ember (Emberling swap)
  ember0: 0x701808,
  ember1: 0xb03010,
  ember2: 0xe06020,
  ember3: 0xf8a038,
  emberWing: 0x882010,
  emberInk: 0x380808,

  // Eyes / glow yellow
  eye0: 0xc08000,
  eye1: 0xf8d028,
  eye2: 0xf8f8b8,

  // Bone (horns, claws, teeth)
  bone0: 0x786058,
  bone1: 0xb8a890,
  bone2: 0xf0e8d8,
  maw: 0x901838,

  // Robe blue (Sage)
  robe0: 0x202c58,
  robe1: 0x304c90,
  robe2: 0x4870b8,
  robe3: 0x78a0d8,
  beard0: 0xa8a0b8,
  beard1: 0xd8d8e0,
  beard2: 0xf8f8f8,

  // Grass
  grass0: 0x1c4024,
  grass1: 0x2c6030,
  grass2: 0x3c8038,
  grass3: 0x58a040,
  grass4: 0x88c050,
  grass5: 0xc0e070,

  // Deep foliage (dense trees)
  leaf0: 0x102818,
  leaf1: 0x1c4428,
  leaf2: 0x2c6430,
  leaf3: 0x48883c,
  leaf4: 0x70b048,

  // Bark / wood
  wood0: 0x382018,
  wood1: 0x603820,
  wood2: 0x8c5830,
  wood3: 0xb88048,
  wood4: 0xd8a868,

  // Dirt path
  dirt0: 0x583828,
  dirt1: 0x805838,
  dirt2: 0xa07850,
  dirt3: 0xc09868,
  dirt4: 0xd8b888,

  // Grey stone
  stone0: 0x383040,
  stone1: 0x585060,
  stone2: 0x807888,
  stone3: 0xa8a0a8,
  stone4: 0xd0c8c8,

  // Pale holy stone
  holy0: 0x787068,
  holy1: 0xa8a090,
  holy2: 0xc8c0a8,
  holy3: 0xe0d8c0,
  holy4: 0xf0ecd8,

  // Water
  water0: 0x102858,
  water1: 0x184888,
  water2: 0x2868b0,
  water3: 0x4890d0,
  water4: 0x88c0f0,
  water5: 0xd8f0f8,

  // Sky
  sky0: 0x3050a8,
  sky1: 0x4068c0,
  sky2: 0x5888d8,
  sky3: 0x78a8e8,
  sky4: 0xa0c8f0,
  sky5: 0xc8e0f8,
  cloud: 0xf0f8f8,

  // Fire FX
  fire0: 0x801808,
  fire1: 0xc83810,
  fire2: 0xf07020,
  fire3: 0xf8b838,
  fire4: 0xf8f0a0,

  // Ice FX
  ice0: 0x203878,
  ice1: 0x3870c8,
  ice2: 0x70b0f0,
  ice3: 0xb8e8f8,
  ice4: 0xf8ffff,

  // UI window
  winInk: 0x080820,
  winHi: 0xf0f0f8,
  winLt: 0xb8b8d8,
  winMid: 0x7070a0,
  winDeep: 0x101848,
  win0: 0x283c98,
  win1: 0x22348a,
  win2: 0x1c2c7c,
  win3: 0x18266e,
  win4: 0x142060,
  win5: 0x101a52,

  // Red (hurt / burning / sash)
  red0: 0x681020,
  red1: 0xb02030,
  red2: 0xe85048,
} as const;
