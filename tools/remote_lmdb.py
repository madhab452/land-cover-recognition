"""Read a remote LMDB over HTTP range requests, without downloading the file.

Why: the BigEarthNet v2 LMDB mirror is a single 155 GB ``data.mdb``. A Kaggle
notebook has ~100 GB of disk, so downloading it always dies at ~65 % with
``EROFS``. But the patches we want are a small, known set of keys: only ~20 % of
them, and each record lives in a contiguous run of overflow pages. Walking the
B-tree and fetching just those runs moves tens of GB instead of 155 GB.

Format reference: LMDB 0.9.29 ``mdb.c``.
  page header (64-bit):   pgno u64 | pad u16 | flags u16 | lower u16 | upper u16   (16 B)
  meta page (>= 16):      magic u32 | version u32 | address u64 | mapsize u64
                          | dbs[2] | last_pg u64 | txnid u64
  db:                     pad u32 | flags u16 | depth u16
                          | branch_pages u64 | leaf_pages u64
                          | overflow_pages u64 | entries u64 | root u64      (48 B)
  node:                   lo u16 | hi u16 | flags u16 | ksize u16 | key | data
  flags:                  P_BRANCH 0x01, P_LEAF 0x02, P_OVERFLOW 0x04, P_META 0x08,
                          F_BIGDATA 0x01 (leaf value is a pgno of an overflow run)
"""

from __future__ import annotations

import struct
import threading
import time
from collections import OrderedDict
from typing import Iterable

import requests

PAGEHDRSZ = 16
P_BRANCH = 0x01
P_LEAF = 0x02
P_OVERFLOW = 0x04
P_META = 0x08
F_BIGDATA = 0x01
NODESIZE = 8


class RemoteLMDBError(RuntimeError):
    pass


