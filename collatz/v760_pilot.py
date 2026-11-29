"""Paired finite-shell bit-boundary pilot. See notes/v760_protocol.md."""
import argparse
import filecmp
import gzip
import json
import math
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import numpy as np

from .v716 import count_res, odd_step
from .v718 import clean, load
from .v721 import geom_word
from .v722 import cylinder
from .v725 import zscore
from .v740_danco import enable
from .v745_estimators import audit_tests

BITS, LENGTH, WINDOW, STRIDE = 1024, 234, 96, 6
MODELS = ("arithmetic", "geometric")
ROOT = Path(__file__).resolve().parents[1]


def log_dyadic(numerator, denominator_bits):
    exponent = numerator.bit_length() - 1
    return math.log(numerator / (1 << exponent)) + (exponent - denominator_bits) * math.log(2)


def trace(start, model, seed, bits=BITS, length=LENGTH):
    """Keep the crossing and every later step, including a visit to one."""
    if model not in MODELS or bits < 2 or length < 1 or start < 1 or not start % 2:
        raise ValueError("invalid trajectory parameters")
    rng = Random(seed)
    numerator, total, tau, first_one = start, 0, None, (0 if start == 1 else None)
    word, logs = [], []
    while tau is None or len(word) < tau + length:
        if model == "arithmetic":
            numerator, k = odd_step(numerator)
            denominator_bits = 0
        else:
            k = geom_word(rng, 1)[0]
            numerator = 3 * numerator + (1 << total)
            denominator_bits = total + k
        total += k
        word.append(k)
        logs.append(log_dyadic(numerator, denominator_bits))
        if first_one is None and numerator == 1 << denominator_bits:
            first_one = len(word)
        if tau is None and total + 1 >= bits:
            tau = len(word)
    return dict(valuations=word, log_size=logs, tau=tau, first_one_step=first_one)


def permutation_check(word, tau, seed, bits=BITS):
    lo, hi = 1 << (bits - 1), (1 << bits) - 1
    results = {}
    for name, horizon in (("234", 234), ("tau", tau), ("tau+96", tau + 96)):
        if horizon > len(word):
            raise ValueError("requested permutation horizon exceeds the recorded path")
        rng = Random(seed)
        matches = []
        for _ in range(32):
            permuted = word[:horizon]
            rng.shuffle(permuted)
            _, _, _, residue, modulus, _ = cylinder(permuted)
            matches.append(count_res(residue, modulus, lo, hi) > 0)
        results[name] = dict(horizon=horizon, realizable=matches, accepted=sum(matches))
    return results


def measure(engine, danco, values, seed):
    raw = np.asarray(values, dtype=float)
    normalized = zscore(raw) if len(raw) else raw
    names = [name for name, _, _ in engine.ESTIMATORS]

    def evaluate(x):
        if not len(x):
            return dict.fromkeys(names, math.nan), "empty_segment"
        estimates = engine.apply_estimators(x)
        if danco is None:
            return estimates, "historical_placeholder"
        return estimates, danco.last_status

    direct, direct_status = evaluate(normalized)
    windows = list(range(0, len(raw) - WINDOW + 1, STRIDE))
    rolling = {name: [] for name in names}
    statuses = []
    for offset in windows:
        estimates, status = evaluate(normalized[offset:offset + WINDOW])
        for name in names:
            rolling[name].append(estimates[name])
        statuses.append(status)
    diagnostics = audit_tests(engine, rolling, seed)
    return clean(dict(raw=raw, normalized=normalized, constant=bool(len(raw) and np.all(raw == raw[0])),
                      window_offsets=windows, estimates=direct, rolling=rolling, tests=diagnostics,
                      diagnostic_seed=seed, danco_direct_status=direct_status, danco_window_statuses=statuses))


def run_pair(job):
    cohort, unit, with_danco = job
    seed = 760029 + 100000 * cohort + 100 * unit
    start = Random(seed).getrandbits(BITS) | (1 << (BITS - 1)) | 1
    engine = load()
    danco = enable(engine) if with_danco else None
    records = []
    for model_id, model in enumerate(MODELS):
        data = trace(start, model, seed + 1)
        tau = data["tau"]
        row = dict(cohort=cohort, unit=unit, model=model, start=str(start), start_seed=seed,
                   geometric_seed=seed + 1 if model == "geometric" else None, **data)
        row["segments"] = {}
        for side_id, (side, lo, hi) in enumerate((
            ("before", max(0, tau - 1 - LENGTH), tau - 1),
            ("after", tau, tau + LENGTH),
        )):
            seg = dict(first_step=lo + 1 if hi > lo else None, last_step=hi if hi > lo else None,
                       length=hi - lo, status="complete" if hi - lo == LENGTH else "short_prefix")
            for flux_id, (flux, key) in enumerate((("valuation", "valuations"), ("log_size", "log_size"))):
                diagnostic_seed = seed + 10 * model_id + 2 * side_id + flux_id
                seg[flux] = measure(engine, danco, data[key][lo:hi], diagnostic_seed)
            row["segments"][side] = seg
        if model == "arithmetic":
            row["permutation_seed"] = seed + 2
            row["permutations"] = permutation_check(data["valuations"], tau, seed + 2)
        records.append(row)
    return records


