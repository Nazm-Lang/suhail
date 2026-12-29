#!/usr/bin/env python3
"""The inline scripts of a built site that server/nazm.dev.conf's security policy does not allow.

  server/hashes.py BOOK     prints each one's hash and page; status 1 when there is any

They are mdBook's own and change only with its version: add the hash to `script-src` and install the
settings on the server BEFORE the site is deployed, or the browser refuses the script."""
import base64
import hashlib
import pathlib
import re
import sys

policy = (pathlib.Path(__file__).parent / "nazm.dev.conf").read_text()
missing = {}
for page in sorted(pathlib.Path(sys.argv[1]).rglob("*.html")):
    for attributes, body in re.findall(r"<script([^>]*)>(.*?)</script>", page.read_text(), re.S):
        if "src=" in attributes or "json" in attributes or not body:
            continue
        name = "sha256-" + base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        if name not in policy:
            missing.setdefault(name, page)
for name, page in missing.items():
    print(f"'{name}'  {page}")
sys.exit(1 if missing else 0)
