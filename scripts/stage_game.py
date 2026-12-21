"""Stage the locked public web runtime; do not edit the upstream checkout."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json, re, shutil, subprocess, sys

upstream, dest = (Path(p).resolve() for p in sys.argv[1:3])
lock = (Path(__file__).resolve().parents[1] / "upstream.lock").read_text().strip()
def git(*args):
    return subprocess.check_output(["git", "-C", str(upstream), *args])
if git("rev-parse", "HEAD").decode().strip() != lock:
    raise SystemExit("Checkout must be exactly the commit in upstream.lock")
tracked = tuple(x.decode() for x in git("ls-files", "-z", "index.html", "assets", "src").split(b"\0") if x)
if git("status", "--porcelain", "--untracked-files=no", "--", "index.html", "assets", "src"):
    raise SystemExit("Upstream has modified tracked runtime files. Use a clean checkout.")
for path in tracked:
    if path.startswith("src/sections/"):  # assembled runtime is src/game.js
        continue
    src = upstream / path
    if not src.is_file() or src.is_symlink():
        raise SystemExit(f"Missing or non-regular upstream runtime file: {path}")
    target = dest / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)

order = json.loads((upstream / "src/sections/order.json").read_text())
if (upstream / "src/game.js").read_text() != "".join((upstream / name).read_text() for name in order):
    raise SystemExit("Committed game.js is stale relative to upstream build.py")

class Refs(HTMLParser):
    def handle_starttag(self, tag, pairs):
        opts = dict(pairs)
        for field in ("src","srcset","data-src","href"):
            if tag not in ("link","script","img","audio","video","source") or not opts.get(field):
                continue
            url = urlsplit(opts[field])
            if not url.scheme and not url.netloc and url.path and not (dest / unquote(url.path.lstrip("/"))).is_file():
                raise SystemExit(f"Missing packaged entry reference: {url.path}")
parser=Refs()
parser.feed((dest/"index.html").read_text())

# Android-only: raise the warmed High resolution ceiling, not the boot or rescue ceilings.
game = dest/"src/game.js"
source = game.read_text()
old = "[[.66,145000],[.78,176000],[.61,118000]][mode]"
new = "[[.66,145000],[.96,270000],[.61,118000]][mode]"
if source.count(old)!=1:
    raise SystemExit("Android quality adaptation needs review for this upstream revision")
game.write_text(source.replace(old,new))
report={"sourceCommit":lock,"gameVersion":"v66-movement-fixes","fileCount":sum(p.is_file() for p in dest.rglob("*")),
        "graphics":{"highWarmPixelCap":270000,"browserHighWarmPixelCap":176000,"preservesAdaptiveFallback":True,"displayHDR":False}}
print(json.dumps(report,indent=2))
