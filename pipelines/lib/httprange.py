"""A read-only, seekable file over HTTP range requests (for reading members of a remote zip). From the legacy
VIIRS-like package (inputs/cheng_monthly/httprange.py), unchanged but for the user agent.

figshare's download links redirect to a signed storage URL that expires; the URL is resolved again
when a request is refused. Reads are served from a 16 MB read-ahead buffer.
"""
import io
import time
import urllib.error
import urllib.request

UA = {'User-Agent': 'ntl4bolivia-provenance/2.1'}


class HTTPRangeFile(io.RawIOBase):
    def __init__(self, url: str, block: int = 16 << 20):
        self.url, self.block, self.pos = url, block, 0
        self._resolve()
        self.buf_start, self.buf = 0, b''

    def _resolve(self):
        req = urllib.request.Request(self.url, headers={**UA, 'Range': 'bytes=0-0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            self.final = r.geturl()
            self.size = int(r.headers['Content-Range'].split('/')[-1])

    def _get(self, a: int, b: int) -> bytes:
        for attempt in range(6):
            try:
                req = urllib.request.Request(self.final, headers={**UA, 'Range': f'bytes={a}-{b - 1}'})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                if len(data) != b - a:
                    raise IOError(f'short read {len(data)} of {b - a}')
                return data
            except (urllib.error.HTTPError, urllib.error.URLError, IOError, TimeoutError) as e:
                if attempt == 5:
                    raise
                time.sleep(2 * (attempt + 1))
                if isinstance(e, urllib.error.HTTPError) and e.code in (400, 403):
                    self._resolve()
        raise RuntimeError('unreachable')

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        out = bytearray()
        while n > 0:
            if not (self.buf_start <= self.pos < self.buf_start + len(self.buf)):
                a = self.pos
                b = min(self.size, a + max(self.block, n if n < (64 << 20) else self.block))
                self.buf_start, self.buf = a, self._get(a, b)
            i = self.pos - self.buf_start
            chunk = self.buf[i:i + n]
            out += chunk; self.pos += len(chunk); n -= len(chunk)
        return bytes(out)

    def readinto(self, b):
        data = self.read(len(b)); b[:len(data)] = data
        return len(data)
