# Request: a bundle without the HTTP client, so a consumer of the image functions doesn't take sandhi, tls and sigil

**Status:** ✅ **RESOLVED** in selah 1.0.2: `dist/selah-core.cyr`, the `[lib.core]` profile.
**Filed:** 2026-12-03, from soorat's Cyrius port, M8 part e (`soorat/docs/development/port-parity.md` §1.29, probe
P33; ledger row L32).
**Placement:** the `[lib]` bundle (`dist/selah.cyr`) and its sidecar (`dist/selah.deps`, which lists `sandhi`). The
HTTP client is `src/http.cyr` (the only file that calls sandhi), used by `src/daimon.cyr` and by `src/capture.cyr`'s
daimon half (`_sl_post_capture`, `SlCaptureClient_capture*`, `SlCaptureClient_list_monitors`).
**Severity:** **Medium** for soorat: its `[lib.screenshot]` profile can't take selah until this lands.
**Affects:** selah 1.0.1 (`7ed1908`).

## Summary

soorat 1.2.0's `screenshot` feature calls selah for six functions: the format mapping, a capture's `Screenshot` record,
`annotate_image`, `redact_image` and the clipboard copy. None of them reaches HTTP. But `dist/selah.cyr` includes
`lib/sandhi.cyr` for its daimon and hoosh clients, and sandhi brings `tls` and `sigil`. That static data lands in every
compile that includes the bundle: DCE drops unreached functions, not global data.

Measured by soorat's probe P33 (`scripts/probes/bundle/run.sh p33`: a minimal `selah_annotate_image` consumer, then one
piece of the closure at a time, cyrius 6.7.18):

| static data over soorat's stdlib leaves | |
|---|---:|
| the bundle | 163,264 B |
| of which `sandhi` (with `tls` and `sigil`) | 113,376 B |
| of which `sigil` alone | 104,240 B |
| bayan, random, chrono, chitra, ranga, sankoch-zlib | 20,320 B |
| selah's own modules | 34,384 B |
| **the bundle less `http.cyr`, `capture.cyr`, `daimon.cyr` and its `sandhi` include** | **54,880 B** |

The compiler's static-data advisory is 131,072 B. The bundle alone, on soorat's leaves, holds 177,256 B and warns. With
soorat's GPU profile the compile holds 224,704 B; with the cut bundle, 116,872 B, under the advisory. soorat's gate
allows no warnings.

Most of sigil's share is a sizing bug in sigil itself, filed there
(`sigil/docs/development/issues/2026-12-03-byte-buffers-declared-as-i64-slots.md`). Fixing it frees 78,400 B, but the
GPU compile with the full bundle would still hold 146,304 B. So the HTTP client has to be separable.

## The request

A second bundle that has everything except the network clients, for example `[lib.core]` → `dist/selah-core.cyr`:
- **left out:** `src/http.cyr`, `src/daimon.cyr`, and the daimon client in `src/capture.cyr`;
- **its sidecar:** no `sandhi`;
- **kept:** the clipboard (`SlCaptureClient_copy_to_clipboard` and `selah_detect_session_type`, which spawn `wl-copy` or
  `xclip`), along with `annotate`, `redact`, the codecs, the core types and history.

One way to do it: split `capture.cyr` into `clipboard.cyr` (core) and `capture.cyr` (the daimon client, after
`http.cyr`). `[lib]` keeps its list, so `dist/selah.cyr` is unchanged for its consumers. A bundle whose network half
is a profile (`[lib.net]`) would serve as well.

## Close

soorat's `[lib.screenshot]` declares `[deps.selah]` with `modules = ["dist/selah-core.cyr"]`, its six selah-typed
functions and Rust's three tests land, and ledger row L32 closes.

## Resolution (selah 1.0.2)

- `src/capture.cyr` was split. Its local half (`SlCaptureClient_save_to_file`, `selah_detect_session_type`,
  `SlCaptureClient_copy_to_clipboard` and their helpers) is `src/capture_local.cyr`. `capture.cyr` keeps the daimon
  client.
- `_sl_truncate` moved from `src/http.cyr` to `src/json.cyr`.
- `[lib.core]` is the `[lib]` list less `http.cyr`, `capture.cyr` and `daimon.cyr`. Its sidecar is sakshi, io, str,
  result, bayan, random, tagged, chrono and syscalls, with no sandhi.
- `scripts/check_core_bundle.py` (CI and the cleanliness check) compiles `tests/core_bundle.tcyr` with only those
  leaves and the named dependencies' bundles, as a consumer's compile has them. It requires that compile to be
  warning-free and passing: 68,504 B of static data, 62,568 B under the advisory.

