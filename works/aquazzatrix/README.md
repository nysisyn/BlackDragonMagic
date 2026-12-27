Aquazz'atrix, the black dracolisk (2026-12-27)

First of the superior black dragon spirits planned for "Summon Draconic
Spirit". Look validated by the user on preview (directions.png, actions.gif):
the game's basilisk x1.4, black with an olive sheen, black dragon horns, bat
wings whose membrane runs along the spine, with a shoulder muscle.

- aqua.py: one frame (needs src/: MBASG1.BAM, MBASG2.BAM of the game, lower
  case names; not committed). wings(): wings for a four-legged body.
- build_aqua.py <out dir>: NYAQG1 / G1E / G2 / G2E.
- build_files.py (from the mod root): the creature, its gaze, the test spell.

Installed by tpa/aquazzatrix.tpa; given to no kit yet. To test:
C:AddSpell("NY#AQZT") then cast it (ally), or C:CreateCreature("NY#CAQZ")
(neutral).