def summarize(rows):
    grouped = {}
    counts, statuses, coverage, shuffles = Counter(), Counter(), {}, Counter()
    for row in rows:
        key = (row["cohort"], row["unit"])
        pair = grouped.setdefault(key, {})
        if row["model"] in pair:
            raise ValueError("duplicate model in paired unit")
        pair[row["model"]] = row
        for horizon, entry in row.get("permutations", {}).items():
            shuffles[(horizon, "accepted")] += entry["accepted"]
            shuffles[(horizon, "attempted")] += len(entry["realizable"])
        for side, seg in row["segments"].items():
            for flux in ("valuation", "log_size"):
                v = seg[flux]
                counts["segments_by_flux"] += 1
                counts["direct_slots"] += len(v["estimates"])
                counts["rolling_slots"] += sum(map(len, v["rolling"].values()))
                statuses.update(v["danco_window_statuses"])
                for name, tests in v["tests"].items():
                    group = coverage.setdefault((row["model"], side, flux, name), Counter())
                    group["direct_finite"] += v["estimates"][name] is not None
                    group["rolling_finite"] += sum(x is not None for x in v["rolling"][name])
                    for diagnostic, test in tests.items():
                        counts["diagnostic_slots"] += 1
                        group[diagnostic + "_valid"] += test["strict_status"] == "ok"
    units, samples = [], {}
    for (cohort, unit), pair in sorted(grouped.items()):
        samples.setdefault(cohort, [])
        changes = {}
        for model in MODELS:
            if model not in pair:
                raise ValueError("missing model in paired unit")
            seg = pair[model]["segments"]
            a, b = (seg[s]["valuation"]["estimates"]["Autocorr1"] for s in ("before", "after"))
            changes[model] = b - a if a is not None and b is not None and all(seg[s]["status"] == "complete" for s in seg) else None
        difference = None
        if all(v is not None for v in changes.values()):
            difference = changes["arithmetic"] - changes["geometric"]
            samples[cohort].append(difference)
        units.append(dict(cohort=cohort, unit=unit, changes=changes, difference=difference))
    rng = np.random.default_rng(760060)
    pooled = interval = None
    if samples and all(samples.values()):
        values = [np.asarray(v) for _, v in sorted(samples.items())]
        pooled = float(np.concatenate(values).mean())
        resampled = [rng.choice(v, size=(10000, len(v)), replace=True) for v in values]
        interval = np.quantile(np.concatenate(resampled, axis=1).mean(axis=1), [.025, .975]).tolist()
    return dict(primary="Autocorr1 on valuations, paired difference in changes", paired_mean=pooled,
                bootstrap_percentile_95=interval, pairs=units,
                cohorts={str(c): dict(valid=len(v), mean=float(np.mean(v)) if v else None) for c, v in samples.items()},
                counts=dict(counts), danco_window_statuses=dict(statuses),
                arithmetic_tau=[r["tau"] for r in rows if r["model"] == "arithmetic"],
                geometric_tau=[r["tau"] for r in rows if r["model"] == "geometric"],
                permutations={h: {k: shuffles[h, k] for k in ("accepted", "attempted")} for h in ("234", "tau", "tau+96")},
                coverage=[dict(model=k[0], side=k[1], flux=k[2], estimator=k[3], **v) for k, v in sorted(coverage.items())])


def read_records(directory):
    records = []
    for cohort in range(2):
        with gzip.open(directory / f"v760_cohort_{cohort}.jsonl.gz", "rt") as stream:
            records.extend(map(json.loads, stream))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--with-danco", action="store_true")
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    if args.summarize:
        print(json.dumps(summarize(read_records(args.output)), indent=2, allow_nan=False))
        return
    if args.workers < 1:
        parser.error("--workers must be positive")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(c, u, args.with_danco) for c in range(2) for u in range(8)]
    with TemporaryDirectory(dir=args.output.parent) as tmp, ProcessPoolExecutor(max_workers=args.workers) as pool:
        stage = Path(tmp) / "pilot"
        stage.mkdir()
        results = pool.map(run_pair, jobs)
        for cohort in range(2):
            with (stage / f"v760_cohort_{cohort}.jsonl.gz").open("wb") as destination:
                with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
                    for unit in range(8):
                        pair = next(results)
                        for row in pair:
                            compressed.write((json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n").encode())
                        print(f"Finished cohort {cohort}, pair {unit}", flush=True)
        rows = read_records(stage)
        starts = [r["start"] for r in rows if r["model"] == "arithmetic"]
        with (ROOT / "results/v748_real_null.jsonl").open() as archived:
            previous = {r["start"] for r in map(json.loads, archived)}
        if len(set(starts)) != 16 or set(starts) & previous:
            raise ValueError("new starts overlap another study unit or the discovery cohort")
        summary = summarize(rows)
        (stage / "v760_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
        try:
            stage.rename(args.output)
        except OSError:
            if not args.output.is_dir():
                raise
            for file in stage.iterdir():
                existing = args.output / file.name
                if not existing.is_file() or not filecmp.cmp(file, existing, shallow=False):
                    raise FileExistsError(f"Output differs at {existing}. Use a new directory.")


if __name__ == "__main__":
    main()
