"""PS1 TIM images edited in place: size, header and palettes never change, only pixels.

python -X utf8 tools/tim.py list FILE            every TIM of a file or back-to-back pack
python -X utf8 tools/tim.py png FILE N OUT.png [CLUT]
"""
import struct
import sys

import numpy as np
from PIL import Image


def rgb(v):
    """Raw 16-bit colours to RGB, 5 bits widened to 8."""
    v = np.asarray(v, dtype=np.uint16)
    c = np.stack([v & 31, v >> 5 & 31, v >> 10 & 31], -1).astype(np.uint8)
    return c << 3 | c >> 2


class Tim:
    """One image inside `data` (a bytearray). .px holds palette indices, or raw 16-bit colours at 16bpp."""

    def __init__(self, data, start=0):
        self.data, self.start = data, start
        magic, flags = struct.unpack_from("<II", data, start)
        if magic != 0x10 or flags & 7 > 2:
            raise ValueError(f"No TIM at {start:#x}")
        self.bpp = (4, 8, 16)[flags & 7]
        pos, self.cluts = start + 8, None
        if flags & 8:
            size, _, _, w, h = struct.unpack_from("<IHHHH", data, pos)
            self.cluts = np.frombuffer(bytes(data[pos+12:pos+12+w*h*2]), "<u2").reshape(-1, 16 if self.bpp == 4 else 256)
            pos += size
        _, self.x, self.y, w, self.h = struct.unpack_from("<IHHHH", data, pos)
        # F_TIMAL1's last block states 255 bytes too many: trust the dimensions.
        self.pos, self.end = pos + 12, pos + 12 + w * self.h * 2
        self.w = w * 16 // self.bpp
        raw = np.frombuffer(bytes(data[self.pos:self.end]), np.uint8)
        if self.bpp == 16:
            self.px = raw.view("<u2").reshape(self.h, self.w).copy()
        elif self.bpp == 8:
            self.px = raw.reshape(self.h, self.w).copy()
        else:
            self.px = np.stack([raw & 15, raw >> 4], -1).reshape(self.h, self.w).copy()

    def save(self):
        """Write .px back into the buffer."""
        if self.bpp == 4:
            px = self.px.reshape(-1, 2)
            raw = (px[:, 0] | px[:, 1] << 4).astype(np.uint8).tobytes()
        else:
            raw = self.px.astype("<u2" if self.bpp == 16 else np.uint8).tobytes()
        if len(raw) != self.end - self.pos:
            raise ValueError("Image size changed")
        self.data[self.pos:self.end] = raw

    def image(self, clut=0):
        return Image.fromarray(rgb(self.px if self.bpp == 16 else self.cluts[clut][self.px]))


def read_all(data):
    out, pos = [], 0
    while pos + 8 < len(data):
        try:
            out.append(Tim(data, pos))
        except (ValueError, struct.error):
            break
        pos = out[-1].end
    return out


def main(argv):
    data = bytearray(open(argv[1], "rb").read())
    tims = read_all(data)
    if argv[0] == "list":
        for i, t in enumerate(tims):
            print(i, hex(t.start), f"{t.w}x{t.h}", f"{t.bpp}bpp", (t.x, t.y), "cluts", 0 if t.cluts is None else len(t.cluts))
    elif argv[0] == "png":
        tims[int(argv[2])].image(int(argv[4]) if len(argv) > 4 else 0).save(argv[3])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
