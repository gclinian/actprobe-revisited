"""[exp-lw] (copy of wm_c3_fetch_wheels.py for cp310) Multi-connection (HTTP range) download of large PyPI wheels, sha256-verified against PyPI's JSON API.
PyPI gives ~0.6 MB/s per connection here; uv opens one connection per file.
usage: python wm_lw_fetch_wheels.py OUTDIR name==version [name==version ...]
"""
import hashlib
import json
import os
import re
import sys
import threading
import urllib.request

UA = {"User-Agent": "pip-like-downloader"}
CHUNK = 16 * 2**20


def pick(name, version):
    with urllib.request.urlopen(urllib.request.Request(f"https://pypi.org/pypi/{name}/{version}/json", headers=UA)) as r:
        d = json.load(r)
    cands = []
    for u in d["urls"]:
        fn = u["filename"]
        if not fn.endswith(".whl"):
            continue
        tags = fn[:-4].split("-")
        py, abi, plat = tags[-3], tags[-2], tags[-1]
        if not (("x86_64" in plat and "manylinux" in plat) or plat == "any"):
            continue
        if not (py in ("py3", "cp310") or "cp310" in py or py.startswith("py3")):
            continue
        build = int(re.match(r"\d+", tags[2]).group()) if len(tags) == 6 else 0
        cands.append((build, fn, u["url"], u["digests"]["sha256"], u["size"]))
    if not cands:
        raise SystemExit(f"no wheel for {name}=={version}")
    return sorted(cands)[-1]


def fetch(url, path, size):
    parts = [(s, min(s + CHUNK, size) - 1) for s in range(0, size, CHUNK)]
    with open(path + ".part", "wb") as f:
        f.truncate(size)
    lock = threading.Lock()
    idx = [0]

    def worker():
        while True:
            with lock:
                if idx[0] >= len(parts):
                    return
                a, b = parts[idx[0]]
                idx[0] += 1
            for attempt in range(5):
                try:
                    req = urllib.request.Request(url, headers={**UA, "Range": f"bytes={a}-{b}"})
                    with urllib.request.urlopen(req, timeout=120) as r:
                        data = r.read()
                    if len(data) != b - a + 1:
                        raise IOError("short read")
                    with lock:
                        with open(path + ".part", "r+b") as f:
                            f.seek(a)
                            f.write(data)
                    break
                except Exception as e:  # retry
                    print("retry", os.path.basename(path), a, e, flush=True)
            else:
                raise SystemExit(f"failed range {a}-{b} of {url}")

    ts = [threading.Thread(target=worker) for _ in range(8)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    jobs = []
    for spec in sys.argv[2:]:
        name, version = spec.split("==")
        build, fn, url, sha, size = pick(name, version)
        jobs.append((fn, url, sha, size))
        print("plan", fn, size, flush=True)

    def run(job):
        fn, url, sha, size = job
        path = os.path.join(out, fn)
        if os.path.exists(path):
            print("exists", fn, flush=True)
            return
        fetch(url, path, size)
        h = hashlib.sha256(open(path + ".part", "rb").read()).hexdigest()
        if h != sha:
            print("SHA MISMATCH", fn, h, sha, flush=True)
            return
        os.replace(path + ".part", path)
        print("ok", fn, flush=True)

    ts = [threading.Thread(target=run, args=(j,)) for j in jobs]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


if __name__ == "__main__":
    main()
