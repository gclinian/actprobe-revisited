"""[exp-R2] Check that topup_l10 episodes replicate the campaign-1 seed-0 initial scene exactly.

For each finished episode of a topup campaign dir, compare with campaign1's seed-0 (and, for contrast, seed-1) episode
of the same (task, init): sim_state_after_init, sim_state_after_reset, fixture_pos/quat, model_body_pos, compiled model
XML, object positions at the first policy step (obj_pos_f32[0]), first-call hidden state emb[0]; plus the reset/noise
seeds used. Read-only on campaign1.
  python scripts/roll2_check_scene.py <campaign_dir> [--max N]
"""
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C1 = RUN / "data/smolvla_nominal/campaign1"


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def mad(a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape:
        return f"shape {a.shape} vs {b.shape}"
    return float(np.nanmax(np.abs(a - b))) if a.size else 0.0


def main():
    camp = Path(sys.argv[1])
    nmax = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 9
    c1 = {(e["task"], e["init"], e["seed"]): e for e in rj(C1 / "episodes.jsonl")}
    eps = [e for e in rj(camp / "episodes.jsonl") if not e.get("error")][:nmax]
    worst = {}
    for e in eps:
        z = np.load(camp / e["file"])
        m = json.loads(str(z["meta_json"]))
        out = [f"{e['key'].split('/')[1][:48]}|s{e['seed']}|i{e['init']}  T={e['T']} succ={e['success']} "
               f"reset_seed={m['reset_seed']} from_seed={m.get('reset_seed_from_seed')} noise_seed={m['noise_seed']} "
               f"rec.reset_seed_from_seed={e.get('reset_seed_from_seed')} n_fix={len(z['fixture_names'])}"]
        for ref_seed in (0, 1):
            r = c1[(e["task"], e["init"], ref_seed)]
            y = np.load(C1 / r["file"])
            my = json.loads(str(y["meta_json"]))
            d = dict(sim_after_reset=mad(z["sim_state_after_reset"][1:], y["sim_state_after_reset"][1:]),
                     sim_after_init=mad(z["sim_state_after_init"][1:], y["sim_state_after_init"][1:]),
                     sim_settled=mad(z["sim_state_settled"][1:], y["sim_state_settled"][1:]),
                     fixture_pos=mad(z["fixture_pos"], y["fixture_pos"]),
                     fixture_quat=mad(z["fixture_quat"], y["fixture_quat"]),
                     model_body_pos=mad(z["model_body_pos"], y["model_body_pos"]),
                     obj_pos_t0=mad(z["obj_pos_f32"][0], y["obj_pos_f32"][0]),
                     sim_state_t0=mad(z["sim_state"][0][1:], y["sim_state"][0][1:]),
                     call_state0=mad(z["call_state"][0], y["call_state"][0]),
                     emb_call0=mad(z["emb"][0], y["emb"][0]),
                     chunk_call0_row0=mad(z["chunks"][0, 0], y["chunks"][0, 0]))
            xml_eq = bool(np.array_equal(z["model_xml_zlib"], y["model_xml_zlib"]))
            out.append(f"   vs campaign1 seed{ref_seed} (reset_seed {my['reset_seed']}, xml_equal={xml_eq}): "
                       + "  ".join(f"{k} {v:.3g}" if isinstance(v, float) else f"{k} {v}" for k, v in d.items()))
            if ref_seed == 0:
                for k, v in d.items():
                    if isinstance(v, float) and k != "chunk_call0_row0":
                        worst[k] = max(worst.get(k, 0.0), v)
                worst["xml_not_equal"] = worst.get("xml_not_equal", 0) + (not xml_eq)
        print("\n".join(out))
    print(f"\n{len(eps)} episodes; max over episodes of |topup - campaign1 seed0| (chunk excluded: noise differs):")
    print("  " + "  ".join(f"{k} {v:.3g}" for k, v in worst.items()))


if __name__ == "__main__":
    main()
