Nysi's draconic look (2026-12-24)

The game's male elf mage (CEMW1*, from the user's BG2EE: GUIIcon.bif) in fixed
colours (charpal.py: black robe, dark gold trim, pale skin, black hair) with
black dragon wings (green membrane), a spiked tail and curled horns drawn over
each frame (parts3d.py: a small 3D model placed on the body's silhouette;
lying frames use the silhouette's long axis).

Output: a BG2-style monster animation (INI type 7000, split_bams=0), BAMs
bam/nysng1.bam (WK SC SD GH DE TW SL GU) and bam/nysng2.bam (A1 A2 A3 A4 A5 SP
CA), 9 directions; installed by tpa/nysi.tpa (component 10) with the ring
NY#NYSIR (opcode 53 while equipped).

Build: extract the source frames from the game (not committed):
  python3 bifx.py src CEMW1 CEMT1  # needs the game's chitin.key and GUIIcon.bif
  python3 build_nysi.py <out dir>  # nysng1.bam, nysng2.bam
Sequence mapping (build_nysi.py G1 / G2): walk 0, ready 27, stand 9, hit 36,
die 45, twitch 54, sleep 81 (get up: sleep reversed); attacks A1-A3, A4 = the
cast's throw (CA 18), A5 = A1, conjure = CA 0, release = CA 9.
First tests (one direction): dragonparts.py, compose.py, test_preview.py.

Second pass (2026-12-24, the user: "improve everything"):
  - wings: curved scalloped trailing edges, lit from the top left (and
    brighter where light passes through), tapered bones with joints, a thumb
    claw and claws at the finger tips, the fingers' sweep a little late; from
    the side, the far wing turned more towards the camera;
  - an acid flame in the hands while casting (flame.py: the hands are the
    skin-coloured pixels, from the game's own palette, away from the face);
  - anchors smoothed on every action; robe charcoal and black (its "leather"
    range showed brown), richer gold trim;
  - thicker horns with a highlight, a spade at the tail's tip, the tail kept
    behind the robe from the front; dying, the wings tilt with the body.

Third pass (2026-12-24, the user's wish): the outfit. The robe gave way to
trousers: the body is now the elf thief's (CEMT1: same rig, same frames as the
mage's), with the mage's head above 27 % of the height (merge.py: no hood);
lying frames, the thief's alone. Colours (charpal.COL2): green instead of
gold (trims, metal), the jerkin black, the trousers black with green on their
brightest folds (the suit's range below the waist).
(Same day: the trousers plain black, the user's wish.)
(Same day: the thief's gloved hand replaced by the mage's bare one, from the same pose.)
(Same day: black dragon horns, pale grey bone, sweeping down round the head with the tips forward beside the jaw, ridged; the skin a little darker.)
(Same day: claws: the hands scaly grey-green, four pale talons curling from each, pointing away from the shoulder.)
(2026-12-25, the user: "ça clip beaucoup": back to the horns and hands of before. parts3d.py, build_nysi.py and flame.py
as at commit 449d245 (the earlier curling horns, bare hands, no claws); the darker skin kept (charpal.py). The black
dragon horns and the claws are in commits df7cb2c, a0b629f and adf0135, should they come back fixed.)
