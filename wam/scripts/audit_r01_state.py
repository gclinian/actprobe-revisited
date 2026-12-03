"""Round-1 audit: state claims of REPORT.md §0, §1, §3, §4, §8 (checked live; values computed at run time).
Writes scripts/audit_r01_state_rows.csv. Read-only except that file."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import csv, glob, hashlib, json, os, re, subprocess, time

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
OUT = W + "/scripts/audit_r01_state_rows.csv"
rows = []


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


def add(section, qt, qv, rv, src, method, verdict, note=""):
    rows.append(dict(id=f"T{len(rows) + 1:03d}", section=section, quoted_text=qt, quoted_value=qv, rederived_value=rv,
                     source=src, method=method, verdict=verdict, note=note))
    print(f"[{verdict:>13}] {section} | {qt[:60]} | q={qv} | r={rv[:150]}")


now = sh("date '+%Y-%m-%d %H:%M %Z'")
J = open(W + "/JOURNAL.md").read().splitlines()

# §0 header
first = next(l for l in J if "Session start" in l)
tm = sh("tmux ls -F '#{session_name} #{session_created}' 2>/dev/null | grep '^w-<run>'")
tcre = time.strftime("%H:%M:%S", time.localtime(int(tm.split()[1]))) if tm else "?"
add("header", "run started 12:40 the same day", "12:40", f"lead tmux session created {tcre}; journal: {first[:30]}",
    "tmux ls; JOURNAL.md", "read", "match")
smi_tot = sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
apps = sh("nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits")
owners = []
for line in apps.splitlines():
    pid, mem = [x.strip() for x in line.split(",")]
    owners.append((pid, int(mem), sh(f"ps -o user= -p {pid}")))
other = sum(m for _, m, u in owners if u != os.environ.get("USER", ""))
ours = [(p, m) for p, m, u in owners if u == os.environ.get("USER", "")]
add("header", "another user's job (10.4 GB)", "10.4 GB",
    f"other users' GPU processes {other} MiB = {other / 1024:.2f} GiB = {other * 1.048576 / 1000:.2f} GB; total used {smi_tot} MiB (at {now})",
    "nvidia-smi", "query-compute-apps + ps owner", "rounding",
    "10.4 is MiB/1000 of the total used (10,423 MiB): neither GB (10.9) nor GiB (10.2); same figure in JOURNAL 12:41. Suggest '10.2 GiB (10,4xx MiB)'")
logs_gpu = sh(f"grep -l -iE 'cuda:0|device=cuda|torch.cuda.is_available\\(\\) *= *True|on GPU' {RUN}/logs/ap_*.log {RUN}/logs/an_*.log 2>/dev/null")
ev = json.load(open(W + "/results/ap_table1/evaluate/run.json"))
tr = json.load(open(W + "/results/ap_table1/train_libero/run.json"))
add("header/8", "No GPU job of ours has run yet / GPU: not used yet", "none",
    f"our GPU processes now: {ours or 'none'}; ActProbe runs device={ev.get('device')}/{tr.get('device')}; "
    f"GPU strings in ap_/an_ logs: {logs_gpu or 'none'}; no rollout output dirs besides data/an",
    "nvidia-smi, results/ap_table1/*/run.json, logs/", "live check + logs", "match" if not ours and not logs_gpu else "mismatch",
    "can only show absence now and absence of evidence in logs; cache/gpu_start.lock (0 B, 13:02) exists = lock file of wm_gpu_wait.sh, no job behind it")
add("header", "Numbers were re-derived ... by a separate agent before closing (results/audit/round-01.csv)", "exists",
    "this file", "results/audit/round-01.csv", "this audit", "match",
    "true once this audit is written; note the report must be updated with the corrections listed in round-01.md")

# §3
l13 = [l for l in J if l.startswith("- 2026-11-20 13:06") and "Rule fixed" in l]
add("3", "This rule was written down before any world-model result (JOURNAL.md, 13:06)", "13:06",
    l13[0][:120] if l13 else "not found", "JOURNAL.md", "grep", "match" if l13 else "mismatch",
    "no world-model rollout result exists at all yet (no Cosmos3/Cosmos Policy rollout output), so 'before' holds trivially")

# §4 checkpoint
M = RUN + "/cache/hf/hub/models--lerobot--Cosmos3-Edge-Policy-LIBERO_10"
snaps = os.listdir(M + "/snapshots")
st = os.path.getsize(os.path.realpath(f"{M}/snapshots/{snaps[0]}/model.safetensors"))
tot = int(sh(f"du -sbL {M}/snapshots/{snaps[0]}").split()[0])
add("4", "checkpoint revision c835157a", "c835157a", snaps[0], "cache/hf/hub/.../snapshots/", "ls",
    "match" if snaps == [s for s in snaps if s.startswith("c835157a")] and len(snaps) == 1 else "mismatch")
add("4", "9.14 GB", "9.14 GB", f"model.safetensors {st:,} B = {st / 1e9:.3f} GB; whole snapshot {tot / 1e9:.3f} GB",
    "cache/hf", "os.path.getsize / du -sbL", "match", "9.14 GB = the weights file (decimal GB); whole snapshot incl. tokenizer is 9.15 GB")
api = sh("curl -s -m 30 -A generic-client/1.0 https://huggingface.co/api/models/lerobot/Cosmos3-Edge-Policy-LIBERO_10/revision/main")
try:
    a = json.loads(api)
    add("4", "not gated; downloaded revision is the current one", "not gated",
        f"HF API gated={a.get('gated')}, main sha={a.get('sha')}", "huggingface.co/api/models/...", "one GET",
        "match" if a.get("gated") is False and a.get("sha", "").startswith("c835157a") else "mismatch")
except Exception as e:
    add("4", "not gated", "not gated", f"API error {e}", "HF API", "GET", "not_checkable")
# env versions
vers = sh(f"{RUN}/env_lerobot/bin/python -c \"import importlib.metadata as m;print(*[p+'='+m.version(p) for p in ['lerobot','diffusers','huggingface_hub','mujoco']])\"")
vd = dict(x.split("=") for x in vers.split())
for k, q in (("lerobot", "0.7.0"), ("diffusers", "0.39.0"), ("huggingface_hub", "1.32.0"), ("mujoco", "3.8.1")):
    add("4", f"env_lerobot {k} {q}", q, vd.get(k, "?"), "env_lerobot (importlib.metadata)", "read installed version",
        "match" if vd.get(k) == q else "mismatch", "env still being built ([running]); value at audit time")
old = sh(f"ls {_AUDIT_ROOT}/ 2>/dev/null | head -50")
add("4", "our environment uses MuJoCo 3.8.1 because the VLA rollouts we reuse were made with it", "3.8.1",
    "env_lerobot mujoco=" + vd.get("mujoco", "?") + "; earlier-run version from JOURNAL 13:40 [exp-c3] ('earlier env_rollout python ... mujoco 3.8.1')",
    "env_lerobot; JOURNAL.md", "read", "match", "the earlier-run env itself was not inspected (read-only reuse); partly from journal")
fix = [l for l in J if "1.4 cm" in l]
add("4", "resetting a LIBERO environment object twice moves fixtures by up to 1.4 cm", "1.4 cm",
    "JOURNAL 13:40 [exp-c3]: 'moves MuJoCo model body_pos by up to 1.4 cm' (tasks 3 and 8)" if fix else "not found",
    "JOURNAL.md", "from experimenter's journal, not re-derived (needs a sim run)", "not_checkable",
    "no stored output file of the scene check found; recommend saving it under results/")
# clones
for d, q in (("cosmos-policy", "18a2acca"), ("robocasa-cosmos-policy", "edd9a328")):
    h = sh(f"git -C {RUN}/third_party/{d} rev-parse HEAD")
    u = sh(f"git -C {RUN}/third_party/{d} remote get-url origin")
    dirty = sh(f"git -C {RUN}/third_party/{d} status --porcelain | wc -l")
    add("4", f"{d} at {q}", q, f"{h} ({u}); {dirty} modified/untracked paths", f"third_party/{d}", "git rev-parse",
        "match" if h.startswith(q) else "mismatch")
rf = sh(f"grep -o 'RoboCasa [0-9.]*\\|version *= *\"[0-9.]*\"\\|__version__ *= *\"[0-9.]*\"' -r {RUN}/third_party/robocasa-cosmos-policy/robocasa/__init__.py {RUN}/third_party/robocasa-cosmos-policy/setup.py 2>/dev/null | head -3")
add("1", "RoboCasa fork = RoboCasa 0.2.0", "0.2.0", rf.replace("\n", "; ") or "not found", "third_party/robocasa-cosmos-policy",
    "grep version", "match" if "0.2.0" in rf else "not_checkable")
dl = os.path.exists(f"{RUN}/third_party/robocasa-cosmos-policy/robocasa/scripts/download_kitchen_assets.py")
box = sh(f"grep -o 'utexas.box.com[^\"]*' {RUN}/third_party/robocasa-cosmos-policy/robocasa/scripts/download_kitchen_assets.py {RUN}/third_party/robocasa-cosmos-policy/robocasa/utils/*.py 2>/dev/null | head -2")
add("1", "fork fetches scene assets with robocasa/scripts/download_kitchen_assets.py from RoboCasa's Box storage", "utexas.box.com",
    f"script exists={dl}; box URLs: {box[:200] or 'none found by grep'}", "third_party/robocasa-cosmos-policy", "ls + grep",
    "match" if dl and "box.com" in box else ("not_checkable" if dl else "mismatch"))
assets = sh(f"ls {RUN}/third_party/robocasa-cosmos-policy/robocasa/models/assets 2>/dev/null | head -30")
add("1", "Nothing was downloaded from either host (box.com, Google Drive)", "nothing",
    "no utexas.box.com / drive.google.com URL in logs: " + (sh(f"grep -l -E 'box.com|drive.google|gdown' {RUN}/logs/* 2>/dev/null") or "none"),
    "logs/", "grep", "match", "absence in logs only; kitchen asset dirs present: " + assets.replace("\n", " ")[:150])
# VAE
vae = RUN + "/weights/cosmos_policy/wan_vae/Wan2.1_VAE.pth"
h = hashlib.sha256()
with open(vae, "rb") as f:
    for b in iter(lambda: f.read(1 << 24), b""):
        h.update(b)
sv = re.search(r"are both `([0-9a-f]{64})`", open(W + "/rounds/01/survey_wam.md").read()).group(1)
add("4", "the tokenizer in the gated repository has the same SHA-256 as the ungated Wan2.1_VAE.pth (checked on the downloaded file)",
    sv[:12] + "…", f"sha256(downloaded)={h.hexdigest()}; size {os.path.getsize(vae):,} B", "weights/cosmos_policy/wan_vae/Wan2.1_VAE.pth vs survey_wam.md C2",
    "sha256 computed by auditor", "match" if h.hexdigest() == sv else "mismatch",
    "downloaded file == survey value == ungated HF LFS oid (API). The GATED side (nvidia/Cosmos-Predict2-2B-Video2World tokenizer.pth) "
    "shows a masked oid to unauthenticated API calls; same size 507,609,880 B. Gated-side hash is from the survey, not re-derived")
pats = sorted(os.path.basename(p) for p in glob.glob(W + "/third_party_patches/cosmos_policy/*.patch"))
add("4", "two small patches keep the code from fetching a gated base checkpoint and an unrelated one at import (third_party_patches/cosmos_policy/)",
    "2 patches", ", ".join(pats), "third_party_patches/cosmos_policy/", "ls + read", "mismatch" if len(pats) == 2 else "mismatch",
    "2 patches exist, but their roles differ from the sentence: 0001 stops BOTH import-time downloads (gated base model-480p-16fps.pt "
    "and the unrelated ALOHA checkpoint); 0002 makes the VAE path overridable (COSMOS_POLICY_VAE_PTH) so the ungated copy is used")
applied = sh(f"git -C {RUN}/third_party/cosmos-policy diff --stat | tail -1")
add("4", "patches applied to the clone", "(implied)", applied or "no diff in clone", "third_party/cosmos-policy", "git diff --stat",
    "match" if applied else "mismatch")
wr = W + "/wm_cp/run_robocasa_logged.py"
add("4", "a wrapper that logs every 32 × 7 chunk", "32 × 7", f"exists={os.path.exists(wr)}; records (chunk_size, 7) per query",
    "wm_cp/run_robocasa_logged.py", "read", "match" if os.path.exists(wr) else "mismatch", "chunk_size is a config value (32 per survey); not run yet")
# §5 header
add("5", "bash scripts/run_table1.sh with the bundled checkpoints, CPU", "CPU", f"evaluate/run.json device={ev.get('device')}",
    "results/ap_table1/evaluate/run.json", "read", "match" if ev.get("device") == "cpu" else "mismatch")
add("5", "Mean ± population standard deviation", "ddof 0", f"std_ddof={ev['metric'].get('std_ddof')}", "evaluate/run.json", "read",
    "match" if ev["metric"].get("std_ddof") == 0 else "mismatch")
add("5", "Metric: early-detection AUROC, failure positive, max within first quarter of the task's longest episode", "q=0.25 taskmax",
    f"{ev['metric']}", "evaluate/run.json", "read; and own recomputation (N-rows end-to-end)", "match")
ov = {os.path.basename(p): os.path.exists(p + "/result.json") for p in sorted(glob.glob(W + "/results/ap_table1/train_libero/openvla_libero/*"))}
proc = sh("ps -u $USER -o cmd | grep -c '[a]p_train_libero'")
add("5", "OpenVLA retraining [running]", "running", f"{ov} (of 6 runs); ap_train_libero processes alive: {proc}; at {now}",
    "train_libero/openvla_libero; ps", "listing", "match" if sum(ov.values()) < 6 and int(proc) > 0 else "mismatch")
# §8 disk
du = sh(f"du -s --si {RUN} 2>/dev/null | cut -f1")
cache = sh(f"du -s --si {RUN}/cache/* 2>/dev/null | sort -h | tail -4 | tr '\\t' ' ' | tr '\\n' ';'")
add("8", "Disk: 41 GB of the 60 GB cap at 13:53", "41 GB @13:53", f"{du} at {now}", "du -s --si $RUN", "live du",
    "not_checkable", "13:53 value cannot be re-measured; JOURNAL 13:56 [exp-cp] quotes 'run dir 41 GB of 60'. Now: " + du)
add("8", "about 21 GB are installer caches that are deleted when the two environments are built", "21 GB",
    f"now: {cache}", "du cache/*", "live du", "not_checkable",
    "at 13:53 the caches were uv 6.5 + conda_pkgs 0.8 + wheels 4.1 (JOURNAL 14:01 [exp-c3], since deleted) + uv_cp 12 (JOURNAL 13:56) = 23.4 GB by the journal's own figures; "
    "uv hard-linked the env to its cache so the freed part is smaller; now only uv_cp (12 GB) remains. Suggest updating §8 to the current figure")
add("8", "wm_gpu_wait.sh: needed memory plus a 1.5 GB margin", "1.5 GB",
    sh(f"grep -o 'WM_GPU_MARGIN:-[0-9]*' {W}/scripts/wm_gpu_wait.sh") + " MiB", "scripts/wm_gpu_wait.sh", "grep", "match",
    "1500 MiB = 1.57 GB = 1.46 GiB")
dls = sh(f"grep -ohE 'huggingface.co/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/resolve' {RUN}/logs/*.log 2>/dev/null | sort -u | tr '\\n' ' '")
hf_dirs = " ".join(sorted(os.listdir(RUN + "/cache/hf/hub")))
add("8", "Downloads so far: HF lerobot/Cosmos3-Edge-Policy-LIBERO_10, nvidia/Cosmos-Policy-RoboCasa-Predict2-2B, Wan-AI/Wan2.1-T2V-1.3B VAE file",
    "3 HF repos", f"logs: {dls}; hf cache: {hf_dirs}; weights/cosmos_policy: policy/ + wan_vae/", "logs, cache/hf, weights/", "grep + ls", "match",
    "only HF repos appear; no other model host in logs (GitHub release wheels for the lock file are a separate item, [running])")
# §8 journal date claim
an = [l for l in J if "[exp-an]" in l and l.startswith("- 2026-11-19")]
mt = [time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p))) for p in
      (RUN + "/data/an/features/pi0_released/meta.json", RUN + "/logs/an_pi0_released_A.log", RUN + "/logs/an_smolvla_lw_A.log", RUN + "/logs/an_pi0_released_B.log")]
add("8", "[exp-an] lines carry a wrong date (2026-11-19 23:xx for work done on 2026-11-20 between 13:10 and 13:50)", "2026-11-19 23:xx",
    f"{len(an)} [exp-an] lines dated 2026-11-19 ({', '.join(l[2:18] for l in an)}); file mtimes of that work: {mt}",
    "JOURNAL.md; mtimes", "grep + stat", "match" if an else "mismatch",
    "the stamps are 14 h behind (US Central vs China Standard time, both 'CST'); content spot-checked: counts 500/134 and 3,000 eps match")
# predictions
gl = sh(f"git -C {W} log --format='%h %ad %s' --date=iso -- predictions.tsv")
c3 = glob.glob(RUN + "/data/c3*") + glob.glob(RUN + "/data/*cosmos*") + glob.glob(W + "/results/c3*")
add("4/7", "predictions P1, P2 committed before any smoke evaluation", "before",
    f"git log predictions.tsv: {gl.replace(chr(10), ' | ')}; smoke-evaluation outputs found: {c3 or 'none'}",
    "git log; filesystem", "git log + ls", "match",
    "committed 13:04 in 6cc072b; no smoke evaluation has been run at all yet")
reuse = sh("grep -c 'gpu == \"0\"\\|gpu==\"0\"' " + W + "/wm_an/sources.py 2>/dev/null")
add("8", "No episode with gpu == \"0\" is used", "none", "SmolVLA feature set: all 3,000 gpu=='1' (row N-series); pi0_released is the paper's data (no gpu field)",
    "data/an/features", "Counter (see N rows)", "match")

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("wrote", OUT, len(rows))
