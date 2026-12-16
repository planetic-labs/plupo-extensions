#!/usr/bin/env python3
import json, os, sys

request = json.load(sys.stdin)
names = [os.path.basename(item["path"]) for item in request["items"]]
print(json.dumps({"status": "success", "items": [{"type": "text", "text": "\n".join(names)}]}))
