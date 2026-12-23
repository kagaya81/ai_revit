"""Which pre-traced plan is this?  Usage:  python showcase/identify.py <pasted image>

Compares the pasted image with every showcase/plans/*/plan.png using a simple
picture fingerprint (white margins trimmed, so a resized or cropped-margin copy
still matches). Prints the best match and how sure it is. Reads files only.
"""
import sys
from pathlib import Path
from PIL import Image, ImageOps

HERE = Path(__file__).parent
N = 24  # fingerprint grid


def fingerprint(path):
    im = Image.open(path).convert("L")
    # trim white margins
    box = ImageOps.invert(im).point(lambda v: 255 if v > 40 else 0).getbbox()
    if box:
        im = im.crop(box)
    small = im.resize((N + 1, N), Image.LANCZOS)
    px = list(small.tobytes())
    rows = [px[r * (N + 1):(r + 1) * (N + 1)] for r in range(N)]
    bits = [row[c] > row[c + 1] for row in rows for c in range(N)]
    small_v = im.resize((N, N + 1), Image.LANCZOS)
    pv = list(small_v.tobytes())
    bits += [pv[r * N + c] > pv[(r + 1) * N + c] for r in range(N) for c in range(N)]
    return bits


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python showcase/identify.py <image>")
    target = fingerprint(sys.argv[1])
    scores = []
    for plan in sorted((HERE / "plans").glob("*/plan.png")):
        fp = fingerprint(plan)
        diff = sum(a != b for a, b in zip(target, fp)) / len(fp)
        scores.append((diff, plan.parent.name))
    scores.sort()
    for diff, name in scores:
        print(f"{name}: {100 * (1 - diff):.0f}% similar")
    best_diff, best = scores[0]
    second = scores[1][0] if len(scores) > 1 else 1.0
    if best_diff < 0.15 and second - best_diff > 0.08:
        print(f"MATCH: {best}")
    else:
        print("NO CLEAR MATCH: compare by eye before building.")


if __name__ == "__main__":
    main()
