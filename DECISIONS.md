# Decisions — branch `two-kits`

Since 2026-12-23: the mod holds **two kits** meant to be played apart or as a
**Monk / Sorcerer** multiclass (the multiclass through IEX, the kits without
it). The physical side of the black dragon goes to the monk, its magic stays
with the sorcerer. Only what is well made and still relevant is kept from
the branch `restructure` (which stays as it was).

## Black Dragon Disciple (sorcerer kit)

The game's Dragon Disciple, in acid:

| Level | Bonus |
|---|---|
| 1 | +1 AC |
| 4 | 25% acid resistance |
| 5 | +1 AC, +1 Constitution |
| 8 | 50% acid resistance |
| 10 | +1 AC |
| 12 | 75% acid resistance |
| 15 | +1 AC, +1 Constitution |
| 16 | 100% acid resistance |
| 20 | +1 AC |
| Drawbacks | d6 hit die, one spell less per spell level and day |

No innate Breath Weapon: the disciple breathes through his spells.

**Meta-Breaths**, bonus spells given with the sorcerer's levels (when the
spell level opens: 1, 4, 6, 8, 10, 12, 14, 16, 18): `GA_` in the kit's CLAB,
known spells cast with his slots, not counted among his level-up picks;
hidden from every spell choice list.

| Level | Spell | |
|---|---|---|
| 1 | Meta-Breath: Orb | new, as Chain Lightning but no stronger than Magic Missile: a liquid acid ball bursts on one creature, drops jump to other enemies within 10 ft. (as many creatures in all as Magic Missiles: 1 at level 1, +1 per 2 levels, 5 at level 9); 1d4 acid each, save vs. Breath for half, no acid eating the next round |
| 2 | Meta-Breath: Spit | the former Acid Reflux, renamed, otherwise unchanged |
| 3 | Meta-Breath: Trap | unchanged |
| 4 | Meta-Breath: Ball | unchanged |
| 5 | Meta-Breath: Cone | unchanged |
| 6 | Meta-Breath: Cloud | remade 2026-12-24 (option A): the line breath (6d4), then at the point a lingering acid cloud as Death Fog, 20 ft., its enemies only, 2d4 a round, save vs. Breath for half, 1 turn; black vapour lit acid yellow |
| 7 | Meta-Breath: Rain | unchanged |
| 8 | Meta-Breath: Eruption | unchanged |
| 9 | Meta-Breath: Animation | new (2026-12-24): the monk's line breath (8d4 acid, save vs. Breath for half), then at its end a dragon of living acid (the game's black dragon animation recoloured, a third of its size): 1 round/level, 80 HP, AC 2, THAC0 9, 3 bites per 2 rounds (2d6 acid only, +2), immune to acid, acid splashes its attackers (1d4); one at a time; named Animated Breath; whenever it dies (its time over, a newer one, slain, or its Burst ability at will) it bursts into a pool: 8d6 acid to its enemies within 15 ft., save vs. Breath for half (the user's idea, in place of stronger stats) |

**Reserved spells** (chosen as usual): Wither and Bloom, Dream Breath, Dream
Flight, Darkness, Rot of Ages, Corrupt Water, Grasping Muck.

**HLA**: the sorcerer's extra spells (levels 6, 7, 8), Call Draconic Ancestor
(Nydra'Nath), Summon Black Manti-Drake (added 2026-12-25: level 18, 120 HP,
AC 0, 2 attacks of 2d8+2 slashing + 1d6 acid, immune to acid and poison, MR
30%; Spike Volley at the nearest enemy it sees, 6d6 piercing, save vs. Breath
for half, every 2 rounds (2026-12-25: no longer limited); as it comes, the
monk's level-10 line breath once, 8d4 acid, enemies only; it no longer knows
Nydra'Nath's breath; 1 round/level + 4).

## Black Dragon Ascendant (monk kit) — designed and built 2026-12-26, its five Dragon Bodies (tpa/monk.tpa; the whole mod is one component, 0)

The user's design (2026-12-26). The nine techniques (wyvern drake, draco-gorgon,
manti-drake...) are dropped; Swamp Stride becomes Free Action.

- The monk, without Lay On Hands, Stunning Blow, Quivering Palm, and without
  the monk's Magic Resistance. Every alignment (2026-12-26; at first the monk's).
