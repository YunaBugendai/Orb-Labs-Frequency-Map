# Experiment 001 — Deterministic frequency map

**Status:** COMPLETED for the v1 SplitMix64 configuration; additional seeds, mappings, and PRNG families remain future experiments.

## Question

Do independent implementations of the same deterministic PRNG produce identical frequency arrays, and what structure is visible in the resulting distribution map?

## Hypothesis

Given the same SplitMix64 v1 algorithm, 64-bit seed, sample count, and bucket mapping, Python, C++, and Orb! implementations will produce byte-for-byte identical frequency arrays.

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

No fresh, independently verified run results have been recorded yet.
