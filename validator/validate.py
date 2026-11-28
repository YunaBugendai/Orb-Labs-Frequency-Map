#!/usr/bin/env python3
"""Validate a frequency-map result and optionally compare it with another."""
import argparse
import hashlib
import json
import os
import struct
import sys

EXPECTED_FORMAT = "orb-frequency-map-v1"
EXPECTED_BUCKETS = 1024 * 1024


def load_result(directory: str):
    with open(os.path.join(directory, "metadata.json"), encoding="utf-8") as source:
        metadata = json.load(source)
    if metadata.get("format") != EXPECTED_FORMAT:
        raise ValueError(f"{directory}: unsupported format")
    if metadata.get("algorithm") != "splitmix64-v1":
        raise ValueError(f"{directory}: unsupported algorithm")
    width, height = int(metadata["width"]), int(metadata["height"])
    buckets = int(metadata["bucket_count"])
    if width != 1024 or height != 1024 or buckets != EXPECTED_BUCKETS:
        raise ValueError(f"{directory}: unexpected grid dimensions")
    path = os.path.join(directory, metadata.get("counts_file", "counts.bin"))
    with open(path, "rb") as source:
        raw = source.read()
    if len(raw) != buckets * 8:
        raise ValueError(f"{directory}: incorrect counts.bin size")
    digest = hashlib.sha256(raw).hexdigest()
    declared = metadata.get("counts_sha256")
    if declared and declared != digest:
        raise ValueError(f"{directory}: SHA-256 mismatch")
    counts = struct.unpack("<" + "Q" * buckets, raw)
    total = sum(counts)
    if total != int(metadata["samples"]):
        raise ValueError(f"{directory}: sum(counts)={total}, expected {metadata['samples']}")
    return metadata, raw, counts, digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_dir")
    parser.add_argument("--compare")
    args = parser.parse_args()
    try:
        meta_a, raw_a, counts_a, hash_a = load_result(args.result_dir)
        print(f"VALID: {args.result_dir}")
        print(f"  samples={meta_a['samples']} seed={meta_a['seed']}")
        print(f"  min={min(counts_a)} max={max(counts_a)} sha256={hash_a}")
        if args.compare:
            meta_b, raw_b, counts_b, hash_b = load_result(args.compare)
            keys = ("algorithm", "seed", "samples", "width", "height", "bucket_mapping")
            differences = [key for key in keys if meta_a.get(key) != meta_b.get(key)]
            if differences:
                raise ValueError("cannot compare incompatible runs; differing metadata: " + ", ".join(differences))
            if raw_a != raw_b:
                mismatches = sum(a != b for a, b in zip(counts_a, counts_b))
                print(f"MISMATCH: {mismatches} of {len(counts_a)} buckets differ")
                return 2
            print(f"IDENTICAL: exact frequency arrays match ({hash_a})")
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, struct.error) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
