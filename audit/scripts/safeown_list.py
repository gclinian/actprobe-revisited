"""List members of an (untrusted) SAFE rollout zip without extracting it.
Usage: python -I safeown_list.py <zip> <out_tsv>
Writes a TSV with name, compressed size, uncompressed size; prints a summary by directory and extension."""
import sys, zipfile, collections, os
zp, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(zp)
infos = z.infolist()
by = collections.defaultdict(lambda: [0, 0, 0])
with open(out, "w") as f:
    f.write("name\tcompress_size\tfile_size\n")
    for i in infos:
        f.write(f"{i.filename}\t{i.compress_size}\t{i.file_size}\n")
        d = os.path.dirname(i.filename)
        base = os.path.basename(i.filename)
        ext = base.split(".", 1)[1] if "." in base else ("<dir>" if i.is_dir() else "<noext>")
        if base.endswith("meta.pkl"): ext = "*meta.pkl"
        k = (d, ext)
        by[k][0] += 1; by[k][1] += i.compress_size; by[k][2] += i.file_size
print(f"members: {len(infos)}  total uncompressed {sum(i.file_size for i in infos)/1e9:.2f} GB  compressed {sum(i.compress_size for i in infos)/1e9:.2f} GB")
for (d, ext), (n, c, u) in sorted(by.items()):
    print(f"{d}\t{ext}\tn={n}\tcomp={c/1e9:.3f}GB\tuncomp={u/1e9:.3f}GB")
print("first 15 names:"); [print("  ", i.filename, i.file_size) for i in infos[:15]]
print("last 5 names:"); [print("  ", i.filename, i.file_size) for i in infos[-5:]]
# check for suspicious paths
bad = [i.filename for i in infos if i.filename.startswith("/") or ".." in i.filename.split("/")]
print("suspicious paths:", bad[:10], len(bad))
