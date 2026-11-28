# Frequency result format — v1

All language implementations MUST write the same output format.

## Parameters

- `width = 1024`
- `height = 1024`
- `bucket_count = width * height = 1,048,576`
- `samples`: configurable unsigned 64-bit integer; default 16,777,216.
- `seed`: configurable unsigned 64-bit integer; default 0.
- PRNG: SplitMix64, algorithm identifier `splitmix64-v1`.
- Bucket: `output & 0xFFFFF` (the low 20 bits).

## SplitMix64

State is an unsigned 64-bit integer. For every sample:

1. Add `0x9E3779B97F4A7C15` to state modulo 2^64.
2. Let `z = state`.
3. `z = (z XOR (z >> 30)) * 0xBF58476D1CE4E5B9` modulo 2^64.
4. `z = (z XOR (z >> 27)) * 0x94D049BB133111EB` modulo 2^64.
5. Output `z XOR (z >> 31)`.
6. Increment counter `output & 0xFFFFF`.

All shifts are logical right shifts. All arithmetic wraps modulo 2^64.

## counts.bin

- Exactly 1,048,576 entries.
- Each entry is an unsigned 64-bit integer.
- Little-endian byte order.
- Entry i is the number of generated outputs assigned to bucket i.
- Sum of all entries MUST equal `samples`.
- File size MUST be 8,388,608 bytes.

## metadata.json

Required fields (the SHA-256 field is optional for producers; the validator always calculates it):

```json
{
  "format": "orb-frequency-map-v1",
  "algorithm": "splitmix64-v1",
  "seed": 0,
  "samples": 16777216,
  "width": 1024,
  "height": 1024,
  "bucket_count": 1048576,
  "bucket_mapping": "output & 0xFFFFF",
  "counts_file": "counts.bin",
  "generator": "implementation-name"
}
```

JSON may contain additional descriptive fields, but required fields and values must be preserved. If present, `counts_sha256` MUST match the SHA-256 of `counts.bin`.

## Rendering rule

Bucket i maps to pixel `(i % width, i // width)`. The visualizer maps counts to grayscale using the minimum and maximum observed counts. It MUST NOT reorder, normalize, smooth, interpolate, or otherwise alter the underlying count data. The PNG is a presentation, not the canonical data.
