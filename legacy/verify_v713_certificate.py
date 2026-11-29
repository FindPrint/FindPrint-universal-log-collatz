#!/usr/bin/env python3
"""Independent stdlib-only verifier for UNIVERSAL_LOG v7.13 certificates.

This verifier intentionally does not import the large UNIVERSAL_LOG monolith.
It re-derives all decisive rational inequalities, block/shell certificates,
exact negative-binomial samples, and output hashes from the emitted artifacts.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from fractions import Fraction
from math import comb
from pathlib import Path


def ceil_frac(x: Fraction) -> int:
    return (x.numerator + x.denominator - 1) // x.denominator


def fingerprint(n: int) -> dict:
    raw = n.to_bytes(max(1, (n.bit_length() + 7) // 8), "big")
    return {"bit_length": n.bit_length(), "sha256_be_bytes": hashlib.sha256(raw).hexdigest()}


def check_package(root: Path) -> dict:
    cert_path = root / "collatz_v713_parameter_certificate.json"
    shell_path = root / "collatz_v713_density_shell_bounds.csv"
    tails_path = root / "collatz_v713_exact_tail_samples.csv"
    tests_path = root / "collatz_v713_tests.json"
    summary_path = root / "collatz_v713_summary.json"
    manifest_path = root / "collatz_v713_manifest.json"
    for path in (cert_path, shell_path, tails_path, tests_path, summary_path, manifest_path):
        if not path.exists():
            raise FileNotFoundError(path)
    cert = json.loads(cert_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    beta = Fraction(cert["beta"])
    z = Fraction(cert["z"])
    Q = Fraction(cert["Q"])
    alpha = Fraction(cert["alpha"])
    p, d = beta.numerator, beta.denominator

    checks = []
    def record(name: str, ok: bool, detail=None):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
        if not ok:
            raise AssertionError(f"verification failed: {name}: {detail}")

    record("beta > log2(3)", pow(3, d) < pow(2, p))
    record("alpha*beta < 1", alpha * beta < 1, str(alpha * beta))
    record("z is exact Chernoff optimizer", z == beta / (2 * beta - 2))

    # q^d = p^p / (2(p-d))^(p-d) / (2d)^d.
    A, B, C = p, 2 * (p - d), 2 * d
    lhs = pow(A, p) * pow(Q.denominator, d)
    rhs = pow(B, p - d) * pow(C, d) * pow(Q.numerator, d)
    record("Chernoff rational comparison q<Q", lhs < rhs,
           {"lhs": fingerprint(lhs), "rhs": fingerprint(rhs)})

    L = int(cert["block"]["length"])
    BL = int(cert["block"]["valuation_sum"])
    record("beta*L equals integer block valuation", beta * L == BL)
    record("two-block slope below one half", 2 * pow(3, 2 * L) < pow(2, 2 * BL))

    min_r = int(cert["minimum_r"])
    j_for_r = ceil_frac(Fraction(min_r, 1) / alpha)
    gap = 1 - alpha * beta
    j_for_h = ceil_frac(1 / gap)
    j0 = max(j_for_r, j_for_h)
    record("minimum shell exponent recomputed", j0 == int(cert["minimum_shell_j"]),
           {"expected": j0, "reported": cert["minimum_shell_j"]})

    with shell_path.open(newline="", encoding="utf-8") as f:
        shell_rows = list(csv.DictReader(f))
    record("at least one shell certificate present", len(shell_rows) >= 1)
    for row in shell_rows:
        j = int(row["j"])
        r = alpha.numerator * j // alpha.denominator
        h = ceil_frac(beta * r)
        q_blocks, s = divmod(r, L)
        residual_h = ceil_frac(beta * s)
        residual = Fraction(pow(3, s), 1 << residual_h)
        c = Fraction(pow(3, L), 1 << BL)
        slope = Fraction(pow(3, r), 1 << h)
        decomposition = c ** q_blocks * residual
        Y = 1 << j
        offset = Fraction(3, 2) ** r - 1
        threshold_q = offset / (1 - slope)
        threshold = threshold_q.numerator // threshold_q.denominator + 1
        offset_shell = 2 * (Fraction(3, 2) ** r) + 1
        record(f"shell {j}: r,h recomputed", r == int(row["r"]) and h == int(row["h"]))
        record(f"shell {j}: block decomposition exact", q_blocks >= 2 and residual <= 1 and c*c < Fraction(1,2) and slope == decomposition and slope < Fraction(1,2))
        record(f"shell {j}: threshold exact", threshold <= Y and threshold.bit_length() == int(row["threshold_bit_length"]) and fingerprint(threshold)["sha256_be_bytes"] == row["threshold_sha256"])
        record(f"shell {j}: offset bound exact", offset_shell <= Y and row["offset_bound_le_2_power_j"] == "True")
        record(f"shell {j}: modulus fits", h <= j and row["threshold_le_2_power_j"] == "True")

    with tails_path.open(newline="", encoding="utf-8") as f:
        tail_rows = list(csv.DictReader(f))
    for row in tail_rows:
        r, h = int(row["r"]), int(row["h"])
        expected_h = ceil_frac(beta * r)
        prob = Fraction(0, 1)
        for K in range(r, h):
            prob += Fraction(comb(K - 1, r - 1), 1 << K)
        qpow = Q ** r
        got = Fraction(int(row["tail_probability_numerator"]), int(row["tail_probability_denominator"]))
        claimed = Fraction(int(row["Q_power_numerator"]), int(row["Q_power_denominator"]))
        record(f"tail r={r}: exact distribution and Chernoff", h == expected_h and got == prob and claimed == qpow and prob <= qpow)

    tests = json.loads(tests_path.read_text(encoding="utf-8"))
    record("embedded internal test suite all passed", tests.get("all_passed") is True)
    record("summary agrees on exponent", abs(summary["density_bound"]["delta_decimal"] - cert["delta_decimal"]) < 1e-15)

    # Verify listed artifacts plus the exact code file in the package root.
    for filename, expected in manifest["artifacts_sha256"].items():
        actual = hashlib.sha256((root / filename).read_bytes()).hexdigest()
        record(f"SHA-256 {filename}", actual == expected)
    code_name = "UNIVERSAL_LOG_v7.13.0_universal_collatz.py"
    code_file = root.parent / code_name if (root.parent / code_name).exists() else root / code_name
    if code_file.exists():
        actual = hashlib.sha256(code_file.read_bytes()).hexdigest()
        record("SHA-256 monolithic code", actual == manifest["code_sha256"])
    else:
        record("monolithic code present for hash verification", False, str(code_file))

    return {"verifier": "verify_v713_certificate.py", "checks_total": len(checks),
            "checks_passed": sum(c["passed"] for c in checks), "all_passed": all(c["passed"] for c in checks),
            "checks": checks, "minimum_shell_j": j0,
            "delta_decimal": cert["delta_decimal"],
            "count_exponent_decimal": cert["count_exponent_decimal"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", nargs="?", default="/mnt/data/results_collatz_v7_13")
    ap.add_argument("--json", dest="json_path")
    args = ap.parse_args()
    result = check_package(Path(args.directory))
    output = json.dumps(result, indent=2, ensure_ascii=False)
    print(output)
    if args.json_path:
        Path(args.json_path).write_text(output + "\n", encoding="utf-8")
    if not result["all_passed"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
