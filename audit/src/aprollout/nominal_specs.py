"""Generic nominal LIBERO task specs: all 10 tasks of libero_spatial / libero_object / libero_goal / libero_10.

Source of truth = the LIBERO benchmark definitions of the installed hf-libero package (task order 0, i.e. the
canonical order 0..9): task name, language instruction (Task.language), BDDL file, init-state file (the benchmark's
50 `.pruned_init` states). Files are read from third_party/VLA-CF/libero/libero (= LIBERO_CONFIG_PATH benchmark_root;
md5-identical to the installed package's bddl_files/init_files for these four suites, checked 2026-11-18 by [exp-R2]).

Each spec has the same dict layout as vlafd.specs (so vlafd.rollout.run_episode / vlafd.features accept it), but with
exactly ONE candidate (the requested task, goal = the BDDL :goal predicates of that task only) -> no alternative-task
rows, no alternative termination: an episode ends at success or at max_steps.
Task keys follow the copied convention `nom_<short>/<task name>` (short in spatial/object/goal/long) so the per-episode
noise generator seed (crc32 of "seed|init|task") equals the copied code's for tasks that exist in both.
"""
from __future__ import annotations

from vlafd import rollout as R
from vlafd import specs as S

BENCHMARKS = {"libero_spatial": "spatial", "libero_object": "object", "libero_goal": "goal", "libero_10": "long"}
SHORT2BENCH = {v: k for k, v in BENCHMARKS.items()}
# step limits after the 10 settle steps, as in the copied code (vlafd.specs.MAX_STEPS)
MAX_STEPS = {b: S.MAX_STEPS[s] for b, s in BENCHMARKS.items()}


def _benchmark_tasks(bench: str):
    R.write_libero_config()
    from libero.libero import benchmark  # noqa: E402

    b = benchmark.get_benchmark_dict()[bench](task_order_index=0)
    assert b.n_tasks == 10, (bench, b.n_tasks)
    return b


def nominal_specs(bench: str) -> list[dict]:
    """bench in libero_spatial / libero_object / libero_goal / libero_10 (or the short names spatial/object/goal/long)."""
    bench = SHORT2BENCH.get(bench, bench)
    short = BENCHMARKS[bench]
    b = _benchmark_tasks(bench)
    out = []
    for i, t in enumerate(b.tasks):
        assert t.problem_folder == bench
        bddl = f"{bench}/{t.bddl_file}"
        init_file = f"{bench}/{t.init_states_file}"
        assert (S.BDDL_ROOT / bddl).exists() and (S.INIT_ROOT / init_file).exists(), (bddl, init_file)
        cand = S._train_candidate(bddl)  # goal predicates parsed from the BDDL, subject = first on/in subject
        assert cand["instruction"] == t.language, (cand["instruction"], t.language)
        assert cand["goal"], bddl
        cand["role"] = "requested"
        cand["instruction"] = t.language
        out.append(dict(kind="nominal", suite=short, benchmark=bench, task_id=i, task_name=t.name,
                        task=f"nom_{short}/{t.name}", bddl=bddl, init_file=init_file, max_steps=MAX_STEPS[bench],
                        candidates=[cand]))
    return out


def all_specs() -> dict[str, list[dict]]:
    return {bench: nominal_specs(bench) for bench in BENCHMARKS}


def compare_with_copied() -> list[dict]:
    """For every task that also exists in the copied vlafd.specs nominal lists (same BDDL file): compare instruction,
    BDDL, init states (tensor-equal), goal predicates and step limit. Returns one row per overlapping pair."""
    import numpy as np
    import torch

    rows = []
    for bench, specs in all_specs().items():
        mine = {sp["bddl"]: sp for sp in specs}
        for short in ["spatial", "object", "goal", "long"]:
            for cp in S.nominal_specs(short):
                sp = mine.get(cp["bddl"])
                if sp is None:
                    continue
                a = np.asarray(torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False))
                c = np.asarray(torch.load(S.INIT_ROOT / cp["init_file"], weights_only=False))
                rows.append(dict(
                    mine=sp["task"], copied=cp["task"], copied_list=short,
                    same_instruction=sp["candidates"][0]["instruction"] == cp["candidates"][0]["instruction"],
                    same_bddl=sp["bddl"] == cp["bddl"], same_init_file=sp["init_file"] == cp["init_file"],
                    same_init_states=bool(a.shape == c.shape and np.array_equal(a, c)), n_init=int(len(a)),
                    same_goal=sp["candidates"][0]["goal"] == cp["candidates"][0]["goal"],
                    same_max_steps=sp["max_steps"] == cp["max_steps"], max_steps=(sp["max_steps"], cp["max_steps"]),
                    copied_n_alt=len(cp["candidates"]) - 1))
    return rows


if __name__ == "__main__":
    import json

    for bench, specs in all_specs().items():
        for sp in specs:
            c = sp["candidates"][0]
            print(bench, sp["task_id"], sp["max_steps"], "|", c["instruction"], "->", c["goal"], f"({c['subject']})")
    rows = compare_with_copied()
    for r in rows:
        print(json.dumps(r))
    keys = ["same_instruction", "same_bddl", "same_init_file", "same_init_states", "same_goal"]
    print(f"overlap with copied nominal lists: {len(rows)} pairs; all equal on {keys}:",
          all(all(r[k] for k in keys) for r in rows),
          "| max_steps differ for:", [(r["mine"], r["copied_list"], r["max_steps"]) for r in rows if not r["same_max_steps"]])
