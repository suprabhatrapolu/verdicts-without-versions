"""Section 3.2: extract individual claims' knowledge-store files from the AVeriTeC shared-task
zip on Hugging Face using HTTP range requests (no full download)."""
import io, sys, os, zipfile, urllib.request

URL = 'https://huggingface.co/chenxwh/AVeriTeC/resolve/main/data_store/knowledge_store/train/train_2000_3067.zip'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw', 'knowledge_store')
os.makedirs(OUT, exist_ok=True)


def resolve(url):
    req = urllib.request.Request(url, method='HEAD')
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.geturl(), int(r.headers['Content-Length'])


class HTTPRangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.size = resolve(url)
        self.pos = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        if whence == 0:
            self.pos = off
        elif whence == 1:
            self.pos += off
        else:
            self.pos = self.size + off
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b''
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={'Range': f'bytes={self.pos}-{end}'})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                break
            except Exception:
                if attempt == 3:
                    raise
        self.pos += len(data)
        return data

    def readinto(self, b):
        data = self.read(len(b))
        b[:len(data)] = data
        return len(data)


f = io.BufferedReader(HTTPRangeFile(URL), buffer_size=1 << 20)
z = zipfile.ZipFile(f)
names = z.namelist()
print('members', len(names), names[:5])
wanted = sys.argv[1:]
for w in wanted:
    cands = [n for n in names if os.path.basename(n).split('.')[0] == w]
    for n in cands:
        info = z.getinfo(n)
        print('extract', n, info.file_size, info.compress_size, flush=True)
        with z.open(n) as src, open(os.path.join(OUT, os.path.basename(n)), 'wb') as dst:
            while True:
                chunk = src.read(1 << 20)
                if not chunk:
                    break
                dst.write(chunk)
