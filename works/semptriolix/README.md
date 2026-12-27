Semptriolix, the black manti-drake (2026-12-27)

Second of the superior black dragon spirits. Replaces the look of the first
manti-drake (works/mantidrake, made from the game's wolf; animation NYMD, its
files kept in bam/ but no more installed). Look approved by the user on
preview (directions.png, actions.png, actions.gif).

- semp.py: the game's panther (MGCP*.BAM in src/, lower case names, not
  committed) in black scales; follows the head, withers and rump through each
  action (PTS standing pose; LEAP marked by eye); erases the panther's tail
  (no_tail; fly_tail / HID for the running frames in the air).
- parts.py: the mane, horns, wings along the spine, scorpion's tail; frame().
- build_semp.py <out dir>: NYSXG1 / NYSXG2 (packed as Nysi's).

The creature is still NY#MDK (tpa/creatures.tpa): it only fights from afar
(poisoned spikes, NY#MDKW; volley every 2 rounds, NY#MDKV) and breathes at an
enemy in melee, every 3 rounds; its own combat AI (baf/ny#mdks.baf).
To test: C:AddSpell("NY#HMDK"), or C:CreateCreature("NY#MDK") (neutral).
