"""Download one SAFE rollout archive from the Google Drive link printed in SAFE's README.
No cookies (use_cookies=False), resume on retry, fixed pause between attempts.
Before each attempt the run directory size is checked; if >= du_limit_gb the attempt is skipped (counts as an attempt).
Stops by itself on success (exit 0) or after max_attempts (exit 2).
A one-line summary is appended to JOURNAL.md every `journal_every` failed/skipped attempts and at the end.
Usage: python -I safeown_download.py <drive_file_id> <output_path> [expected_bytes]
           [interval_s=600] [max_attempts=7] [du_limit_gb=58] [journal_every=0]
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os, sys, time, subprocess
import gdown

fid, out = sys.argv[1], sys.argv[2]
expected = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "0" else None
interval = int(sys.argv[4]) if len(sys.argv) > 4 else 600
max_attempts = int(sys.argv[5]) if len(sys.argv) > 5 else 7
du_limit = float(sys.argv[6]) if len(sys.argv) > 6 else 58.0
journal_every = int(sys.argv[7]) if len(sys.argv) > 7 else 0
RUN = _AUDIT_ROOT
URL = f"https://drive.google.com/file/d/{fid}/view?usp=drivesdk"


def du_gb():
    r = subprocess.run(["du", "-s", "--block-size=1G", RUN], capture_output=True, text=True)
    return float(r.stdout.split()[0])


def journal(msg):
    if journal_every <= 0:
        return
    with open(os.path.join(RUN, "JOURNAL.md"), "a") as f:
        f.write(f"- {time.strftime('%H:%M')} [exp-G] {msg}\n")


fails_since_journal = []
for attempt in range(1, max_attempts + 1):
    d = du_gb()
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] attempt {attempt}/{max_attempts}, du={d:.0f} GB", flush=True)
    status = None
    if d >= du_limit:
        status = f"skipped (du {d:.0f} GB >= {du_limit:.0f})"
        print(status, flush=True)
    else:
        try:
            r = gdown.download(id=fid, output=out, quiet=False, use_cookies=False, resume=True,
                               retries=2, user_agent="Mozilla/5.0 (X11; Linux x86_64)")
            if r and os.path.isfile(out):
                sz = os.path.getsize(out)
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] done: {out} {sz} bytes", flush=True)
                if expected and abs(sz - expected) > 0.02 * expected:
                    print("WARNING size differs from expected", expected, flush=True)
                journal(f"Download SUCCEEDED at attempt {attempt}/{max_attempts}: {out} ({sz/1e9:.2f} GB) from {URL}.")
                sys.exit(0)
            status = f"gdown returned {r!r}"
        except Exception as e:
            status = f"error: {type(e).__name__}: {str(e).strip().splitlines()[0] if str(e).strip() else ''}"
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {status}", flush=True)
            print(str(e), flush=True)
    fails_since_journal.append(f"{attempt}@{time.strftime('%H:%M')}")
    if journal_every > 0 and len(fails_since_journal) >= journal_every and attempt < max_attempts:
        journal(f"Download attempts {', '.join(fails_since_journal)} failed/skipped (last: {status[:90]}). Loop continues.")
        fails_since_journal = []
    if attempt < max_attempts:
        time.sleep(interval)

journal(f"Download loop ENDED: all {max_attempts} attempts failed/skipped (last ones: {', '.join(fails_since_journal)}). Stopping as instructed.")
print("giving up after max attempts", flush=True)
sys.exit(2)
