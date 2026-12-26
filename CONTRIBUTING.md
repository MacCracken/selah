# Contributing to Selah

Thank you for your interest in contributing to Selah!

## Development

1. Fork and clone the repository
2. Install Cyrius at the version `cyrius.cyml` pins (`[package].cyrius`)
3. Run `cyrius deps --features mcp`, then `cyrius test`, to verify your environment
4. Make your changes
5. Run the checks in [`docs/development.md`](docs/development.md) before submitting; CI runs the same ones

## Pull Requests

- Keep PRs focused on a single change
- Include tests for new functionality
- Include benchmarks for performance-sensitive changes
- Update CHANGELOG.md
- Leave `rust-old/`, `lib/` and the generated files (`tests/golden/`, `src/ai_data.cyr`, `src/debug_data.cyr`,
  `dist/`) to their generators

## Testing

- Unit tests: `tests/<module>.tcyr`, a suite per module, and `tests/mcp/` for the MCP server
- Golden corpus: `tests/parity.tcyr` replays the Rust crate's answers in `tests/golden/`
- Benchmarks: `tests/selah.bcyr` and `tests/mcp/mcp.bcyr`

## Benchmarks

Run benchmarks with history tracking:

```bash
./scripts/bench-history.sh
```

This appends to `bench-history.csv`. [`docs/benchmarks-rust-v-cyrius.md`](docs/benchmarks-rust-v-cyrius.md) sets the
results beside Rust's.
