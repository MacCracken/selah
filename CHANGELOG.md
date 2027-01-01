# Changelog

All notable changes to Selah will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [1.2.0] - 2027-01-01

It writes `.ico` files, and takes the chitra that reads them.

### Added

- **`selah_encode_ico(pics, len_out, detail_out = 0): Result`** (`src/ico_enc.cyr`) writes several RGBA pictures as one
  `.ico` file, each picture a PNG inside. `pics` is a vec of `*SlImage`.
  - Ok holds the bytes (`selah_bytes_free`), with their count in `len_out`. The pictures stay the caller's.
  - They are written in the order given. A side is 1 to 256, and a picture need not be square. Two pictures of the same
    size are both written, as the format allows.
  - No pictures, more than 65,535, a picture without pixels or with a side out of range, a file past 4 GiB and a refused
    allocation are `SL_ERR_ANNOTATION`, each with its reason, such as
    `failed to encode icon: picture 2 of 4 is 512 x 512, and a side is 1 to 256`. All pictures are checked before the
    first is encoded. Without memory for the reason, the error is the same and its detail is 0. chitra and ImageMagick
    read at most 1,024 pictures from one file; selah writes more when asked to.
  - It is in all three bundles, and no `SL_FMT_*`: capture, annotation and the MCP tools don't offer icons. selah does
    not read them; chitra does, from its 1.6.0 on.
  - Files of the sizes 16, 32, 64 and 256, with transparent pixels, were read back pixel for pixel by ImageMagick 7, by
    chitra 1.6.0, and by the Python code of `scripts/check_ico_example.py`. `tests/ico.tcyr` has chitra read back whole
    files, each picture by its number. The writer's
    tests give the same results on x86_64, aarch64 (qemu) and x86_64 PE (wine). No Windows has opened one.
- **`docs/examples/png_to_ico.cyr`**, a program that makes an icon file of PNG files. AGNOS's site icon is the first one
  made with it. CI builds and runs it (`scripts/check_ico_example.py`).

### Changed

- **chitra 1.4.2 → 1.6.0.** It reads 16-bit PNGs unrounded and icons, each through calls of its own, and selah calls
  neither: a capture that is an icon is refused as before, because selah looks at the format itself first.

## [1.1.0] - 2026-12-24

Cyrius 6.7.24 and the libraries released for it, and a public encoder for raw pixels. Most of what selah had worked
around or filed with cyrius, sandhi, bayan, sankoch, bote and hoosh is fixed there, so those workarounds are gone, and
several limits with them. **selah now needs cyrius 6.7.23 or newer**: the three bundles' tests pass at 6.7.23, and at
6.7.22 the bundle cannot be resolved (`lib/float_text.cyr` is missing).

### Added

- **`selah_encode_rgba(rgba, w, h, fmt, quality, len_out, detail_out = 0): Result`** (`src/codec.cyr`) encodes RGBA8
  pixels that are in no file, a renderer's frame, as PNG, JPEG or BMP. Requested by soorat for its screenshots
  (`docs/development/issues/archived/2026-11-15-public-raw-rgba-encoders.md`, resolved).
  - Ok holds the bytes (`selah_bytes_free`), with their count in `len_out`. `quality` is JPEG's, held to 1..100;
    selah's other functions encode at 75.
  - WebP and an unknown format are `SL_ERR_UNSUPPORTED_FORMAT`. No pixels, a side below 1, a JPEG side over 65,535,
    more pixels than the format's writer takes, and a refused allocation are `SL_ERR_ANNOTATION`, each with its reason.
  - It is in all three bundles, `dist/selah-core.cyr` included.

### Changed

- **An MCP request over stdio can be 4 MiB long** (it was 131,072 bytes, about 1,950 bare rectangles in one
  `selah_annotate` call). The 10,000 annotations the tool accepts fit, at up to about 400 bytes each. A longer line is
  still refused with `-32700 parse error: line too long`. This is `selah_run_server`'s limit; a server built on
  `selah_mcp_dispatcher` has its own transport's (ADR 0002 #25).
