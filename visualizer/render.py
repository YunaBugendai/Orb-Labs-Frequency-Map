#!/usr/bin/env python3
"""Render canonical frequency counts as a grayscale PNG; does no generation."""
import argparse
import csv
import json
import math
import os
import struct
import zlib

EXPECTED_FORMAT = "orb-frequency-map-v1"


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path: str, width: int, height: int, pixels: bytes) -> None:
    # PNG grayscale, 8-bit, no interlace. Each scanline starts with filter byte 0.
    rows = b"".join(b"\x00" + pixels[y * width:(y + 1) * width] for y in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    payload = (b"\x89PNG\r\n\x1a\n"
               + png_chunk(b"IHDR", ihdr)
               + png_chunk(b"IDAT", zlib.compress(rows, level=9))
               + png_chunk(b"IEND", b""))
    with open(path, "wb") as output:
        output.write(payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_dir")
    parser.add_argument("--out", default=None)
    parser.add_argument("--csv", default=None)
    args = parser.parse_args()

    metadata_path = os.path.join(args.result_dir, "metadata.json")
    with open(metadata_path, encoding="utf-8") as source:
        metadata = json.load(source)
    if metadata.get("format") != EXPECTED_FORMAT:
        raise SystemExit("Unsupported result format")
    width, height = int(metadata["width"]), int(metadata["height"])
    bucket_count = int(metadata["bucket_count"])
    if width <= 0 or height <= 0 or width * height != bucket_count:
        raise SystemExit("Invalid grid dimensions")

    counts_path = os.path.join(args.result_dir, metadata.get("counts_file", "counts.bin"))
    expected_bytes = bucket_count * 8
    if os.path.getsize(counts_path) != expected_bytes:
        raise SystemExit(f"counts.bin must be exactly {expected_bytes} bytes")
    with open(counts_path, "rb") as source:
        raw = source.read()
    counts = struct.unpack("<" + "Q" * bucket_count, raw)
    if sum(counts) != int(metadata["samples"]):
        raise SystemExit("Count total does not equal metadata.samples")

    low, high = min(counts), max(counts)
    if high == low:
        pixels = bytes([128]) * bucket_count
    else:
        scale = 255.0 / (high - low)
        pixels = bytes(max(0, min(255, round((value - low) * scale))) for value in counts)

    output_path = args.out or os.path.join(args.result_dir, "frequency.png")
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    write_png(output_path, width, height, pixels)
    print(f"PNG: {output_path}; min={low}; max={high}; buckets={bucket_count}")

    if args.csv:
        os.makedirs(os.path.dirname(os.path.abspath(args.csv)), exist_ok=True)
        with open(args.csv, "w", newline="", encoding="utf-8") as target:
            writer = csv.writer(target)
            writer.writerow(["bucket", "x", "y", "count"])
            for index, count in enumerate(counts):
                writer.writerow([index, index % width, index // width, count])
        print(f"CSV: {args.csv}")


if __name__ == "__main__":
    main()
