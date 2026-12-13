"""Minimal UE .locres reader/writer (versions 0-3)."""
import struct, sys, json

MAGIC = bytes.fromhex("0E147475674A03FC4A15909DC3377F1B")


def crc32_ue(s: str) -> int:
    """UE FCrc::StrCrc32 (used for key hashes in locres v2+)."""
    import zlib
    # StrCrc32: crc over each TCHAR as 4 bytes (little-endian uint32) - UE5 uses StrCrc32 on TCHAR (UTF-16) widened.
    crc = 0xFFFFFFFF
    tbl = _tbl()
    for ch in s:
        c = ord(ch)
        for _ in range(4):
            crc = (crc >> 8) ^ tbl[(crc ^ c) & 0xFF]
            c >>= 8
    return (~crc) & 0xFFFFFFFF


_T = None
def _tbl():
    global _T
    if _T is None:
        _T = []
        for i in range(256):
            c = i
            for _ in range(8):
                c = (c >> 1) ^ 0xEDB88320 if c & 1 else c >> 1
            _T.append(c)
    return _T


HASHES = {}


class R:
    def __init__(s, b): s.b, s.p = b, 0
    def u8(s): v = s.b[s.p]; s.p += 1; return v
    def i32(s): v = struct.unpack_from("<i", s.b, s.p)[0]; s.p += 4; return v
    def u32(s): v = struct.unpack_from("<I", s.b, s.p)[0]; s.p += 4; return v
    def i64(s): v = struct.unpack_from("<q", s.b, s.p)[0]; s.p += 8; return v
    def fstr(s):
        n = s.i32()
        if n == 0: return ""
        if n < 0:
            n = -n; v = s.b[s.p:s.p + 2 * n].decode("utf-16-le"); s.p += 2 * n
        else:
            v = s.b[s.p:s.p + n].decode("latin-1"); s.p += n
        return v[:-1]


def read(path):
    b = open(path, "rb").read(); r = R(b)
    if b[:16] != MAGIC: raise ValueError("legacy locres v0 not supported")
    r.p = 16; ver = r.u8()
    arr_off = r.i64()
    sp = r.p; r.p = arr_off
    cnt = r.i32(); strings = []
    for _ in range(cnt):
        strings.append(r.fstr())
        if ver >= 2: r.i32()
    r.p = sp
    if ver >= 3: r.u32()
    ns_cnt = r.u32(); data = []  # list of (ns, key, srchash, text)
    for _ in range(ns_cnt):
        nh = r.u32() if ver >= 2 else 0
        ns = r.fstr(); HASHES[ns] = nh; kc = r.u32()
        for _ in range(kc):
            kh = r.u32() if ver >= 2 else 0
            key = r.fstr(); HASHES[(ns, key)] = kh; sh = r.u32(); idx = r.i32()
            data.append([ns, key, sh, strings[idx]])
    return ver, data


def wfstr(out, s):
    if s == "":
        out += struct.pack("<i", 0); return
    try:
        e = (s + "\0").encode("ascii"); out += struct.pack("<i", len(e)) + e
    except UnicodeEncodeError:
        e = (s + "\0").encode("utf-16-le"); out += struct.pack("<i", -(len(e) // 2)) + e


def write(path, data, ver=3):
    strings, sidx, refs = [], {}, []
    for _, _, _, t in data:
        if t not in sidx: sidx[t] = len(strings); strings.append(t); refs.append(0)
        refs[sidx[t]] += 1
    nss = {}
    for ns, k, sh, t in data: nss.setdefault(ns, []).append((k, sh, sidx[t]))
    out = bytearray(MAGIC) + bytes([ver]) + b"\0" * 8
    if ver >= 3: out += struct.pack("<I", len(data))
    out += struct.pack("<I", len(nss))
    for ns, keys in nss.items():
        if ver >= 2: out += struct.pack("<I", HASHES.get(ns, crc32_ue(ns)))
        wfstr(out, ns); out += struct.pack("<I", len(keys))
        for k, sh, i in keys:
            if ver >= 2: out += struct.pack("<I", HASHES.get((ns, k), crc32_ue(k)))
            wfstr(out, k); out += struct.pack("<Ii", sh, i)
    off = len(out); struct.pack_into("<q", out, 17, off)
    out += struct.pack("<i", len(strings))
    for s, rc in zip(strings, refs):
        wfstr(out, s)
        if ver >= 2: out += struct.pack("<i", rc)
    open(path, "wb").write(out)


if __name__ == "__main__":
    ver, d = read(sys.argv[1])
    print("version", ver, "entries", len(d))
    if len(sys.argv) > 2:
        json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