- **Draconic Transformation**, innate at will from level 1: puts a summoned
  item, **Dragon Body**, in the helmet slot; the same ability, swapped for
  its reverse while transformed (as the old branch's Spread / Fold Wings,
  NY#TWGS / NY#TWGF: opcodes 172 / 171), takes it off. One Dragon Body per
  tier (the spell's headers by level), worn by this kit only, not
  dispellable. Without it, the kit loses most of its powers (its price: the
  helmet slot).
- What the Dragon Body gives (acid resistance +20% per tier):

| Level | Dragon Body |
|---|---|
| 1 | Free Action, 20% acid resistance, the Breath Weapon (NY#BLIN: 10-ft. line, 4d4, save vs. Breath for half, recharge 24 rounds) |
| 5 | Black Dragon Bite: 10% of his successful unarmed hits, 1d8 piercing + 2d4 acid; immune to critical hits; 40% |
| 10 | Breath Weapon II (NY#BLIM: 20 ft., 8d4, save -2, recharge 12 rounds); the tail attack (the old branch's Draconic Tail); Blindsense (immune to blindness, sees and attacks invisible enemies, a little more vision range); 60% |
| 15 | Dragon Wings: +3 AC, Wing Buffet, passive only: 5% chance when hit in melee to cast it around him (not on allies); 80% |
| 20 | Breath Weapon III (NY#BLI2: 30 ft., 12d4, save -4, recharge 6 rounds); Frightful Presence, an aura on / off (the old branch's NY#TFPON / NY#TFPOF); 100% |

- Critical hits: any item in the helmet slot protects from them in the EE
  games; the tier 1 to 4 Dragon Bodies carry the item flag that removes it,
  so that it comes at level 5 as designed.
- Its look (Nysi's sprite, works/nysi_v4): levels 1-9 the V4 without wings
  nor tail (NYS1), 10-14 without wings (NYS2), 15+ the V4 (NYSN); made
  2026-12-26 (NYSI_VARIANT=bare / nowings): without the tail the tail strike
  becomes claws, without the wings the wing strike becomes a bite. The Ring of
  the Black Dragon that gave the look to anyone is removed.
- A helmet worn: the transformation fails ("Take off your helmet first!")
  and the ability is given back (the global script checks the slot; opcode
  143 replaces the slot's item). The Dragon Body is not droppable, and both
  abilities remove every copy of it wherever it is (a script may move it to
  the pack). (User's agreement, 2026-12-26.)
- The breath comes and goes with the Dragon Body, by the global script
  (NY_BDA_BODY / NY_BDA_BREADY; its recharge NY_BDD_LINECD); the script
  also picks the Dragon Body of his level, and replaces it at a level-up.
- Choices made while building (2026-12-26, to check with the user): Wing
  Buffet passive only, the user's (2026-12-26: no active ability), instant, no casting time nor graphics, bypassing magic resistance (the game's dragons', without its damage: thrown back,
  knocked down 3 s, save vs. Breath, his enemies only); its 5% chance comes
  on any hit taken, ranged ones too (the game's "hit" trigger); the bite
  comes on any melee hit, with a weapon too; the tail is the old branch's
  (each round at the nearest enemy, 1d6, 2d6 from level 10).
- Open: the wording and the balance; the look for kits that are not Nysi
  (another race or sex).

## Removed

Dragon Claw, Acidosis, Frightful Presence, Draconic Resilience (its
Constitution is now the kit's passive), Dragon Apotheosis as a spell, Black
Dragon Bite, Meta-Breath: Pool, Noxious Gas, Plant Growth, Emerald Blossom,
and every summoning spell (for now: Manifest Heritage, Spider Spawn, Wyvern
Call, Bladebite).

**Magic resistance** (2026-12-24): every Meta-Breath ignores it (their effects: resist 3, still dispellable).

### Black Dragon Ascendant: balance changes (2026-12-26, the user's)

After comparing with the community monk kits (report "Équilibrage du kit
moine dragon noir"):
- the monk's magic resistance is kept (no longer removed from the CLAB);
- protection from critical hits from level 1 (every Dragon Body protects as
  any helmet), Free Action from level 5 (in place of each other);
- the tail: a flat 1d12 crushing at every level (NY#ATLS, a copy of the old
  branch's NY#TTLS);
- seeing and attacking invisible creatures moves from level 10 to 15
  (Blindsense at 10 keeps the blindness immunity and the wider sight).
- (2026-12-26, tests) The Dragon Body follows the monk's level, not the
  character's first class (an IEX Sorcerer/Monk 10/9 got the level-10 body):
  permanent spell states NY_BDA_L5/L10/L15/L20 from the kit's CLAB. The
  breath holds its caster 6 s ("out of breath", the user's; 2 s again from 2026-12-27, as every breath). Return to Human
  Form shows the game's Natural Form icon (PLYMANB).
