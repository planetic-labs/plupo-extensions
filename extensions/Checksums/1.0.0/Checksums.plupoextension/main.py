#!/usr/bin/env python3
import hashlib
import json
import os
import sys

lines = []
for item in json.load(sys.stdin)["items"]:
    digest = hashlib.sha256()
    with open(item["path"], "rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    lines.append(digest.hexdigest() + "  " + os.path.basename(item["path"]))
print(json.dumps({"status": "success", "items": [{"type": "text", "text": "\\n".join(lines)}]}))
