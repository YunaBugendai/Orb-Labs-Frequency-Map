# Experiment 001 — Deterministic frequency map

**Status:** COMPLETED for the v1 SplitMix64 configuration across seeds 0, 1, and 42; alternate mappings and PRNG families remain future experiments.

## Question

Do independent implementations of the same deterministic PRNG produce identical frequency arrays, and what structure is visible in the resulting distribution map?

## Hypothesis

Given the same SplitMix64 v1 algorithm, 64-bit seed, sample count, and bucket mapping, Python and C++ implementations will produce byte-for-byte identical frequency arrays.

A secondary expectation is that the 20-bit bucket counts will be approximately balanced over a sufficiently large sample. This is a statistical expectation, not a promise that every bucket has exactly the same count.

## Method

- Grid: 1,024 × 1,024.
- Buckets: 1,048,576.
- Default samples: 16,777,216.
- Seeds: 0, 1, and 42.
- Algorithm: SplitMix64 v1.
- Bucket: low 20 bits of each output.
- Canonical output: little-endian uint64 frequency array.

Each implementation is run independently. The validator checks metadata, file size, count sum, and SHA-256; then compares the raw arrays. The visualizer renders the already-produced counts without changing them.

## Controls

- Identical algorithm constants and overflow semantics.
- Identical seed, sample count, and bucket mapping.
- No shared output file between generators.
- Fresh output directories for each language.
- Repeat each implementation with the same parameters.
- Record toolchain and machine details for performance experiments.

## Failure criteria

- Any output array differs across implementations.
- Sum of frequencies differs from the declared sample count.
- Metadata or binary format is invalid.
- Repeating a deterministic run changes its output.

## Interpretation limits

A successful result demonstrates deterministic cross-language agreement for this algorithm and configuration. It does not establish that all computer processes are deterministic, nor does a heatmap by itself prove randomness or non-randomness. Statistical tests and independent PRNG families would be separate experiments.

## Results

Full-scale runs completed by GitHub Actions on 2026-11-28. Each run used 16,777,216 samples and 1,048,576 buckets (expected mean = 16 per bucket). Python and C++ outputs were byte-for-byte identical for every seed.

| Seed | SHA-256 (both implementations) | Min | Max | Population variance | Chi-square | Approx. upper-tail p |
|---:|---|---:|---:|---:|---:|---:|
| 0 | `6f26eef03b22b2c33b9ddfd8f63f44a4d18eb4c8d6890554ad5051fafa76d48d` | 1 | 38 | 16.001501 | 1,048,674.375 | 0.472463 |
| 1 | `ea2258d0450a1028dd180625a28bcd65f21dd6e67ea25358e54a8d14f3be2e41` | 1 | 38 | 15.998367 | 1,048,469.000 | 0.528993 |
| 42 | `d41398d14de6ea3f669cbcdcc46d26d02b5f280d3a4a223fd2a5d31b8952afd3` | 1 | 44 | 15.996141 | 1,048,323.125 | 0.568864 |

For all three runs, the observed mean was exactly 16 and there were no empty buckets. Each chi-square test had 1,048,575 degrees of freedom; the reported p-values use the Wilson–Hilferty approximation.

### Interpretation

Across these three runs, the observed frequency distributions are consistent with the equal-probability bucket model; the diagnostic does not show a meaningful deviation. The visual map looks like fine-grained noise, with no obvious large-scale pattern. Neither the p-value nor the heatmap proves that the generator is truly random. SplitMix64 is deterministic, and this experiment does not test cryptographic unpredictability or all possible forms of dependence.

### Next experiments

1. Compare low-bit and high-bit bucket mappings as separate, pre-registered conditions.
2. Add another PRNG family as a separate algorithm version.
3. If investigating sequence dependence, use dedicated serial-correlation and bit-level tests rather than relying on the heatmap.
