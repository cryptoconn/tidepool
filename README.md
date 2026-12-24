# Tidepool

A cell-stage roguelite. You start as a single cell in a primordial ocean, eat plants or meat, and evolve into a clump of hex cells by placing mouths, flagella, spikes, stingers, claws, shells, eyes and more on its edges. Each run has three chapters of ten levels each, with bosses at levels 4, 7 and 10:

- **Sea:** from the Sunlit Shallows down to the Leviathan Trench (the Drifting Colony, the Lantern Maw, the Leviathan)
- **Land:** from the Tidal Flats to the Crater of the Colossus, where legs replace flagella (the Hive Queen, the Tyrant, the Colossus)
- **Sky:** from the Updraft Cliffs to the Eye of the Storm, where wings do the work, with wind, updrafts and lightning (the Roc, the Thunderbird, the Sky Serpent)

Play: https://cryptoconn.github.io/tidepool/

- Touch (drag to steer), mouse (hold to swim toward the cursor, right-click to dash) or keyboard (WASD / arrows, Space to dash)
- Controllers work everywhere, including menus, the map and the body editor, with vibration and the button names of Xbox, PlayStation and Nintendo controllers
- A playable tutorial with two small stages, and short tips the first time something new comes up
- 27 body parts, 33 creature types, 23 mutations, 51 places, 18 bosses
- A branching map for every chapter: fixed bosses, different places on every path, elite dens and side rooms along the way
- Mutation drafts and a gene market between levels; runs are saved at every level and can be continued
- Ancestral DNA, Lineage unlocks, 54 trophies and a fossil record of past organisms; tap a fossil to look at it up close
- Your creature is one soft body you shape yourself: drag the spine to stretch and bend it, pull the sides wider or thinner, with mirror mode or freely. Cells add size, the shape keeps its area like clay, and long bodies are faster but turn slower
- Home tide pool: lineages that make it out of the sea settle there; breed two of them, and the young one starts a run with traits from both parents
- Five species campaigns with a short story each and a final form at the end
- A world that remembers: heavily hunted creatures get rare and others take their place, and your past winners live in the wild
- A story told through 15 memory shells and three decisions, with seven endings that depend on how you evolved
- The rift: endless stages after the ending, with 13 strange mutations that stack
- Five stage goals besides growing: guard a nest, lead a herd, hunt a marked beast, survive the night, bring back stolen eggs
- Twelve encounters between stages, each with choices, risks and rewards
- Enemies and bosses keep pace with a growing creature. From the second boss on, bosses brace when they are rushed and strike back in an announced circle, so hit and back off
- Two possible bosses for every boss stage; the second one shows up once you have beaten the first
- Merge three of the same part into a stronger level II or III one, and pair parts up for eight combos
- Five starting species, eight difficulty tiers that add new dangers, and a daily run that is the same for everyone
- Elites that drop parts, side rooms (nest raid, escape, duel) and your own fossils coming back as rivals
- A bestiary of 33 creatures and 18 bosses, with notes on how each one fights
- The evolve editor zooms (pinch, scroll or the + and − buttons) and can swap all water parts for legs, or legs for wings, in one tap
- Generated music that changes with each level
- English and German
- Graphics presets (Low, Standard, High, Ultra) with switches for bloom, giant background creatures, detailed bodies, light rays and more; Ultra renders everything as real 3D models with three.js and a custom rendering pipeline: procedural HDR environments per stage for image-based lighting, physically based materials with normal, roughness and cavity maps, soft shadows plus screen-space contact shadows, ambient occlusion, screen-space reflections, depth fog and light shafts, temporal anti-aliasing with upscaling, bloom, velocity-based motion blur and ACES tone mapping. Detail and resolution follow the frame rate automatically. Body parts, plants, rocks, shells, bones, small animals and the skin textures are modelled and baked in Blender (scripts and .blend files in `blender/`). Creatures are soft bodies: one skin over all cells, with breathing, heartbeat, swimming motion, dents and recoil when hit, and a shudder when they level up. The ground of each stage has its own mix of plants, stones, moved earth, bones, shells and tiny animals. The evolve screen uses the same materials, and you can drag to turn your creature around
- Works offline after the first visit; progress is stored in the browser

`index.html` is the whole game in one file. `sw.js` caches it for offline play.
