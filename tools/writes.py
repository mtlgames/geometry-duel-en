"""Every byte the build changes, with the bytes it replaces: phase7.py checks the list with romdiff.py."""
import numpy as np


class Log(dict):
    """{file: [(offset, original bytes, new bytes, writer)]}"""

    def put(self, path, data, at, new, by):
        """Write `new` into the file's buffer and record it."""
        self.setdefault(path, []).append((at, bytes(data[at:at+len(new)]), bytes(new), by))
        data[at:at+len(new)] = new

    def changes(self, path, before, after, by, at=0):
        """Record what another writer changed: `before` became `after`, both found at `at` in the file. Changes less
        than 64 bytes apart are one write."""
        if len(before) != len(after):
            raise ValueError(f"{by}: {path} changed size")
        diff = np.flatnonzero(np.frombuffer(before, np.uint8) != np.frombuffer(after, np.uint8))
        if not diff.size:
            return
        for run in np.split(diff, np.flatnonzero(np.diff(diff) > 64) + 1):
            lo, hi = int(run[0]), int(run[-1]) + 1
            self.setdefault(path, []).append((at + lo, bytes(before[lo:hi]), bytes(after[lo:hi]), by))
