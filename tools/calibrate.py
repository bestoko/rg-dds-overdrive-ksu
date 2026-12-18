"""Derive an overdrive table from slow-motion footage of test-pattern/cal.html.

    ffmpeg -i clip.mp4 -vf "crop=W:H:X:Y,format=gray" -f rawvideo cal.raw
    python3 tools/calibrate.py cal.raw --size WxH \
        --corners "x,y x,y x,y x,y" --rest A:B --pulse B:C [--top-gain G] out.json
    python3 tools/make_lut.py out.json src/lut.h

  --size     width x height of the cropped frames
  --corners  the grid's four corners inside the crop: top-left, top-right, bottom-left,
             bottom-right (outer corners of the 9x9 block of cells)
  --rest     frame range in which every cell is resting, just before a flash
  --pulse    frame range that contains that flash and its peak for every cell
  --top-gain how bright the top row of the picture is compared with the bottom row for
             the same grey (1.0 = evenly lit). Estimate it from the white border.

Run it once with --dump to print a few cell traces and pick the frame ranges.

How it works. The grid's rows rest at nine grey levels and each cell flashes to its
column's level for one frame. For every cell the script reads the brightness just before
the flash and at the peak of the flash. The diagonal cells never change, so they give the
camera reading for each steady grey level; that turns any reading back into "the grey
level this looks like". The result is R(start, drive): where the pixel gets to in one
frame. The table is R inverted: for each start and target, the drive value that lands on
the target.

Uneven brightness across the picture is corrected with a simple model: left-to-right from
the white bottom row, top-to-bottom from --top-gain. It is an approximation, and so is the
2.2 curve used to make camera values roughly linear. Check the result on film.
"""
import argparse
import json
import statistics as st

L = [0, 32, 64, 96, 128, 160, 192, 224, 255]
N = 9


def lin(v):
    return (max(v, 0.0) / 255.0) ** 2.2


def cell_traces(raw, w, h, corners):
    tl, tr, bl, br = corners
    frames = len(raw) // (w * h)
    cw = abs(tr[0] - tl[0]) / N
    ch = abs(bl[1] - tl[1]) / N
    hx, hy = max(2, int(cw * 0.22)), max(2, int(ch * 0.22))   # sample the middle of a cell
    out = {}
    for r in range(N):
        for c in range(N):
            u, v = (c + 0.5) / N, (r + 0.5) / N
            tx, ty = tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u
            bx, by = bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u
            x, y = int(tx + (bx - tx) * v), int(ty + (by - ty) * v)
            trace = []
            for f in range(frames):
                base, s, n = f * w * h, 0, 0
                for yy in range(y - hy, y + hy + 1, 2):
                    o = base + yy * w + x - hx
                    s += sum(raw[o:o + 2 * hx])
                    n += 2 * hx
                trace.append(s / n)
            out[r, c] = trace
    return out, frames


def interp(points, x):
    p = sorted(points)
    if x <= p[0][0]:
        return p[0][1] + (x - p[0][0])
    if x >= p[-1][0]:
        return p[-1][1] + (x - p[-1][0])
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def show(title, m):
    print(title)
    print("      " + " ".join("%4d" % d for d in L))
    for r in range(N):
        print("%4d  " % L[r] + " ".join("%4.0f" % m[r][c] for c in range(N)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--size", required=True)
    ap.add_argument("--corners", required=True)
    ap.add_argument("--rest")
    ap.add_argument("--pulse")
    ap.add_argument("--top-gain", type=float, default=1.0)
    ap.add_argument("--dump", action="store_true")
    a = ap.parse_args()

    w, h = (int(x) for x in a.size.lower().split("x"))
    corners = [tuple(float(v) for v in p.split(",")) for p in a.corners.split()]
    traces, frames = cell_traces(open(a.raw, "rb").read(), w, h, corners)
    print("frames", frames)
    if a.dump or not (a.rest and a.pulse and a.out):
        for key in ((0, 0), (4, 4), (8, 8), (4, 0), (4, 8), (0, 8), (8, 0)):
            print("cell row %d col %d:" % key, " ".join("%.0f" % v for v in traces[key][::4]))
        print("(every 4th frame shown; choose --rest and --pulse from these)")
        return
    r0, r1 = (int(x) for x in a.rest.split(":"))
    p0, p1 = (int(x) for x in a.pulse.split(":"))

    rest, peak = {}, {}
    for (r, c), t in traces.items():
        rest[r, c] = st.median(t[r0:r1])
        seg = t[p0:p1]
        peak[r, c] = max(seg) if c > r else min(seg) if c < r else st.median(t[r0:p1])

    # Brightness model: columns from the white row, rows from --top-gain.
    col = [lin(rest[N - 1, c]) / lin(rest[N - 1, N - 1]) for c in range(N)]
    row = [a.top_gain ** ((N - 1 - r) / (N - 1)) for r in range(N)]
    steady = [lin(peak[k, k]) / (col[k] * row[k]) for k in range(N)]
    g = [x ** (1 / 2.2) for x in steady]
    if any(g[i] >= g[i + 1] for i in range(N - 1)):
        raise SystemExit("steady levels are not in order: check the corners and exposure")

    def level(v, r, c):
        x = (lin(v) / (col[c] * row[r])) ** (1 / 2.2)
        if x <= g[0]:
            return 0.0
        if x >= g[-1]:
            return 255.0
        for i in range(N - 1):
            if g[i] <= x <= g[i + 1]:
                return L[i] + (L[i + 1] - L[i]) * (x - g[i]) / (g[i + 1] - g[i])

    start = [[level(rest[r, c], r, c) for c in range(N)] for r in range(N)]
    reach = [[level(peak[r, c], r, c) for c in range(N)] for r in range(N)]
    for k in range(N):
        start[k][k] = reach[k][k] = float(L[k])
    show("level each cell was really at before the flash (row = nominal start, column = drive)", start)
    show("level reached after one frame", reach)

    # Cells have not fully settled between flashes, so put R onto the nominal start levels.
    R = [[0.0] * N for _ in range(N)]
    for c in range(N):
        pts = [(start[r][c], reach[r][c]) for r in range(N)]
        for r in range(N):
            R[r][c] = min(255.0, max(0.0, interp(pts, L[r])))
    for r in range(N):
        R[r][r] = float(L[r])
        for c in range(r + 1, N):
            R[r][c] = max(R[r][c], R[r][c - 1])
        for c in range(r - 1, -1, -1):
            R[r][c] = min(R[r][c], R[r][c + 1])
    show("R(start, drive): level reached in one frame", R)

    lut = [[0.0] * N for _ in range(N)]
    for r in range(N):
        for j, e in enumerate(L):
            line = R[r]
            if e >= line[-1]:
                d = 255.0
            elif e <= line[0]:
                d = 0.0
            else:
                for c in range(N - 1):
                    if line[c] <= e <= line[c + 1]:
                        span = line[c + 1] - line[c]
                        d = L[c] if span == 0 else L[c] + (L[c + 1] - L[c]) * (e - line[c]) / span
                        break
            lut[r][j] = d
        lut[r][r] = float(L[r])
    show("table: value to drive (row = previous level, column = new level)", lut)
    json.dump({"L": L, "LUT": lut, "R": R}, open(a.out, "w"))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
