"""compare allocators on the same seeded boards: greedy vs gemini vs ollama.

usage:
    python benchmarks/bench_allocators.py greedy
    python benchmarks/bench_allocators.py gemini
    python benchmarks/bench_allocators.py ollama:qwen3.5:cloud
    python benchmarks/bench_allocators.py greedy gemini --seeds 10

prints ticks-to-clean per seed and the mean, then appends a markdown row to
benchmarks/results.md so the readme table stays honest.
"""

import argparse
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

load_dotenv()

from core import llm_brain
from core.swarm_async import SwarmSim

SEEDS = [7, 11, 21, 42, 99, 123, 2026, 314, 555, 808]


async def run_one(brain, seed, max_ticks=200, timeout=90):
    llm_brain.brain_feed.clear()
    sim = SwarmSim(brain=brain, seed=seed)
    t0 = time.perf_counter()
    try:
        await asyncio.wait_for(sim.run(max_ticks), timeout=timeout)
    except asyncio.TimeoutError:
        # ponytail: one slow seed kills the row, rerun it later instead of hanging forever
        print(f"  seed {seed:>4}: TIMEOUT after {timeout}s (api slow/down), skipping")
        return None
    dt = time.perf_counter() - t0
    return sim.tick_count, sim.env.trash_left, dt


async def bench(brain, seeds):
    ticks, lefts, times = [], [], []
    for seed in seeds:
        res = await run_one(brain, seed)
        if res is None:
            continue
        t, left, dt = res
        ticks.append(t)
        lefts.append(left)
        times.append(dt)
        print(f"  seed {seed:>4}: {t:>3} ticks, {left} left, {dt:.1f}s")
    if not ticks:
        print(f"  {brain}: no seeds completed, nothing recorded")
        return None, [], [], []
    mean = sum(ticks) / len(ticks)
    print(f"  {brain}: mean {mean:.1f} ticks over {len(seeds)} seeds, {sum(lefts)} trash left total")
    return mean, ticks, lefts, times


def append_result(brain, seeds, mean, ticks, lefts, times):
    out = Path(__file__).resolve().parent / "results.md"
    header = "| allocator | seeds | mean ticks | min | max | trash left | mean sec |\n|---|---|---|---|---|---|---|\n"
    if not out.exists():
        out.write_text(header, encoding="utf-8")
    row = (
        f"| {brain} | {len(seeds)} | {mean:.1f} | {min(ticks)} | {max(ticks)} | "
        f"{sum(lefts)} | {sum(times) / len(times):.1f} |\n"
    )
    with out.open("a", encoding="utf-8") as f:
        f.write(row)
    print(f"  appended to {out}")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brains", nargs="+", help="greedy | gemini | ollama:<model>")
    ap.add_argument("--seeds", type=int, default=len(SEEDS))
    args = ap.parse_args()
    seeds = SEEDS[: args.seeds]

    for brain in args.brains:
        print(f"\n== {brain} ==")
        mean, ticks, lefts, times = await bench(brain, seeds)
        if ticks:
            append_result(brain, seeds, mean, ticks, lefts, times)


if __name__ == "__main__":
    asyncio.run(main())
