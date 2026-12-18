#!/usr/bin/env python3
import json, sys

request = json.load(sys.stdin)
names = [item["name"] for item in request["items"]]
print(json.dumps({"status": "success", "items": [{"type": "text", "text": "\n".join(names)}]}))