- **OCR sends hoosh a larger image.** hoosh takes a request of 8 MiB since 2.13.2, so an image is re-encoded or
  shrunk only when its request is over that (1 MiB before).
  - An older hoosh still works. When a request over 1 MiB gets a 413, or its connection breaks, hoosh is asked once
    more with the image fitted under 1 MiB. hoosh before 2.13.2 refuses such a request before it has read it, so its
    client usually sees the connection break, not the 413.
  - A PNG of 2,630,444 bytes was read three times out of three through hoosh 2.13.1 and through hoosh 3.0.2, each with
    a stand-in for the model's provider. No real provider's model has been asked (ADR 0002 #6).
  - hoosh 2.13.2 also passes images to Anthropic, Gemini and Ollama models.
- **An answer over the size limit is told as one.** An answer whose declared length is more than 64 KiB over the limit
  gets the usual `response too large (N bytes, limit M)`, and one that passes the limit by as much without declaring a
  length gets `response too large (over M bytes)`. Both were reported as a malformed answer (ADR 0002 #22).
- **An integer from 2^63 to 2^64 − 1 keeps its digits** in the `invalid redaction target` message, as in Rust's; it was
  shown as the nearest double.
- **JSON with a raw control character inside a string is refused**, a line break in a model's OCR answer for one, as
  JSON requires and serde_json does. 1.0.2 accepted it.
- **A history entry whose nanoseconds are outside 0 to 1,999,999,999 is refused** by `SlHistoryStore_record`, with
  `failed to serialize history entry: …`. 1.0.2 wrote a wrong time for it.
- **The clipboard's failure texts** (ADR 0002 #23). `wl-copy` and `xclip` are run by the stdlib's `exec_feed`.
  - A tool that crashes is reported by its signal, without ` (core dumped)`.
  - When the pipes or the process for a tool cannot be had, the text is `it could not be started`, without the system's
    reason. A file on `PATH` that the system cannot run is still told as `exit status: 127`.
  - A tool is looked for only in the absolute directories of `PATH`, and nowhere when `PATH` is unset.
  - A deadline that the host sets with `proc_set_timeout_ms` applies, as `clipboard tool failed: timed out`.

### Fixed

- **`SlHooshClient_ocr` when memory runs out.** The image, the request and the answer are on the freelist, and an
  allocation refused there could end the process, crash it, or leave a piece out of the request. The call fails with
  an error now, `out of memory` where the allocation was selah's own. `SlDaimonClient_register_agent` could be sent
  without its API key in the same way. A client or a configuration that there is no memory for is 0, and a call through
  such a client says `out of memory`. `tests/daimon.tcyr` refuses the freelist allocations of whole calls one after
  another, with a short and a 20,000-byte model name.
- **A PNG of pixels that do not compress was refused** with `failed to encode image: out of memory or out of range`. Of
  square images with noise in all four channels, 1.0.2 encoded every size up to 64 × 64 pixels and refused every one
  from 65 × 65 to 400 × 400, and 512 × 512 and 1,000 × 1,000. The buffer has the size that sankoch asks for now: 1.1.0
  encodes all of them, and `tests/codec.tcyr` encodes 512 × 512 pixels of such noise and reads them back.
- **The OCR prompt could be overwritten.** It was built once on the heap and kept in a global, so a program that
  scopes selah's calls with `alloc_push` and `alloc_pop` sent other data in its place on the next call. It is a string
  constant now.
- **Decoding base64 no longer grows the process.** Each decoded image stayed in memory until the program ended, which
  mattered for the MCP server's captures. It is on the freelist now (bayan 1.11.2's `_a` form).
- **The LICENSE notice** now says version 3 of the License only, as the manifest and the README always did.
- **The tests clean up behind them.** A run that passed left 16 folders of the MCP tests and a PNG of the core bundle's
  test in `/tmp`.

### Performance

The fastest of five runs, 1.0.2 (cyrius 6.7.18) and 1.1.0 (cyrius 6.7.24) alternating on a busy machine. Every bench,
and Rust's figures, are in [docs/benchmarks-rust-v-cyrius.md](docs/benchmarks-rust-v-cyrius.md); none is slower.

| Bench | 1.0.2 | 1.1.0 |
|---|---|---|
| `encode_png_512` | 55.4 ms | 21.7 ms |
| `decode_png_512` | 18.2 ms | 9.94 ms |
| `encode_jpeg_512` | 32.4 ms | 24.1 ms |
| `decode_jpeg_512` | 17.3 ms | 12.2 ms |
| `render_to_image_64x64` | 1.18 ms | 0.36 ms |
| `history_list_1000` | 8.77 ms | 4.22 ms |
| `capture_parse_1mb` | 18.9 ms | 2.49 ms |
| `mcp_annotate_8x8_stdio` | 315 µs | 120 µs |

Most of it comes from the compiler, sankoch and bayan. In selah itself the PNG filter now works on eight bytes at a
time and writes the same bytes. For one 256 × 256 frame, the filter takes 3.8 ms where it took 9.6 ms, and the whole
PNG 20.2 ms where it took 45.7 ms; both pairs have the compiler's gain in them.

### Dependencies

- cyrius 6.7.18 → 6.7.24; chitra 1.4.1 → 1.4.2, ranga 2.4.0 → 2.5.0, and for the MCP bundle bote 3.8.15 → 3.9.0. If
  you take `dist/selah-mcp.cyr`, move your own `[deps.bote]` tag to 3.9.0: the bundle calls a function that is new
  there.
- **The core bundle's static data rose from 68,504 B to 122,184 B**, 8,888 B under the compiler's advisory. ranga
  includes ganita, and ganita 1.5.1's tables for correctly rounded functions take 53,152 B. selah uses none of them; a
  ranga bundle without ganita would take them out again. The full bundle's fell from 177,088 B to 166,952 B, because
  sigil's buffers shrank by more than that.
- Two stdlib modules are new in the bundles' sidecars: `float_text` and `heap`.

### Removed

- `src/spawn.cyr`, and selah's own float printer, RFC 3339 writer, JSON number pre-pass, history heap and spare arena
  chunk: the stdlib has each now. They were private.
- The deadlines per read and per write that selah set beside the one for the whole call: sandhi's `total_ms` bounds a
  blocked read since 1.14.0.

### Not in this release

- WebP is still refused, and so is CMYK JPEG; the CMYK conversion moves to 1.2.0 on the
  [roadmap](docs/development/roadmap.md), whose later versions move up by one as well.
- Capture still has no live daimon to talk to: daimon has no `/v1/screen/*` routes.
- The MCP bundle does not build for Windows, because majra does not.

### Verified

- **The CI steps pass at 6.7.24.** 18 test units, 1,005 assertions (797 in 1.0.2), also with `--bounds`; the golden
  corpus's 48,095 rows give the counts they gave in 1.0.2.
- **The three targets.** `parity.tcyr`, `selah.tcyr` and `core_bundle.tcyr` print identical output on x86_64 ELF,
  aarch64 (qemu) and x86_64 PE (wine), and the MCP suites on x86_64 and aarch64. `capture.tcyr` passes on x86_64 and
  aarch64; under wine 12 of its 84 checks fail (10 of 64 in 1.0.2), all of them the clipboard's, which run `/bin/sh`.
- **CI's installer** is downloaded first and then run, with retries. Piped into `sh`, a failed download passed for a
  finished install.

### Docs

- CONTRIBUTING.md and SECURITY.md describe the Cyrius library; they still named the Rust crate's files and `make
  check`.

## [1.0.2] - 2026-12-03

A core bundle without the network clients, for consumers that annotate, redact, encode or copy to the clipboard but
never call daimon or hoosh. Requested by soorat, whose screenshot profile could not take selah: the full bundle's
static data is over the compiler's 128 KiB advisory in any including compile
(`docs/development/issues/archived/2026-12-03-a-bundle-without-the-http-client.md`, resolved). No API changed.

### Added

- **`dist/selah-core.cyr`, the `[lib.core]` profile** (`cyrius.cyml`). It holds everything in `dist/selah.cyr` except
  the network clients: `src/http.cyr`, `src/capture.cyr`'s daimon client and `src/daimon.cyr`.
  - Its sidecar, `dist/selah-core.deps`, drops `sandhi`, and with it `tls` and `sigil`.
  - A consumer takes it with `modules = ["dist/selah-core.cyr"]`.
  - Measured over a consumer's stdlib leaves (soorat's probe P33): the full bundle adds 163,264 B of static data, of
    which `sandhi` is 113,376 B, and the core bundle adds 54,880 B. A consumer's compile of the core bundle alone
    holds 68,504 B, where the full bundle's holds 177,256 B.
- **`tests/core_bundle.tcyr`**: the core bundle as a consumer sees it (12 assertions). It covers the types, the three
  encoders, `annotate_image`, `redact_image`, PII detection, the history, `save_to_file`, the session type and
  `SL_VERSION`.
- **`scripts/check_core_bundle.py`** (CI and the cleanliness check). `cyrius test` prepends sandhi to every unit, so
  this check compiles the unit as a consumer's compile has it:
  - the bundle names no network leaf, holds no network module and calls no network name;
  - `tests/core_bundle.tcyr` compiles with only the sidecar's leaves and the named dependencies' bundles;
  - that compile must be warning-free and pass, and the check reports its static data.

  Six broken inputs make it fail: a network leaf in the sidecar, an `http.cyr` module, a call to `_sl_http_call`, the
  full bundle in the core bundle's place, a failing assertion, and a missing leaf (`bayan`).

### Changed

- **`src/capture.cyr` is split.** The capture client's local half moved to the new `src/capture_local.cyr`, so the
  core bundle has it without the HTTP client:
  - `SlCaptureClient_save_to_file`, `selah_detect_session_type` and `SlCaptureClient_copy_to_clipboard`;
  - their helpers, and `SlSessionType`.

  `capture.cyr` keeps the daimon client. No function changed. `dist/selah.cyr` holds the same code, with
  `capture_local.cyr` placed before `capture.cyr`.
- **`_sl_truncate`** (the longest UTF-8 prefix within a byte count) moved from `src/http.cyr` to `src/json.cyr`, beside
  the other UTF-8 helpers. The clipboard's error text uses it.

### Verified

- **The cleanliness check is clean.** 18 test units pass, with no warning besides the tolerated `large static data`.
  - The golden corpus's counts are unchanged.
  - distlib (three bundles), fmt, lint, vet, the build, the benches, `deps --locked` (with and without `mcp`) and
    audit all pass.
  - Surface parity has 0 missing, and the Rust-test ledger has 288 of 289 tests ported and 1 n/a.
  - The README example and the core-bundle check pass, and there is no `@unsafe` and no abort.
- **The three targets.** `parity.tcyr`, `selah.tcyr` and `core_bundle.tcyr` print identical output on x86_64 ELF,
  aarch64 (qemu) and x86_64 PE (wine).
  - `capture.tcyr` passes on x86_64 and aarch64.
  - Under wine it fails 10 of 64, with output identical to 1.0.1's: the failures are not from this change.

## [1.0.1] - 2026-11-14

chitra 1.4.1. chitra 1.4.0 and 1.4.1 answered the decoder issues selah filed at M3, and this release takes them up:
more files decode, they decode more accurately and faster, and a decode's memory goes back.

### Changed

- **chitra 1.3.1 → 1.4.1** (`cyrius.cyml`, `cyrius.lock`). It brings no new dependency, and sankoch stays at 2.8.9.
- **Progressive JPEG decodes** (ADR 0002 #2 closed, ledger L15). It was refused with `SL_ERR_UNSUPPORTED_FORMAT`.
  The fixture decodes to exactly the pixels of the baseline file with the same coefficients, and more accurately
  than Rust (mean error 1.724 against 1.808).
- **Subsampled JPEG is upsampled as libjpeg does** (L12): interpolated, not box. On the 4:2:0 fixtures the mean error
  against the source fell from 2.345 to 1.724, now ahead of Rust's 1.808.
- **5- and 6-bit BMP channels round to the nearest level** (L13). The 16-bpp fixtures now match the format's values
  exactly.
- **Images over 16.7 megapixels decode** (L17). selah's own limits are the only ones that apply: 32,768 px a side,
  and 512 MiB for the decoded buffer.
- **A decode's memory goes back** (L16). chitra decodes through the freelist (`chitra_image_decode_budget_via`), and
  `SlImage_free` returns the image. Through chitra 1.3.1 every decode stayed with the process, which mattered for
  the MCP server.
- **A 32-bpp `BI_RGB` BMP is opaque by chitra's own decode** (L11), so selah's guard is gone.
- **Faster decoding** (L18). In an interleaved A/B against 1.0.0, the 512 × 512 JPEG went from 48.9 ms to 14.8 ms
  and the PNG from 19.3 ms to 15.5 ms. Against Rust measured at the same moment, they are 11× and 17×, from 38× and
  21×. What is left of a PNG decode is mostly sankoch's inflate, filed there.
- **Still refused:** WebP (ADR 0002 #1), and CMYK JPEG (#16). chitra 1.4.0 now returns CMYK samples, and the
  conversion to RGB is selah's, scheduled for 1.1.0.

### Verified

- **Golden corpus:** the oracle stops marking the progressive fixture as a refusal. The known-defect list reported
  each fix as a failure until its row came off.
  - `decode`: 64 ok, 2 accepted, 0 upstream (was 55 / 3 / 8). The known-defect list is empty.
  - `codec`: 364 ok, 116 accepted.
  - `annotate`: 3,453 ok, 4 accepted.
  - The harness output is identical on x86_64 ELF, aarch64 and x86_64 PE.
- **Subsampled JPEG is gated on accuracy over a pair**, with the maintainer's approval
  ([port-parity.md §11](docs/development/port-parity.md)).
  - chitra matches libjpeg byte for byte. zune-jpeg, Rust's decoder, rounds its upsampling differently, so on a
    gradient one of them leads by direction: mirroring the image reverses the lead.
  - Each subsampled fixture now has a partner turned 180°. The row passes when the port's mean error over the pair is
    within 0.050 of Rust's, and its worst pixel within 2 of Rust's worst.
  - Conformance with Rust (K_jpeg) applies without subsampling only.
  - Every subsampled row passes. The new gate run against 1.0.0's box upsampling fails all of them.
- **Tests:** `tests/codec.tcyr` checks that progressive decodes, and that 1,000 decodes leave resident memory within
  4 MiB.
  - Through the freelist, resident memory grows by nothing.
  - Through the bump heap it grows by 66 MiB, which fails the check.
  - Returning the memory costs about 1 ms of a 512 × 512 decode.
- **Benchmarks:** Rust's codec numbers were re-measured. The M3 figures had been taken under load and were about
  2× slow, which made the ratios look better than they were. On a quiet machine selah encodes PNG at 9.7× Rust,
  BMP at 1.8× and JPEG at 4.5×
  ([benchmarks-rust-v-cyrius.md](docs/benchmarks-rust-v-cyrius.md)).

### Filed

- **sankoch:** inflate runs 12–49× slower than fdeflate on the same streams, and is now most of a PNG decode
  (`sankoch/docs/development/issues/2026-11-14-inflate-is-most-of-a-png-decode.md`).
- **chitra:** the decode-throughput issue, still open, gained the same-moment numbers: JPEG 11× Rust and PNG 17×.

### Docs

- The roadmap now holds only open work, scheduled by version: 1.0.x as upstream fixes land, 1.1.0 for the
  selah-side items, 1.2.0 for the live services, 1.3.0 for WebP and retiring `rust-old/`, and later work carried
  from the Rust roadmap.
- ADR 0002 #2 is closed and #16 updated. The ledger rows L11–L17 are closed or handed to selah, and L18 updated.

## [1.0.0] - 2026-11-14

**selah is a Cyrius library.** 1.0.0 ports the Rust crate 0.30.0, which is frozen in `rust-old/` as the reference
oracle ([port plan](docs/development/selah-port-plan.md), [ADR 0001](docs/adr/0001-cyrius-port-with-rust-oracle.md)).
Accuracy is the bar, and Rust is the floor, not behaviour to imitate ([ADR 0003](docs/adr/0003-accuracy-is-the-bar.md)).
The Rust crate stays at 0.30.x on crates.io for Rust consumers.

### Breaking

Every change from Rust 0.30.0's API and behaviour is a row of [ADR 0002](docs/adr/0002-port-api-divergences.md), with
how parity still compares it. In short:

- **A Cyrius API.** `selah_<name>` functions, `Sl<Name>` types with `Sl<Name>_<method>`, `SL_*` constants and enum
  members (#11). Errors are `SL_ERR_*` codes in a `Result`, with the text through an optional `detail_out` (#10).
  The clients are blocking with deadlines, not `async` (#8). Consumers include `dist/selah.cyr`, or
  `dist/selah-mcp.cyr` for the MCP server.
- **The clients speak to the live Cyrius services** (#4, #6, #7): daimon's `POST /v1/agents`, and hoosh's chat
  completions for OCR, which needs a model. `heartbeat` (#5) and `with_client` (#9) are gone.
- **Refused for now, each filed upstream:** WebP (#1), progressive JPEG (#2), CMYK JPEG (#16), images over 16.7 MP.
- **Fixed where Rust was wrong:** JPEG encoding to the exact mathematics (#17), a layer with a non-finite region
  is refused rather than saved unreadable (#19), JSON defects serde ignored are refused (#21).
- **Files are written atomically and private** (#18): layers, screenshots and the MCP outputs.
- **The MCP server** (#24, #25): annotations in `tools/list`, schema violations as `isError` results, `serverInfo`
  is selah's, and a 128 KiB request line over stdio.

### Verified

- **Golden corpus:** 48,095 rows in 12 modules, generated from Rust 0.30.0 and replayed on every `cyrius test`; the
  harness output is identical on x86_64 ELF, aarch64 and x86_64 PE, and the MCP harness's on x86_64 and aarch64
  (the MCP profile does not build for Windows: bote's dependency majra does not target it)
  ([port-parity.md](docs/development/port-parity.md)).
  Rust decodes all 165 images the port encodes, loads all 45 layers it writes and lists its history files
  (`oracle --reverse`).
- **Rust's tests:** all 289 accounted for, 288 ported and one not applicable
  ([rust-test-ledger.md](docs/development/rust-test-ledger.md), `scripts/rust_test_ledger.py --check` in CI).
- **Surface:** all 113 public items of the Rust crate (functions, methods, types, constants, re-exports) have a
  counterpart (`scripts/surface_parity.py`).
- **Benchmarks:** the 13 criterion benches and 15 Cyrius-only ones beside Rust's numbers
  ([benchmarks-rust-v-cyrius.md](docs/benchmarks-rust-v-cyrius.md)); the series starts in `bench-history.csv`.
- **Gates:** a warning-free build and test, `test --bounds`, `cyrius audit`, `distlib --check` for both bundles,
  `deps --locked` for both profiles, no `@unsafe` and nothing that aborts in `src/`.

### Port — M7 (release)

- **The Rust-test ledger** (`scripts/rust_test_ledger.py`, after tanmatra's): each `#[test]` and doc test of
  `rust-old/` matched to its Cyrius test group, or a reason; `docs/development/rust-test-ledger.md` is generated, and
  CI checks it. Two group titles were corrected so the match is exact.
- **Full surface parity:** `scripts/surface_parity.py` now checks public types and `lib.rs`'s re-exports too. It
  found Rust's `Screenshot` missing: `SlScreenshot` is added to `core.cyr` (its serde derives stay uncarried; nothing
  reads or writes one).
