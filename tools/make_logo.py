# -*- coding: utf-8 -*-
"""无 PIL 环境下的极简 PNG 读写：把无界音乐 logo 转成「白色线条 + 透明背景」。"""
import struct, zlib, os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    idat = b''
    w = h = bd = ct = None
    while pos < len(d):
        ln = struct.unpack('>I', d[pos:pos + 4])[0]
        typ = d[pos + 4:pos + 8]
        body = d[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT':
            idat += body
        pos += 12 + ln
    raw = zlib.decompress(idat)
    ch = 4 if ct == 6 else 3
    stride = w * ch
    out = bytearray(w * h * 4)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        for x in range(w):
            r, g, bl = line[x * ch], line[x * ch + 1], line[x * ch + 2]
            al = line[x * ch + 3] if ch == 4 else 255
            o = (y * w + x) * 4
            out[o], out[o + 1], out[o + 2], out[o + 3] = r, g, bl, al
        prev = line
    return w, h, bytes(out)


def write_png(path, w, h, rgba):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgba[y * w * 4:(y + 1) * w * 4]
    def chunk(t, b):
        return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                           + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def main():
    src = os.path.join(W, 'assets', 'avatar.png')
    w, h, px = read_png(src)
    # 采样四角，判断底色
    corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    for cx, cy in corners:
        o = (cy * w + cx) * 4
        print('corner', (cx, cy), tuple(px[o:o + 4]))

    out = bytearray(len(px))
    for i in range(0, len(px), 4):
        r, g, b, a = px[i], px[i + 1], px[i + 2], px[i + 3]
        lum = (r * 299 + g * 587 + b * 114) // 1000
        alpha = 255 - lum                      # 白底 → 0，黑线 → 255
        alpha = alpha * a // 255                # 叠加原 alpha
        out[i], out[i + 1], out[i + 2], out[i + 3] = 255, 255, 255, alpha

    # 裁掉四周留白，让 logo 在页面上更饱满
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            if out[(y * w + x) * 4 + 3] > 16:
                minx = min(minx, x)
                maxx = max(maxx, x)
                miny = min(miny, y)
                maxy = max(maxy, y)
    pad = 8
    minx, miny = max(0, minx - pad), max(0, miny - pad)
    maxx, maxy = min(w - 1, maxx + pad), min(h - 1, maxy + pad)
    cw, chh = maxx - minx + 1, maxy - miny + 1
    crop = bytearray(cw * chh * 4)
    for y in range(chh):
        src_off = ((miny + y) * w + minx) * 4
        crop[y * cw * 4:(y + 1) * cw * 4] = out[src_off:src_off + cw * 4]

    dst = os.path.join(W, 'assets', 'logo.png')
    write_png(dst, cw, chh, bytes(crop))
    print('wrote', dst, os.path.getsize(dst), 'bytes', cw, 'x', chh)


if __name__ == '__main__':
    main()
