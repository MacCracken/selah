"""The core bundle (dist/selah-core.cyr, `[lib.core]`, 1.0.2) compiles as a consumer compiles it: without sandhi.

Usage, from the repo root (after `cyrius deps`, which vendors lib/):
    python3 -I scripts/check_core_bundle.py .

`cyrius test` prepends every leaf of selah's own `[deps] stdlib`, sandhi among them, to every unit, so it can't show
what the core bundle needs. A consumer's compile has only the bundle's sidecar leaves and selah's named dependencies'
bundles. This script checks:
1. dist/selah-core.deps and the bundle's `# Requires` block name no network leaf (sandhi, tls, net, sigil), and the
   bundle holds none of the network modules (src/http.cyr, src/capture.cyr, src/daimon.cyr) and calls none of their
   names;
2. tests/core_bundle.tcyr, compiled by `cyrius test --no-deps --bounds` with only those leaves, the named bundles
   (lib/chitra.cyr with its lib/sankoch-zlib.cyr, lib/ranga.cyr) and the test leaf lib/assert.cyr, is warning-free (no
   `large static data` among them) and passes;
3. the same unit with a 128 KiB pad reports the bundle's static data, printed against the compiler's 131,072 B
   advisory.
Exit 1 on any failure. Stdlib only.
"""
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
NETWORK_LEAVES = {"sandhi", "tls", "net", "sigil"}
NETWORK_MODULES = ["http.cyr", "capture.cyr", "daimon.cyr"]
NETWORK_NAMES = re.compile(r"\b(sandhi_\w+|SANDHI_\w+|_sl_http_\w+|SlHttpResponse|SlDaimon\w*|SlHoosh\w*|"
                           r"SlCaptureClient_(new|with_timeout|capture\w*|list_monitors))\b")
# selah's named dependencies' bundles as `cyrius deps` vendors them: chitra (with its own sankoch-zlib) and ranga.
NAMED = ["chitra.cyr", "sankoch-zlib.cyr", "ranga.cyr"]
ADVISORY = 131072
problems = []

deps = [l.strip() for l in (root / "dist/selah-core.deps").read_text().splitlines()
        if l.strip() and not l.startswith("#")]
bundle = (root / "dist/selah-core.cyr").read_text()
requires = re.findall(r'^include "lib/([a-z_-]+)\.cyr"$', bundle, re.M)
for leaf in sorted(NETWORK_LEAVES & (set(deps) | set(requires))):
    problems.append(f"the core bundle requires the network leaf `{leaf}`")
for m in NETWORK_MODULES:
    if f"# --- {m} ---" in bundle:
        problems.append(f"the core bundle holds src/{m}")
code = "\n".join(l for l in bundle.splitlines() if not l.lstrip().startswith("#"))
for name in sorted({m.group(1) for m in NETWORK_NAMES.finditer(code)}):
    problems.append(f"the core bundle names `{name}`")
for f in NAMED + [f"{d}.cyr" for d in deps] + ["assert.cyr"]:
    if not (root / "lib" / f).exists():
        problems.append(f"lib/{f} is missing: run `cyrius deps` first")
if problems:
    for p in problems:
        print("core bundle:", p)
    sys.exit(1)


def compile_unit(name, pad):
    """Writes build/core_bundle/<name>.tcyr (the consumer's includes, then tests/core_bundle.tcyr) and runs it."""
    out = root / "build/core_bundle"
    out.mkdir(parents=True, exist_ok=True)
    lines = [f'include "lib/{d}.cyr"' for d in deps] + [f'include "lib/{f}"' for f in NAMED]
    lines.append('include "lib/assert.cyr"')
    if pad:
        lines.append("var _core_bundle_pad: i64[16384];")
    lines.append('include "tests/core_bundle.tcyr"')
    unit = out / f"{name}.tcyr"
    unit.write_text("\n".join(lines) + "\n")
    r = subprocess.run(["cyrius", "test", "--no-deps", "--bounds", str(unit.relative_to(root))], cwd=root,
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


rc, text = compile_unit("consumer", False)
warnings = [l for l in text.splitlines() if l.startswith("warning")]
passed = re.search(r"^(\d+) passed, (\d+) failed", text, re.M)
if rc != 0 or not passed or passed.group(2) != "0":
    problems.append(f"the consumer compile fails (exit {rc}):\n{text}")
for w in warnings:
    problems.append(f"the consumer compile warns: {w}")
rc2, text2 = compile_unit("consumer_pad", True)
total = re.search(r"large static data \((\d+) bytes\)", text2)
if not total:
    problems.append(f"the padded compile reports no static data (exit {rc2}):\n{text2}")
for p in problems:
    print("core bundle:", p)
if problems:
    sys.exit(1)
static = int(total.group(1)) - 16384 * 8
print(f"core bundle: ok (no network leaf or module; a consumer's compile is warning-free and passes: "
      f"{passed.group(1)} assertions, {static} B of static data, {ADVISORY - static} B under the advisory)")
