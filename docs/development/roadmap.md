# Selah Roadmap

> Volatile state lives in [`state.md`](state.md); finished work is in [`CHANGELOG.md`](../../CHANGELOG.md). The
> Cyrius port (M0–M7, 1.0.0) is complete; its plan of record, with the conversion ledger the `L` numbers below refer
> to, is [`selah-port-plan.md`](selah-port-plan.md). The Rust crate's roadmap through 0.30.0 is in git history and
> `rust-old/`; its open items are carried into the versions below.

## Upstream fixes, picked up as they land

Each item retires a workaround or a limit when the named fix lands upstream. Every issue is filed in its own
repository, with selah's measurement, unless the item says otherwise.

- [x] **1.0.2:** a bundle without the HTTP client, for soorat's screenshot profile
  (`docs/development/issues/archived/2026-12-03-a-bundle-without-the-http-client.md`): `dist/selah-core.cyr`,
  `[lib.core]`
- [x] **1.1.0:** everything below was fixed upstream by cyrius 6.7.24 and its libraries, and is taken up:
  - sigil: byte buffers declared as i64 slots. The full bundle's compile on a consumer's leaves holds 166,952 B of
    static data (177,088 B before), not the 99 KB this item expected, because ganita grew at the same time (below)
  - bote: the stdio line limit (L23), 4 MiB now
  - sandhi: the over-cap answer named (L22), and `total_ms` bounding a blocked read (L10)
  - bayan: base64 with an allocator (L19), and the JSON parser's speed (L21)
  - sankoch: inflate (part of L18), and the table reset of each compression (L20)
  - hoosh: images to every provider, and an 8 MiB body limit (L8)
  - cyrius: the freelist's reuse of large blocks (L24), a spawn that feeds stdin (L3), the RFC 3339 writer (L5), a
    bounded heap for the history list (L4), a shortest float printer (L1), and the `#derive(Serialize)` defects (L2;
    the hand-written codecs stay, because the derived reader accepts what serde refuses)
- [x] **1.1.0:** a public encoder for raw RGBA pixels, for soorat's screenshots
  (`docs/development/issues/archived/2026-11-15-public-raw-rgba-encoders.md`): `selah_encode_rgba`
- [ ] chitra: PNG decode speed (L18, `chitra/docs/development/issues/2026-11-14-decode-throughput-is-about-20x-rust-image.md`)
- [ ] ranga: a bundle without ganita. selah calls only ranga's `blend_row`, but the bundle includes ganita, and since
  ganita 1.5.1 that is 53,152 B of tables in every compile, the core bundle's included. Not filed yet
- [x] **1.2.0:** chitra 1.6.0, which reads icons: `tests/ico.tcyr` reads back whole files of `selah_encode_ico` with it
- [ ] majra: a Windows (PE) build, without which the MCP bundle has none

## 1.2.0 — writing icons

- [x] **Writing `.ico` files**, decided 2026-12-31 and next after the desktop's new pointers, as the second piece of the
  AGNOS icon work: `selah_encode_ico`. Reading them is chitra's, from its 1.6.0 on
  - One function takes several RGBA pictures and writes one file. `selah_encode_rgba` takes one picture, and an icon is
    the same picture at several sizes
  - Every picture goes in as a PNG, which `_sl_png_encode` writes already: what is new is the directory in front. A
    side is 1 to 256, and 256 is written as 0
  - The first file: the site icon of AGNOS, out of `agnosticos/docs/brand/agnos-icon-{16,32,64,256}.png`, written by
    `docs/examples/png_to_ico.cyr`. ImageMagick and chitra 1.6.0 read each picture back equal to its PNG
  - It stays out of `SL_FMT_*`, and capture, annotation and the MCP tools do not offer it: a screenshot is no icon

## 1.3.0 — the selah-side items

- [ ] **CMYK and YCCK JPEG.** chitra 1.4.0's `chitra_jpeg_decode_cmyk` returns the samples and the Adobe transform;
  selah converts them to RGB, approximate unless the file carries an ICC profile, measured against the CMYK
  fixture's source and Rust. Closes ADR 0002 #16 (L14)
- [ ] **A format-aware metadata scan for the stub OCR**: skip compressed pixel data (PNG `IDAT`, JPEG scans), so the
  scan stops finding "text" in it (Rust roadmap)
- [ ] **MCP: optional path confinement** to an allowed root directory (Rust roadmap)
- [ ] **MCP: a per-call rendering work budget** for `selah_annotate` (Rust roadmap)

## 1.4.0 — the live services

- [ ] **Capture against a live daimon** once its `/v1/screen/*` routes ship (L9,
  `daimon/docs/development/issues/2026-11-14-selah-screen-capture-routes.md`). If daimon's contract differs from
  Rust's, retarget `CaptureClient` under an ADR 0002 row
- [ ] **OCR checked on real providers.** hoosh passes images to Anthropic, Gemini and Ollama models since 2.13.2, as
  well as to OpenAI-compatible ones, and selah asks within its 8 MiB limit since 1.1.0 (L8, closed). Neither has been
  run against a real provider
- [ ] **Redaction that sees the pixels**: map OCR bounding boxes to PII matches, so `selah_redact` redacts text
  rendered in the image instead of failing closed (Rust roadmap)

## 1.5.0 — WebP, and retiring the oracle

- [ ] **WebP decode and encode** (ADR 0002 #1), in selah or a sibling codec package; the Rust oracle covers it
  (`image` decodes lossy and lossless, encodes lossless)
- [ ] **Remove `rust-old/`** once WebP is done or explicitly dropped and the corpus and its generator are archived
  (port plan §7)
- [ ] **A shared encoder package** (L6): selah's PNG, BMP, JPEG and ICO writers, which aethersafta and kiran would
  otherwise each carry. Where it lives is the maintainer's call

## Later (1.x)

Carried from the Rust roadmap (0.25–0.26); each needs a service API that does not exist yet.

- [ ] Describe a screenshot's content through hoosh
- [ ] Smart crop by content saliency through hoosh (the rule-of-thirds crop stays the fallback)
- [ ] Annotation suggestions
- [ ] Agent lifecycle with daimon: registration is there (ADR 0002 #4); a heartbeat returns once daimon keeps
  liveness for an API agent (ADR 0002 #5)
- [ ] Index screenshots for semantic search through daimon, and query their content in natural language (RAG)
- [ ] agnoshi intents (voice-driven capture)
- [ ] t-ron as MCP security middleware

Dropped from the Rust roadmap: "adopt ranga for format I/O" (chitra decodes and selah encodes; the encoders' home is
the 1.5.0 item above).
