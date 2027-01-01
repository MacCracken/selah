# Getting started with selah

## Depend on it

selah needs cyrius 6.7.23 or newer. In your project's `cyrius.cyml`:

```toml
[deps.selah]
git = "https://github.com/MacCracken/selah.git"
tag = "1.2.0"
modules = ["dist/selah.cyr"]
```

`cyrius deps` vendors the bundle into your `lib/`, with what it needs (chitra, ranga and the stdlib modules its
manifest names). Include nothing by hand: the manifest's modules are prepended to every build.

Without the daimon and hoosh clients (capture over HTTP, OCR), take `dist/selah-core.cyr` instead. It holds everything
else, including annotation, redaction, the codecs, PII detection, the history and the clipboard. It has no sandhi, so
your compile carries no TLS stack. A compile of it alone holds 122,184 B of static data, 8,888 B under the compiler's
advisory.

## A first program

```cyrius
fn main(): i64 {
    alloc_init();
    var n = 0;
    var png = file_read_whole_max("shot.png", 268435456, &n);
    if (png == 0) { return 1; }
    var anns = vec_new();
    var r = SlRect_new(f32_from(10.0), f32_from(10.0), f32_from(120.0), f32_from(40.0));
    vec_push(anns, SlAnnotation_new(SL_KIND_REDACTION, r, SL_COLOR_BLACK));
    var out_n = 0;
    var detail = 0;
    var t, out = selah_annotate_image(png, n, anns, SL_FMT_PNG, &out_n, &detail);
    if (is_err_result(t) == 1) {
        str_println(selah_error_display(out, detail));
        return 1;
    }
    file_write_all("shot_redacted.png", out, out_n);
    selah_bytes_free(out);
    return 0;
}

var r = main();
sys_exit_group(r);
```

Every fallible function returns a `Result` with an `SL_ERR_*` code, and its message through the optional last
argument; `selah_error_display` prints both. If you have pixels and no file (a renderer's frame), `selah_encode_rgba`
writes them as PNG, JPEG or BMP. The README's example (tested in `tests/selah.tcyr`) adds PII detection.

## An icon

`selah_encode_ico` writes several pictures as one `.ico` file, each a PNG inside: the same picture at each size, and
every size drawn for itself, because the function scales nothing. It takes a vec of `SlImage`, whose sides are 1 to
256, and keeps their order. [`../examples/png_to_ico.cyr`](../examples/png_to_ico.cyr) is a whole program around it:

```sh
cyrius build docs/examples/png_to_ico.cyr build/png_to_ico
build/png_to_ico favicon.ico icon-16.png icon-32.png icon-64.png icon-256.png
```

selah does not read icons. chitra does, from its 1.6.0 on.

## The MCP server

Take `dist/selah-mcp.cyr` instead of `dist/selah.cyr`, declare bote 3.9.0 beside it, and call
`selah_run_server("http://localhost:8090")`: the five tools over stdio. [`../mcp-tools.md`](../mcp-tools.md)
describes them.

## Working on selah itself

[`../development.md`](../development.md): building, the test suites, the golden corpus against the Rust oracle, and
the checks before a change lands.
