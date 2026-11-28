#!/usr/bin/env python3
"""Reference SplitMix64 frequency-map generator."""
import argparse
import hashlib
import json
import os
import struct

WIDTH = 1024
HEIGHT = 1024
BUCKET_COUNT = WIDTH * HEIGHT
MASK64 = (1 << 64) - 1
BUCKET_MASK = BUCKET_COUNT - 1


def splitmix64_next(state: int) -> tuple[int, int]:
    state = (state + 0x9E3779B97F4A7C15) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return state, (z ^ (z >> 31)) & MASK64


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="results/python")
    parser.add_argument("--seed", type=lambda x: int(x, 0), default=0)
    parser.add_argument("--samples", type=int, default=16_777_216)
    args = parser.parse_args()
    if not 0 <= args.seed <= MASK64:
        parser.error("--seed must be an unsigned 64-bit integer")
    if not 1 <= args.samples <= MASK64:
        parser.error("--samples must be between 1 and 2^64-1")

    counts = [0] * BUCKET_COUNT
    state = args.seed
    for _ in range(args.samples):
        state, value = splitmix64_next(state)
        counts[value & BUCKET_MASK] += 1

    os.makedirs(args.out, exist_ok=True)
    binary_path = os.path.join(args.out, "counts.bin")
    with open(binary_path, "wb") as output:
        pack = struct.Struct("<Q").pack
        for count in counts:
            output.write(pack(count))

    digest = hashlib.sha256()
    with open(binary_path, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)

    metadata = {
        "format": "orb-frequency-map-v1",
        "algorithm": "splitmix64-v1",
        "seed": args.seed,
        "samples": args.samples,
        "width": WIDTH,
        "height": HEIGHT,
        "bucket_count": BUCKET_COUNT,
        "bucket_mapping": "output & 0xFFFFF",
        "counts_file": "counts.bin",
        "counts_sha256": digest.hexdigest(),
        "generator": "python-reference",
    }
    with open(os.path.join(args.out, "metadata.json"), "w", encoding="utf-8") as output:
        json.dump(metadata, output, indent=2)
        output.write("\n")
    print(f"Wrote {binary_path}; samples={args.samples}; sha256={digest.hexdigest()}")


if __name__ == "__main__":
    main()
