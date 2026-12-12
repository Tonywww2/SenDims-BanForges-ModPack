"""Compare logs and allocation samples from two offline SDBF test runs."""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import argparse
import csv
import json
import re


HASH = re.compile(r"\[SR-NETHASH\] plate PlateKey\[cx=(-?\d+), cz=(-?\d+)\] segs=(\d+) lakes=(\d+) shape=([0-9a-f]+)")
STALL = re.compile(r"\[([\d.]+)s\].*? Allocation Stall \((Render thread|Server thread)\) ([\d.]+)ms")


def get_log(directory):
    for name in ("game.log", "latest.log", "console.txt"):
        path = directory / name
        if path.exists():
            return path.read_text(encoding="utf-8", errors="replace")
    raise FileNotFoundError(directory)


def measure(directory, override, seconds):
    log = get_log(directory)
    hashes = defaultdict(set)
    for x, z, seg, lakes, shape in HASH.findall(log):
        hashes[f"{x},{z}"].add((int(seg), int(lakes), shape))
    result = {
        "plates": len(hashes),
        "active_shapes": log.count("[C2ME dfc] new shape:"),
        "active_compiles": log.count("[C2ME dfc] compiled root "),
        "workers": re.findall(r"worldgen workers: (\d+) on", log)[:1],
        "conflicting_plates": sorted(key for key in hashes if len(hashes[key]) > 1),
    }
    gcfile = directory / "gc.log"
    if not gcfile.exists():
        return result, hashes
    gc = gcfile.read_text(encoding="utf-8", errors="replace")
    boot = re.search(r"^\[(.+?)\]\[([\d.]+)s\]", gc)
    if boot is None:
        return result, hashes
    origin = datetime.fromisoformat(boot[1]).timestamp() - float(boot[2])
    result["heap_MiB"] = {k: int(v) for k, v in re.findall(r"\] (Min|Initial|Max|Soft Max) Capacity: (\d+)M", gc)}
    samples = []
    if (directory / "data.jsonl").exists():
        for line in (directory / "data.jsonl").read_text(encoding="utf-8-sig").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if "now" in row:
                samples.append(row)
    start = next((r["now"] - origin for r in samples if (r.get("ctl") or {}).get("action") == "far"), None)
    if start is not None:
        result["first_far_request_s"] = round(start, 3)
        arrival = next((r for r in samples if r["now"] >= start + origin and (r.get("server") or {}).get("action") == "far"), None)
        if arrival is not None:
            result["first_far_report_delay_s"] = round(arrival["now"] - origin - start, 3)
            result["destination"] = [arrival["server"].get(field) for field in ("x", "y", "z")]
    if override is not None:
        start = override
    if start is None:
        return result, hashes
    end = start + seconds
    result["interval_s"] = [round(start, 3), round(end, 3)]
    result["diagnostic_gc_in_window"] = [float(t) for t in re.findall(r"\[([\d.]+)s\].+?Major Collection \((?:Heap Inspection Initiated GC|Heap Dump Initiated GC|Diagnostic Command)\)\s*$", gc, re.M) if start <= float(t) < end]
    stalls = STALL.findall(gc)
    for thread in ("Render thread", "Server thread"):
        values = [float(wait) for t, name, wait in stalls if name == thread and start <= float(t) < end]
        result[thread] = {"stalls": len(values), "sum_ms": round(sum(values), 3), "max_ms": max(values, default=0)}
    if samples:
        result["window_covered_by_process_samples"] = (samples[0]["now"] - origin <= start and samples[-1]["now"] - origin >= end)
    vm = directory / "vm.csv"
    if vm.exists():
        with vm.open(encoding="utf-8-sig") as source:
            used = [int(r["used"]) for r in csv.DictReader(source) if r.get("used") and start <= int(r["millis"]) / 1000 - origin < end]
        if used:
            result["peak_used_MiB"] = round(max(used) / 2**20, 2)
    tracks = directory / "all.tsv"
    if tracks.exists():
        weights = Counter()
        times = []
        with tracks.open(encoding="utf-8") as source:
            for line in source:
                stamp, size, thread, allocated, caller, *_ = line.split("\t")
                t = int(stamp) / 1000 - origin
                times.append(t)
                if not start <= t < end:
                    continue
                weights["total"] += int(size)
                if thread.startswith("streamsreflowing-sampler"):
                    weights["SR_sampler"] += int(size)
                if thread.startswith("C2ME worker"):
                    weights["C2ME_worker"] += int(size)
                if "DfcCompiler." in caller:
                    weights["DfcCompiler_first"] += int(size)
                    if thread.startswith("streamsreflowing-sampler"):
                        weights["SR_sampler_DfcCompiler_first"] += int(size)
        if times and min(times) <= start and max(times) >= end:
            result["allocation_MiB_overlapping"] = {key: round(val / 2**20, 2) for key, val in weights.items()}
            result["allocation_MiB_s"] = round(weights["total"] / 2**20 / seconds, 2)
        else:
            result["incomplete_jfr"] = True
    return result, hashes


def comparison(ref, test):
    common = ref.keys() & test.keys()
    return {
        "matched_common_count": sum(ref[k] == test[k] for k in common),
        "changed": {k: [sorted(ref[k]), sorted(test[k])] for k in sorted(common) if ref[k] != test[k]},
        "only_baseline": sorted(ref.keys() - common),
        "only_test": sorted(test.keys() - common),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("test", type=Path)
    parser.add_argument("--base-start", type=float)
    parser.add_argument("--test-start", type=float)
    parser.add_argument("--seconds", type=float, default=54)
    args = parser.parse_args()
    if not args.seconds > 0:
        parser.error("Specify a positive measurement length")
    baseline, original = measure(args.base, args.base_start, args.seconds)
    candidate, current = measure(args.test, args.test_start, args.seconds)
    output = {"baseline": baseline, "test": candidate, "SR_NETHASH": comparison(original, current)}
    output["heap_signals_match"] = bool(baseline.get("heap_MiB")) and baseline.get("heap_MiB") == candidate.get("heap_MiB")
    print(json.dumps(output, indent=2))
