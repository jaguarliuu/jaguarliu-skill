"""Summarize positive per-frame intervals in a CSV, without dropping spikes."""
import argparse
import csv
import json
import math
from pathlib import Path


def read_frames(path, column):
    with path.open("r", encoding="utf-8-sig", newline="") as fp:
        reader = csv.reader(fp, strict=True)
        header = [h.strip() for h in next(reader, [])]
        if not column or header.count(column) != 1:
            raise ValueError(f"{path.name}: expected one column {column!r}")
        index = header.index(column)
        frames = []
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"{path.name}:{reader.line_num}: wrong number of fields")
            try:
                value = float(row[index])
                if not math.isfinite(value) or value <= 0:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{path.name}:{reader.line_num}: expected positive finite ms") from None
            frames.append(value)
        if not frames:
            raise ValueError(f"{path.name}: no frame samples")
        return frames


def summarize(frames, budget):
    ordered = sorted(frames)
    n = len(ordered)
    over = sum(x > budget for x in frames)
    run = longest = 0
    start = None
    for index, ms in enumerate(frames, 1):
        run = run + 1 if ms > budget else 0
        if run > longest:
            longest = run
            start = index - run + 1
    warnings = []
    if n < 20:
        warnings.append("Fewer than 20 samples. P95 and P99 equal the maximum.")
    elif n < 100:
        warnings.append("Fewer than 100 samples. P99 equals the maximum.")
    return {
        "frames": n,
        **{f"p{p}_ms": ordered[(p*n + 99)//100 - 1] for p in (50, 95, 99)},
        "max_ms": ordered[-1],
        "worst_sample_1based": frames.index(ordered[-1]) + 1,
        "over_budget_frames": over,
        "over_budget_pct": 100 * over / n,
        "longest_over_budget_frames": longest,
        "longest_run_start_1based": start,
        "warnings": warnings,
    }


def analyze(before, after, fps, column):
    if not math.isfinite(fps) or fps <= 0 or not math.isfinite(1000 / fps) or 1000 / fps == 0:
        raise ValueError("fps must yield a finite positive budget")
    budget = 1000 / fps
    result = {"fps_target": fps, "budget_ms": budget, "percentiles": "nearest rank",
              "column_ms": column, "before": summarize(read_frames(before, column), budget)}
    if after is not None:
        result["after"] = summarize(read_frames(after, column), budget)
        a, b = result["before"], result["after"]
        result["after_minus_before"] = {
            key: b[key] - a[key] for key in ("p50_ms", "p95_ms", "p99_ms", "max_ms")
        }
        result["after_minus_before"]["over_budget_percentage_points"] = (
            b["over_budget_pct"] - a["over_budget_pct"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--fps", required=True, type=float)
    parser.add_argument("--column", default="frame_ms")
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(args.before, args.after, args.fps, args.column),
                         ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
