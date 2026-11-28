#!/usr/bin/env python3
"""Compute descriptive and chi-square diagnostics for a frequency-map result."""
import argparse
import json
import math
import os
import struct
from collections import Counter

EXPECTED_FORMAT = "orb-frequency-map-v1"


def analyze(result_dir: str) -> dict:
    with open(os.path.join(result_dir, "metadata.json"), encoding="utf-8") as source:
        metadata = json.load(source)
    if metadata.get("format") != EXPECTED_FORMAT:
        raise ValueError("unsupported result format")
    width, height = int(metadata["width"]), int(metadata["height"])
    buckets = int(metadata["bucket_count"])
    if width <= 0 or height <= 0 or width * height != buckets:
        raise ValueError("invalid grid dimensions")
    path = os.path.join(result_dir, metadata.get("counts_file", "counts.bin"))
    expected_size = buckets * 8
    if os.path.getsize(path) != expected_size:
        raise ValueError(f"counts file must be exactly {expected_size} bytes")
    with open(path, "rb") as source:
        raw = source.read()
    counts = [value[0] for value in struct.iter_unpack("<Q", raw)]
    samples = int(metadata["samples"])
    total = sum(counts)
    if total != samples:
        raise ValueError(f"sum(counts)={total}, metadata.samples={samples}")
    if samples == 0:
        raise ValueError("samples must be positive")

    expected = samples / buckets
    chi_square = sum((count - expected) ** 2 / expected for count in counts)
    degrees_freedom = buckets - 1
    # Wilson-Hilferty transform gives a useful upper-tail approximation for
    # a chi-square statistic with very large degrees of freedom.
    if degrees_freedom > 0 and expected >= 5:
        transformed = (chi_square / degrees_freedom) ** (1 / 3)
        z = (transformed - (1 - 2 / (9 * degrees_freedom))) / math.sqrt(2 / (9 * degrees_freedom))
        p_upper = 0.5 * math.erfc(z / math.sqrt(2))
        p_applicable = True
    else:
        z, p_upper, p_applicable = None, None, False

    mean = total / buckets
    variance = sum((count - mean) ** 2 for count in counts) / buckets
    histogram = dict(sorted(Counter(counts).items()))
    report = {
        "format": EXPECTED_FORMAT,
        "algorithm": metadata.get("algorithm"),
        "seed": metadata.get("seed"),
        "samples": samples,
        "buckets": buckets,
        "expected_count_per_bucket": expected,
        "observed_min": min(counts),
        "observed_max": max(counts),
        "observed_mean": mean,
        "observed_population_variance": variance,
        "empty_buckets": histogram.get(0, 0),
        "chi_square": chi_square,
        "degrees_of_freedom": degrees_freedom,
        "wilson_hilferty_z_approx": z,
        "chi_square_upper_tail_p_approx": p_upper,
        "p_approximation_applicable_expected_count_at_least_5": p_applicable,
        "count_histogram": {str(k): v for k, v in histogram.items()},
        "interpretation": (
            "Descriptive diagnostic only. The p-value is an approximation under "
            "an independent-uniform-output null model; it is not proof of randomness."
        ),
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_dir")
    parser.add_argument("--json-out")
    parser.add_argument("--summary-out")
    args = parser.parse_args()
    try:
        report = analyze(args.result_dir)
    except (OSError, ValueError, KeyError, json.JSONDecodeError, struct.error) as error:
        parser.error(str(error))

    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as target:
            target.write(rendered + "\n")
    if args.summary_out:
        with open(args.summary_out, "a", encoding="utf-8") as target:
            target.write("## Frequency distribution diagnostics\n\n")
            target.write(f"- Samples: {report['samples']:,}\n")
            target.write(f"- Buckets: {report['buckets']:,}\n")
            target.write(f"- Expected mean per bucket: {report['expected_count_per_bucket']:.6f}\n")
            target.write(f"- Observed min / max: {report['observed_min']} / {report['observed_max']}\n")
            target.write(f"- Observed mean / variance: {report['observed_mean']:.6f} / {report['observed_population_variance']:.6f}\n")
            target.write(f"- Empty buckets: {report['empty_buckets']}\n")
            target.write(f"- Chi-square: {report['chi_square']:.3f} (df={report['degrees_of_freedom']})\n")
            target.write(f"- Wilson–Hilferty z approximation: {report['wilson_hilferty_z_approx']:.4f}\n")
            target.write(f"- Approximate upper-tail p-value: {report['chi_square_upper_tail_p_approx']:.6g}\n\n")
            target.write("> This is a diagnostic under an independent-uniform-output null model, not proof of randomness.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
