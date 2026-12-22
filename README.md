![Simulation Demo](assets/demo.gif)

# env-rover

three autonomous rovers, one dirty grid, zero humans needed. this is the simulation backend for a swarm of trash-collecting rovers ? the kind that will one day roll down real roads scooping up the plastic nobody should have to pick up by hand.

the whole thing runs on a split brain:

- **the task allocator** is mission control. it stares at the board and decides who goes where ? pure task allocation, one async json call per round, nothing else. pick your brain at startup: **gemini 3.8 flash** (cloud) or any **ollama** model running on your own machine, zero tokens, and the hud shows its thinking stream live.
- **a-star + manhattan distance** is the driver. once a rover gets its target, classic pathfinding walks it there step by step. no tokens burned on steering.

the llm never touches the wheel. the math never gets creative. each covers the other's weakness and the swarm just cleans.

i started this after a road trip from konkan to mumbai ? kilometers of plastic along the shoulder, over and over. that image never left. tech isn't the opposite of nature, it's the tool that gives nature its space back. env-rover is me building toward that, one tick at a time.

**status: currently building the python sim backend, hardware integration comes later.**

## how it works (under the hood)

![swarm mindmap](assets/mindmap.png)

```
   task allocator                      a-star + manhattan
   (gemini or ollama)     ->           steering
   who goes after what                 how to actually get there
```

every tick, three things happen:

1. **allocate** ? rovers with no valid target ping the allocator. the brain sees every rover position plus every trash coordinate and replies with json assigning exactly one trash tile to each rover. async, so no rover ever blocks another. the ollama path streams the model's reasoning tokens straight into the hud's brain feed panel, so you literally watch it think.
2. **drive** ? each rover runs a-star (heapq open set, manhattan heuristic, 4 directions) to its assigned target and takes one step down that path per tick. trash tiles are walkable, only the grid walls aren't.
3. **scoop** ? stand on trash and it's gone. if another rover scoops your target mid-drive, your target dies and the next allocation round hands you a new one.

why split it like this: llm calls are slow and cost money but they're good at judgment. a-star is instant and free but has zero judgment. one call allocates for the whole swarm, then the math drives until the world changes. and when the brain throttles, hallucinates a coordinate that isn't even on the trash list, or wraps its json in markdown fences for no reason ? a greedy nearest-unclaimed-trash allocator takes over and the swarm never stalls. the fallback is also the benchmark: if the llm can't out-allocate a 15-line greedy function, it hasn't earned its tokens yet.

the isometric view is 2.5d, not a real 3d engine ? the projection is two lines of math: `screen_x = (x - y) * (TILE_W / 2)`, `screen_y = (x + y) * (TILE_H / 2)`. every block is three polygons (top + left + right faces) with different shades to fake lighting. full 3d engines are bloat for what this needs.

### repo layout

```
core/llm_brain.py          task allocator: gemini or ollama backend, async, json + greedy fallback
core/swarm_async.py        SwarmSim engine + the startup brain picker (gemini / ollama / greedy)
simulation/grid_env.py     numpy grid world, manhattan, a-star, trash, walls
simulation/visualizer.py   isometric 2.5d pygame renderer + live brain feed hud
benchmarks/bench_allocators.py   greedy vs gemini vs ollama over seeded boards
tests/test_sim.py          42 checks, zero network needed
```

### roadmap, honest version

done:
- neuro-symbolic split: llm allocates, a-star drives
- dual brain: gemini 3.8 flash (cloud) or any local ollama model, picked at startup
- 3-rover async swarm, full board cleans in ~70 ticks
- isometric minecraft-style visualizer + live brain feed hud
- a-star verified optimal against a bfs reference on 30 random cases
- benchmark harness: greedy vs gemini vs ollama on the same seeded boards

in progress:
- allocator prompt tuning, the models still make the occasional lazy pick
- running the benchmark on more seeds + more local models

later, much later:
- rover-rover collision awareness (they can share a tile rn)
- bigger grids, partial observability, comm delays
- hardware. real motors. real trash.

### benchmark (ticks to clean 40 trash, 24x24 grid)

| allocator | seeds | mean ticks | min | max | trash left |
|---|---|---|---|---|---|
| greedy | 10 | 66.2 | 55 | 82 | 0 |
| gemini 3.1 flash lite | 3 | 79.0 | 79 | 79 | 0 |

the gemini row is small because the free tier kept timing out on the other seeds (503s), not because i cherry picked it. rerun with `python benchmarks/bench_allocators.py gemini --seeds 10` when the api is having a good day. full numbers in `benchmarks/results.md`.

## how i used ai

i started coding in 2020, before gpt existed, so i dont blindly trust model output. ai was a pair programmer on this repo, not the author:

- **ai did:** boilerplate, docstrings, test scaffolding, catching typos, reviewing diffs, helping me phrase the readme.
- **i did:** the architecture (llm allocates, a-star drives), the fallback design, the a-star implementation and its bfs optimality check, the async swarm loop, the isometric renderer, the benchmark, and every decision in `WORK-LOGS/whatididanddoing.md`.
- **the rule:** i can explain every file in this repo. if i cant, it doesnt ship.

the worklog is the receipt. it has the dead ends too (the llm steering version that hugged walls, the deleted game source, the cert render bug).

## timeline

- **may 2026** ? concept, sketch, technical doc, tinkercad model, first web game
- **sep 1, 2026** ? repo goes public, game source recovered from the live deploy
- **sep 8?9, 2026** ? python sim sprint: grid env, llm brain, async swarm, a-star, isometric visualizer, ollama support, tests
- **dec 2026** ? benchmark harness, readme cleanup, real test count

## how to run locally

needs python 3.10+.

```
pip install -r requirements.txt
cp .env.example .env    # paste your GOOGLE_API_KEY in
```

headless sim in the terminal:

```
python core/swarm_async.py
```

it asks which brain to run with first ? gemini (needs `GOOGLE_API_KEY`), ollama (lists your installed models and lets you pick), or greedy (offline, no key, no llm).

pygame window with the full isometric visual stack:

```
python simulation/visualizer.py
```

run the test suite:

```
python tests/test_sim.py
```

run the benchmark:

```
python benchmarks/bench_allocators.py greedy
python benchmarks/bench_allocators.py gemini --seeds 10
```

no api key? everything still runs ? the greedy allocator covers it, so the swarm moves whether or not gemini shows up.

## the game

before the python pivot there was a playable 3d web game ? first-person rover, waste collection, 5 levels. it still lives at [envroverimplemento.netlify.app](https://envroverimplemento.netlify.app) and the full source is in `envroverimplemento/` (index.html + game.js, three.js, zero build step). beat all 5 levels and it hands you a pdf certificate of environmental awareness, jsPDF-generated in the browser. fixed the cert render (the title and footer used to punch through the borders and the score line printed on top of the body text).

## assets

- `assets/demo.gif` ? the run above, auto-captured from the actual sim
- `assets/mindmap.png` ? how the rovers sense, think, plan and talk, formulas included
- `assets/envrover_model_1.0.png` ? 1.0 design render
- `assets/ENV-ROVER_Technical_Doc.pdf` ? original concept doc
- `assets/IMG_0186.PNG`, `assets/3dMODEL-env-rover-1.0-rough.zip` ? early tinkercad model

progress log: `WORK-LOGS/whatididanddoing.md`
thought process: `whatithought.md`

##### Signing off,
#### Vedant
