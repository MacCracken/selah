"""The example program docs/examples/png_to_ico.cyr builds, runs, and its icons hold what went in.

Usage, from the repo root (after `cyrius deps`, which vendors lib/):
    python3 -I scripts/check_ico_example.py .

It writes PNG files of its own, has the program make an icon of them, and reads the icon back with the code below,
which shares nothing with selah or chitra:
1. the directory, field by field against the format: an icon, its count, each side with 256 as 0, no colours, one plane,
   32 bits per pixel, and every size and offset exact, the pictures one after another up to the end of the file;
2. each picture: a whole PNG of 8-bit RGBA with right checksums, equal to its source pixel for pixel, the colours under
   transparent pixels too.
Then it gives the program what it must refuse. Exit 1 on any failure. Stdlib only.
"""
import struct
import subprocess
import sys
import zlib
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png_write(w, h, rgba):
    """An 8-bit RGBA PNG with every row unfiltered."""
    rows = b"".join(b"\0" + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))
    return (PNG_MAGIC + png_chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + png_chunk(b"IDAT", zlib.compress(rows)) + png_chunk(b"IEND", b""))


def png_read(data):
    """(w, h, pixels) of an 8-bit RGBA PNG that is not interlaced and ends where `data` does."""
    assert data[:8] == PNG_MAGIC, "a picture is no PNG"
    pos, idat, head, ended = 8, b"", None, False
    while pos < len(data):
        assert not ended, "bytes after IEND"
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        assert len(body) == n, "a chunk is cut off"
        assert struct.unpack(">I", data[pos + 8 + n:pos + 12 + n])[0] == zlib.crc32(kind + body), "a wrong checksum"
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        elif kind == b"IEND":
            ended = True
        pos += 12 + n
    assert ended and head and head[2:] == (8, 6, 0, 0, 0), f"not a whole 8-bit RGBA PNG: {head}"
    w, h = head[:2]
    raw, out, prev = zlib.decompress(idat), bytearray(), bytearray(w * 4)
    assert len(raw) == h * (1 + w * 4), "too many or too few rows"
    for y in range(h):
        f, row = raw[y * (1 + w * 4)], bytearray(raw[y * (1 + w * 4) + 1:(y + 1) * (1 + w * 4)])
        for i in range(w * 4):
            a = row[i - 4] if i >= 4 else 0
            b, c = prev[i], prev[i - 4] if i >= 4 else 0
            p = a + b - c
            paeth = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            row[i] = (row[i] + (0, a, b, (a + b) // 2, paeth)[f]) & 255
        out += row
        prev = row
    return w, h, bytes(out)


def ico_read(data):
    """[(w, h, pixels)] of an icon whose directory says everything right; an error says what it has wrong."""
    reserved, kind, count = struct.unpack("<HHH", data[:6])
    assert (reserved, kind) == (0, 1) and count > 0, f"not the header of an icon: {data[:6].hex()}"
    pictures, at = [], 6 + 16 * count
    for i in range(count):
        w, h, colours, zero, planes, bpp, size, off = struct.unpack("<BBBBHHII", data[6 + 16 * i:22 + 16 * i])
        assert (colours, zero, planes, bpp) == (0, 0, 1, 32), f"picture {i + 1}: {(colours, zero, planes, bpp)}"
        assert off == at and off + size <= len(data), f"picture {i + 1}: at {off} for {size}, and {at} is next"
        at = off + size
        pw, ph, pixels = png_read(data[off:at])
        assert (w or 256, h or 256) == (pw, ph), f"picture {i + 1}: the directory says {w} x {h}, it is {pw} x {ph}"
        pictures.append((pw, ph, pixels))
    assert at == len(data), f"{len(data) - at} bytes after the last picture"
    return pictures


def drawn(w, h):
    """A w x h picture: a colour for each pixel, alpha from 0 on the left to 255, so colours lie under alpha 0 too."""
    return bytes(v & 255 for y in range(h) for x in range(w)
                 for v in (x * 7 + y, y * 5 ^ x, (x * y) >> 2, x * 255 // max(w - 1, 1)))


def main(root):
    out = root / "build/ico_example"
    out.mkdir(parents=True, exist_ok=True)
    tool = out / "png_to_ico"
    tool.unlink(missing_ok=True)
    r = subprocess.run(["cyrius", "build", "docs/examples/png_to_ico.cyr", str(tool.relative_to(root))], cwd=root,
                       capture_output=True, text=True)
    if r.returncode != 0 or not tool.exists():
        return f"the program does not build:\n{r.stdout}{r.stderr}"

    def run(icon, files):
        icon.unlink(missing_ok=True)
        return subprocess.run([tool, icon] + files, capture_output=True, text=True)

    sides = [(16, 16), (32, 32), (64, 64), (256, 256), (16, 16), (1, 256), (256, 3)]
    files = []
    for i, (w, h) in enumerate(sides):
        files.append(out / f"in_{i}.png")
        files[i].write_bytes(png_write(w, h, drawn(w, h)))
    icon = out / "out.ico"
    r = run(icon, files)
    if r.returncode != 0 or r.stdout or r.stderr:
        return f"the program fails (exit {r.returncode}): {r.stdout}{r.stderr}"
    try:
        pictures = ico_read(icon.read_bytes())
    except (AssertionError, struct.error, zlib.error) as e:
        return f"the icon cannot be read: {e}"
    if pictures != [(w, h, drawn(w, h)) for w, h in sides]:
        return "a picture is not the one that went in"

    wide = out / "wide.png"
    wide.write_bytes(png_write(257, 16, drawn(257, 16)))
    for files, why in (([files[0], wide], "picture 2 of 2 is 257 x 16"), ([files[0], root / "VERSION"], "cannot decode"),
                       ([out / "none.png"], "cannot read"), ([], "usage")):
        r = run(icon, files)
        if r.returncode != 1 or why not in r.stderr or icon.exists():
            return f"expected a refusal with `{why}`: exit {r.returncode}, {r.stderr.strip()}"
    print(f"ico example: ok ({len(sides)} pictures read back pixel for pixel, 4 refusals)")
    return None


if __name__ == "__main__":
    problem = main(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
    if problem:
        print("ico example:", problem)
        sys.exit(1)
