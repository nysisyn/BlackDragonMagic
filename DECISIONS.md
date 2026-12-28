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

Remade 2026-12-27 (the user's lineup, after the research "Effets de souffle
draconique"; works/meta_breaths/build_meta_breaths.py): every Meta-Breath is
the acid line breath, then its effect. Spell levels 1-3: line V1 (10 ft.,
4d4); 4-6: V2 (20 ft., 8d4); 7-9: V3 (30 ft., 12d4), the monk's breath's
animations. For all: the dragon's roar, the disciple held 2 seconds and not
hit by his own breath, magic resistance ignored, save vs. Breath for half the
damage and to avoid the effect (one save per spell: the EE rolls one die for
all a spell's effects, to check in game), allies hit. A zone at the line's
end (cloud, pool, explosion) is always created; each creature in it saves for
itself. The game's acid spells (Melf's Acid Arrow, Vitriolic Sphere, Death
Fog, Acid Storm) stay as they are. Faithful to the Draconomicon 3.5 where it
can be (Blinding, Stunning, Dispelling and Animate Breath are its Meta Breaths).

| Level | Spell | Casting time | Effect (failed save) |
|---|---|---|---|
| 1 | Black Dragon Breath | 0 | the line alone (4d4: an area at level 1 that ignores magic resistance, kept as it is) |
| 2 | Nauseating Breath | 2 | a cloud at the line's end, 10 ft., 3 rounds: each round, unconscious 1 round (as Stinking Cloud, whose unconsciousness is not broken by damage); the poison planned with it dropped |
| 3 | Blinding Breath | 2 | blind 1 round per 3 levels (2 at 6th, 6 at 18th; 2 rounds was too short) |
| 4 | Stunning Breath | 3 | stunned 1 round (the Draconomicon's) |
| 5 | Frightful Breath | 3 | panic 1 round per 2 levels, save at -2 |
| 6 | Dispelling Breath | 3 | dispel magic at the caster's level (Dispel Magic's) |
| 7 | Animate Breath | 5 | the Animated Breath (from 2026-12-24's Animation, level 9 then): a dragon of living acid at the line's end, 1 round/level, 80 HP, AC 2, THAC0 9, 3 bites per 2 rounds (2d6 acid), immune to acid, acid splashes its attackers (1d4); one at a time; it bursts whenever it dies (8d6 acid to its enemies within 15 ft., save vs. Breath for half) |
| 8 | Pooling Breath | 6 | a pool at the line's end, 15 ft., 1 turn: each round 2d6 acid (half on a save) and -1 AC for 5 rounds (failed save), never more than -5 while in it (2d6 rather than 1d6: too weak for level 8) |
| 9 | Blooming Breath ("Souffle d'éclosion") | 7 | an explosion at the line's end, 20 ft., 1d4/level (20d4 at most), allies hit as by the line |

Casting times: a breath is quick, the effects that take a creature out of
the fight cost time; Stunning Breath at 3, not 4 (with a short line, 4 would
cost nearly the round it stuns). Icons: Remastered Spell Icons style (yellow
#CED41F), Blinding V6, Stunning, Frightful V3, Dispelling, Animate made for
them, the breath's (1), the Cloud's (2), the Pool's (8) and the Ball's spiral
(9) reused; without that mod, the breath's icon with the spell level in Roman
numerals (works/icons/meta_breaths_2026-12-27).

Before (2026-12-23 to 26): Orb, Spit, Trap, Ball, Cone, Cloud, Rain,
Eruption, Animation (the git history).

**Black dragon's beasts and Nydra'Nath** (2026-12-28; supersedes the choice between
nine ancestors of 2026-12-27, below). The user's: Nydra'Nath alone the HLA, at the
planetar's level; the other ancestors no more called by choice, but spells of levels 3 to
9 summon the best monsters, each with a small chance that a stronger ancestor answers.
- **Call Draconic Ancestor** (both kits, once a day): Nydra'Nath: 150 HP, magic resistance
  60% (30% before), regeneration 2 HP a second, 4 in his rage; a hit in four dispels magic
  (the planetar's sword's). Planetar: 110 HP, 75%, 4 HP a second, dispels and kills.
- **Spells** (bonus spells since 2026-12-28, the user's: given by the CLAB with the spell level's
  Meta-Breath, 6th to 18th level, no more chosen; reserved to the disciple; 1 round/level + 2, at most 22):
  Summon Manti-Drake, Dracolisk, Black Wyvern, Dracimera (the user wanted it in),
  Draco-Hydra, Draco-Sphinx, Dragon Turtle; their levels below. Numbers: the table at the top of tpa/beasts.tpa. A beast
  keeps one power or two of its ancestor's, no name, no acid breath (but the dracimera's and the turtle's).
- **Seven spells, eight creatures, three ages** (the user's, 2026-12-28, night, after a long test;
  it supersedes the four next entries where they differ: one creature a spell, 60/35/5%, the
  ancestors' part). A small chance of a far stronger creature made an encounter trivial; now
  Manifest Dragon Heritage I to VII each call one creature among two to five, at even odds, of
  about the same strength: luck chooses who comes. Young, Adult, Ancient, one age a spell level:
  I M1 G1; II M2 G2 L1 C1; III M3 G3 L2 W1; IV L3 C2 W2 H1; V C3 W3 H2 S1 D1; VI H3 S2 D2;
  VII S3 D3 (letters: tpa/beasts.tpa; I to III are the user's lists, but for the names of the
  ages). An adult has its kind's power, an ancient breathes acid. The dracogriff joins, with a
  piercing cry (a charge was judged too hard to make). The dracimera has its own look (NYDM, the
  bare skull), no more the Swamp Beast's; nor has the wyvern drake Fyzz'Tikrana's (NYWD, the same
  skull, horns curled forward, wings of a dark green: the user's, 2026-12-28). Its venom, the game's
  wyvern's, stays (the user's). The mummy: 50 HP, 1 attack. The numbers: works/beasts/table.py.
  The named ancestors: console only, for now.
- **Three answers**, the odds of the game's Conjure Elementals (the user's, 2026-12-28, evening;
  before, 90% and 10%): 60% the beast, 35% a greater one (a third more HP, AC -1, THAC0 -3,
  weapon +1, 3 levels), 5% the ancestor: twice the HP and more, twice the attacks, every power,
  his breath, a roar, his name and words. Scaled to the spell's level, not level 25 for all.
- **The bond** (the user's, 2026-12-28, later): a summoned creature slain (not when its time
  ends), beast or ancestor, costs its summoner 1d4 Necrotic damage a spell level, no save;
  Nydra'Nath 9d4. (The felines': 1d6 magic before.) Not the mummies nor the Animated Breath.
- **Balance, level by level** (with the user, 2026-12-28), against the summonings of the same
  level in his game (IWDification's Monster Summoning, the priest's Animate Dead).
  3, the Manti-Drake: a frail shooter, 30 HP (38 before), volley 1d6 every round (2d6 every
  2: the same damage); Semptriolix 48 HP (58).
  4, the Dracolisk: left as it is.
  5, the Wyvern Drake: the game's Wyvern Call's wyvern (level 6) exactly, by the user's choice:
  63 HP, 2 attacks, bite 2d8 or (60%) sting 1d6 with its venom of 100 damage, save at -4;
  immune to acid and blindness besides, and it grows. Fyzz'Tikrana: the same venom, 100 HP.
  6, the Dracimera: against Icewind Dale II's chimera (110 HP, 4 attacks, fire breath 6d10): bites
  of 1d8+2 (1d10+2), 2 attacks, the greater one 5 per 2 rounds (3), the Swamp Beast 4 (5). The
  user's: one bite in two bleeds, the other deals 2d4 Necrotic (one roll of the weapon); and each
  has the line breath, in the monk's versions: I (4d4) every 5 rounds, II (8d4) every 4 for the
  greater one, III (12d4, 30 ft.) every 3 for the ancestor.
  7, the Draco-Hydra: 3, 4 (greater), 5 (Corrolisk) attacks; its damage judged high by the
  user: bites of 1d6 (1d8+2 before), Corrolisk 1d8+1 (1d10+2); regeneration 1, 2, 3 HP a second.
  8, the Draco-Sphinx: 2 attacks for all three (3, 3, 5; the user: "that's a lot of attacks"); no
  more roar, but the game's Creeping Doom, Insect Plague and Summon Insects (the user's), one after
  another, each every 10 rounds; Hekatomb's breath is version III. Against Summon Fiend's glabrezu.
  9, the Dragon Turtle: against Gate's pit fiend, which spares a group protected from evil (the
  user's remark): it strikes a little less, but lasts longer. 2 attacks for all three (3, 3, 5),
  beak 3d8+3 (2d8+3), Boganatrazz 4d8+4; AC -6, -7, -10 (-4, -5, -9); breath 8d6, 10d6 every 4
  rounds, 12d6 (30 ft., save at -4) every 3.