class RemoteLMDB:
    """Random access to an LMDB data file served over HTTP range requests."""

    def __init__(
        self,
        url: str,
        session: requests.Session | None = None,
        retries: int = 6,
        timeout: tuple[float, float] = (30.0, 180.0),
        cache_pages: int = 24_000,
    ):
        self.url = url
        self.session = session or requests.Session()
        self.retries = retries
        self.timeout = timeout
        self.cache_pages = cache_pages
        self.fetcher = None
        self._cache: OrderedDict[int, bytes] = OrderedDict()
        self._lock = threading.Lock()
        self.bytes_fetched = 0
        self.requests_made = 0

        self.size = self._remote_size()
        head = self._range(0, 2 * 4096)
        meta = self._parse_meta(head)
        self.page_size = meta["page_size"]
        self.root = meta["root"]
        self.depth = meta["depth"]
        self.entries = meta["entries"]
        self.overflow_pages = meta["overflow_pages"]
        self.txnid = meta["txnid"]
        self._cache_page(0, head[0 : self.page_size])
        self._cache_page(1, head[self.page_size : 2 * self.page_size])

        if 2 * self.page_size != 2 * 4096:
            # page size was not 4096: re-read the meta pages at the right stride
            head = self._range(0, 2 * self.page_size)
            self._cache_page(0, head[: self.page_size])
            self._cache_page(1, head[self.page_size :])

    # ------------------------------------------------------------------ io
    def _remote_size(self) -> int:
        with self.session.get(
            self.url, headers={"Range": "bytes=0-0"}, timeout=self.timeout, stream=True
        ) as r:
            r.raise_for_status()
            content_range = r.headers.get("content-range", "")
        if "/" not in content_range:
            raise RemoteLMDBError(f"server did not report a size: {content_range!r}")
        return int(content_range.rsplit("/", 1)[1])

    def _range(self, start: int, end: int) -> bytes:
        """Inclusive byte range [start, end]."""
        end = min(end, self.size - 1)
        if self.fetcher is not None:
            return self.fetcher(start, end)
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                r = self.session.get(
                    self.url,
                    headers={"Range": f"bytes={start}-{end}"},
                    timeout=self.timeout,
                )
                if r.status_code != 206:
                    raise RemoteLMDBError(f"range not honoured: HTTP {r.status_code}")
                payload = r.content
                want = end - start + 1
                if len(payload) != want:
                    raise RemoteLMDBError(f"short range: {len(payload)} of {want} bytes")
                with self._lock:
                    self.bytes_fetched += len(payload)
                    self.requests_made += 1
                return payload
            except Exception as exc:  # network hiccup
                last_error = exc
                time.sleep(min(20.0, 1.5 * (attempt + 1)))
        raise RemoteLMDBError(f"range request failed after {self.retries} tries: {last_error}")

    def _cache_page(self, pgno: int, data: bytes) -> None:
        with self._lock:
            self._cache[pgno] = data
            self._cache.move_to_end(pgno)
            while len(self._cache) > self.cache_pages:
                self._cache.popitem(last=False)

    def page(self, pgno: int) -> bytes:
        with self._lock:
            hit = self._cache.get(pgno)
            if hit is not None:
                self._cache.move_to_end(pgno)
                return hit
        start = pgno * self.page_size
        data = self._range(start, start + self.page_size - 1)
        self._cache_page(pgno, data)
        return data

    # -------------------------------------------------------------- parsing
    def _parse_meta(self, head: bytes) -> dict:
        best = None
        for offset in (0, 4096):
            magic, version = struct.unpack_from("<II", head, offset + PAGEHDRSZ)
            if magic != 0xBEEFC0DE:
                raise RemoteLMDBError(f"bad LMDB magic at page {offset // 4096}: 0x{magic:08x}")
            mapsize, = struct.unpack_from("<Q", head, offset + PAGEHDRSZ + 16)
            db_off = offset + PAGEHDRSZ + 24
            free_db = self._parse_db(head, db_off)
            main_db = self._parse_db(head, db_off + 48)
            last_pg, txnid = struct.unpack_from("<QQ", head, db_off + 96)
            meta = {
                "version": version,
                "mapsize": mapsize,
                "page_size": free_db["pad"],
                "flags": free_db["flags"],
                "free_pages": free_db["entries"],
                "depth": main_db["depth"],
                "branch_pages": main_db["branch_pages"],
                "leaf_pages": main_db["leaf_pages"],
                "overflow_pages": main_db["overflow_pages"],
                "entries": main_db["entries"],
                "root": main_db["root"],
                "last_pg": last_pg,
                "txnid": txnid,
            }
            if best is None or meta["txnid"] > best["txnid"]:
                best = meta
        assert best is not None
        if not 1024 <= best["page_size"] <= 65536:
            raise RemoteLMDBError(f"implausible page size {best['page_size']}")
        return best

    @staticmethod
    def _parse_db(buf: bytes, offset: int) -> dict:
        pad, flags, depth = struct.unpack_from("<IHH", buf, offset)
        branch, leaf, overflow, entries, root = struct.unpack_from("<QQQQQ", buf, offset + 8)
        return {
            "pad": pad,
            "flags": flags,
            "depth": depth,
            "branch_pages": branch,
            "leaf_pages": leaf,
            "overflow_pages": overflow,
            "entries": entries,
            "root": root,
        }

    def _nodes(self, page: bytes):
        """Yield (key, mn_flags, lo_hi, key_offset) for every node on a page.

        Branch pages store the child page number in the node header
        (``lo | hi << 16 | flags << 32``), not in a data area; leaf pages store
        ``lo | hi << 16`` as the value size and put the value after the key.
        """
        pgno, pad, flags, lower, upper = struct.unpack_from("<QHHHH", page, 0)
        nkeys = (lower - PAGEHDRSZ) >> 1
        for i in range(nkeys):
            ptr, = struct.unpack_from("<H", page, PAGEHDRSZ + 2 * i)
            lo, hi, nflags, ksize = struct.unpack_from("<HHHH", page, ptr)
            key = page[ptr + NODESIZE : ptr + NODESIZE + ksize]
            yield key, nflags, lo | (hi << 16), ptr + NODESIZE + ksize

    # ---------------------------------------------------------------- reads
    def get(self, key: str | bytes) -> bytes | None:
        if isinstance(key, str):
            key = key.encode()
        pgno = self.root
        for _ in range(self.depth + 1):
            page = self.page(pgno)
            pgno_here, pad, flags, lower, upper = struct.unpack_from("<QHHHH", page, 0)
            nodes = list(self._nodes(page))
            if not nodes:
                return None
            if flags & P_BRANCH:
                child = None
                for nkey, nflags, lo_hi, _ in nodes:
                    if nkey <= key:
                        child = lo_hi | (nflags << 32)
                    else:
                        break
                if child is None:
                    return None
                pgno = child
                continue
            if flags & P_LEAF:
                for nkey, nflags, dsize, data_off in nodes:
                    if nkey == key:
                        if nflags & F_BIGDATA:
                            value_pgno = struct.unpack_from("<Q", page, data_off)[0]
                            return self._read_overflow(value_pgno, dsize)
                        return page[data_off : data_off + dsize]
                return None
            raise RemoteLMDBError(f"unexpected page flags 0x{flags:02x} at pgno {pgno}")
        raise RemoteLMDBError("tree deeper than its recorded depth")

    def _read_overflow(self, pgno: int, size: int) -> bytes:
        """Read a value stored on overflow pages.

        LMDB writes an overflow run as one contiguous blob: a single page
        header followed by ``mp_pages * psize - 16`` bytes of payload. The
        following "pages" have no headers of their own (mdb_page_flush writes
        ``psize * mp_pages`` bytes straight from the in-memory buffer), so one
        range request fetches the whole value.
        """
        n_pages = (size + PAGEHDRSZ + self.page_size - 1) // self.page_size
        start = pgno * self.page_size
        blob = self._range(start, start + n_pages * self.page_size - 1)
        own, = struct.unpack_from("<Q", blob, 0)
        if own != pgno:
            raise RemoteLMDBError(f"overflow page mismatch: expected {pgno}, header says {own}")
        return blob[PAGEHDRSZ : PAGEHDRSZ + size]

    def locate(self, key: str | bytes) -> tuple[int, int] | None:
        """Descend the tree for ``key`` and return ``(overflow_pgno, size)``.

        Only pages on the path are needed, and they stay cached, so locating
        100 k keys costs a few thousand leaf reads rather than a full walk.
        """
        if isinstance(key, str):
            key = key.encode()
        pgno = self.root
        for _ in range(self.depth + 4):
            page = self.page(pgno)
            _, _, flags, _, _ = struct.unpack_from("<QHHHH", page, 0)
            nodes = list(self._nodes(page))
            if not nodes:
                return None
            if flags & P_BRANCH:
                child = None
                for nkey, nflags, lo_hi, _ in nodes:
                    if nkey <= key:
                        child = lo_hi | (nflags << 32)
                    else:
                        break
                if child is None:
                    return None
                pgno = child
                continue
            if flags & P_LEAF:
                for nkey, nflags, dsize, data_off in nodes:
                    if nkey == key:
                        if not (nflags & F_BIGDATA):
                            return None
                        value_pgno, = struct.unpack_from("<Q", page, data_off)
                        return value_pgno, dsize
                return None
            raise RemoteLMDBError(f"unexpected page flags 0x{flags:02x} at pgno {pgno}")
        return None

    def read_overflow_pages(self, http, pgno: int, size: int) -> bytes:
        """Fetch one value's overflow run through an external HTTP client."""
        n_pages = (size + PAGEHDRSZ + self.page_size - 1) // self.page_size
        start = pgno * self.page_size
        blob = http.range(start, start + n_pages * self.page_size - 1)
        own, = struct.unpack_from("<Q", blob, 0)
        if own != pgno:
            raise RemoteLMDBError(f"overflow page mismatch: expected {pgno}, header says {own}")
        return blob[PAGEHDRSZ : PAGEHDRSZ + size]

    def iter_leaf_values(self):
        """Yield ``(key, overflow_pgno, size)`` for every cached leaf page.

        Much faster than 100 k individual descents: one pass over ~18 k pages
        also parses each node only once. Requires the tree to be cached.
        """
        for page in list(self._cache.values()):
            _, _, flags, _, _ = struct.unpack_from("<QHHHH", page, 0)
            if not (flags & P_LEAF):
                continue
            for key, nflags, dsize, data_off in self._nodes(page):
                if nflags & F_BIGDATA:
                    pgno, = struct.unpack_from("<Q", page, data_off)
                    yield key, pgno, dsize
                else:
                    yield key, None, dsize

    def prefetch_tree(self, http, workers: int = 32, max_span_pages: int = 64,
                      gap_pages: int = 4, progress=None) -> dict:
        """Fetch every branch and leaf page, using merged range requests.

        A page-by-page walk costs one round trip per page (18 k on this file,
        ~70 min at 220 ms each). Merging neighbours into runs of <= 64 pages
        turns that into ~300 requests.
        """
        from concurrent.futures import ThreadPoolExecutor

        frontier = [self.root]
        seen: set[int] = set()
        pages = branch = leaf = 0
        started = time.time()

        while frontier:
            pgnos = sorted({p for p in frontier if p not in seen})
            if not pgnos:
                break
            seen.update(pgnos)
            runs: list[tuple[int, int]] = []
            start = prev = pgnos[0]
            for p in pgnos[1:]:
                if p - prev <= gap_pages and p - start < max_span_pages:
                    prev = p
                else:
                    runs.append((start, prev))
                    start = prev = p
            runs.append((start, prev))

            def fetch_run(run: tuple[int, int]) -> None:
                a, b = run
                blob = http.range(a * self.page_size, (b + 1) * self.page_size - 1)
                for i in range(b - a + 1):
                    self._cache_page(a + i, blob[i * self.page_size:(i + 1) * self.page_size])

            with ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(fetch_run, runs))
            pages += len(pgnos)

            nxt: list[int] = []
            for pg in pgnos:
                page = self._cache.get(pg)
                if page is None:
                    continue
                _, _, flags, _, _ = struct.unpack_from("<QHHHH", page, 0)
                if flags & P_BRANCH:
                    branch += 1
                    for _, nflags, lo_hi, _ in self._nodes(page):
                        child = lo_hi | (nflags << 32)
                        if child not in seen:
                            nxt.append(child)
                elif flags & P_LEAF:
                    leaf += 1
            frontier = nxt
            if progress:
                progress(pages, branch, leaf, len(runs))

        return {
            "pages": pages,
            "branch_pages": branch,
            "leaf_pages": leaf,
            "seconds": round(time.time() - started, 1),
            "cached": len(self._cache),
        }

    # ------------------------------------------------------------- traversal
    def load_tree(self, workers: int = 8, progress=None) -> dict:
        """Fetch every branch and leaf page into the cache (a few tens of MB)."""
        from concurrent.futures import ThreadPoolExecutor

        branch, leaf = 0, 0
        frontier = [self.root]
        fetched = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            while frontier:
                pages = list(pool.map(self.page, frontier))
                frontier = []
                for page in pages:
                    fetched += 1
                    pgno_here, pad, flags, lower, upper = struct.unpack_from("<QHHHH", page, 0)
                    nodes = list(self._nodes(page))
                    if flags & P_BRANCH:
                        branch += 1
                        for _, nflags, lo_hi, _ in nodes:
                            child = lo_hi | (nflags << 32)
                            with self._lock:
                                known = child in self._cache
                            if not known:
                                frontier.append(child)
                    elif flags & P_LEAF:
                        leaf += 1
                if progress:
                    progress(fetched, branch, leaf)
        return {"pages_in_cache": len(self._cache), "branch_pages": branch, "leaf_pages": leaf}

    def stats(self) -> dict:
        return {
            "file_bytes": self.size,
            "page_size": self.page_size,
            "depth": self.depth,
            "entries": self.entries,
            "tree_bytes": len(self._cache) * self.page_size,
            "bytes_fetched": self.bytes_fetched,
            "requests": self.requests_made,
        }
