# TODO

Rewritten 2026-12-01 from the state of branch `restructure` (reviewed with
the author: each former idea kept, done or dropped).

## To check in game (branch `restructure`)
Files stored in the mod: **new character needed** (effects already applied
to an older character stay). Installed without error on a mock BG2:EE
(English and French); not all played yet.

### Fragile points first (changed 2026-12-01, not seen in game)
- [ ] Spell states of the transformations and of Breath Weapon's recharge
      (opcode 328 now with special 1): each transformation applied once only;
      Breath Weapon really waits its recharge.
- [ ] Acidosis: no more "You cannot cast multiple instances of the same
      contingency spell" message, casting not blocked.
- [ ] Draconic Tail: same kind of mechanism (two opcodes 232 each round): no
      message spam either; no strike while invisible (TAILON renewed each
      round), at most one creature a round (NY#MELEE).
- [ ] Black Dragon Bite: removed on a hit (opcode 112 + 321), kept on a miss.
- [ ] Meta-Breath: Trap: black puffs at the explosion (cast by the creatures
      hit, opcode 148 NY#BBALK).
- [ ] Meta-Breath: Rain: casting glow (spell flags copied from the Ball).

### Kit
- [ ] Plain sorcerer: d6, one spell slot less per spell level.
- [ ] Acid resistance 20% at levels 4, 8, 12, 16, 20 (100% at 20); a
      character created at a high level gets them all.
- [ ] Only the kit is offered its spells (plain sorcerer, Dragon Disciple,
      mage: no); names, descriptions and Remastered Spell Icons icons in
      English and French (RSI installed before the mod).

### Draconic Transformations (effects at once, permanent, not cast)
- [ ] 1 Dragon Claw: Extend / Retract Claws, 1 claw, the second from level 10,
      +1 to +5, +2 to hit more, bite 20%.
- [ ] 2 Draconic Resilience: +1 CON, +1 to all saves, doubled at level 15 (to
      see: learned before 15, after, and at 15 exactly). Needs its own icon
      (Acid Mastery's for now).
- [ ] 3 Swamp Stride: 50% poison resistance; Grease, Entangle, Web,
      Stinking Cloud, Spike Growth.
- [ ] 4 Draconic Tail: once a round the nearest enemy in melee reach, save vs.
      Breath negates: 1d6 crushing (2d6 / 3d6 / 4d6 at 10 / 15 / 20) and prone
      1 s; not while invisible.
- [ ] 5 Dragon Wings: +4 movement; Spread / Fold Wings, the wings in the helmet
      slot (the mod's item NY#TWNGW, animation ZW, black: gradient 136; protects
      from critical hits). To see:
      the wings drawn on the disciple (elf avatars only: 1PP animation), black;
      a helmet already worn. Wing Buffet removed.
- [ ] 6 Blindsense: blindness immunity, invisible creatures seen.
- [ ] 7 Acidosis: 1d4 acid to every melee attacker, acid damage +20%.
- [ ] 8 Frightful Presence: aura on / off (portrait icon); lower-level
      enemies within 20 ft. save vs. Spell or panic 2 rounds, then immune
      24 h.
- [ ] 9 Dragon Apotheosis: +4 AC, +4 STR, +2 CHA; immune to sleep, paralysis,
      hold, acid; the Breath Weapon twice as long and wide (NY#BLI2, its
      200% line: drawn right?), half again the next round on a failed save.
      The kit's acid resistance stops at 80% (level 16).

### Acid spells
- [ ] **Acid death (prototype, 2026-12-03), Acid Spit only:** an enemy killed while the spit burns leaves a pool of acid bubbling and fuming where it fell (NY#ACDD, ~2.5 s, sizzling sound). Check that it plays at all (a dead creature casting through its Die() contingency), on the right spot, and only once. If it works: extend to the other acid spells. Note: it also plays if the enemy dies of something else while the acid burns.
- [ ] Breath Weapon (innate, level 3): 4d4 to 9d4 (level 18), save vs.
      Breath for half, recharge 10 to 5 rounds, "Breath Weapon Recharged".
- [ ] 1 Black Dragon Bite: 5 rounds, 1d6 piercing + 1d8 acid +1/level,
      -2 AC 2 rounds (see the fragile points).
- [ ] 2 Acid Spit: Melf's Acid Arrow, 30 ft., casting time 1, yellow blob.
- [ ] 3 Meta-Breath: Trap: Skull Trap in acid, 1d4 per level (5d4 at least,
      20d4), save vs. Breath for half, black puffs.
- [ ] 4 Meta-Breath: Ball: 1d4 per level (12d4), black puffs, half again
      the next round on a failed save (kept 2026-12-01, to judge in game).
- [ ] 5 Meta-Breath: Cone: 1d4 per level (9d4 at least, 20d4), no save, black
      puffs (a little under Cone of Cold).
- [ ] 6 Meta-Breath: Cloud: Death Fog's cloud (15 ft., 1 turn), 2d4 a round,
      no save, range 8 ft., the disciple not hit. To see in game: the breaths'
      animations at 75 % (NY#BCLX1-3) fit the 15 ft.; the black puffs keep coming.
- [ ] 7 Meta-Breath: Rain: Acid Storm, its damage too (1d4 x3, 1d6 x3, then
      1d8 a round), save vs. Breath for half, half speed, the black rain with
      the same slant.
- [ ] 8 Meta-Breath: Eruption: 20 ft. around the disciple, the swirl of
      yellow / black puffs, the disciple visible in its middle.
      No later damage; a push (about 10 ft., save vs. Breath negates, allies
      too): to tune in game (speed 20 for 1 s, Wing Buffet 30 for 2 s).
- [ ] 9 Meta-Breath: Pool: merged with Swampy Lake - the swamp (lake, roots,
      insects), 15 ft., 1 turn; allies too, 4d6 a round, save vs. Breath for half,
      a failed save: insects, poison or roots for 2 rounds at random; the
      disciple in it: 3 HP a round, +2 AC. To see in game: the three zones
      drawn once (not one more each round), the random effect, the bonus.
- [ ] Meta-Breaths: magic resistance applies to their damage (Breath Weapon
      and the Bite still ignore it).
- [ ] Casting glow on every breath (Evocation), none on Breath Weapon.

### Other spells
- [ ] **Rapacious Raider (the invisibility theme, midnight-blue icons), to make:** Vanish (level 1: invisibility, instant, 2 rounds; icons ready NY#RVANB / C, works/icons/rsi/ny#rvan_*), Invisibility (icons ready NY#RINVB / C), Swamp Veil (Invisibility 10' radius; icons ready NY#RSWVB / C), Improved Invisibility (icons ready NY#RIMIB / C), Submerge (Shadow Door; icons ready NY#RSUBB / C), Mislead (icons ready NY#RMISB / C), Mass Improved Invisibility (icons ready NY#RMIIB / C), Continuous Invisibility (level 8, Improved Invisibility reapplied; icons ready NY#RCOIB / C), Permanent Invisibility (level 9, reapplied every second, not dispellable, short; icons ready NY#RPEIB / C).
- [ ] **Kit drawback, decided 2026-12-03 (not coded yet): one defensive spell a level taken out of the disciple's spell choice** (he defends himself by invisibility, the Camouflage series, and passive defences to come), through the spell choice filter (ny_kit_hidden, tpa/global.tpa): 1 Shield (SPWI114), 2 Mirror Image (SPWI212), 3 Protection from Normal Missiles (SPWI311), 4 Stoneskin (SPWI408), 5 Protection from Normal Weapons (SPWI511), 6 Protection from Magic Weapons (SPWI611), 7 Mantle (SPWI708), 8 Improved Mantle (SPWI808), 9 Absolute Immunity (SPWI907). Time Stop stays. Open: remove them too from a disciple who already knows them (a game going on)?
- [ ] **The disciple's Spider Spawn and Wyvern Call (2026-12-03):** his own versions (same as the game's for now, calling the mod's copies of the creatures). Check: at creation / level-up a disciple sees these, not the game's (and the other classes see the game's only); a disciple who already knew the game's one gets it swapped (spellbook); the summons work as before (spiders by level). Next: Find Familiar (always a black pseudo-dragon), the black animations, the HLA.
- [ ] **Corrupt Water remade, now level 5 (2026-12-03):** a very large storm round the caster (35 ft.), only enemies, 3 rounds (4 at 12, 5 at 16, 6 at 20): invisibility washed off, cannot become invisible nor hide in shadows this round and the next, save vs. Death or poisoned 1 round. Check: allies and the disciple stay dry; the rain dense enough over the whole area (showers of 3 drops); thieves cannot hide.
- [ ] **Noxious Gas (new, level 6, 2026-12-03):** single target, 40 ft.: a gas bubble bursts in its face, 1d6 acid + 1d6 poison per 2 levels, save vs. Breath for half; then the vapours cling 3 rounds (4 at 15, 5 at 18): 2d6 poison a round, THAC0 -2. Check: the damage (both types, half on a save), the clinging vapours looping on the target for the whole duration, then gone; the bubble at the start (smooth, not pixelated).
- [ ] **Rot of Ages, its visual (2026-12-03):** a small necrotic-green cloud bursting round the target's head and dispersing in about 3 s (instead of the poison splash). Check it shows (wispy, not a black square), at head height, and its sound. 1st test: much too high; now drawn from the feet (VVC flag 'modify for height' off, also for the muck's tendrils, the gas and the acid death).
- [ ] **Grasping Muck (new, level 4 (5 at first), 2026-12-03):** black muck at a point, 20 ft., 3 rounds (4 at level 12, 5 at 15, 6 at 18); each round 3 tendrils grasp 3 enemies (never allies): save vs. Death at -2 or restrained 1 round (cannot move, AC -2, THAC0 -2). Check: only 3 creatures a round, only enemies; the muck patches show; the mud tendrils on the victims (looping for the round, not black squares).
- [ ] **Corrupt Water, new look (2026-12-03, 2nd try; first: the rain showed 1 second, Ice Storm's projectile, now Stinking Cloud's as the Darkness):** no more black hail: black drops fall here and there, splash and leave oily black-green puddles with ripples, for the 3 rounds. Check: the drops show (semi-transparent puddles, not black squares), the rain is dense enough over the whole area (granularity 0x248 / 0x24A of NY#SCWTP to tune).
- [ ] **Plant Growth, new look (2026-12-03, 2nd try):** first try: the roots flew off to the edges and vanished (Entangle's projectile, ring, random speed). Now Stinking Cloud's projectile as the Darkness: small and tall peat-brown roots scattered in the area, growing and sinking back, for 1 turn. Check they stay in place for the whole spell.
- [ ] 1 Rot of Ages: blinded 1 round; save vs. Death or disease; recast:
      stacks + nausea.
- [ ] 2 Darkness: black clouds at a point (30 ft.), 15 ft., 3 / 5 / 7 / 9 rounds
      (levels 1 / 6 / 11 / 16); inside, allies too: unseen from outside and
      blind. To see: the clouds, leaving the cloud, Blindsense.

### Manifest Heritage (summoned spirits, immune to acid; no more blurred since 2026-12-03)
- [ ] Undecided (2026-12-01), ideas only: (a) theme "the draconic creatures of
      the black dragon's domain", a cycle 1 pseudo-dragon, 4 spider (Spider
      Spawn), 6 wyvern (Wyvern Call), snake / spider out of theme; (b) one
      spell summoning one spirit at random (Dracolisk, Draco-Hydra, Wyvern
      Drake, Dracimera, Dragon Turtle) of equal power with distinct roles
      (control, melee, hunter, area, tank).
- [ ] Direction (2026-12-02), still ideas: generic monsters, not black-dragon
      ones, so no acid immunity. Basilisk: control (gaze). Hydra:
      regeneration and several attacks. Chimera: fire breath. Dragon Turtle:
      high resilience, a shell defence, steam breath. The breaths hit only
      enemies (op324 on the SPLPROT row EA < 200), for safety. Reference: the
      Google Sheet tab "Invocations de base" (the base game's summons).
- [ ] 3 Bladebite (the shaman's spirit snake), 5 Summon Dracolisk (the
      game's greater basilisk), 7 Summon Chimera, 8 Summon Draco-Hydra:
      they appear, fight, use their gaze / breath, vanish at the end.
- [x] 9 Summon Dragon Turtle: appears from its spell, blurred (2026-12-01).
- [ ] 2026-12-03: no summon blurred any more (Bladebite too: its weapon
      copied without Blur); the dracolisk is the game's basilisk made almost
      black (NYDB, made at install from MBAS*.BAM).
      To check in game: colour of the dracolisk.
      The draco-hydra black too (its belly plates, horns and teeth light,
      eyes and mouths acid green: build_mm7.py, black()).
      The dragon turtle black too, its shell's green pattern acid green
      (build_turtle.py, black()).

### HLA
- [ ] Call Draconic Ancestor (Nydra'Nath): kept as an HLA.

### Other games
- [ ] IWD:EE: the whole list once.
- [ ] EET: install and test (no worry expected).

## To do
- [ ] Corrupt Water and Plant Growth: their visuals are the game's own (the
      colour does not change the explosion effects): a new visual each (Nysi
      looks for one).
- [ ] Clones (Mislead, Project Image, Simulacrum): no more Acidosis nor tail on
      them (opcode 321 in MISLEAD / PROJIMAG / SIMULACR.SPL). To see: hitting
      the clone, the disciple hitting it, no loop.
- [ ] 4 Corrupt Water (2026-12-02): black rain (Ice Storm's; gradient 136: no
      effect, Ice Storm's look),
      20 ft., 3 rounds: invisibility washed off (no save), save vs. Death or
      poisoned 1 round; no damage. To see: the black rain.
- [ ] 3 Plant Growth (2026-12-02): dark roots around the caster (Entangle's,
      gradient 54: no effect, Entangle's look), 20 ft., 1 turn: everyone inside, the caster too, moves at
      50%; no save, no damage; Swamp Stride: immune. To see: the darker roots,
      the slow, Swamp Stride.
- [ ] Manifest Heritage, the other spirits to review: Black Pseudo-Dragon
      (familiar), Kobold, Lizardfolk, Half-Dragon (Nydra'Nath) at 4, Black
      Wyvern at 6; the spirits' names.
- [ ] Build scripts: some files were patched after their script (Rain flags,
      spell states, Blur...): make the scripts give the files as they are.

## Dropped (2026-12-01)
- Orb (bounces), Bolt, Final Breath, Dragon Scale, Draconic Resilience,
  Acidosis as a level 2 spell; extra HLA spells of levels 6, 7, 8; Summon
  Reptile (hydra); the former spells of the spells component (Solvent of
  Corrosion...); one spirit of each kind at a time; a redrawn hydra animation (the present one is enough) and
  dracolisk (the game's greater basilisk now).
