"""Replace the first N video frames of a video-only CRI USM with frames from a new IVF.
usage: python -I usm_splice.py orig.usm head.ivf out.usm
Keyframe structure of head.ivf must match (keyframe at frame N in the original).
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usm, utf

orig, headivf, out = sys.argv[1:4]
d = open(orig, 'rb').read()
h = open(headivf, 'rb').read()

def ivf_frames(buf):
    p = 32; fr = []
    while p < len(buf):
        n, pts = struct.unpack('<IQ', buf[p:p + 12]); fr.append(buf[p + 12:p + 12 + n]); p += 12 + n
    return buf[:32], fr

chunks = list(usm.chunks(d))
data_idx = [k for k, (i, s, t, p, raw) in enumerate(chunks) if s == b'@SFV' and t == 0]
# original payloads -> split into (ivf header?) + frame header + frame
orig_payloads = [chunks[k][3] for k in data_idx]
ivf_hdr = bytearray(orig_payloads[0][:32])
assert ivf_hdr[:4] == b'DKIF'
newhdr, newframes = ivf_frames(h)
NW, NH = struct.unpack('<HH', newhdr[12:16])
OW, OH = struct.unpack('<HH', ivf_hdr[12:16])
ivf_hdr[12:16] = newhdr[12:16]  # new picture size (frame count/timebase stay original)
ivf_hdr = bytes(ivf_hdr)
if (NW, NH) != (OW, OH):
    assert len(newframes) == len(orig_payloads), 'resolution change needs all frames replaced'
N = len(newframes)
print('replacing', N, 'of', len(orig_payloads), 'frames')

payloads = []
for k, p in enumerate(orig_payloads):
    if k >= N:
        payloads.append(p); continue
    body = p[32:] if k == 0 else p
    n, pts = struct.unpack('<IQ', body[:12])
    newp = struct.pack('<IQ', len(newframes[k]), pts) + newframes[k]
    payloads.append((ivf_hdr + newp) if k == 0 else newp)

outb = bytearray(); frame_off = []; dk = 0; maxchunk = 0
for k, (i, s, t, p, raw) in enumerate(chunks):
    if s == b'@SFV' and t == 0:
        pl = payloads[dk]; dk += 1
        hdr = bytearray(raw[:8 + raw[9]])
        pad = (-(len(hdr) + len(pl))) % 32
        hdr[4:8] = struct.pack('>I', len(hdr) - 8 + len(pl) + pad)
        hdr[10:12] = struct.pack('>H', pad)
        frame_off.append(len(outb))
        c = bytes(hdr) + pl + b'\0' * pad
        maxchunk = max(maxchunk, len(c)); outb += c
    else:
        outb += raw

ivfsize = sum(len(p) for p in payloads)
maxpl = max(len(p) for p in payloads)
# patch headers (all header chunks precede the data, so offsets are unchanged)
for i, s, t, p, raw in chunks:
    if t == 0 and s != b'CRID': continue
    base = i + 8 + d[i + 9]
    if d[base:base + 4] != b'@UTF': continue
    name, rows = utf.parse(outb, base)
    if name == 'CRIUSF_DIR_STREAM':
        dur = None
        utf.patch(outb, rows[0]['filesize'], len(outb))
        utf.patch(outb, rows[1]['filesize'], ivfsize)
        for r in rows:
            utf.patch(outb, r['avbps'], int(r['avbps'][0] * ivfsize / rows[1]['filesize'][0]))
        if maxpl > rows[1]['minbuf'][0]:
            delta = maxpl - rows[1]['minbuf'][0]
            utf.patch(outb, rows[1]['minbuf'], maxpl)
            utf.patch(outb, rows[0]['minbuf'], rows[0]['minbuf'][0] + delta)
    elif name == 'VIDEO_HDRINFO':
        for k, v in (('width', NW), ('height', NH), ('mat_width', NW), ('mat_height', NH), ('disp_width', NW), ('disp_height', NH)):
            if rows[0][k][1] is not None: utf.patch(outb, rows[0][k], v)
        if maxchunk > rows[0]['ixsize'][0]:
            utf.patch(outb, rows[0]['ixsize'], maxchunk)
    elif name == 'VIDEO_SEEKINFO':
        for r in rows:
            utf.patch(outb, r['ofs_byte'], frame_off[r['ofs_frmid'][0]])
open(out, 'wb').write(outb)
print('written', out, len(outb), 'bytes; max chunk', maxchunk, 'max payload', maxpl)
