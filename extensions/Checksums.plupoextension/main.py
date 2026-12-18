#!/usr/bin/env python3
import hashlib
import json
import os
import sys

lines = []
request = json.load(sys.stdin)
items = request["items"]
running = request["paths"]["running"]


def check_running():
    if not os.path.exists(running):
        sys.exit(0)



for index, item in enumerate(items):
    check_running()
    print(json.dumps({"status": "progress", "progress": index / len(items),
                      "message": item["name"]}), flush=True)
    digest = hashlib.sha256()
    with open(item["path"], "rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            check_running()
            digest.update(chunk)
    lines.append(digest.hexdigest() + "  " + item["name"])
print(json.dumps({"status": "success", "items": [{"type": "text", "text": "\n".join(lines)}]}))
