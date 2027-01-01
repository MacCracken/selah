# selah — Current State

> Refreshed every release and at each port milestone. CLAUDE.md is preferences/process/procedures (durable); this
> file is **state** (volatile).

## Version

**1.2.0**, 2027-01-01: `selah_encode_ico`, which writes several RGBA pictures as one `.ico` file,
`docs/examples/png_to_ico.cyr`, which makes one of PNG files, and chitra 1.6.0, which reads them. AGNOS's site icon is
the first.

1.1.0 moved to cyrius 6.7.24 and the libraries released for it, took up every upstream fix that selah had filed or
worked around (the ledger's L1–L5, L8, L10, L19–L24), and added `selah_encode_rgba` for soorat's screenshots. 1.0.2
(tagged) added a core bundle without the HTTP client (`dist/selah-core.cyr`, `[lib.core]`). 1.0.1 was 1.0.0, the Cyrius
port (M0–M7), on chitra 1.4.1, which fixed the decoder defects and limits selah filed (port-parity §11). The Rust
crate's final release, 0.30.0 (tag `0.30.0`, commit `1a494b4`), stays frozen in `rust-old/` as the reference oracle
until WebP is ported or dropped (port plan §7). Accuracy is the bar, and Rust is the floor
([ADR 0003](../adr/0003-accuracy-is-the-bar.md)). Plan of record: [`selah-port-plan.md`](selah-port-plan.md).

## Toolchain

- **Cyrius pin**: `6.7.24` (`cyrius.cyml [package].cyrius`); a consumer needs 6.7.23 or newer (`lib/float_text.cyr`)
- **Oracle**: rustc 1.100.0 for `rust-old/` and `scripts/oracle/`

## Port progress

| Milestone | State |
|---|---|
| M0 Initialize | ✅ done 2026-11-14 |
| M1 Foundation | ✅ done 2026-11-14 |
| M2 PII and smart crop | ✅ done 2026-11-14 |
| M3 Codecs | ✅ done 2026-11-14 |
| M4 Annotation | ✅ done 2026-11-14 |
| M5 System and clients | ✅ done 2026-11-14 |
| M6 MCP profile | ✅ done 2026-11-14 |
| M7 Release 1.0.0 | ✅ done 2026-11-14, tagged `1.0.0` |

## Source

- Rust oracle: `rust-old/` (7,160 lines in `src/`, 289 tests), frozen; green from its new location (2026-11-14).
- Cyrius: `src/` holds error, version_str, log, scratch, fmtf, json, uuid, rfc3339, geometry, the generated
  debug_data, core, the generated ai_data, ai, png_enc, bmp_enc, jpeg_enc, codec, ico_enc, fsutil, raster, annotate,
  the selah facade, history, http, capture_local, capture and daimon, bundled as `dist/selah.cyr` (`[lib]`), and mcp,
  which the `[lib.mcp]` profile adds as `dist/selah-mcp.cyr` (about 10,000 lines in all, 470 of them generated
  tables). The `[lib.core]` profile leaves out the network clients (http, capture, daimon) as `dist/selah-core.cyr`,
  whose sidecar has no sandhi.
  `src/main.cyr` is the build-smoke stub.
- Surface parity: 113/113 public items, functions, methods, types, constants and re-exports
  (`scripts/surface_parity.py .`; `heartbeat` and `with_client` removed by ADR 0002 #5 and #9).
- Rust-test ledger: closed. 289 tests, 288 ported and one not applicable
  ([`rust-test-ledger.md`](rust-test-ledger.md), `scripts/rust_test_ledger.py . --check`).
- **Known limits:**
  - decoding runs about 7× (JPEG) and 9× (PNG) slower than Rust (L18, filed with chitra; it was 11× and 17× at 1.0.1);
  - ranga's bundle includes ganita, and with ganita 1.5.1 that is 53,152 B of tables in every compile. selah calls only
    ranga's `blend_row`. Not filed yet;
  - the MCP server's stdio refuses a request line over 4 MiB (ADR 0002 #25);
  - the MCP profile does not build for x86_64 PE: bote's dependency majra does not target Windows. The `[lib]` bundle
    does.

## Tests

- `cyrius test` (19 units, 3 of them in `tests/mcp/`): `tests/parity.tcyr` (the golden corpus), the ported Rust tests
  (`error`, `geometry`, `core`, `ai`, `codec`, `annotate`, `fsutil`, `integration`, `history`, `http`, `capture`,
  `daimon` and `mcp`: 274 Rust tests and 14 doctests), `ico` (the icon writer, which Rust has no counterpart of), and
  `selah.tcyr` and `core_bundle.tcyr` (the bundles, as a consumer sees them). The HTTP tests run against a loopback
  mock server on a thread (`tests/mock_http.cyr`).
- `scripts/check_core_bundle.py` compiles `core_bundle.tcyr` with only a consumer's leaves. That compile is
  warning-free, with 122,184 B of static data, 8,888 B under the advisory (68,504 B at 1.0.2; ganita's tables are the
  difference).
- `scripts/check_ico_example.py` builds the example program and reads its icons back in Python, which shares no code
  with selah or chitra.
- `tests/mcp/` (the MCP suites, the MCP golden harness, the `dist/selah-mcp.cyr` smoke test and the MCP benches) runs
  under a plain `cyrius test`: its `test.cyml` prepends bote. Under `--features mcp` every bote symbol would be
  defined twice.
- Golden corpus: 48,095 rows, every module gated, the harness output identical on x86_64 ELF, aarch64 (qemu) and
  x86_64 PE (wine); the MCP harness on x86_64 and aarch64. Re-run for 1.1.0 at cyrius 6.7.24 (port-parity §12).
  - M1's 34,863 and `ai`'s 8,457 are all class A and all pass.
  - `decode` (66): 64 ok, 2 accepted (WebP under ADR 0002 #1, CMYK under #16). A subsampled JPEG is gated on accuracy
    over the fixture and its partner turned 180° (port-parity §11); the known-defect list is empty.
  - `codec` (480): 364 ok, 116 accepted (WebP).
  - `annotate` (3,457): 3,453 ok, 4 accepted (WebP).
  - `system` (662): 654 ok, 8 accepted (WebP captures, and the ADR 0002 #21 JSON rows).
  - `mcp` (110): 106 ok, 4 accepted (WebP under ADR 0002 #1, the hoosh engine under #24), through Rust's real stdio
    server.
  - `scripts/oracle -- --reverse`: Rust decodes all 165 Cyrius-encoded images, loads all 45 Cyrius-written layers and
    lists all 3 Cyrius-written history files.
  - See [`port-parity.md`](port-parity.md) §2 and §5–§9.
- Benches: all 13 criterion benches ported, plus 6 codec, 5 M5 and 4 MCP benches with Rust numbers from
  `oracle --bench` ([`../benchmarks-rust-v-cyrius.md`](../benchmarks-rust-v-cyrius.md)).

## Dependencies

Declared in `cyrius.cyml`, vendored in `lib/` and pinned in `cyrius.lock`:

- stdlib: syscalls, string, alloc, str, fmt, io, fs, vec, hashmap, heap, math, float_text, tagged, result, freelist,
  chrono, random, process, thread, bayan, sandhi, sakshi
- chitra 1.6.0 (brings sankoch 2.10.2's zlib profile), ranga 2.5.0
- optional, feature `mcp`: bote 3.9.0 (brings libro 2.15.0, majra 2.13.1, patra 1.17.3, sigil 3.14.9)
- test scope: assert, bench

Every build of selah's own units prints the tolerated `warning: large static data` advisory (the deps' aggregate
tables; CLAUDE.md). A consumer's compile of the core bundle has no sandhi and does not.

## Consumers

soorat (its screenshot profile takes the core bundle, and has its own copies of the encoders until it moves to
`selah_encode_rgba`). taswir, aethersafta and kiran are planned; none is in Cyrius yet. Rust consumers stay on 0.30.x.

## Waiting on other repos

- daimon: `/v1/screen/*` routes (`daimon/docs/development/issues/2026-11-14-selah-screen-capture-routes.md`, L9)
- chitra: decode speed (`chitra/docs/development/issues/2026-11-14-decode-throughput-is-about-20x-rust-image.md`, L18),
  open for PNG; its other seven selah issues closed in chitra 1.4.0 and 1.4.1
- ranga: a bundle without ganita (above). Not filed yet
- majra: a build for x86_64 PE. Not filed

## Next

soorat takes `selah_encode_rgba`, from 1.1.0 on. [`roadmap.md`](roadmap.md) schedules the rest: 1.3.0 for the
selah-side items unblocked now (CMYK conversion, a format-aware metadata scan, MCP path confinement and a render
budget), 1.4.0 for the live services, 1.5.0 for WebP and retiring `rust-old/`. Each ledger row leaves when its
upstream fix lands.