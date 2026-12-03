"""[exp-P5] Campaign-9 start check on its first finished episodes (CPU, read only).

  python scripts/pi05_c9_firstcheck.py <campaign9_dir> <out.json> [n=3]     exit 0 = PASS, 1 = FAIL, 2 = not enough episodes

For each of the first n error-free episodes of campaign 9 (by t_end):
  scene   : identical to the campaign-6 seed-0 episode of the same cell -- sim state after reset (without time), after
            set_init_state, after the settle steps, fixture names / pos / quat, model body names / pos / quat, model XML
            without content_type attributes, first proprio state call_state[0]: difference exactly 0
  noise   : first-call chunk (chunks[0], both rows) differs from the campaign-6 episodes of the cell with seeds 0, 1, 2;
            meta noise_seed = crc32(f'{seed}|{init}|{task}') and differs from those three
  format  : same array names, dtypes, ndim and trailing shapes as the campaign-6 seed-0 episode; same meta_json keys;
            equal meta fields policy, hf_repo, replan, n_samples, n_alt_max, row_layout, emb, mode, dtype, camera,
            chunk_size, num_inference_steps, max_steps, settle_steps, reset_seed, reset_index
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pi05_val_checks import load, scene  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
C6 = RUN / "data/pi05_nominal/campaign6"
SAME_META = ["policy", "hf_repo", "replan", "n_samples", "n_alt_max", "row_layout", "emb", "mode", "dtype", "camera",
             "chunk_size", "num_inference_steps", "max_steps", "settle_steps", "reset_seed", "reset_index", "task",
             "instruction", "init"]


def rj(p):
    out = []
    for l in open(p):
        try:
            out.append(json.loads(l))
        except Exception:
            pass
    return out


def main():
    c9, outp = Path(sys.argv[1]), Path(sys.argv[2])
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    E9 = sorted([r for r in rj(c9 / "episodes.jsonl") if not r.get("error")], key=lambda r: r["t_end"])[:n]
    if len(E9) < n:
        print(f"only {len(E9)} finished episodes"); sys.exit(2)
    c6 = {(r["task"], r["seed"], r["init"]): r for r in rj(C6 / "episodes.jsonl") if not r.get("error")}
    res, ok_all = [], True
    for r in E9:
        A = load(c9 / r["file"])
        mA = json.loads(str(A["meta_json"]))
        B0 = load(C6 / c6[(r["task"], 0, r["init"])]["file"])
        mB = json.loads(str(B0["meta_json"]))
        sc = scene(A, B0)
        num = [k for k, v in sc.items() if isinstance(v, float)]
        scene_ok = all(sc[k] == 0.0 for k in num) and sc["fixture_names_equal"] and sc["body_names_equal"] and \
            sc["xml_equal_wo_content_type"]
        noise = {}
        for s in (0, 1, 2):
            B = load(C6 / c6[(r["task"], s, r["init"])]["file"])
            noise[f"chunk0_maxabs_vs_seed{s}"] = float(np.abs(A["chunks"][0].astype(np.float64) - B["chunks"][0].astype(np.float64)).max())
            noise[f"noise_seed_seed{s}"] = json.loads(str(B["meta_json"]))["noise_seed"]
        ns_expect = zlib.crc32(f"{r['seed']}|{r['init']}|{r['task']}".encode()) % (2 ** 31)
        noise_ok = all(noise[f"chunk0_maxabs_vs_seed{s}"] > 0 for s in (0, 1, 2)) and mA["noise_seed"] == ns_expect and \
            all(noise[f"noise_seed_seed{s}"] != mA["noise_seed"] for s in (0, 1, 2)) and r["seed"] in (3, 4, 5)
        fa = {k: (str(A[k].dtype), A[k].ndim, tuple(A[k].shape[1:])) for k in A}
        fb = {k: (str(B0[k].dtype), B0[k].ndim, tuple(B0[k].shape[1:])) for k in B0}
        fmt_diff = sorted(k for k in set(fa) | set(fb) if fa.get(k) != fb.get(k))
        meta_keys_diff = sorted(set(mA) ^ set(mB))
        meta_val_diff = [k for k in SAME_META if mA.get(k) != mB.get(k)]
        fmt_ok = not fmt_diff and not meta_keys_diff and not meta_val_diff
        ok = scene_ok and noise_ok and fmt_ok
        ok_all &= ok
        res.append(dict(key=r["key"], seed=r["seed"], init=r["init"], success=r["success"], T=r["T"], gpu=r["gpu"],
                        scene=sc, scene_ok=scene_ok, noise=noise, noise_seed=mA["noise_seed"], noise_ok=noise_ok,
                        format_arrays_differing=fmt_diff, meta_keys_differing=meta_keys_diff,
                        meta_values_differing=meta_val_diff, format_ok=fmt_ok, ok=ok))
        print(f"{r['key']}: scene {'OK' if scene_ok else 'FAIL'} (max {max(sc[k] for k in num):g}), noise "
              f"{'OK' if noise_ok else 'FAIL'} (chunk0 diff vs seeds 0/1/2 " +
              " / ".join(f"{noise[f'chunk0_maxabs_vs_seed{s}']:.3f}" for s in (0, 1, 2)) + f"), format "
              f"{'OK' if fmt_ok else 'FAIL ' + str(fmt_diff + meta_keys_diff + meta_val_diff)}", flush=True)
    outp.write_text(json.dumps(dict(passed=bool(ok_all), episodes=res), indent=1, default=str))
    print("PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
