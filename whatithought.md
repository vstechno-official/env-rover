# what i thought (and what the ai thought)

this is not a polished essay. its the actual reasoning trail behind env-rover, including the parts where i was wrong and the parts where the ai pushed back. i wrote the decisions, the ai helped me write them down.

## the start: a road trip and a dumb question

may 2026, konkan to mumbai. plastic on the shoulder for kilometers. i kept thinking: why is a human picking this up by hand in 2026? that question became the technical doc, the tinkercad model, and the first web game. the game was a way to explain the idea to people who wouldnt read a pdf. it was not the product.

## the pivot: game -> simulation

by september the web game had drifted into two near-duplicate folders and i had deleted the source once already (recovered it from netlify, which is why the worklog has an INCIDENT entry). i stopped and asked: what am i actually trying to prove? not that i can make a three.js game. that a swarm of rovers can decide who cleans what without a human assigning every tile.

so the product became the python sim. the game stayed as a demo.

## the first brain was wrong

my first version asked the llm for one move per tick. it burned tokens on steering and the model hugged walls. the ai and i looked at the trace and the fix was obvious: the llm is good at judgment (who goes where), a-star is good at math (how to get there). split the brain. one async json call per allocation round, then a-star drives until the world changes.

that is the whole architecture. the llm never touches the wheel.

## why greedy is both fallback and benchmark

every llm call can fail: throttle, 503, hallucinated coordinate, markdown fences around json. if the swarm stalls on a bad reply, the demo is dead. so a 15-line greedy nearest-unclaimed-trash allocator catches every failure. but i didnt want the fallback to be an excuse. if the llm cant beat greedy on ticks-to-clean, it hasnt earned its tokens. that is why the benchmark exists: same seeds, same board, greedy vs gemini vs ollama.

the first real numbers: greedy averages 66.2 ticks over 10 seeds. gemini 3.1 flash lite did 79 ticks on the one seed that didnt time out. the free tier was throwing 503s all day, so the gemini row is 3 seeds, not 10. i wrote that in the readme instead of hiding it. a small honest row is better than a fake big one.

## why 2.5d instead of a 3d engine

a full 3d engine is bloat for a grid. the isometric projection is two lines: `screen_x = (x - y) * TILE_W / 2`, `screen_y = (x + y) * TILE_H / 2`. every block is three polygons with different shades. it looks like minecraft, it runs on a laptop, and i can explain every line. that is the bar.

## what the ai did and what i did

the ai was a pair programmer. it wrote boilerplate, docstrings, test scaffolding, caught typos, reviewed diffs, and helped me phrase this readme. it did not decide the architecture, the fallback, the benchmark, or the visual style. those came from me staring at the trace and the worklog.

the rule i keep: if i cant explain a file, it doesnt ship. that is why the worklog has dead ends in it. the dead ends are the proof i was actually thinking.

## what i want next

- more seeds and more local models in the benchmark, so the table is real
- rover-rover collision awareness (right now they can share a tile)
- partial observability and comm delays, because real rovers dont see the whole board
- hardware. real motors. real trash. but only after the sim earns it.

## the 3d model question

the tinkercad model is a concept, not a manufacturing file. it has the right silhouette (solar deck, camera mast, arm, collection bag) but no dimensions, no suspension geometry, no mass budget. improving it means deciding what the next version is for: a prettier render for the portfolio, or a printable/measurable design that could actually be built. i havent decided yet. if i do, the next step is a dimensioned side view and a bill of materials, not more polygons.
