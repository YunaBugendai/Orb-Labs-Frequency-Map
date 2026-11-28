# Experiment 001 — Deterministic frequency map

**Status:** COMPLETED for the v1 SplitMix64 configuration; additional seeds, mappings, and PRNG families remain future experiments.

## Question

Do independent implementations of the same deterministic PRNG produce identical frequency arrays, and what structure is visible in the resulting distribution map?

## Hypothesis

Given the same SplitMix64 v1 algorithm, 64-bit seed, sample count, and bucket mapping, Python and C++ implementations will produce byte-for-byte identical frequency arrays.

A secondary expectation is that the 20-bit bucket counts will be approximately balanced over a sufficiently large sample. This is a statistical expectation, not a promise that every bucket has exactly the same count.

## Method

- Grid: 1,024 × 1,024.
- Buckets: 1,048,576.
- Default samples: 16,777,216.
- Seed: 0.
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

Full-scale run completed by GitHub Actions on 2026-11-28.

- Configuration: SplitMix64 v1, seed 0, 16,777,216 samples, 1,048,576 buckets (expected mean = 16 per bucket).
- Python and C++ outputs were byte-for-byte identical.
- SHA-256 of both `counts.bin` files: `6f26eef03b22b2c33b9ddfd8f63f44a4d18eb4c8d6890554ad5051fafa76d48d`.
- Observed bucket counts: minimum 1, maximum 38; no empty buckets.
- Observed mean: 16.000000; population variance: 16.001501.
- Pearson chi-square: 1,048,674.375 with 1,048,575 degrees of freedom.
- Wilson–Hilferty transformed z approximation: 0.0691; approximate upper-tail p-value: 0.4725.

### Interpretation

The observed frequency distribution is consistent with the equal-probability bucket model for this run; the diagnostic does not show a meaningful deviation. The visual map looks like fine-grained noise, with no obvious large-scale pattern. Neither the p-value nor the heatmap proves that the generator is truly random. SplitMix64 is deterministic, and this experiment does not test cryptographic unpredictability or all possible forms of dependence.

### Next experiments

1. Repeat with several independent seeds and compare the distribution summaries.
2. Compare low-bit and high-bit bucket mappings as separate, pre-registered conditions.
3. Add another PRNG family as a separate algorithm version.
4. If investigating sequence dependence, use dedicated serial-correlation and bit-level tests rather than relying on the heatmap.
