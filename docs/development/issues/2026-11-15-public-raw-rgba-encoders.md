# Request: public PNG, JPEG and BMP encoders for raw RGBA, so a renderer can save screenshots without its own codecs

**Status:** 🟡 **OPEN**: feature request.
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
