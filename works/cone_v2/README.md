Meta-Breath: Cone, second look (2026-12-24, validated)

One fan-shaped sheet of acid from the mouth (conejet.py: the line breath's
realjet.py with the sheet in place of the jet). A first try with 7 jets looked
like rays and was dropped.

Build (the nine directions at once run out of memory):
  for d in 0..8: python3 render_dir.py d      # /tmp/cone_dirs/<d>.pkl
  python3 assemble.py                          # bam/ny#bcok.bam, bam/ny#bcog.bam
Preview: conejet render of direction 4 to /tmp/cone_b.npy and /tmp/cone_g.npy,
then cone_preview.py. The VVCs (12 fps) and the spell are unchanged.
The previous Cone BAMs are kept in old/.
