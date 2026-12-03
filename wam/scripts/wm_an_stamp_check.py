"""[exp-an] Verify that saved in-domain predictions belong to the CURRENT cohort of a feature set and write the cohort
stamp (results/an/<tag>/indomain_cohort.json) that the renderers check (for results trained before stamps existed).

Usage: python scripts/wm_an_stamp_check.py <tag> [...]
Per protocol with predictions (B, A, Afixed): every partition must cover exactly the current cohort's audit ids, and
the saved test episodes (label, length) of every run must equal the current cohort's. Only then the stamp is written;
otherwise the tag is reported as STALE and no stamp is written (renderers then show its in-domain numbers as stale).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402


def check(tag):
    ok_any = False
    for prot in ["B", "A", "Afixed"]:
        base = C.PRED / tag / prot
        if not base.exists():
            continue
        coh = {e["audit_id"]: e for e in load_cohort(tag, seeds=C.protocol_a_seeds(tag) if prot != "B" else None)}
        bad = []
        for part in sorted(base.glob("*/*/partition.json")):
            fx = json.loads(part.read_text())
            ids = set(fx["train"]) | set(fx["val"]) | set(fx["test"])
            if ids != set(coh):
                bad.append(f"{part.parent.name}: partition covers {len(ids)} ids, cohort {len(coh)}")
                continue
            for ep in part.parent.glob("*/*/test_episodes.json"):
                for e in json.loads(ep.read_text()):
                    c = coh.get(e["audit_id"])
                    if c is None or c["label"] != e["label"] or c["length"] != e["length"]:
                        bad.append(f"{ep.parent.parent.parent.name}/{ep.parent.parent.name}: {e['audit_id']} differs")
                        break
        if bad:
            print(f"{tag} {prot}: STALE ({len(bad)} problems, e.g. {bad[0]})")
            continue
        C.write_indomain_stamp(tag, prot, len(coh), int(sum(e["label"] for e in coh.values())))
        print(f"{tag} {prot}: predictions match the current cohort ({len(coh)} episodes); stamp written")
        ok_any = True
    return ok_any


if __name__ == "__main__":
    for t in sys.argv[1:]:
        check(t)
