# Nysi V5 (2026-12-28) - his look in the mod (approved in game), the V4's successor

A model of his own in three dimensions, with no game art: drawn five times
larger than the sprite, then reduced. The V4's approved wings, horns and tail
(their shapes come from `../nysi_v4/parts_v4.py`), its colours, its actions and
its frame counts.

- `sh mk.sh` compiles `render.c`, a small ray marcher (round cones joined
  smoothly, and the wings' membranes) in the game's oblique view.
- `model.py`: the body, from a pose. `motion.py`: the poses of every action.
- `build_v5.py <out> [resref]`: the two BAMs, about 4 minutes. `NYSI_PX`: pixels
  a foot (11: a fifth taller than the V4; 12 is finer but taller still);
  `NYSI_VARIANT` as the V4 (`full`, `nowings`, `bare`).
- `post.py`: sharpening, contour. `prev.py out zoom ACT:direction:frames ...`: a
  look at chosen frames, without building. `preview_v5.py <BAMs> <out> [resref]`:
  the previews to send (two GIFs, a sheet of the 9 directions, a portrait).
- `NYSI_HEAD`: the head (.94, as the game's elves; 1.30 was too big). The colours
  and the sharpening are held back on purpose, to sit with the game's sprites.
- `NYSI_TAIL`: the thickness of the tail (.72; 1 was the first V5).
- `model.DETAIL`: what only the large portrait shows.
- In the mod: `full` -> NYSN, `nowings` -> NYS2, `bare` -> NYS1 (tpa/nysi.tpa).
