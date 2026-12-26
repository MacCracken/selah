# Request: public PNG, JPEG and BMP encoders for raw RGBA, so a renderer can save screenshots without its own codecs

**Status:** ✅ **RESOLVED** in selah 1.1.0: `selah_encode_rgba`, in `dist/selah.cyr` and `dist/selah-core.cyr`.
**Filed:** 2026-11-15, from soorat's Cyrius port (`soorat/docs/development/soorat-port-plan.md`, D8 and ledger row
L9).
**Placement:** `src/png_enc.cyr` (`_sl_png_encode`, line 195), `src/jpeg_enc.cyr` (`_sl_jpeg_encode`, line 485),
`src/bmp_enc.cyr` (`_sl_bmp_encode`, line 30): all private today.
**Severity:** **Low.** soorat's plan vendors these three private encoders as a marked stand-in until this
lands.
**Affects:** selah 1.0.1.

## Summary

soorat 1.2.0's `screenshot` module reads back an RGBA8 frame from the GPU and encodes it as PNG, JPEG or BMP,
using the `image` crate in Rust. selah 1.0.1 has exactly those three encoders, and its JPEG encoder is the one
whose FDCT rounding selah corrected against `image`. But they are private:
- `selah_annotate_image` and `selah_redact_image` take **encoded** bytes;
- no public entry encodes a raw RGBA buffer.

A consumer that has pixels, not a file, has no public path.

## Request

A public entry over the existing encoders, e.g.:

```cyrius
# Encode `w × h` RGBA8 pixels; returns a Result: Ok(bytes) with the length in *len_out, or Err(SL_ERR_*).
fn selah_encode_rgba(rgba, w, h, format, quality, len_out): Result
```

Here `format` is one of `SL_FORMAT_PNG`, `SL_FORMAT_JPEG` or `SL_FORMAT_BMP`, and `quality` applies to JPEG only.
Or three public wrappers, one per format. Error codes should cover zero sizes, overflowing `w·h·4`, and
allocation failure.

## Close

soorat's `screenshot` module calls the public entry instead of its vendored copies, and its stand-in note
(`UPSTREAM(L9)`) comes out.

## Data point: soorat, 2026-12-03 (the encoder's speed)

soorat 2.0's screenshots go through these encoders (vendored until this lands; M8). Its twin of Rust's
`screenshot/encode_png_256` (a 256 × 256 RGBA8 frame) takes 9.20 ms a PNG, against Rust's 461.65 µs (cyrius 6.7.18,
x86_64, `taskset -c 10`). The time divides as follows:
- `_sl_png_filter_rows` takes 4.81 ms (about 18 ns a byte for the five candidate filters per row);
- sankoch's `zlib_compress` takes 4.32 ms (filed there).

This is the split selah's own `encode_png_512` shows (`docs/benchmarks-rust-v-cyrius.md`). The filter choice is half of
soorat's encode, and its time is selah's own.

## Resolution (selah 1.1.0)

- **`selah_encode_rgba(rgba, w, h, fmt, quality, len_out, detail_out = 0): Result`** (`src/codec.cyr`) encodes `w × h`
  RGBA8 pixels as `SL_FMT_PNG`, `SL_FMT_JPEG` or `SL_FMT_BMP`.
  - Ok holds the bytes, freed with `selah_bytes_free`, with their count in `len_out`.
  - `quality` is for JPEG only, held to 1..100. `selah_annotate_image` and `selah_redact_image` encode at 75.
  - WebP and an unknown format are `SL_ERR_UNSUPPORTED_FORMAT`. No pixels, a side of 0 or less, a JPEG side over
    65,535, more than 2^30 pixels, and a refused allocation are `SL_ERR_ANNOTATION`, with the reason in `detail_out`.
  - `tests/codec.tcyr` covers each format and each refusal, and `tests/core_bundle.tcyr` calls it as soorat would.
- **The PNG filter** scores and writes a row eight bytes at a time. On one 256 × 256 RGBA8 frame (the fastest of five
  alternating runs on a busy machine, 1.0.2 with cyrius 6.7.18 against 1.1.0 with 6.7.24):
  - `_sl_png_filter_rows`: 9.6 → 3.8 ms;
  - the whole PNG: 45.7 → 20.2 ms, sankoch's deflate being most of the rest.

  The output is byte for byte what the plain filters give; `tests/codec.tcyr` checks it against them.
- soorat drops its vendored copies when it moves to 1.1.0, which needs cyrius 6.7.23 or newer.
