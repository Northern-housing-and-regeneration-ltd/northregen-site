#!/usr/bin/env python3
"""Build the members-only site.

Reads index.src.html and img/, inlines every image (resized), encrypts the whole
page with AES-256-GCM using a key derived from the password (PBKDF2-SHA256), and
writes dist/index.html: a "Members only" sign-in screen that decrypts the site in
the browser. Without the password, the published files contain no readable content.

Usage:  SITE_PASSWORD=... python3 build.py
"""
import base64, gzip, io, json, os, re, sys
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = Path(__file__).resolve().parent
ITER = 310_000
MAX_W = 1400

pw = os.environ.get("SITE_PASSWORD")
if not pw:
    sys.exit("Set SITE_PASSWORD")

html = (ROOT / "index.src.html").read_text()

def data_uri(rel):
    im = Image.open(ROOT / rel).convert("RGB")
    w = MAX_W if "/team/" not in rel else 480
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=68, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

cache = {}
def sub(m):
    rel = m.group(2)
    if rel not in cache:
        cache[rel] = data_uri(rel)
    return m.group(1) + cache[rel]
html = re.sub(r'(["(])(img/[\w./-]+\.jpe?g)', sub, html)
if "img/" in re.sub(r"data:image[^\"')]+", "", html):
    print("warning: some img/ references were not inlined", file=sys.stderr)

salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, gzip.compress(html.encode(), 9), None)
payload = json.dumps({"s": base64.b64encode(salt).decode(), "i": base64.b64encode(iv).decode(),
                      "n": ITER, "c": "site.bin"})

gate = (ROOT / "gate.html").read_text().replace("__PAYLOAD__", payload)
out = ROOT / "dist"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(gate)
(out / "site.bin").write_bytes(ct)
(out / ".nojekyll").write_text("")
(out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
print(f"built dist/: page {len(gate)/1e3:.0f} KB, encrypted site {len(ct)/1e6:.1f} MB, {len(cache)} images inlined")
