# Orb! generator adapter

This directory defines the required adapter contract for Orb!.

The Orb! generator must implement the exact algorithm and binary output contract in [../../protocol/output-format.md](../../protocol/output-format.md). It must write:

- `counts.bin`: 1,048,576 little-endian unsigned 64-bit counters.
- `metadata.json`: required v1 metadata.

The Orb! implementation must use unsigned 64-bit wraparound for SplitMix64 arithmetic. If Orb! does not yet support a required integer operation or binary file operation, document that limitation rather than silently changing the algorithm.

No Orb! source or repository has been modified as part of setting up this experiment. This adapter will be implemented only after the language syntax and standard-library capabilities are verified against the current Orb! toolchain.
