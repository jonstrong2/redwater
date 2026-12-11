Redwater dev tools (not used by the game).

story_harness.py  - headless story check. Needs: pip install playwright && playwright install chromium
                    python3 story_harness.py <folder with index.html> out.json
                    Snapshots, for every point in the story chain: contact markers, which story calls ring,
                    what each dev-menu jump sets, and what each mission sets when skipped/passed.
story_baseline_v174.json - the snapshot for v174. Compare a new build's output against it; any difference
                    should be one you meant to make.

How to add a story mission: see the "STORY GLUE" block in index.html (search for STORY_CHAIN).
smoke_scenes.py   - runs the diner, park, bar scenes, a protest and a blizzard live for ~9 s each and reports
                    page errors. python3 smoke_scenes.py <folder with index.html>

New interior or always-running mechanic: one row in the SYS table ("WORLD SYSTEMS" block in index.html).

THE SAME-LEVEL RULE (v174)
Anything multi-level (bridges, overpasses, parkade floors, rooftops, train roofs) is handled by one rule:
every "is A near B?" check must also call sameLevel(yA, yB) (2.5 m) - or atLevel(x,z[,y]) for a ring or marker.
That covers busting, punching, pickups, mission rings and story markers, cops/peds closing in, blast damage and
the street girls' horn. New decks need nothing special as long as new proximity checks use it.
Known exception: bullets pass through decks (walls are columns, no floors).
