# Orb Labs — Frequency Map

A reproducible experiment for studying the output distribution of deterministic pseudo-random number generators across programming languages.

## Research question

When the same deterministic algorithm, seed, and parameters are implemented in different languages, do they produce identical frequency data? What distribution patterns appear when those frequencies are rendered as a square heatmap?

**This experiment does not test whether computers are fundamentally random.** SplitMix64 is a deterministic pseudo-random number generator (PRNG). Identical inputs should produce identical outputs. The experiment examines implementation agreement and the distribution of generated values.

## Experiment v1

| Parameter | Value |
|---|---:|
| Grid | 1,024 × 1,024 |
| Frequency buckets | 1,048,576 |
| Default samples | 16,777,216 |
| PRNG | SplitMix64 |
| Default seed | 0 |
| Bucket mapping | low 20 bits of each 64-bit output |
| Count storage | unsigned 64-bit integers, little-endian |

Each bucket index maps directly to one pixel: `x = index % 1024`, `y = index // 1024`. Pixel brightness is derived from that bucket's count. The visualizer does not generate numbers or modify counts.

## Repository layout

- `generators/python/`: reference Python implementation.
- `generators/cpp/`: C++ implementation.
- `visualizer/`: converts a completed result into PNG (and optional CSV).
- `validator/`: checks result structure, metadata, and count totals.
- `analysis/`: computes statistical diagnostics from canonical frequency data.
- `protocol/`: machine-readable output contract.
- `experiments/`: experiment records and run notes.

## Run

### Python generator

```bash
python generators/python/generate.py --out results/python
```

### C++ generator

Compile with a C++17 compiler:

```bash
g++ -O3 -std=c++17 generators/cpp/main.cpp -o frequency-generator
./frequency-generator --out results/cpp
```

Both generators accept `--seed` and `--samples`. Use identical values when comparing implementations.

### Validate and visualize

```bash
python validator/validate.py results/python
python visualizer/render.py results/python --out results/python/frequency.png
```

Optional CSV export:

```bash
python visualizer/render.py results/python --out results/python/frequency.png --csv results/python/frequencies.csv
```

To compare two implementations:

```bash
python validator/validate.py results/python --compare results/cpp
```

The validator compares the exact binary frequency arrays, not the rendered PNGs.

## Output files

Every generator writes:

- `counts.bin`: exactly 1,048,576 little-endian unsigned 64-bit counters.
- `metadata.json`: parameters and algorithm identifier; generators may include a SHA-256 digest.

Do not compare runs with different seeds, sample counts, bucket mappings, or algorithm versions.

## Statistical diagnostics

`analysis/analyze.py` computes the expected and observed bucket counts, empty buckets, population variance, Pearson chi-square statistic, and a Wilson–Hilferty upper-tail p-value approximation when the expected count per bucket is at least 5. This is a diagnostic under an independent-uniform-output null model; it is not a proof of randomness. The full-scale GitHub Actions matrix repeats the default 16,777,216-sample experiment with seeds 0, 1, and 42. For each seed it compares Python and C++ arrays, analyzes the distribution, renders a PNG, and uploads the raw data and analysis as a 14-day artifact.

## Scientific controls and limitations

1. A matching result across languages establishes implementation agreement for this test, not universal randomness.
2. A heatmap can expose structure, but visual appearance alone is not a statistical test.
3. The low 20 output bits are used deliberately and identically in every implementation. A later experiment can compare low-bit, high-bit, and modulo mappings as separate conditions.
4. SplitMix64 is deterministic. Repeating a run with the same seed and parameters should reproduce the same counts.
5. Record compiler version, runtime version, operating system, and hardware separately when studying performance. Do not infer speed from a single unrecorded run.

See [protocol/output-format.md](protocol/output-format.md) for the exact file contract.
