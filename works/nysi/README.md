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
  python3 bifx.py src CEMW1        # needs the game's chitin.key and GUIIcon.bif
  python3 build_nysi.py <out dir>  # nysng1.bam, nysng2.bam
Sequence mapping (build_nysi.py G1 / G2): walk 0, ready 27, stand 9, hit 36,
die 45, twitch 54, sleep 81 (get up: sleep reversed); attacks A1-A3, A4 = the
cast's throw (CA 18), A5 = A1, conjure = CA 0, release = CA 9.
First tests (one direction): dragonparts.py, compose.py, test_preview.py.
