"""List the members of a remote zip via HTTP Range requests (reads only the central directory, not the data).
usage: python -I wm_cp_remote_zip_list.py URL OUT.tsv"""
import io, sys, urllib.request, zipfile

class HTTPRangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req) as r:
            self.size = int(r.headers["Content-Length"])
            self.url = r.url  # follow redirect once
        self.pos = 0
        self.nbytes = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b""
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req) as r:
            data = r.read()
        self.pos += len(data); self.nbytes += len(data)
        return data
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)

url, out = sys.argv[1], sys.argv[2]
f = HTTPRangeFile(url)
z = zipfile.ZipFile(io.BufferedReader(f, buffer_size=1 << 20))
with open(out, "w") as fo:
    for i in z.infolist():
        fo.write(f"{i.filename}\t{i.file_size}\t{i.CRC:08x}\t{'%04d-%02d-%02d %02d:%02d' % i.date_time[:5]}\n")
print(f"{url}: {len(z.infolist())} members, archive {f.size} B, fetched {f.nbytes} B", file=sys.stderr)