- **Docs rewritten for Cyrius:** the README (its example is compiled and run in `tests/selah.tcyr`, and
  `scripts/check_readme_example.py` keeps the two equal), `docs/development.md`, `docs/architecture/overview.md` and
  the getting-started guide. `docs/mcp-tools.md` came with M6.
- **`scripts/bench-history.sh`** (ranga's), appending every Cyrius bench to `bench-history.csv`.
- **CI:** the ledger, the README example, and a check that `src/` has nothing that aborts.
- **`VERSION` 1.0.0**, and `SL_VERSION` with it (the User-Agent and the MCP `serverInfo`).
- A suspected codec regression was measured away: M4's tree and this one give the same codec times back to back;
  the doubled figures of one run were another process's load.

### Port — M6 (MCP profile)

- **`src/mcp.cyr`**, in a new `[lib.mcp]` profile bundled as `dist/selah-mcp.cyr` (its consumer declares bote):
  - the five tools on bote 3.8.15, with Rust's names, descriptions and input schemas, and `selah_ocr` and
    `selah_history` read-only (`selah_ocr` open-world);
  - every answer is Rust's: a text block holding the payload as serde_json prints it (keys sorted), or `isError` with
    Rust's message;
  - paths are checked as Rust checked them: no `..` and no NUL; an input must be a regular image file of at most
    256 MiB; an output must carry an image extension and must not be an existing symlink, directory or device;
  - `selah_history`'s `since` is read as chrono's `parse_from_rfc3339` reads it, strictly, with its error texts;
  - `selah_mcp_dispatcher(api_url, history)` is public, `selah_run_server` serves stdio, and
    `selah_mcp_set_hoosh_config` gives `selah_ocr`'s hoosh engine its model.
- **`src/json.cyr`:** the JSON string writer behind every JSON selah writes finds plain runs a word at a time and
  assembles its output in a 4 KiB chunk (a 782-byte payload 16.9 → 9.15 µs; 64 KiB 1.31 → 0.285 ms). Also
  `_sl_json_value_fmt`, serde_json's `Value` Display.
- **`src/scratch.cyr`:** one spare 64 KiB chunk kept between arenas (L24), where each arena mapped a fresh one:
  6.2 µs a call to 0.18 µs.
- **`src/fsutil.cyr`:** `_sl_write_atomic_nosync`. The MCP outputs and `CaptureClient::save_to_file` stay atomic
  and private but drop the fsync (28.7 ms a file to 0.76 ms).
- **`src/rfc3339.cyr`:** the `+00:00` form chrono's `to_rfc3339` writes.
- **Divergences (ADR 0002):**
  - #24: `tools/list` carries the annotations; a schema violation is an `isError` result (bote 3.x, SEP-1303), not
    −32602; `serverInfo` is selah's; the hoosh engine needs a model; the dispatcher is public.
  - #25: bote's stdio refuses a request line over 128 KiB, about 1,950 bare annotations (filed, L23).
  - #18 extended: the MCP outputs written atomically, without the sync.
- **Golden:** a new `mcp` module, 110 rows (106 ok, 4 accepted), through Rust's real stdio server: the oracle runs
  itself as `--mcp-serve` in a session directory per row, with a one-shot daimon for captures. Responses are compared
  byte for byte with the directory, times and ids masked, and written images pixel for pixel. Identical on x86_64
  and aarch64 (qemu). Two mutation probes showed the gates bite.
- **Tests:** `tests/mcp/`, run by a plain `cyrius test` (its `test.cyml` prepends bote):
  - `mcp.tcyr`: 40 Rust tests (`test_run_async_inside_current_thread_runtime` is n/a: the port has no async
    runtime), the stdio transport end to end on both sides of bote's line, the hoosh engine through a mock,
    `serverInfo`, and strict RFC 3339 (114 assertions);
  - `parity_mcp.tcyr` (the golden rows) and `bundle.tcyr` (`dist/selah-mcp.cyr` as a consumer sees it);
  - `core.tcyr`: the JSON string writer against a byte-by-byte one, every byte value at every position in a word.
- **Benches** (`tests/mcp/mcp.bcyr`, with Rust's numbers from `oracle --bench`, both through stdio on the same
  tmpfs): the round trip 1.3×, `tools/list` 1.0×, `selah_annotate` on 8 × 8 4.4× (sankoch L20, chitra L18),
  `selah_history` 3.0× (bayan L21).
- **Filed:** bote: the stdio line limit has no setter (L23). Appended selah's data point to cyrius's freelist issue
  (every block over 4 KiB is a fresh mapping, L24).
- **Oracle:** `tools/list` rows sorted by name, as Rust's bote lists its tools in HashMap order, which changed between
  runs.

### Port — M5 (system and clients)

- **`src/history.cyr`:** `SlHistoryEntry` and `SlHistoryStore` (open, open_default, record, list, get, delete).
  - One JSON line per entry, byte for byte as serde_json writes it, read as serde reads it; a line that doesn't read
    is skipped.
  - Writers take `flock` on `<history>.lock`, retried every 10 ms for 5 s; a torn last line is terminated before an
    append; `delete` rewrites the file atomically and keeps every line it cannot read.
  - `list` keeps the newest entries in a bounded heap (newest first, ties in file order), each line parsed in a
    scratch arena reset per line.
- **`src/http.cyr`:** requests over sandhi with `read_ms`, `write_ms` and `total_ms` (L10), Rust's status text
  (reason phrase, lossy UTF-8, the 512-byte cut), Rust's "too large" text, and endpoint URLs with the url crate's
  segment encoding.
- **`src/spawn.cyr`** (L3): a tool run with bytes on its stdin and its stderr kept, in one poll loop; SIGPIPE blocked
  and consumed through a signalfd.
- **`src/capture.cyr`:** `SlCaptureClient` (capture, capture_full, capture_region, capture_monitor, list_monitors,
  save_to_file, copy_to_clipboard), `RegionSpec`, session detection, the clipboard's MIME sniff from image 0.25.10's
  table. Core gained `SlMonitor` and `SlCaptureRegion`, and Rect's Debug form.
- **`src/daimon.cyr`:** the configs (with Rust's JSON and a Debug that never shows the key) and the clients,
  retargeted (D2): `register_agent` posts to daimon's `POST /v1/agents`; `ocr` asks hoosh's chat completions,
  downscaling and re-encoding the image as JPEG until the request fits hoosh's 1 MiB cap (L8), and scales the regions
  back. `heartbeat` is gone.
- **`src/scratch.cyr`:** a freelist arena handed to sandhi and bayan, so requests and parses leave nothing behind (a
  request with a 256 MiB cap leaves 736 bytes on the bump heap; a parse, none).
- **`src/json.cyr`**, for every reader: `-0` reads as −0.0 and an integer past i64 as the nearest double, as serde
  reads them (bayan read 0 and refused); a float literal past f64 is refused in a field selah reads; strings must be
  UTF-8. One pass, a word at a time through plain ASCII.
- **Rust's `{:?}` beyond ASCII:** `src/debug_data.cyr`, generated from Rust (914 ranges), makes every Debug text
  exact.
- **Divergences (ADR 0002):**
  - #21: a defect in a member serde ignores (a duplicate key, a lone surrogate, invalid UTF-8) is refused.
  - #22: the HTTP layer's own transport texts; sandhi's PROTOCOL error past its buffer; the endpoint kept as given.
  - #23: the clipboard ends when the tool exits, and a tool that leaves input unread is an error.
  - #1, #6, #9 and #18 extended: WebP capture refused; OCR needs a model, and a fenced answer is unwrapped;
    `with_timeout`; `save_to_file` atomic and 0600.
- **Golden:** a new `system` module, 662 rows (654 ok, 8 accepted), through Rust's own HistoryStore and clients
  against a loopback copy of `serve_once`. Rust lists every Cyrius-written history file (`oracle --reverse`).
  Identical on x86_64 ELF, aarch64 (qemu) and x86_64 PE (wine). Two mutation probes showed the gates bite.
- **Tests:**
  - `history.tcyr`: 18 Rust tests, the `HistoryStore::open` doctest and `test_history_store_integration`.
  - `http.tcyr`: 6 Rust tests, against a loopback mock server on a thread (`tests/mock_http.cyr`).
  - `capture.tcyr`: 19 Rust tests, and the spawn helper's cases; also run under qemu-aarch64.
  - `daimon.tcyr`: 20 Rust tests (the two heartbeat tests as one), and the OCR downscale end to end.
- **Benches** (new, with Rust's numbers from `oracle --bench`): `history_record` 0.84×, `history_list_1000` 11×,
  `history_get_1000` 19×, `history_delete_miss_1000` 16×, `capture_parse_1mb` 96×.
  - The scratch allocator went from a freelist call per allocation to an arena on the freelist (3.5 µs a history
    line to nothing), and the JSON pre-pass was fused into one word-at-a-time pass (2.2 to 0.75 µs a line; 29 to
    19 ms for the 1 MiB answer).
- **Filed:**
  - cyrius: no spawn that feeds stdin (L3);
  - bayan: the JSON parser's throughput (L21), and base64 encoding added to the allocator issue (L19);
  - sandhi: the whole response cap reserved per request, and over-cap reported as PROTOCOL (L22).

### Port — M4 (annotation)

- **`src/raster.cyr`:** Rust's rasterizer in Rust's arithmetic.
  - Rect geometry in f32, pixel bounds rounded outward, saturating float → int casts.
  - Fill, ranga `blend_row` for highlights, stroke, and stamp.
  - The ellipse, sampled at a bound of 2^20 points; lines clipped with Liang–Barsky, then Bresenham.
- **`src/annotate.cyr`:**
  - `SlAnnotationCanvas`: add, remove, clear, count, `apply_redaction`.
  - The layer file is serde_json's pretty print, byte for byte, read back as serde reads it.
  - `to_svg`, and `render_to_image`, which refuses NaN redactions first.
- **`src/selah.cyr`:** `selah_decode_image_data`, `selah_annotate_image`, `selah_redact_image`.
- **`src/fsutil.cyr`** (brought forward from M5): bounded reads that refuse non-regular files, atomic 0600 writes, and
  private directories.
- **Divergences (ADR 0002):**
  - #18: the layer file is written atomically and 0600.
  - #19, a Rust defect: Rust wrote a layer it could not load back when a region was not finite. The port refuses
    that save.
  - #20: the API shapes of ids, vecs and returned bytes.
- **Golden:** a new `annotate` module, 3,457 rows: render by CRC of the RGBA over every kind × 29 rect classes × 3
  colours on 1×1 to 512×512, SVG, layers both ways, base64 verdicts, and `redact_image`. All match.
  - Rust loads every Cyrius-written layer (`oracle --reverse`).
  - Two mutation probes showed the gates bite.
  - New fixtures: a 512×512 gradient, and a PNG carrying PII in tEXt.
- **Tests:**
  - `annotate.tcyr`: 38 Rust tests and the canvas doctest.
  - `integration.tcyr`: 14 integration tests and the three `lib.rs` doctests.
  - `fsutil.tcyr`: 7 Rust tests.
- **Benches:** `render_to_image_64x64` 61×, `render_to_image_512_bmp` 8.2×, `to_svg_100` 5.0× Rust.
  - M1's f32 printer gained an integer fast path, which took `to_svg` from 380 to 201 µs.
  - The PNG filter loop got tighter, which took `encode_png_512` from 59 to 49 ms.
- **Filed:**
  - bayan: base64 has no allocator form (L19);
  - sankoch: about 110 µs of LZ77 table reset per compression, and a level-blind rate (L20).

### Port — M3 (codecs)

- **`src/codec.cyr`:**
  - `SlImage` (RGBA8, pixels owned by selah or by chitra), `selah_convert_format`, `selah_bytes_free`, and
    `SL_MAX_IMAGE_DIMENSION` / `SL_MAX_DECODE_ALLOC`.
  - **Decoding:** the signature is sniffed (GIF stays refused). A header probe enforces Rust's limits, the larger of
    the native and RGBA buffers included, before chitra allocates. chitra's errors map to `AnnotationError`, and
    progressive and CMYK JPEG to `UnsupportedFormat`.
  - A 32-bpp `BI_RGB` BMP decodes opaque, as the format defines it (L11).
- **Encoders:**
  - `src/png_enc.cyr`: kii's PNG writer on the freelist.
  - `src/bmp_enc.cyr`: a V4 header, BI_BITFIELDS with alpha, the layout `image` writes for RGBA.
  - `src/jpeg_enc.cyr`: baseline, 4:4:4, quality 75 like Rust. Its coefficients are computed to the mathematics:
    20-bit FDCT constants, 6 fraction bits of YCbCr, round to nearest. 0.008 % of them differ from an exact f64
    evaluation, against 0.56 % for `image` 0.25.10, whose FDCT biases its odd outputs (ADR 0002 #17).
- **Gates:**
  - `decode` is gated under ADR 0003: class A, plus class B accuracy and conformance.
  - New in the harness: the `upstream` outcome and its known-defect list, exact `adr=0002#N` parsing with the error
    variant checked, and `c:` CRC tokens.
  - New `codec` module: 252 `convert_format` and 212 `encode` rows. PNG and BMP are lossless under both decoders.
    `scripts/oracle -- --reverse` has Rust decode every Cyrius-encoded file, and `-- --bench` gives Rust's codec
    numbers.
- **The JPEG encoder's bound changed after its first comparison.** It started per image, "no worse than Rust's own
  JPEG + 0.050 mean / + 2 max", and 7 synthetic-noise images failed it. Two correct encoders differ there by
  rounding noise: −1.28 to +0.55 dB per image, while the port is ahead over the corpus, 28.542 against 28.531 dB.
  It now gates on the exact mathematics instead, which the maintainer approved on 2026-11-14. The history is in
  port-parity.md §5.
- **Tests:** `tests/codec.tcyr`: 8 Rust tests and the `convert_format` doctest, plus round trips, the F4 guard and
  the refusal codes (57 assertions). The bundle smoke test converts PNG to BMP.
- **Benches:** six codec benches. Encoders run at 1.1–5.6× Rust; chitra's decoding at 19–23× (L18).
- **Filed with chitra:**
  - every decode's memory is kept for the life of the process (L16);
  - a fixed 16.7 MP cap below selah's limits (L17; a 16.8 MP fixture added);
  - decode throughput (L18).

### Port — accuracy policy (before M3)

- **[ADR 0003](docs/adr/0003-accuracy-is-the-bar.md): accuracy is the bar.**
  - Ground truth decides where it exists: source pixels, the format spec, the math. The port must be at least as
    accurate as Rust.
  - Rust's behaviour is matched exactly only where it is the contract: JSON, layers, history, SVG, enum names,
    verdicts.
  - A Rust defect is fixed in the port. A dependency defect is filed upstream with the measurement, and its rows go
    on a named known-defect list.
- **Ground-truth fixtures:** the oracle writes `fixtures/<file>.source.rgba` for the 13 JPEG fixtures. The harness
  prints chitra's and Rust's mean and max error against them.
- **What the measurement found:**
  - without chroma subsampling the decoders are equally accurate (F2: not a defect);
  - with subsampling chitra's box upsampling is 0.13–1.34 worse on the mean and up to 24 worse at the worst pixel
    (F1).
- **Class B redefined** (port plan §4, port-parity.md §5):
  - accuracy: mean and max error against the source, no worse than the reference decoder's + 0.05 / + 2;
  - conformance: K_jpeg = 2 where the decoders upsample alike.
- **Filed with chitra** (`docs/development/issues/2026-11-14-*`):
  - interpolated chroma upsampling (F1);
  - rounded sub-8-bit BMP channels (F3);
  - an opaque 32-bpp `BI_RGB` (F4);
  - the CMYK samples (F5);
  - progressive JPEG, of which selah is now the consumer.
- **ADR 0002 #16:** CMYK refused, temporarily. Ledger rows L11–L15 track the chitra filings, including the F4
  opacity guard selah adds at M3.

### Port — M2 (PII detection and smart crop)

- **`src/ai.cyr`**:
  - `selah_suggest_redactions`: emails, Luhn-checked cards (plain, dashed or space-grouped), IPv4 addresses and
    phones, each token reported once, in text order;
  - `selah_extract_text_regions`: the stub OCR;
  - `selah_suggest_smart_crop`: in f32, as Rust computes it;
  - the three result types with serde's JSON.

  Each list-returning function has an `_a` form that takes the allocator first, so a caller can keep a call's
  results in an arena (port plan D10).
- **`src/ai_data.cyr`, generated by the oracle**: Rust's `char::is_alphanumeric` as 858 code-point ranges. rustc
  1.100 carries Unicode 18.0.0 and the stdlib's `lib/unicode` 17.0.0, so only a table from Rust matches the email
  trim exactly.
- **Golden corpus**: `ai`, 8,451 rows (Rust's test inputs, a seeded PII generator, every image fixture through the
  OCR stub, crops up to `u32::MAX`), every one class A and equal on x86_64 ELF, aarch64 and x86_64 PE.
- **Ported Rust tests**: `tests/ai.tcyr` (39 tests and the doctest, plus one Cyrius-only test of the `_a` forms).
- **Benches**: the four M2 benches, at 5.6× to 7.2× Rust.
- **Surface parity**: 37/37.

### Port — M1 (foundation)

- **Modules** (`src/`), bundled as `dist/selah.cyr` through `[lib]`:
  - `error`: `SlError` codes; fallible functions take a trailing `detail_out = 0` for the message (port plan D7);
  - `log`: sakshi, bote's contract;
  - `fmtf`: the shortest round-trip digits of f32 and f64 in Rust's Display and serde_json's forms (impetus's
    Burger & Dybvig printer, generalised as pravash's);
  - `json`: serde_json's string escaping, and readers on bayan that accept and refuse what serde does (both of
    serde's enum forms, and the array form of a struct);
  - `uuid`: v4 ids, written hyphenated or simple, read in all four of `Uuid::parse_str`'s forms;
  - `rfc3339`: chrono's AutoSi writer and its relaxed parser, item by item;
  - `geometry`: `SlRect` in hisab's `{min, max}` f32 layout, so every operation rounds as Rust's does;
  - `core`: the enums, `xml_escape`, `derive_output_path`, `SlColor`, `SlRedactionTarget`, `SlCaptureSource`,
    `SlAnnotation`, each with its Display and serde JSON.
- **Golden corpus**: six new oracle modules (`error`, `fmtf`, `geometry`, `core`, `uuid`, `rfc3339`), 34,863 rows,
  every one class A and every one equal, on x86_64 ELF, aarch64 and x86_64 PE.
- **Ported Rust tests**: `tests/error.tcyr`, `tests/geometry.tcyr`, `tests/core.tcyr` (64 tests and 7 doctests, plus
  three Cyrius-only); `tests/selah.tcyr` includes `dist/selah.cyr` the way a consumer does.
- **Benches**: the six M1 benches against Rust in `docs/benchmarks-rust-v-cyrius.md` (5.2× to 32×).
- **Surface parity**: `scripts/surface_parity.py`, 34/34 for the ported modules; in CI with `distlib --check`.
- **ADR 0002** rows #14 (serde_json's error text is not reproduced; the verdict is) and #15 (rect accessors return the
  f32's exact f64, since Cyrius has no f32 return type).
- **Filed upstream**: cyrius `2026-11-14-chrono-rfc3339-has-no-fraction-or-offset` (ledger L5).

### Port — M0 (initialize)

- **Oracle frozen**: 0.30.0 (tag `0.30.0`, `1a494b4`) moved to `rust-old/` by `cyrius port` on Cyrius 6.7.18. It is
  green from there: 289 tests. `rust-old/Cargo.lock` is tracked (`.gitignore` ignores only `/Cargo.lock`), so the
  oracle builds against its released dependency versions. The Rust CI, scripts, development guide and architecture
  overview moved to `rust-old/`.
- **Scaffold repaired** (cyrius issue `2026-11-08-cyrius-port-clobbers-project-docs-and-omits-bench`):
  - `CLAUDE.md` merged from the Rust rules and the scaffold's Cyrius rules;
  - the roadmap restored, with the port milestones on top;
  - `state.md` written for the real version;
  - `cyrius.cyml` takes `version = "${file:VERSION}"`, and `[test] stdlib` has `bench`;
  - the six stub functions are documented, so `cyrius audit` passes.
- **Manifest**:
  - chitra 1.3.1 and ranga 2.4.0;
  - bote 3.8.15, optional behind `[features] mcp`;
  - sankoch through chitra's zlib profile, not the full fold.
  - `lib/` and `cyrius.lock` are vendored by `cyrius deps --features mcp`.
- **CI**: the scaffold's Cyrius workflow, extended with `test --bounds`, both `deps --locked` profiles, `audit`, and
  a no-`@unsafe` check on `src/`.
- **ADRs**: [0001](docs/adr/0001-cyrius-port-with-rust-oracle.md) (the port and its oracle) and
  [0002](docs/adr/0002-port-api-divergences.md) (the API changes, each with its parity comparison).
- **Toolchain probes**: f32 rect arithmetic is bit-identical to Rust; small values through `Result`; chitra,
  sankoch and bayan in one unit; bote's dispatcher; sandhi against a mock server; the error-detail design. Results
  are in the port plan §2. Upstream:
  - daimon and hoosh issues filed for the routes selah needs;
  - a data point appended to sandhi's `total_ms` issue.
- **Golden generator** (`scripts/oracle/`):
  - a Rust crate on `rust-old/` by path, with its lock seeded from `rust-old/Cargo.lock` (every shared crate at the
    oracle's version);
  - deterministic output, with `--check`;
  - format 1 is specified in its README;
  - the first module, `decode`: 63 fixtures (PNG in every colour type and depth, Adam7, tRNS; BMP in palette, RLE,
    bitfield, top-down and V4 forms; JPEG baseline at every subsampling, with restart intervals, progressive and
    CMYK; WebP; GIF; malformed and oversized inputs), with Rust 0.30.0's verdict and RGBA through `annotate_image`.
- **Parity harness** (`tests/parity.tcyr`, `tests/parity_core.cyr`): replays `tests/golden/modules.txt`. Each row
  ends ok, FAILED, measured, accepted (ADR 0002) or pending; the exit code is the number of failing modules.
- **Decode baseline** ([port-parity.md](docs/development/port-parity.md)), chitra 1.3.1 against Rust's decoders:
  - every PNG and most BMPs bit-identical, and every refusal agrees;
  - JPEG within 2 without chroma subsampling;
  - five findings for M3 to settle: chroma upsampling (up to 36), 16-bit BMP expansion (±1), 32-bit `BI_RGB` alpha,
    CMYK refused, and K_jpeg = 2.
  - Identical on x86_64 ELF, aarch64 (qemu) and x86_64 PE (wine).

## [0.30.0] - 2026-11-14

**Final Rust release.** selah is moving to Cyrius as **1.0.0**. This tree is frozen in `rust-old/` as the parity
oracle for that port ([`docs/development/selah-port-plan.md`](docs/development/selah-port-plan.md)). Rust consumers
stay on 0.30.x; there is no Rust 1.0.

### Changed

- **Toolchain**: MSRV 1.89 → **1.100** (edition 2024 remains the latest edition). The CI MSRV job now sets
  `RUSTUP_TOOLCHAIN=1.100`: `rust-toolchain.toml`'s `stable` channel outranked the toolchain the job installed, so
  the job ran the runner's preinstalled 1.99.1 and failed
- **ranga** 0.29 → 1.0 — `PixelBuffer` accessors; highlight blending now uses row-wise SIMD `blend_row`
- **bote** 0.50 → 0.92 — `selah_ocr` and `selah_history` carry MCP read-only tool annotations
- **reqwest** 0.12 → 0.13 (`rustls` feature, aws-lc-rs provider; `ring` no longer in the tree)
- **hisab** 1.3 → 1.4 with `default-features = false` (`geo`, `num`, `transforms` only — `num` is required because hisab 1.4's `transforms` uses it without enabling it)
- **base64** 0.22 → 0.23, **criterion** 0.5 → 0.8 (`std::hint::black_box`)
- **image** restricted to the codecs selah supports (`png`, `jpeg`, `bmp`, `webp`): exotic decoders (TIFF, EXR, GIF, AVIF, …) are no longer reachable from untrusted input; dependency tree 288 → 229 crates; the `paste` (RUSTSEC-2024-0436) ignore is gone — zero ignored advisories
- **tokio** is now optional and only pulled in by the `mcp` feature (feature set reduced to `rt`)
- **hoosh** dependency removed — it was never used; the `ai` feature is kept as a reserved no-op so existing `features = ["ai"]` keep building
- Redundant dev-dependencies removed; stale `deny.toml` license allowances and `ring` clarification removed
- `CaptureClient::capture(CaptureRegion::Window(_))` now returns `InvalidRegion` instead of silently capturing the **full screen** (daimon's API has no window selector)
- `HistoryStore::open_default()` returns an error instead of writing under `./` when neither `XDG_DATA_HOME` nor `HOME` is an absolute path; empty/relative `XDG_DATA_HOME` is ignored per the XDG spec
- `suggest_redactions()` returns matches in text order (was grouped by type) and reports each token at most once
- MCP default outputs (`selah_annotate`, `selah_redact`) are written next to the input file instead of the server's working directory; output format follows the output extension
- MCP tools only accept inputs whose content is a supported image, and only write outputs with an image extension (`selah_capture` infers the format from it; a contradicting `format` is an error)
- MCP `selah_capture` reports and records the absolute output path

### Added

- `Rect::normalized()`, `Rect::is_finite()`; `ImageFormat::from_path()`; `RedactionTarget::key()`; `FromStr` for `AnnotationKind` (case-insensitive)
- `annotate::{MAX_IMAGE_DIMENSION, MAX_DECODE_ALLOC, MAX_LAYER_FILE_BYTES, LAYER_VERSION}` and `mcp::{MAX_INPUT_FILE_BYTES, MAX_ANNOTATIONS}` limits
- `HistoryStore::path()`
- MCP `selah_ocr` `engine: "hoosh"` now actually calls hoosh (was silently ignored); response includes `engine` and `is_stub`
- `#![forbid(unsafe_code)]`
- Benchmarks: `render_to_image_512_bmp`, `to_svg_100`, `extract_text_regions_64k`

### Security

- **Redaction leaks fixed**: redaction rects with negative width/height (drag from bottom-right) drew nothing; fractional edges left partially-covered pixels unredacted. Rects are now normalized and rounded outward; a NaN redaction region is an error instead of a silent no-op. SVG output normalizes rects too (SVG drops negative sizes)
- **MCP `selah_redact` is explicit about what it did**: stub-OCR matches (which come from embedded metadata, not pixels) are reported as `metadata_matches` — the re-encoded output does not carry that metadata — with a warning that rendered text was not analyzed; if a real OCR engine reports text it cannot locate, the tool fails closed instead of writing an unredacted `*_redacted` copy. `redact_image()` logs a warning and its docs no longer suggest a pixel-redaction route that doesn't exist
- **MCP file access**: `selah_annotate`/`selah_redact` validated only the input path — `output` is now validated too (also empty/NUL paths). Inputs must be supported images (so e.g. `selah_ocr` can no longer echo a private key's contents); outputs must have an image extension and may not be an existing symlink/directory/device (no clobbering `~/.bashrc` or writing through links)
- **Resource exhaustion**: image decoding enforces dimension/allocation limits, budgeting both the native buffer and the RGBA working copy from the header (decompression bombs, incl. small-file grayscale images that expand 4×); MCP inputs and annotation layers are size-capped and must be regular files (`/dev/zero`, FIFOs rejected before opening); HTTP error bodies are truncated and response bodies size-capped; HTTP connect timeout added
- **Rasterizer**: arrows are clipped to the canvas before Bresenham (previously `i32` overflow → panic in debug builds and up to ~2³² iterations for far-off endpoints); ellipse sampling is capped, skipped when off-canvas, and clamped before integer conversion (huge partly-visible circles overflowed `i64`)
- **No panicking HTTP fallback**: if the TLS backend cannot initialise, requests return `SelahError::Api` instead of `reqwest::Client::new()` panicking
- **daimon**: `DaimonConfig::api_key` was never sent — now sent as `Authorization: Bearer`; `Debug` redacts it; agent IDs are percent-encoded path segments (no path injection) and validated
- **hoosh OCR**: confidence clamped to `0..=1`, non-finite/empty regions dropped
- **History**: file permissions `0600` (directory `0700`); `Rect` deserialization rejects non-finite/out-of-range values
- `mask_pii` panicked on multibyte UTF-8 (byte slicing) — now char-based
- `xml_escape` drops characters that are illegal in XML 1.0 so SVG output is always well-formed

### Fixed

- **JPEG output was broken**: `convert_format`/`annotate_image`/`render_to_image` to JPEG always failed (`Rgba8` unsupported by the encoder); alpha is now dropped for JPEG
- **History locking**: replaced the create/delete lockfile (stale forever after a crash) with OS file locks (`File::try_lock`); `record` now takes the lock too, so appends can no longer be lost to a concurrent `delete`; `delete` rewrites atomically (temp + fsync + rename); `list` streams with bounded memory (top-N heap) and skips invalid-UTF-8 lines instead of failing; a torn final line (crash mid-append) is terminated before the next append so that entry isn't lost
- **MCP `selah_annotate`** rejected schema-conformant input (required `id`, PascalCase `kind`, `color`); now accepts the advertised schema (lowercase/any-case kind, optional color, extra fields ignored)
- **MCP runtime**: async handlers ran via `Handle::block_on`, which deadlocks on a current-thread runtime; now uses a private runtime on a scoped thread
- **MCP argument validation**: invalid `format`, `region`, `since`, `limit`, `engine` and `targets` are errors instead of being silently defaulted/ignored; output is validated before capturing
- **PII detection**: emails/IPs/cards followed by punctuation (`user@example.com.`, `10.0.0.1.`) were missed; space-grouped cards (`4111 1111 1111 1111`, Amex `3782 822463 10005`) and `(555) 123-4567` are detected; IPs are no longer also reported as phone numbers; removed an `unwrap()`
- **SVG arrows** referenced an undefined `#arrow` marker; each arrow now gets its own marker in its color
- Clipboard: MIME type sniffed from data (was always `image/png`); stdin fed from a separate thread and only the exit status awaited (avoids pipe deadlock with forking clipboard tools); empty `WAYLAND_DISPLAY` no longer counts as Wayland
- `CaptureClient` regions: partly off-screen regions are clipped instead of shifted; empty/non-finite regions rejected; `capture_monitor("")` rejected
- `DaimonClient`/`HooshClient` trim trailing slashes from endpoints
- Annotation layers with a newer `version` are rejected instead of misread

### Performance

Criterion medians, `./scripts/bench-history.sh` (baseline = pre-upgrade `424dc7e`; history in `bench-history.csv`):

| Benchmark | Baseline | Deps only | Final | vs baseline |
|-----------|---------:|----------:|------:|------------:|
| `render_to_image_64x64` | 24.7 µs | 17.5 µs | 17.6 µs | **−29%** |
| `render_to_image_512_bmp` (new) | — | 2.48 ms | 1.39 ms | **−44%** vs deps |
| `to_svg_100` (new) | — | 49.0 µs | 43.2 µs | **−12%** vs deps |
| `extract_text_regions_64k` (new) | — | 88.3 µs | 66.8 µs | **−24%** vs deps |
| `suggest_redactions_clean` | 830 ns | 710 ns | 412 ns | **−50%** |
| `suggest_redactions_pii` | 1.27 µs | 1.17 µs | 513 ns | **−60%** |
| `suggest_redactions_long` | 73.5 µs | 69.6 µs | 41.1 µs | **−44%** |
| `xml_escape_plain` | 36.0 ns | 45.5 ns | 23.3 ns | **−35%** |
| `xml_escape_long` | 2.92 µs | 2.72 µs | 679 ns | **−77%** |
| `xml_escape_special` | 114 ns | 103 ns | 139 ns | +22% |
| `rect_intersects` | 1.33 ns | 1.16 ns | 1.06 ns | −20% |
| `rect_contains_point` | 0.99 ns | 1.25 ns | 1.31 ns | +33% |

- Rendering: row-slice fills and SIMD `blend_row` instead of per-pixel `set_rgba`/`blend_pixel`; no RGBA copy when the decoded image is already RGBA (`into_rgba8`)
- PII detection: single pass, no per-token allocations
- `xml_escape`: table-driven scan with bulk copies and a no-escape fast path. The dense-special-character input is slower because it now also filters XML-illegal characters (the realistic plain/long inputs are 35–77% faster)
- `rect_contains_point` normalizes negative-size rects (correctness); still ~1.3 ns

### Known limitations (unchanged by this release)

- The local OCR is a stub: it scans encoded file bytes, so it can report spurious matches from compressed pixel data and never sees rendered text
- The MCP server does not confine paths to a root directory (absolute paths are allowed by design)
- No aggregate rendering budget per `selah_annotate` call beyond `MAX_ANNOTATIONS` and per-shape caps
- `read_limited` checks the file type before opening; a path swapped for a FIFO in that window can still block
- `CaptureClient::save_to_file` writes with the process umask (typically `0644`)

## [0.29.4] - 2026-03-29

### Changed

- **bote** 0.22 → 0.50 — migrated MCP tool registration to `ToolDef::new()`/`ToolSchema::new()` constructor API
- **hisab** 0.24 → 1.3
- **ranga** 0.24 → 0.29.4
- **hoosh** 1.0 added as optional dependency behind `ai` feature flag
- Updated all transitive dependencies to latest compatible versions

## [0.24.3] - 2026-03-24

### Changed

- **Major restructure**: converted from workspace with 5 sub-crates + binary into a flat `[lib]` crate
- Adopted `hisab` for geometry — `Rect` is now backed by `hisab::Rect` (f32 min/max Vec2), with custom serde for backward compatibility
- All sub-crates (`selah-core`, `selah-capture`, `selah-annotate`, `selah-ai`, `selah-mcp`) are now modules under `src/`
- Removed binary target (`[[bin]]`) — selah is now a pure library crate
- Re-export `hisab::Vec2` as `selah::Vec2` for convenience
- Added `decode_image_data()`, `annotate_image()`, and `redact_image()` convenience functions at crate root
- Added `geometry::Rect` wrapper with x/y/width/height accessors over hisab's min/max representation
- Added `#[non_exhaustive]` to `SelahError`
- Version scheme changed from CalVer to SemVer (0.24.3)
- Adopted `bote` for MCP server — replaced custom JSON-RPC implementation with bote's ToolRegistry, Dispatcher, and stdio transport
- Adopted `ranga` for annotation rendering — pixel operations use `PixelBuffer`, alpha blending uses `ranga::blend::blend_pixel()` with SIMD acceleration
- Added `daimon` module with `DaimonClient`, `DaimonConfig`, `HooshClient`, `HooshConfig` for agent lifecycle and LLM vision OCR integration
- MCP feature-gated behind `mcp` feature flag (enabled by default)
- GUI/CLI extracted to separate `taswir` application

## [2026.3.24] - 2026-03-24

### Security

- Fix SVG XSS injection: text content in `to_svg()` is now XML-escaped to prevent script injection when SVG output is rendered in a browser
- Add path traversal protection to all MCP tool file operations — paths containing `..` components are rejected
- Mask detected PII in MCP `selah_redact` tool responses — matched text is now partially redacted (e.g. `us************om`) instead of returned verbatim

### Fixed

- **Redaction pipeline**: zero-size redaction regions (from stub OCR) are now filtered out instead of silently producing unchanged images; CLI warns when OCR bounding boxes are unavailable
- **Phone detection**: require separator characters (dashes, dots, parens) to avoid false positives on timestamps, serial numbers, and other digit sequences
- **MCP server**: replaced blocking `stdin.lock().lines()` with async `tokio::io::BufReader` to avoid blocking the tokio runtime
- **GUI**: `ensure_texture()` no longer panics on image decode failure — displays error in status bar instead
- **Capture client**: `f64` region coordinates are now safely clamped to `u32` range instead of using unchecked `as` casts (negative values become 0)
- **History**: `delete` operation now uses file locking to prevent corruption from concurrent processes
- **HTTP timeout**: `CaptureClient` now sets a 30-second request timeout instead of hanging indefinitely if daimon is unresponsive
- **OCR stub honesty**: `OcrResult` now includes `is_stub` flag and confidence capped at 0.1; CLI prints explicit warning about stub limitations

### Changed

- `ImageFormat` now implements `FromStr`, eliminating duplicated format-parsing match blocks across CLI, MCP, and convert commands
- Added `derive_output_path()` helper in `selah-core` to replace duplicated `{stem}_{suffix}.{ext}` logic
- Extracted `check_response()` HTTP error helper in `selah-capture` to deduplicate response checking across 3 API methods
- Removed unused `format` parameter from `CaptureClient::save_to_file()`
- Added `xml_escape()` utility to `selah-core` for safe SVG/XML string embedding
- **78 tests** across all crates (up from 55), 0 warnings

## [2026.3.17] - 2026-03-17

### Added — Initial Release

- **selah-core**: Screenshot types, annotation primitives (shapes, text, arrows), crop regions, image formats, color and geometry types
- **selah-capture**: Daimon screen capture API client (`/v1/screen/capture`), file saving, clipboard placeholder
- **selah-annotate**: Annotation canvas with drawing tools, redaction, SVG overlay rendering
- **selah-ai**: Regex-based PII detection (email, phone, credit card, IP), rule-of-thirds smart crop suggestions, text region extraction
- **CLI**: `capture`, `annotate`, `ocr`, `redact` subcommands
- **CI/CD**: GitHub Actions for check, test, clippy, fmt, release (amd64 + arm64)

### Added — Phase 2

- **`selah convert`**: Image format conversion between PNG, JPEG, BMP, and WebP
- **Annotation persistence**: Save/load annotation layers as JSON files (`--save`/`--load` flags on `selah annotate`)
- **Enhanced history viewer**: `--json` output, `--info <uuid>` detail view, `--delete <uuid>` entry removal
- **Clipboard integration**: Marked complete (Wayland/X11 detection via `wl-copy`/`xclip`)
- **`selah gui`**: Interactive annotation GUI built on egui + eframe with tool palette, drag-to-annotate, zoom/pan, save/export
- **Multi-monitor support**: `--list-monitors` and `--monitor <id>` flags on `selah capture` via daimon API
- **Keyboard shortcuts**: In-app shortcuts for annotation tools (R/C/A/H/T/D/V), zoom (+/-/0), undo (Ctrl+Z), save (Ctrl+S)
- **72 tests** across all crates, 0 warnings
