# Nysi V4 (2026-12-25)

The version in the mod (component 10). Looks and moves chosen and approved by
the user on previews: all black, green and ivory (no bronze, no gold).

- `build_v4.py`: the body (the monk's own pixels recoloured, nothing pasted), the
  poses of every action, the BAMs: `python3 build_v4.py <out>` writes
  `nysng1.bam` and `nysng2.bam`, to copy to `bam/`.
- `parts_v4.py`: wings, horns, crown, tail, effects, as a small 3D model.
- `preview_v4.py`, `zoom_v4.py`: previews (`ACTS`, `DIRS`, `CROP`, `OUT`, `Z`).
- `src`: a link to the game's `CEMB1*` BAMs (in `GUIIcon.bif`, taken out with
  `../nysi/bifx.py`); never committed.

`LEAN` in `build_v4.py` gives how far he leans back in each frame of the fall;
`PLAN` picks the casting frames one by one from the monk's.
