"""Check the supplied Go1 course dimensions. Standard library only."""
import argparse
import csv
import math
from pathlib import Path

LEGS = ("FR", "FL", "RR", "RL")
RISE = .9 * math.tan(math.radians(8))
# Minimum duration, finish x interval and elevation for the default courses.
LIMITS = {"flat": (10, .60, 1.5, 0), "slope": (12, 1.50, 2.40, RISE),
          "stairs": (13, 1.45, 2.2, .1), "combined": (21, 3.10, 3.85, RISE + .1)}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read(path, width, dt):
    with path.open(encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        rows = [list(map(float, row)) for row in reader]
    require(rows and all(len(r) == width and all(map(math.isfinite, r)) for r in rows),
            f"empty or invalid data in {path}")
    require(0 <= rows[0][0] <= dt and
            all(.8 * dt < b[0] - a[0] < 1.2 * dt for a, b in zip(rows, rows[1:])),
            f"missing samples or clock reset in {path}")
    return rows


def joints(path):
    lines = path.read_text().splitlines()
    def values(label):
        vals = []
        for line in lines[lines.index(label + ":") + 1:]:
            if not line.startswith("- "):
                break
            vals.append(line[2:].strip())
        return vals
    names = values("name")
    expected = {f"{leg}_{part}_joint" for leg in LEGS for part in ("hip", "thigh", "calf")}
    require(len(names) == 12 and set(names) == expected, "joint names incomplete")
    for key in ("position", "velocity"):
        data = values(key)
        require(len(data) == 12 and all(math.isfinite(float(v)) for v in data), key)


def placements(scene, path, end):
    feet = read(path, 13, .01)
    require(abs(feet[-1][0] - end) < .1, "foot and pose time mismatch")
    combined = scene == "combined"
    x0, base = (2.02, RISE) if combined else (.35, 0.)
    stages = [(-.5, .34 if combined else .35, 0., 0.)]
    if combined:
        stages.extend([(.34, 1.24, 0., RISE / .9), (1.24, x0, RISE, 0.)])
    for i in range(4):
        left = x0 + i * .27
        stages.append((left, left + (.27 if i < 3 else 1.3), base + .025 * (i + 1), 0.))
    for j, leg in enumerate(LEGS):
        k = 1 + 3 * j
        previous = -1
        for n, (left, right, z, slope) in enumerate(stages):
            def on_surface(row):
                x, y, h = row[k:k+3]
                return left <= x < right and abs(y) < .5 and abs(h - z - slope * (x-left)) < .002
            hits = [r[0] for r in feet if r[0] > previous and on_surface(r)]
            require(len(hits) >= 3, f"{leg} missing stage {n}")
            previous = hits[2]
            if n == len(stages)-1:
                require(on_surface(feet[-1]), f"{leg} off final platform")


def check(scene, pose, foot, msg):
    rows = read(pose, 7, .05)
    time, lo, hi, height = LIMITS[scene]
    t, x, y, z = rows[-1][:4]
    require(t >= time, f"stopped at {t}s")
    lateral = max(abs(r[2]) for r in rows)
    roll, pitch = [math.degrees(max(abs(r[i]) for r in rows)) for i in (4, 5)]
    def drift(window):
        return 1000 * max(math.dist(r[1:3], window[0][1:3]) for r in window)
    stand = drift(rows[20:41])
    stop = drift(rows[-31:] if scene == "flat" else rows[-41:])
    print(f"{scene:9} t={t:.2f}s x={x:.4f}m |y|max={lateral*100:.2f}cm "
          f"roll={roll:.2f}deg pitch={pitch:.2f}deg stand={stand:.3f}mm stop={stop:.3f}mm")
    require(lo <= x <= hi and abs(z - height - .314) < .03, "outside finish area")
    require(lateral < .1 and roll < 10 and pitch < 20 and min(r[3] for r in rows) > .24,
            "unstable pose")
    require(stand < 5 and stop < 5, "excessive drift")
    if foot:
        placements(scene, foot, t)
    if msg:
        joints(msg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, help="Go1 directory or captured results")
    parser.add_argument("--archives", action="store_true", help="test the supplied CSV archives")
    args = parser.parse_args()
    failures = 0
    for scene in LIMITS:
        d = args.root / ("" if scene == "flat" and not (args.root / "flat").is_dir() else scene)
        for i, seed in enumerate((17, 43) if args.archives else (None,), 1):
            base = d / f"run{seed}" if seed and scene == "combined" else d
            pose, foot, msg = base/"pose.csv", base/"feet.csv", base/"joints.txt"
            if seed and scene != "combined":
                pose = d / (f"flat-test{i}.csv" if scene == "flat" else f"run{seed}.csv")
                foot, msg = d/f"feet{seed}.csv", None
            try:
                if not args.archives and (d/"exit-code.txt").exists():
                    require((d/"exit-code.txt").read_text().strip() == "0", "launcher failed")
                check(scene, pose, foot if scene in ("stairs", "combined") else None, msg)
                print(f"PASS {pose} " + ("12 joints" if msg else "(no archived ROS sample)"))
            except (OSError, ValueError, csv.Error) as e:
                print(f"FAIL {pose} - {e}")
                failures += 1
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