- **Two attacks for all** (the user's, 2026-12-28), but Nydra'Nath (3) and the draco-hydra (3, 4, 5
  heads); the weapons made up for it, for the damage of about 3 attacks: Semptriolix 2d8+4 (4 of
  1d10+3), Aquazz'atrix 3d8+1 (2d6+1), Fyzz'Tikrana 4d8+2 or 2d6+2 (2d8+2, 1d6+2), the Swamp
  Beast 3d8+2 (2d6+1), the greater Dracimera 2d6+4 (5 per 2 rounds of 1d8+3).
- **Three ages** (the user's, 2026-12-28): the beast at 60% is Young X, the one at 35% Adult X, the
  ancestor (5%) the largest. One animation in three sizes, 65%, 82%, 100% (works/ages); names in
  the files unchanged (NY#BTn, NY#BTnG).
- **Blur** (the user's, 2026-12-28): the ancestors, spirits, and Nydra'Nath look blurred (opcode 65,
  the look alone: Blur's AC and saves are effects apart); the beasts, base and greater, are not.
- **At home in the marsh** (the user's, 2026-12-28): every summoned creature of the spells and
  the HLA is immune to Grease, Entangle, Web, Spike Growth (and Spike Stones) and blindness,
  with Blindsight; Grasping Muck already spares allies.
- **Names** (the user's): every spell Manifest Dragon Heritage: X; the wyvern is the Wyvern
  Drake; the HLA is Manifest Dragon Heritage: Half-Dragon, its creature Nydra'Nath.
- **One creature a spell level** (2026-12-28, later the same day; the user's): lynx 1,
  Kamadrake 2 (weakened), manti-drake 3, dracolisk 4, wyvern 5, dracimera 6, draco-hydra 7,
  draco-sphinx 8, dragon turtle 9: the order of their challenge ratings, each made half
  dragon (+2 in D&D 3.5): manticore 5, basilisk 5 (the dracolisk is one already: 7), wyvern
  6, chimera 7, hydra 4 to 10 by its heads, androsphinx 9, dragon turtle 9. 2nd edition: the
  dracolisk 7+3 Hit Dice, the wyvern drake 8+7 (Cult of the Dragon). 5th: 3, -, 6, 6, 8, 17, 17.
- **The lynx and the Kamadrake set aside** for now (2026-12-28, the user's): no spell, console
  only; `ny_feline_spells` in tpa/heritage.tpa gives them back. The summonings start at 3.
- **They grow** (the user's idea): 5 caster levels after the spell is had, and again at 10
  (manti-drake: 11 and 16): 20% more HP (ancestors 15%), AC -1, THAC0 -2, weapon +1, 2 levels.
  Nydra'Nath does not: he is had at level 18.
- Baazel'Split (a devil, not a dragon's beast) and the other felines: aside, console only.
- Animated Breath: 3 bites per 2 rounds at last (its file had 1 per 2 rounds).

**Call Draconic Ancestor, before** (2026-12-27; supersedes the two summonings below):
one high-level ability, a choice between the black dragon spirits (for the
tests; a draw later): Nydra'Nath, Semptriolix, Aquazz'atrix, Pharaon Hekatomb I,
The Swamp Beast, Baazel'Split, Boganatrazz, Corrolisk (its hydra given wings, as the others). Both kits have it: LUNYB.2DA
(sorcerer), LUNYM.2DA (monk: the Sun Soul's abilities and this one).
All: level 25, acid 100%, magic resistance 30%, no other resistance, magical
weapons to hit, Blindsight, free movement; no blur; regeneration for the hydra
only; the breath's version II (8d4) and their abilities, regularly; "Spirit of
X", a title and a line spoken as they appear.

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

**Magic resistance** (2026-12-24): every Meta-Breath ignores it (damage: resist 0; lasting effects: resist 3, still dispellable).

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

**Wither and Bloom's damage** (2026-12-28, asked by Nysi): Necrotic, the type that
NysiTweak or Morpheus Tweaks adds. The kit is installed before them, so the script
(lua/m_nynecr.lua) looks for it in game; without it, magic as before, named Necrotic.

**The monk's tail** (2026-12-28, seen by Nysi): it had never struck. The Dragon
Bodies copied its two triggers (opcode 232) without their "special", which holds
what they test. Mended; its name is in the combat log.

**The monk's bite** (2026-12-28, asked by Nysi): it grows with the Dragon Body:
1d8 piercing + 2d4 acid (level 5), 2d8 + 4d4 (10), 3d8 + 6d4 (15), 4d8 + 8d4 (20);
still 10% of the melee hits. (Its piercing dice were 2d4 until then, by mistake.)

**The Dragon Body's levels** (2026-12-28, chosen by Nysi): 1, 4, 8, 12, 16 (1, 5,
10, 15, 20 before; read the tables above so), for the multiclasses' sake: wings in
the middle of BG2, the whole body at the start of ToB. The CLAB gives the level's
state again at every level, so that older characters catch up at their next one.

**The monk's Breath Weapon is gone** (2026-12-28, the user's); in its place Dragon
Claws (NY#ACLW), the Dark Moon monk's Frozen Fist in acid: 1 turn, +2 acid damage a
hit, a use at levels 1, 5, 10, 15..., transformed or not; the icon of the old
Dragon Claw in the acid's green. Who had the breath loses it by the script.
