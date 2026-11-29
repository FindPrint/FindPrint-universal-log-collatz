"""Replay the seeded calibration, the paired pilot and the real DANCo benchmark."""
import argparse
import json
import math
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
import sys

from .v740_danco import benchmark
from .v745_estimators import worker as original_controls
from .v750_calibration import worker as split_controls
from .v760_pilot import read_records, run_pair, summarize

ROOT = Path(__file__).resolve().parents[1] / "results"


def compare(expected, actual, path="record"):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for k in expected:
            compare(expected[k], actual[k], f"{path}/{k}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for i, (a, b) in enumerate(zip(expected, actual)):
            compare(a, b, f"{path}/{i}")
    elif type(expected) is float and type(actual) is float and math.isclose(expected, actual, rel_tol=1e-8, abs_tol=1e-10):
        return
    elif type(expected) is not type(actual) or expected != actual:
        raise ValueError(f"Reproduction mismatch at {path}")


def check_calibration(row):
    if "mode" in row:
        replay = original_controls((row["mode"], row["rep"]))[0]
    else:
        replay = split_controls((row["kind"], row["rep"], row["window"], row["stride"]))
    if row["raw"] != replay["raw"]:
        raise ValueError("raw calibration series differs")
    for field in ("seed", "rolling", "tests"):
        compare(row[field], replay[field], f"calibration/{row['kind']}/{row['rep']}/{field}")


def check_pair(records):
    first = records[0]
    regenerated = run_pair((first["cohort"], first["unit"], True))
    compare(records, regenerated, f"pilot/{first['cohort']}/{first['unit']}")


def danco_report():
    with redirect_stdout(sys.stderr):
        result = benchmark()
    return {k: v for k, v in result.items() if k not in ("cold_times", "cached_times")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="recompute all 102 calibration records and 16 pilot pairs")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    rows = []
    for filename in ("v750_calibration.jsonl", "v751_extra.jsonl"):
        with (ROOT / filename).open() as stream:
            rows.extend(map(json.loads, stream))
    if len(rows) != 102:
        raise ValueError("the calibration archive must contain 102 records")
    calibration = rows if args.all else [rows[0], rows[8], rows[-1]]
    pilot = read_records(ROOT / "v760")
    pairs = [pilot[i:i + 2] for i in range(0, len(pilot), 2)]
    if len(pairs) != 16:
        raise ValueError("the pilot archive must contain 16 pairs")
    compare(json.loads((ROOT / "v760/v760_summary.json").read_text()), summarize(pilot), "summary")
    selected = pairs if args.all else [pairs[0], pairs[8]]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(check_calibration, calibration))
        list(pool.map(check_pair, selected))
    compare(json.loads((ROOT / "v760/danco.json").read_text()), danco_report(), "DANCo")
    print(f"Reproduced {len(calibration)} calibration records, {len(selected)} independent pairs and 36 DANCo cases.")


if __name__ == "__main__":
    main()
