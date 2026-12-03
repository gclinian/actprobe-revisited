"""[exp-audit] List zip members of robocasa/robocasa-assets (rev pinned) via HTTP Range reads of the central directory only.
usage: python -I audit_r01_ziplist.py OUTDIR
Writes OUTDIR/<zip>.tsv (member<TAB>size) for wm_cp_check_asset_coverage.py. Reads only EOCD + central directory."""
import struct, sys, os, urllib.request
REV = "1b92c3d02ca4354984fec961357db0bff7b32166"
ZIPS = ["fixtures.zip", "textures.zip", "generative_textures.zip", "objaverse.zip", "aigen_objs.zip"]
UA = {"User-Agent": "generic-audit-client"}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)

def rng(url, a, b):
    req = urllib.request.Request(url, headers={**UA, "Range": f"bytes={a}-{b}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def size(url):
    req = urllib.request.Request(url, method="HEAD", headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Length"])

for z in ZIPS:
    url = f"https://huggingface.co/datasets/robocasa/robocasa-assets/resolve/{REV}/{z}"
    n = size(url)
    tail = rng(url, max(0, n - 70000), n - 1)
    i = tail.rfind(b"PK\x05\x06")
    cd_size, cd_off = struct.unpack("<II", tail[i + 12:i + 20])
    total = struct.unpack("<H", tail[i + 10:i + 12])[0]
    j = tail.rfind(b"PK\x06\x06")  # zip64 EOCD
    if j >= 0:
        total, cd_size, cd_off = struct.unpack("<QQQ", tail[j + 32:j + 56])
    cd = rng(url, cd_off, cd_off + cd_size - 1)
    p = 0; names = []
    while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
        csz, usz = struct.unpack("<II", cd[p + 20:p + 28])
        fl, el, cl = struct.unpack("<HHH", cd[p + 28:p + 34])
        names.append((cd[p + 46:p + 46 + fl].decode("utf-8", "replace"), usz))
        p += 46 + fl + el + cl
    with open(os.path.join(out, z.replace(".zip", ".tsv")), "w") as f:
        for nm, us in names:
            f.write(f"{nm}\t{us}\n")
    print(z, n, "members", len(names), "eocd_total", total)
