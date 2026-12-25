Black manti-drake (2026-12-24)

The game's wolf (MWLF, BG1-style monster) made 1.6 times larger, in black
scales with an olive sheen (its own bushy tail erased), with a mane of spiky
strands, black dragon horns, bat wings with olive membranes (parts3d.py, as
Nysi's) and a segmented scorpion's tail arching over the back, a stinger at
its tip (it strikes in the attacks, lies limp when the beast is dead).

Output: BAMs bam/nymdg1(e).bam (walk, stand, ready, hit, die, twitch) and
bam/nymdg2(e).bam (3 attacks), 8 directions (NE E SE mirrored from NW W SW);
installed by tpa/mantidrake.tpa (component 11) with a neutral test creature
NY#MDTC: C:CreateCreature("NY#MDTC").

Build: python3 bifx.py src MWLF (from the game; not committed), then
python3 build_manti.py <out dir>.

Summon Black Manti-Drake (2026-12-25): the sorcerer's high-level ability.
build_hla.py writes its files: the ability NY#HMDK and its EFF NY#HMDKE (Call
Draconic Ancestor's, calling NY#MDK), the creature NY#MDK (from Nydra'Nath's),
Spike Volley NY#MDKV (6d6 piercing, save vs. Breath for half) with its
projectile NY#MDKP / BAM NY#MDKSP, the script baf/ny#mdks.baf, and the icons
(art in works/icons/rsi/ny#hmdk_C_80.png, ny#mdkv_C_80.png). The claws
NY#MDKW are made at install (tpa/creatures.tpa). Needs src/ (bifx.py MWLF).
